"""Mathematical, geometry and rendered-scene contracts for the course-notation M07 cut."""

from __future__ import annotations

import inspect
import math
import unittest
from unittest.mock import patch

import numpy as np
from manim import DEFAULT_WAIT_TIME, Axes, Dot, Line, MathTex, Rectangle, Text, ValueTracker, VGroup, config

import moving_reference as mr
from moving_reference import (
    A_COEF,
    AXIS_FRAME_MARGIN_X,
    AXIS_FRAME_MARGIN_Y,
    FORMULA_MAX_RIGHT,
    FORMULA_TEX,
    FRAME_HEIGHT,
    FRAME_WIDTH,
    GRID_OPACITY,
    GRID_RUN_SLOTS,
    GRID_STEP,
    HOLD_S,
    LATTICE_HALF_X,
    LATTICE_HALF_Y,
    MORPH_END_S,
    MORPH_START_S,
    MOTION_END_S,
    MOTION_START_S,
    NEW_AXIS_HALF_X,
    NEW_AXIS_HALF_Y,
    OLD_AXIS_HALF_X,
    OLD_AXIS_HALF_Y,
    POINT_LABEL_BUFF,
    POINT_LABEL_SIZE,
    POSTHISTORY_SEGMENTS,
    PREHISTORY_FADE_START_S,
    PREHISTORY_SEGMENTS,
    PRE_MOTION_END_S,
    PRE_MOTION_START_S,
    QUIET_PAD,
    RATE,
    READOUT_DECIMALS,
    REFERENCE_DOT_RADIUS,
    REFERENCE_RING_RADIUS,
    SCALE,
    STAR_LABEL_LOW_LEFT,
    STATE_DOT_RADIUS,
    T0,
    T_STAR,
    TOTAL_S,
    WHITE_PAGE,
    X0,
    MovingReference,
    bar_g,
    build_rig,
    grid_run_counts,
    grid_runs,
    grid_handover_of_s,
    history_times,
    integrate_rk4,
    lattice_line_segments,
    physical_to_screen,
    quiet_bounds,
    reference_field,
    reference_point,
    reference_velocity,
    screen_embedding,
    selected_of_s,
    shift_of_s,
    state_at,
    tau_of_s,
    update_rig,
    x_at,
    x_flow,
)

FRAME = (-FRAME_WIDTH / 2.0, -FRAME_HEIGHT / 2.0, FRAME_WIDTH / 2.0, FRAME_HEIGHT / 2.0)


def readout_values(numbers) -> np.ndarray:
    return np.array([number.number for number in numbers])


def tex_text(mob) -> str:
    if isinstance(mob, MathTex):
        return "".join(mob.tex_strings)
    return " ".join(tex_text(sub) for sub in mob.submobjects)


def block_alpha(block) -> float:
    return float(block[0][0].get_fill_opacity())


def bounds(mob) -> np.ndarray:
    return np.array([mob.get_left()[0], mob.get_bottom()[1], mob.get_right()[0], mob.get_top()[1]])


def overlaps(first, second) -> bool:
    return not (first[2] <= second[0] or second[2] <= first[0]
                or first[3] <= second[1] or second[3] <= first[1])


def segment_hits_box(start: np.ndarray, end: np.ndarray, box: np.ndarray, slack: float = 1e-6) -> bool:
    box = box + np.array([slack, slack, -slack, -slack])
    low, high = 0.0, 1.0
    direction = end - start
    for axis in (0, 1):
        if abs(direction[axis]) < 1e-12:
            if start[axis] < box[axis] or start[axis] > box[axis + 2]:
                return False
            continue
        enter = (box[axis] - start[axis]) / direction[axis]
        leave = (box[axis + 2] - start[axis]) / direction[axis]
        if enter > leave:
            enter, leave = leave, enter
        low, high = max(low, enter), min(high, leave)
        if low > high:
            return False
    return True


def polyline_hits_box(points: np.ndarray, box: np.ndarray) -> bool:
    if len(points) < 2:
        return False
    if points[:, 0].max() < box[0] or points[:, 0].min() > box[2]:
        return False
    if points[:, 1].max() < box[1] or points[:, 1].min() > box[3]:
        return False
    return any(segment_hits_box(points[i], points[i + 1], box) for i in range(len(points) - 1))


def visible_grid_segments(grid) -> list:
    return [segment for slots in grid for segment in slots if segment.get_stroke_opacity() > 1e-9]


def horizontal_segments(grid) -> list:
    return [segment for segment in visible_grid_segments(grid)
            if abs(segment.get_start()[1] - segment.get_end()[1]) < 1e-9]


def vertical_segments(grid) -> list:
    return [segment for segment in visible_grid_segments(grid)
            if abs(segment.get_start()[0] - segment.get_end()[0]) < 1e-9]


def spec_floor(eta: float) -> float:
    """Smoothstep floor independently specified using the selected ramp width."""
    r = float(np.clip(min(eta / mr.GRID_FLOOR_ETA,
                          (1.0 - eta) / mr.GRID_FLOOR_ETA), 0.0, 1.0))
    return 0.16 * (3.0 * r * r - 2.0 * r * r * r)
def spec_grid_alphas(eta: float) -> tuple[float, float]:
    """(old, new) grid opacities of the selected profile: `F + (.32-F)*(1-h)` / `F + (.32-F)*h`."""
    floor = spec_floor(eta)
    share = float(np.clip(eta, 0.0, 1.0))
    span = GRID_OPACITY - floor
    return floor + span * (1.0 - share), floor + span * share


def grid_line_colors(grid) -> set[str]:
    return {segment.get_stroke_color().to_hex() for segment in visible_grid_segments(grid)}


def active_quiet_boxes(rig, s: float, *, include_new_tips: bool = True) -> list[np.ndarray]:
    """Quiet boxes production carves around at video time `s`.

    The visibility gates mirror `update_rig` exactly, so the run-slot contract compares
    against the boxes the scene actually uses: labels and old ghost tips are live from
    `DEGENERATE_EPS` (production draws any alpha above that), while the new axis tips join
    the carve only once the new axes are actually visible (`split > 0.02`).

    The two carve identities differ: `text_boxes` (the grid carve) adds new-axis endpoint
    tips, while `shaft_text` (the old physical-shaft carve) never contains them — the new
    endpoint tips belong to grid keepouts. Pass `include_new_tips=False` to obtain the
    shaft carve; it then also mirrors the hold extras production appends only to
    `shaft_text` once `MOTION_END_S`: the enlarged `x^*` label box and the fixed new
    y-axis strip.
    """
    readout_phase = 0 if s < MORPH_START_S else 1 if s < MORPH_END_S else 2
    stage = 0 if s < MORPH_START_S else 1 if s < MORPH_END_S else 2 if s < MOTION_END_S else 3
    boxes = [quiet_bounds((rig.readout_pre, rig.readout_morph, rig.readout_post)[readout_phase]),
             quiet_bounds(rig.formulas[stage])]
    inside = lambda box: (box[0] >= FRAME[0] + 0.08 and box[2] <= FRAME[2] - 0.08
                          and box[1] >= FRAME[1] + 0.08 and box[3] <= FRAME[3] - 0.08)
    for label in (rig.state_label_pre, rig.reference_label_pre,
                  rig.state_label_post, rig.reference_label_post):
        if label.get_fill_opacity() > mr.DEGENERATE_EPS and inside(bounds(label)):
            boxes.append(quiet_bounds(label))
    for index, (label, axis, tip_threshold) in enumerate(zip(
            (rig.new_axis_labels[0], rig.new_axis_labels[1],
             rig.old_axis_labels[0], rig.old_axis_labels[1]),
            (rig.new_axes.x_axis, rig.new_axes.y_axis,
             rig.old_axes.x_axis, rig.old_axes.y_axis),
            (0.02, 0.02, mr.DEGENERATE_EPS, mr.DEGENERATE_EPS))):
        label_box = bounds(label)
        if label.get_fill_opacity() > mr.DEGENERATE_EPS and inside(label_box):
            boxes.append(quiet_bounds(label))
        if index < 2 and not include_new_tips:
            continue  # new endpoint tips are grid keepouts, never old-carve keepouts
        for tip in axis.get_tips():
            tip_box = bounds(tip)
            if ((tip.get_fill_opacity() > tip_threshold or tip.get_stroke_opacity() > tip_threshold)
                    and inside(tip_box)):
                # production carves with raw tip geometry (padded boxes cut the shaft short)
                boxes.append(np.array(tip_box))
    if not include_new_tips and s >= MOTION_END_S:
        box = mr.quiet_bounds(rig.reference_label_post)
        boxes.append(np.array([box[0] - 0.10, box[1] - 0.10, box[2] + 0.10, box[3] + 0.10]))
        x2s, x2e = rig.new_axes.y_axis.get_start(), rig.new_axes.y_axis.get_end()
        boxes.append(np.array([min(x2s[0], x2e[0]) - 0.10, min(x2s[1], x2e[1]) - 0.10,
                               max(x2s[0], x2e[0]) + 0.10, max(x2s[1], x2e[1]) + 0.10]))
    return boxes


class ModelContractTest(unittest.TestCase):
    def test_reference_solution_and_course_error_field(self) -> None:
        for t in (0.0, 0.7, T_STAR, 4.923076923076923, 8.0):
            np.testing.assert_allclose(reference_field(t, reference_point(t)), reference_velocity(t), atol=1e-12)
            np.testing.assert_allclose(bar_g(t, np.zeros(2)), np.zeros(2), atol=1e-12)
            probe = np.array([0.2, -0.1])
            np.testing.assert_allclose(
                bar_g(t, probe),
                reference_field(t, probe + reference_point(t)) - reference_velocity(t),
                atol=1e-12,
            )

    def test_state_and_x_match_independent_rk4_and_the_analytic_flow(self) -> None:
        field = lambda t, y: reference_field(t, y)
        for t in (0.0, 0.7, T_STAR, 4.923076923076923, 8.0):
            np.testing.assert_allclose(state_at(t), integrate_rk4(field, state_at(0), 0.0, t), atol=1e-7)
            np.testing.assert_allclose(x_at(t), state_at(t) - reference_point(t), atol=1e-12)
            np.testing.assert_allclose(x_at(t), x_flow(t - T0), atol=1e-12)
            self.assertAlmostEqual(
                np.linalg.norm(x_at(t)), math.sqrt(0.4) * math.exp(-A_COEF * t), places=12)

    def test_history_samples_true_x_history_without_future(self) -> None:
        for start, end in ((0.0, T_STAR), (T_STAR, 4.0), (T_STAR, 8.0)):
            times = history_times(start, end)
            np.testing.assert_allclose(
                np.array([x_at(float(q)) for q in times]),
                np.array([state_at(float(q)) - reference_point(float(q)) for q in times]),
                atol=1e-12,
            )
            self.assertAlmostEqual(times[0], start)
            self.assertAlmostEqual(times[-1], end)
            self.assertTrue(np.all(times <= end))


class TimelineContractTest(unittest.TestCase):
    def test_clock_has_static_pre_motion_frozen_morph_continuation_and_hold(self) -> None:
        self.assertAlmostEqual(RATE, 8.0 / 13.0)
        self.assertAlmostEqual(T_STAR, 24.0 / 13.0)
        self.assertEqual((PRE_MOTION_START_S, PRE_MOTION_END_S), (2.0, 5.0))
        self.assertEqual((MORPH_START_S, MORPH_END_S), (5.0, 9.0))
        self.assertEqual((MOTION_START_S, MOTION_END_S), (9.0, 19.0))
        self.assertAlmostEqual(TOTAL_S, 20.5)
        self.assertAlmostEqual(PRE_MOTION_START_S + (T_STAR / RATE), PRE_MOTION_END_S)
        for s in (0.0, 2.0):
            self.assertAlmostEqual(tau_of_s(s), 0.0)
        self.assertAlmostEqual(tau_of_s(3.5), 12.0 / 13.0)
        self.assertAlmostEqual(tau_of_s(5.0), T_STAR)
        self.assertAlmostEqual(tau_of_s(7.0), T_STAR)
        self.assertAlmostEqual(tau_of_s(9.0), T_STAR)
        self.assertAlmostEqual(tau_of_s(14.0), T_STAR + 40.0 / 13.0)
        self.assertAlmostEqual(tau_of_s(19.0), 8.0)
        self.assertAlmostEqual(tau_of_s(20.5), 8.0)
        self.assertAlmostEqual(selected_of_s(4.999), 0.0)
        self.assertAlmostEqual(selected_of_s(5.0), 0.0)
        self.assertAlmostEqual(selected_of_s(7.0), 0.5)
        self.assertAlmostEqual(selected_of_s(9.0), 1.0)
        self.assertAlmostEqual(selected_of_s(19.0), 1.0)

    def test_display_shift_and_points_are_continuous_across_both_boundaries(self) -> None:
        for boundary in (MORPH_START_S, MORPH_END_S):
            left = boundary - 1e-7
            right = boundary + 1e-7
            point = state_at(tau_of_s(boundary))
            np.testing.assert_allclose(physical_to_screen(point, left), physical_to_screen(point, right), atol=1e-5)
            np.testing.assert_allclose(shift_of_s(left), shift_of_s(right), atol=1e-5)
        np.testing.assert_allclose(shift_of_s(3.5), np.zeros(2), atol=0.0)
        np.testing.assert_allclose(shift_of_s(5.0), np.zeros(2), atol=0.0)
        np.testing.assert_allclose(shift_of_s(7.0), 0.5 * reference_point(T_STAR), atol=1e-12)
        np.testing.assert_allclose(shift_of_s(9.0), reference_point(T_STAR), atol=1e-12)


class CoordinateGeometryContractTest(unittest.TestCase):
    def test_zoom_is_isotropic_and_main_axes_fill_the_frame(self) -> None:
        rig = build_rig()
        self.assertGreaterEqual(SCALE, 3.1)
        self.assertLessEqual(SCALE, 3.5)
        self.assertEqual(WHITE_PAGE, "#FFFFFF")
        self.assertEqual(config.background_color.to_hex(), WHITE_PAGE)
        self.assertAlmostEqual(NEW_AXIS_HALF_X, (FRAME_WIDTH / 2.0 - AXIS_FRAME_MARGIN_X) / SCALE)
        self.assertAlmostEqual(NEW_AXIS_HALF_Y, (FRAME_HEIGHT / 2.0 - AXIS_FRAME_MARGIN_Y) / SCALE)
        self.assertAlmostEqual(OLD_AXIS_HALF_X, NEW_AXIS_HALF_X)
        self.assertAlmostEqual(OLD_AXIS_HALF_Y, NEW_AXIS_HALF_Y)
        np.testing.assert_allclose(rig.new_axes.c2p(0.0, 0.0), np.zeros(3), atol=0.0)
        for axis in (rig.new_axes, rig.old_axes):
            self.assertAlmostEqual(axis.x_axis.unit_size, SCALE)
            self.assertAlmostEqual(axis.y_axis.unit_size, SCALE)
        np.testing.assert_allclose(rig.new_axes.x_axis.get_end(), [FRAME_WIDTH / 2.0 - AXIS_FRAME_MARGIN_X, 0, 0], atol=1e-9)
        np.testing.assert_allclose(rig.new_axes.y_axis.get_end(), [0, FRAME_HEIGHT / 2.0 - AXIS_FRAME_MARGIN_Y, 0], atol=1e-9)
        self.assertEqual([label.tex_strings[0] for label in rig.new_axis_labels], [r"x_1", r"x_2"])
        self.assertEqual([label.tex_strings[0] for label in rig.old_axis_labels], [r"y_1", r"y_2"])

    def test_no_opaque_white_plate_exists_in_the_scene(self) -> None:
        rig = build_rig()
        plates = [mob for mob in rig.dynamic.get_family() if isinstance(mob, Rectangle)]
        self.assertEqual(plates, [])
        self.assertFalse(any(isinstance(mob, Rectangle) for mob in rig.formulas[2].get_family()))
        self.assertFalse(any(isinstance(mob, Rectangle) for mob in rig.readout.get_family()))
        update_rig(rig, 14.0)
        self.assertTrue(any(segment.get_stroke_opacity() > 0.2 for slots in rig.new_grid for segment in slots))

    def test_initial_physical_state_and_unit_reference_fit_zoomed_view(self) -> None:
        rig = build_rig()
        np.testing.assert_allclose(state_at(T0), [1.6, 0.2], atol=1e-12)
        np.testing.assert_allclose(rig.state_dot.get_center(), screen_embedding([1.6, 0.2]), atol=1e-9)
        self.assertGreater(rig.state_dot.get_center()[0], 0.55 * FRAME_WIDTH / 2.0)
        self.assertLess(rig.state_label_pre.get_right()[0], FRAME_WIDTH / 2.0)
        self.assertGreater(rig.state_label_pre.get_left()[0], -FRAME_WIDTH / 2.0)
        self.assertLess(SCALE * float(np.linalg.norm(reference_point(0.0))),
                        min(FRAME_WIDTH / 2.0, FRAME_HEIGHT / 2.0) - 0.5)
        self.assertLess(SCALE * float(np.linalg.norm(x_at(T_STAR))), 2.0)
        self.assertLess(NEW_AXIS_HALF_Y, 1.55)

    def test_all_coordinate_axes_have_geometric_tips_at_both_ends(self) -> None:
        rig = build_rig()
        for s, axes_group in ((0.0, rig.old_axes), (9.0, rig.new_axes), (14.0, rig.new_axes)):
            update_rig(rig, s)
            for axis in (axes_group.x_axis, axes_group.y_axis):
                endpoints = ((axis.get_tip(), axis.get_end()),
                             (axis.start_tip if axis.has_start_tip() else None, axis.get_start()))
                for tip, endpoint in endpoints:
                    self.assertIsNotNone(tip)
                    self.assertGreater(float(np.linalg.norm(tip.tip_point - tip.base)), 0.0)
                    self.assertTrue(
                        tip.get_fill_opacity() > 0.01 or tip.get_stroke_opacity() > 0.01,
                        f"axis endpoint tip is missing or hidden at s={s}")
                    self.assertLess(float(np.linalg.norm(tip.tip_point - endpoint)), 1e-8)

    def test_old_axes_keep_native_tips_and_follow_minus_shift(self) -> None:
        rig = build_rig()
        self.assertIsNotNone(rig.old_axes.x_axis.get_tip())
        self.assertIsNotNone(rig.old_axes.y_axis.get_tip())
        for s in (0.0, 3.5, 5.0, 5.3, 6.4, 7.0, 9.0, 14.0, 19.0, 20.467):
            update_rig(rig, s)
            shift = shift_of_s(s)
            origin = screen_embedding(-shift)
            np.testing.assert_allclose(rig.old_axes.c2p(0.0, 0.0), origin, atol=1e-9)
            for axis, unit, half in ((rig.old_axes.x_axis, np.array([1.0, 0.0]), OLD_AXIS_HALF_X),
                                     (rig.old_axes.y_axis, np.array([0.0, 1.0]), OLD_AXIS_HALF_Y)):
                np.testing.assert_allclose(
                    axis.get_start(), screen_embedding(-half * unit - shift), atol=1e-9)
                np.testing.assert_allclose(
                    axis.get_end(), screen_embedding(half * unit - shift), atol=1e-9)

    def test_old_axis_tip_and_label_are_wholly_hidden_when_outside_frame(self) -> None:
        rig = build_rig()
        margin = 0.08
        for s in np.linspace(0.0, TOTAL_S, 81):
            update_rig(rig, float(s))
            for index, (axis, label) in enumerate(zip((rig.old_axes.x_axis, rig.old_axes.y_axis), rig.old_axis_labels)):
                tip = axis.get_tip()
                self.assertIsNotNone(tip)
                tip_bounds = (tip.get_left()[0], tip.get_bottom()[1], tip.get_right()[0], tip.get_top()[1])
                label_bounds = tuple(bounds(label))
                eps = 1e-9
                tip_inside = (tip_bounds[0] + eps >= FRAME[0] + margin and tip_bounds[2] - eps <= FRAME[2] - margin
                              and tip_bounds[1] + eps >= FRAME[1] + margin and tip_bounds[3] - eps <= FRAME[3] - margin)
                label_inside = (label_bounds[0] + eps >= FRAME[0] + margin and label_bounds[2] - eps <= FRAME[2] - margin
                                and label_bounds[1] + eps >= FRAME[1] + margin and label_bounds[3] - eps <= FRAME[3] - margin)
                tip_visible = tip.get_fill_opacity() > 0.001 or tip.get_stroke_opacity() > 0.001
                label_visible = label.get_fill_opacity() > 0.001
                alpha_high = (mr.ghost_alpha_factor(float(s)) > 0.001) and (float(s) < MOTION_END_S)
                readout_phase = 0 if float(s) < MORPH_START_S else 1 if float(s) < MORPH_END_S else 2
                stage = 0 if float(s) < MORPH_START_S else 1 if float(s) < MORPH_END_S else 2 if float(s) < MOTION_END_S else 3
                panels = [quiet_bounds((rig.readout_pre, rig.readout_morph, rig.readout_post)[readout_phase]),
                          quiet_bounds(rig.formulas[stage])]
                tip_on_panel = any(overlaps(quiet_bounds(tip), panel) for panel in panels)
                label_on_panel = any(overlaps(quiet_bounds(label), panel) for panel in panels)
                # the old y2 label also fades near the fixed new y-axis (smooth bisection guard)
                axis_fade = 1.0
                if index == 1 and rig.new_axes.y_axis.get_stroke_opacity() > 1e-6:
                    b = np.array(label_bounds)
                    axis_fade = 0.0 if (b[0] <= 0.0 <= b[2]) else float(np.clip(min(abs(b[0]), abs(b[2])) / QUIET_PAD, 0.0, 1.0))
                # The arrow has to stay joined to its carved shaft: a live text keepout that
                # cuts the shaft through the arrow base would leave the arrow floating
                # detached, and such an arrow is wholly hidden instead. Evaluated
                # counterfactually with the arrow's own keepout restored, because a hidden
                # arrow stops carving and would otherwise look joined.
                keepouts = [box for box in active_quiet_boxes(rig, float(s), include_new_tips=False)
                            if not np.allclose(box, bounds(tip))]
                joints = grid_runs(axis.get_start(), axis.get_end(), keepouts + [bounds(tip)])
                shaft_joined = bool(joints) and max(run[1][index] for run in joints) >= bounds(tip)[index] - 0.01
                if alpha_high:
                    self.assertEqual(tip_visible, tip_inside and not tip_on_panel and shaft_joined,
                                     f"ghost tip whole-or-hidden when alpha high s={s}")
                    self.assertEqual(label_visible,
                                     label_inside and not label_on_panel and axis_fade > 0.001,
                                     f"ghost label whole-or-hidden when alpha high s={s}")
                if tip_visible:
                    self.assertTrue(tip_inside, f"visible tip must be wholly inside s={s}")
                    self.assertFalse(tip_on_panel, f"visible tip must not sit on a panel s={s}")
                if label_visible:
                    self.assertTrue(label_inside, f"visible label must be wholly inside s={s}")
                    self.assertFalse(label_on_panel, f"visible label must not sit on a panel s={s}")
    def test_old_ghost_frame_persists_translated_at_022_through_hold_with_targeted_y2_clearance(self) -> None:
        rig = build_rig()
        for s in (19.0, TOTAL_S - 1e-3, 20.467):
            update_rig(rig, float(s))
            # overall ghost ~0.22
            self.assertAlmostEqual(rig.old_axes.get_stroke_opacity(), 0.22, places=2)
            # translation still applied
            shift = mr.shift_of_s(float(s))
            origin = screen_embedding(-shift)
            self.assertLess(float(np.linalg.norm(rig.old_axes.c2p(0.0, 0.0) - origin)), 0.01)
            # y1 (non-colliding) label is whole-or-hidden: visible ghost only if wholly in frame
            if rig.old_axis_labels[0].get_fill_opacity() > 0.01:
                b = bounds(rig.old_axis_labels[0])
                self.assertGreaterEqual(b[0], FRAME[0]); self.assertLessEqual(b[2], FRAME[2])
                self.assertGreaterEqual(b[1], FRAME[1]); self.assertLessEqual(b[3], FRAME[3])
                self.assertAlmostEqual(rig.old_axis_labels[0].get_fill_opacity(), 0.22, places=2)
            # y2 (colliding) label/tip targeted hidden
            self.assertLess(rig.old_axis_labels[1].get_fill_opacity(), 0.01)
            tip_y2 = rig.old_axes.y_axis.get_tip()
            if tip_y2 is not None:
                self.assertLess(tip_y2.get_fill_opacity(), 0.01)
            # shafts remain at ghost opacity (carved but visible)
            self.assertGreater(rig.old_x_runs[0].get_stroke_opacity(), 0.1)
            self.assertGreater(rig.old_y_runs[0].get_stroke_opacity(), 0.1)
            # strengthened F1 shaft + tip checks
            x2s = rig.new_axes.y_axis.get_start()
            x2e = rig.new_axes.y_axis.get_end()
            y2_label_b = bounds(rig.old_axis_labels[1])
            tip_y2 = rig.old_axes.y_axis.get_tip()
            tip_b = bounds(tip_y2) if tip_y2 is not None else y2_label_b
            if rig.old_axis_labels[1].get_fill_opacity() > 0.01:
                self.assertFalse(segment_hits_box(x2s, x2e, y2_label_b, slack=0.02))
            if tip_y2 is not None and (tip_y2.get_fill_opacity() > 0.01 or tip_y2.get_stroke_opacity() > 0.01):
                self.assertFalse(segment_hits_box(x2s, x2e, tip_b, slack=0.02))
            star_b = bounds(rig.reference_label_post)
            if rig.old_axis_labels[1].get_fill_opacity() > 0.01:
                self.assertFalse(overlaps(y2_label_b, star_b))
            if tip_y2 is not None and (tip_y2.get_fill_opacity() > 0.01 or tip_y2.get_stroke_opacity() > 0.01):
                self.assertFalse(segment_hits_box(x2s, x2e, star_b, slack=0.02) or overlaps(tip_b, star_b))
            np.testing.assert_allclose(rig.new_axes.c2p(0.0, 0.0), np.zeros(3), atol=0.0)

    def test_grid_handover_moves_old_paper_then_freezes_new_grid(self) -> None:
        rig = build_rig()
        update_rig(rig, MORPH_START_S)
        update_rig(rig, 5.3)
        shift = shift_of_s(5.3)
        self.assertGreater(float(np.linalg.norm(shift)), 0.0)
        sources = lattice_line_segments(LATTICE_HALF_X, LATTICE_HALF_Y, GRID_STEP)
        for grid, grid_shift in ((rig.old_grid, shift), (rig.new_grid, np.zeros(2))):
            for slots, source in zip(grid, sources):
                vertical = abs(source[0][0] - source[1][0]) < 1e-9
                for segment in slots:
                    if segment.get_stroke_opacity() <= 1e-9:
                        continue
                    if vertical:
                        self.assertAlmostEqual(segment.get_start()[0],
                                               SCALE * (source[0][0] - grid_shift[0]), places=9)
                    else:
                        self.assertAlmostEqual(segment.get_start()[1],
                                               SCALE * (source[0][1] - grid_shift[1]), places=9)

        for s in (0.0, 5.0, 5.3, 6.4, 7.0, 8.0, 8.4, 8.8, 9.0, 14.0, 19.0, 20.467):
            update_rig(rig, s)
            handover = grid_handover_of_s(s)
            self.assertAlmostEqual(handover, selected_of_s(s), places=12)
            expected_old, expected_new = spec_grid_alphas(selected_of_s(s))
            for old_slots, new_slots in zip(rig.old_grid, rig.new_grid):
                old_visible = [segment.get_stroke_opacity() for segment in old_slots if segment.get_stroke_opacity() > 1e-9]
                new_visible = [segment.get_stroke_opacity() for segment in new_slots if segment.get_stroke_opacity() > 1e-9]
                for alpha in old_visible:
                    self.assertAlmostEqual(alpha, expected_old, places=9)
                for alpha in new_visible:
                    self.assertAlmostEqual(alpha, expected_new, places=9)
                if old_visible and new_visible:
                    self.assertAlmostEqual(old_visible[0] + new_visible[0],
                                           GRID_OPACITY + spec_floor(selected_of_s(s)), places=9)

        sources = lattice_line_segments(LATTICE_HALF_X, LATTICE_HALF_Y, GRID_STEP)
        for s in (9.0, 14.0, 19.0, 20.467):
            update_rig(rig, s)
            for slots, source in zip(rig.new_grid, sources):
                vertical = abs(source[0][0] - source[1][0]) < 1e-9
                for segment in slots:
                    if segment.get_stroke_opacity() <= 1e-9:
                        continue
                    if vertical:
                        self.assertAlmostEqual(segment.get_start()[0], SCALE * source[0][0], places=9)
                    else:
                        self.assertAlmostEqual(segment.get_start()[1], SCALE * source[0][1], places=9)
            self.assertTrue(all(segment.get_stroke_opacity() < 1e-9
                                for slots in rig.old_grid for segment in slots))
            for slots in rig.new_grid:
                vis = [s.get_stroke_opacity() for s in slots if s.get_stroke_opacity() > 1e-9]
                if vis:
                    self.assertAlmostEqual(vis[0], GRID_OPACITY, places=9)

    def test_both_grid_identities_are_visible_through_the_whole_morph(self) -> None:
        """During 5-9 s the moving physical grid and the fixed new-coordinate grid must be
        simultaneously on screen, not one replacing the other late in the morph."""
        rig = build_rig()
        self.assertEqual(grid_handover_of_s(MORPH_START_S), 0.0)
        self.assertEqual(grid_handover_of_s(MORPH_END_S), 1.0)
        self.assertAlmostEqual(grid_handover_of_s(7.0), 0.5, places=12)

        # pre-morph: the physical paper grid is the only grid
        for s in (0.0, 2.4, 4.9):
            update_rig(rig, float(s))
            self.assertEqual(visible_grid_segments(rig.new_grid), [], f"new grid visible at s={s}")
            self.assertGreater(len(horizontal_segments(rig.old_grid)), 0)
            self.assertGreater(len(vertical_segments(rig.old_grid)), 0)
            for segment in visible_grid_segments(rig.old_grid):
                self.assertAlmostEqual(segment.get_stroke_opacity(), GRID_OPACITY, places=9)

        # interior morph: both identities carry lattice ink on screen at the same time
        for s in (5.3, 7.0, 8.8):
            update_rig(rig, float(s))
            eta = selected_of_s(float(s))
            expected_old, expected_new = spec_grid_alphas(eta)
            for grid, expected, name in ((rig.old_grid, expected_old, "old"),
                                         (rig.new_grid, expected_new, "new")):
                drawn = visible_grid_segments(grid)
                self.assertGreater(len(drawn), 0, f"{name} grid has no ink at s={s}")
                self.assertGreater(len(horizontal_segments(grid)), 0,
                                   f"{name} grid has no horizontal lattice ink at s={s}")
                self.assertGreater(len(vertical_segments(grid)), 0,
                                   f"{name} grid has no vertical lattice ink at s={s}")
                for segment in drawn:
                    self.assertAlmostEqual(segment.get_stroke_opacity(), expected, places=9)
            # one shared profile: the pair shares the floor and the complementary split
            observed = {round(segment.get_stroke_opacity(), 9)
                        for grid in (rig.old_grid, rig.new_grid)
                        for segment in visible_grid_segments(grid)}
            expected_weights = {round(expected_old, 9), round(expected_new, 9)}
            self.assertEqual(observed, expected_weights,
                             f"handover weights not complementary at s={s}: {sorted(observed)}")
            self.assertAlmostEqual(expected_old + expected_new,
                                   GRID_OPACITY + spec_floor(eta), places=12)

        # mid-morph both grids sit at the same, clearly visible half density
        update_rig(rig, 7.0)
        for grid in (rig.old_grid, rig.new_grid):
            alpha = max(segment.get_stroke_opacity() for segment in visible_grid_segments(grid))
            self.assertAlmostEqual(alpha, spec_grid_alphas(0.5)[0], places=9)
            self.assertGreater(alpha, 0.4 * GRID_OPACITY)
            self.assertGreaterEqual(alpha, 0.16)

        # post-morph: the fixed new-coordinate grid only
        for s in (9.0, 14.0, 20.467):
            update_rig(rig, float(s))
            self.assertEqual(visible_grid_segments(rig.old_grid), [], f"old grid survives at s={s}")
            self.assertGreater(len(horizontal_segments(rig.new_grid)), 0)
            self.assertGreater(len(vertical_segments(rig.new_grid)), 0)
            for segment in visible_grid_segments(rig.new_grid):
                self.assertAlmostEqual(segment.get_stroke_opacity(), GRID_OPACITY, places=9)

    def test_grid_identities_use_distinct_colors_and_a_visibility_floor(self) -> None:
        """Selected profile: distinct low-saturation colours per grid identity plus a
        smoothly ramped visibility floor, so both lattices stay legible across the whole
        5-9 s morph while the exact endpoints are preserved."""
        rig = build_rig()

        # distinct scene-local colours for the two identities
        self.assertEqual(mr.C_GRID, "#8C99A6")
        self.assertEqual(mr.C_NEW_GRID, "#A15B4A")
        self.assertNotEqual(mr.C_NEW_GRID, mr.C_AXIS)
        self.assertNotEqual(mr.C_NEW_GRID, mr.C_REFERENCE)
        update_rig(rig, 7.0)
        self.assertEqual(grid_line_colors(rig.old_grid), {mr.C_GRID})
        self.assertEqual(grid_line_colors(rig.new_grid), {mr.C_NEW_GRID})

        # exact endpoints: old-only at 5 s, new-only at 9 s
        update_rig(rig, 5.0)
        self.assertEqual(visible_grid_segments(rig.new_grid), [])
        for segment in visible_grid_segments(rig.old_grid):
            self.assertAlmostEqual(segment.get_stroke_opacity(), GRID_OPACITY, places=9)
        update_rig(rig, 9.0)
        self.assertEqual(visible_grid_segments(rig.old_grid), [])
        for segment in visible_grid_segments(rig.new_grid):
            self.assertAlmostEqual(segment.get_stroke_opacity(), GRID_OPACITY, places=9)
        for s in (5.1, 5.3, 5.6, 6.4, 7.0, 8.4, 8.8, 8.9):
            update_rig(rig, float(s))
            for grid, name in ((rig.old_grid, "old"), (rig.new_grid, "new")):
                visible = visible_grid_segments(grid)
                self.assertGreater(len(visible), 0, f"{name} grid has no ink at s={s}")
                alpha = max(segment.get_stroke_opacity() for segment in visible)
                self.assertGreaterEqual(alpha, 0.16,
                                        f"{name} grid below 0.16 at s={s}: {alpha}")
        # interior morph: both identities stay at or above the visibility floor
        for s in (5.3, 6.4, 7.0, 8.8):
            update_rig(rig, float(s))
            eta = selected_of_s(float(s))
            expected_old, expected_new = spec_grid_alphas(eta)
            for grid, expected, name in ((rig.old_grid, expected_old, "old"),
                                         (rig.new_grid, expected_new, "new")):
                drawn = visible_grid_segments(grid)
                self.assertGreater(len(drawn), 0, f"{name} grid has no ink at s={s}")
                for segment in drawn:
                    self.assertAlmostEqual(segment.get_stroke_opacity(), expected, places=9)
                    self.assertGreaterEqual(segment.get_stroke_opacity(), 0.16,
                                            f"{name} grid below the visibility floor at s={s}")

        # Dense samples include both exact endpoints and ramp boundaries; assert the selected
        # smoothstep profile directly so a discontinuity cannot hide between coarse samples.
        ramp_times = sorted(set(np.concatenate((
            np.linspace(5.0, 5.2, 41),
            np.linspace(8.8, 9.0, 41),
            np.array([5.0, 5.2, 8.8, 9.0]),
        )).tolist()))
        for s in ramp_times:
            update_rig(rig, float(s))
            expected_old, expected_new = spec_grid_alphas(selected_of_s(float(s)))
            for grid, expected, name in ((rig.old_grid, expected_old, "old"),
                                         (rig.new_grid, expected_new, "new")):
                actual = max((segment.get_stroke_opacity()
                              for segment in visible_grid_segments(grid)), default=0.0)
                self.assertAlmostEqual(actual, expected, places=9,
                                       msg=f"{name} grid opacity diverges from profile at s={s}")

        # outside the morph no extra identity appears
        for s in (0.0, 2.4, 4.9, 9.5, 14.0, 20.467):
            update_rig(rig, float(s))
            if s < MORPH_START_S:
                self.assertEqual(visible_grid_segments(rig.new_grid), [], f"new grid at s={s}")
            else:
                self.assertEqual(visible_grid_segments(rig.old_grid), [], f"old grid at s={s}")

        # geometry is untouched by the profile: same lattice positions per identity
        update_rig(rig, 7.0)
        sources = lattice_line_segments(LATTICE_HALF_X, LATTICE_HALF_Y, GRID_STEP)
        for slots, source in zip(rig.new_grid, sources):
            vertical = abs(source[0][0] - source[1][0]) < 1e-9
            for segment in slots:
                if segment.get_stroke_opacity() <= 1e-9:
                    continue
                if vertical:
                    self.assertAlmostEqual(segment.get_start()[0], SCALE * source[0][0], places=9)
                else:
                    self.assertAlmostEqual(segment.get_start()[1], SCALE * source[0][1], places=9)

        # post-morph: the fixed new-coordinate grid only
        for s in (9.0, 14.0, 20.467):
            update_rig(rig, float(s))
            self.assertEqual(visible_grid_segments(rig.old_grid), [], f"old grid survives at s={s}")
            self.assertGreater(len(horizontal_segments(rig.new_grid)), 0)
            self.assertGreater(len(vertical_segments(rig.new_grid)), 0)
            for segment in visible_grid_segments(rig.new_grid):
                self.assertAlmostEqual(segment.get_stroke_opacity(), GRID_OPACITY, places=9)

    def test_same_reference_marker_moves_to_and_remains_at_fixed_zero(self) -> None:
        rig = build_rig()
        marker_identity = id(rig.reference_dot)
        for s in (3.5, 5.0, 7.0, 9.0, 14.0, 19.0, 20.467):
            update_rig(rig, s)
            self.assertEqual(id(rig.reference_dot), marker_identity)
            if s >= MORPH_END_S:
                np.testing.assert_allclose(rig.reference_dot.get_center(), screen_embedding(np.zeros(2)), atol=1e-9)
        update_rig(rig, 7.0)
        relative = (rig.state_dot.get_center() - rig.reference_dot.get_center())[:2]
        np.testing.assert_allclose(relative, SCALE * x_at(T_STAR), atol=1e-9)

    def test_old_and_new_axis_labels_stay_apart_outside_the_crossfade(self) -> None:
        rig = build_rig()
        for s in np.linspace(0.0, TOTAL_S - 1e-3, 401):
            update_rig(rig, float(s))
            for index, (new_label, old_label) in enumerate(zip(rig.new_axis_labels, rig.old_axis_labels)):
                if min(new_label.get_fill_opacity(), old_label.get_fill_opacity()) < 0.02:
                    continue
                first, second = bounds(new_label), bounds(old_label)
                if not overlaps(first, second):
                    continue
                overlap_x = min(first[2], second[2]) - max(first[0], second[0])
                overlap_y = min(first[3], second[3]) - max(first[1], second[1])
                self.assertLess(overlap_x * overlap_y, 0.05, f"axis labels stack at s={s}")
                self.assertGreater(s, MORPH_START_S)
                self.assertLess(s, MORPH_START_S + 0.8)
                self.assertEqual(index, 0)

    def test_new_axes_reveal_early_and_old_axes_fade_as_a_moving_ghost(self) -> None:
        rig = build_rig()
        update_rig(rig, 5.0)
        self.assertLess(rig.new_axes.x_axis.get_stroke_opacity(), 0.01)
        # base old shaft strokes stay hidden: only the clipped run pools draw the old shafts
        self.assertLess(rig.old_axes.x_axis.get_stroke_opacity(), 1e-9)
        self.assertLess(rig.old_axes.y_axis.get_stroke_opacity(), 1e-9)
        self.assertGreater(max(seg.get_stroke_opacity() for seg in rig.old_x_runs), 0.99)
        self.assertLess(rig.new_axis_labels[0].get_fill_opacity(), 0.01)
        self.assertGreater(rig.old_axis_labels[0].get_fill_opacity(), 0.99)
        update_rig(rig, 6.4)
        self.assertGreater(rig.new_axes.x_axis.get_stroke_opacity(), 0.99)
        self.assertLess(rig.old_axes.x_axis.get_stroke_opacity(), 1e-9)
        self.assertLess(rig.old_axes.y_axis.get_stroke_opacity(), 1e-9)
        self.assertAlmostEqual(max(seg.get_stroke_opacity() for seg in rig.old_x_runs), 0.22, places=6)
        self.assertAlmostEqual(max(seg.get_stroke_opacity() for seg in rig.old_y_runs), 0.22, places=6)
        # Semantic contract: the displayed chart during 5-9 s is w_eta = y - eta*ybar(t*),
        # so the fixed new-coordinate labels x1/x2 must stay invisible for eta < 1.
        self.assertLess(rig.new_axis_labels[0].get_fill_opacity(), 1e-9, "x1 visible during w_eta morph")
        self.assertLess(rig.new_axis_labels[1].get_fill_opacity(), 1e-9, "x2 visible during w_eta morph")
        update_rig(rig, 8.999)
        self.assertLess(rig.new_axis_labels[0].get_fill_opacity(), 1e-9, "x1 visible just before morph end")
        self.assertLess(rig.new_axis_labels[1].get_fill_opacity(), 1e-9, "x2 visible just before morph end")
        update_rig(rig, 9.0)
        self.assertGreater(rig.new_axes.x_axis.get_stroke_opacity(), 0.99)
        self.assertLess(rig.old_axes.x_axis.get_stroke_opacity(), 1e-9)
        self.assertLess(rig.old_axes.y_axis.get_stroke_opacity(), 1e-9)
        self.assertAlmostEqual(max(seg.get_stroke_opacity() for seg in rig.old_x_runs), 0.22, places=6)
        self.assertAlmostEqual(max(segment.get_stroke_opacity() for segment in rig.new_grid[0]), GRID_OPACITY, places=6)
        self.assertLess(max(segment.get_stroke_opacity() for segment in rig.old_grid[0]), 1e-9)
        # reveal ramps only after the morph completes
        update_rig(rig, 9.2)
        self.assertGreater(rig.new_axis_labels[0].get_fill_opacity(), 0.1, "x1 not revealing after morph")
        self.assertLess(rig.new_axis_labels[0].get_fill_opacity(), 0.99, "x1 reveal too fast")
        update_rig(rig, 9.4)
        self.assertGreater(rig.new_axis_labels[0].get_fill_opacity(), 0.99, "x1 not fully revealed")
        self.assertGreater(rig.new_axis_labels[1].get_fill_opacity(), 0.99, "x2 not fully revealed")


class CarvedQuietZoneContractTest(unittest.TestCase):
    def test_grid_is_carved_around_every_live_text_box(self) -> None:
        rig = build_rig()
        for s in (0.0, 2.4, 3.5, 4.9, 5.3, 6.4, 7.6, 8.4, 9.2, 11.0, 14.0, 17.0, 19.0, 20.467):
            update_rig(rig, float(s))
            boxes = active_quiet_boxes(rig, float(s))
            self.assertGreaterEqual(len(boxes), 2)
            for grid in (rig.old_grid, rig.new_grid):
                for segment in visible_grid_segments(grid):
                    for box in boxes:
                        self.assertFalse(segment_hits_box(segment.get_start(), segment.get_end(), box),
                                         f"grid run enters a text quiet box at s={s}")
            # the carve must not hollow out the whole viewport: most lattice lines keep ink
            for grid in (rig.old_grid, rig.new_grid):
                if max(segment.get_stroke_opacity() for slots in grid for segment in slots) < 1e-9:
                    continue
                self.assertGreater(sum(1 for slots in grid if slots[0].get_stroke_opacity() > 1e-9), len(rig.old_grid) // 2)

    def test_grid_quiet_boxes_include_both_tips_for_visible_new_axes(self) -> None:
        rig = build_rig()
        for s in (5.3, 9.0, 14.0):
            update_rig(rig, s)
            boxes = active_quiet_boxes(rig, s)
            for axis in (rig.new_axes.x_axis, rig.new_axes.y_axis):
                for tip in axis.get_tips():
                    if tip.get_fill_opacity() > 0.02 or tip.get_stroke_opacity() > 0.02:
                        self.assertTrue(any(np.allclose(box, bounds(tip)) for box in boxes),
                                        f"visible new endpoint tip missing from grid carve at s={s}")

    def test_grid_run_slots_cover_every_required_split(self) -> None:
        rig = build_rig()
        sources = lattice_line_segments(LATTICE_HALF_X, LATTICE_HALF_Y, GRID_STEP)
        worst_old = worst_new = 0
        for s in np.linspace(0.0, TOTAL_S - 1e-3, 241):
            update_rig(rig, float(s))
            boxes = active_quiet_boxes(rig, float(s))
            old_shift, new_shift = shift_of_s(float(s)), np.zeros(2)
            worst_old = max(worst_old, max(grid_run_counts(old_shift, boxes)))
            worst_new = max(worst_new, max(grid_run_counts(new_shift, boxes)))
            for grid, grid_shift in ((rig.old_grid, old_shift), (rig.new_grid, new_shift)):
                for slots, source in zip(grid, sources):
                    expected = grid_runs(screen_embedding(source[0] - grid_shift),
                                         screen_embedding(source[1] - grid_shift), boxes)
                    drawn = [segment for segment in slots if segment.get_stroke_opacity() > 1e-9]
                    expected_old, expected_new = spec_grid_alphas(selected_of_s(float(s)))
                    requested_alpha = (expected_old if grid is rig.old_grid else expected_new)
                    if requested_alpha <= 1e-9:
                        self.assertFalse(drawn)
                        continue
                    self.assertLessEqual(len(drawn), GRID_RUN_SLOTS)
                    self.assertEqual(len(drawn), len(expected), f"pool truncates at s={s}")
                    for segment, (start, end) in zip(drawn, expected):
                        np.testing.assert_allclose(segment.get_start(), start, atol=1e-9)
                        np.testing.assert_allclose(segment.get_end(), end, atol=1e-9)
        self.assertLessEqual(max(worst_old, worst_new), GRID_RUN_SLOTS)
        self.assertGreaterEqual(worst_old, 1)
        measured_capacity = max(worst_old, worst_new)
        self.assertGreaterEqual(GRID_RUN_SLOTS, measured_capacity)
    def test_carve_boxes_track_readout_and_formula_phases(self) -> None:
        rig = build_rig()
        update_rig(rig, 3.5)
        pre_boxes = active_quiet_boxes(rig, 3.5)
        self.assertTrue(any(np.allclose(box, quiet_bounds(rig.readout_pre)) for box in pre_boxes))
        self.assertTrue(any(np.allclose(box, quiet_bounds(rig.formulas[0])) for box in pre_boxes))
        update_rig(rig, 14.0)
        post_boxes = active_quiet_boxes(rig, 14.0)
        self.assertTrue(any(np.allclose(box, quiet_bounds(rig.readout_post)) for box in post_boxes))
        self.assertTrue(any(np.allclose(box, quiet_bounds(rig.formulas[2])) for box in post_boxes))
        self.assertFalse(any(np.allclose(box, quiet_bounds(rig.readout_pre)) for box in post_boxes))


    def test_visible_old_shaft_runs_never_enter_live_text_boxes(self) -> None:
        rig = build_rig()
        for s in (0.0, 2.4, 3.5, 4.9, 5.3, 6.4, 7.6, 9.0, 11.0, 14.0, 16.0, 17.0, 19.0, 20.467):
            update_rig(rig, float(s))
            # `shaft_text` mirrors the physical-paper carve: live text/panels plus the old
            # ghost's own tips, but not the new endpoint tips (grid keepouts only) and,
            # at/after MOTION_END_S, plus the enlarged star box and fixed y-axis strip.
            boxes = active_quiet_boxes(rig, float(s), include_new_tips=False)
            for pool in (rig.old_x_runs, rig.old_y_runs):
                for segment in pool:
                    if segment.get_stroke_opacity() <= 1e-9:
                        continue
                    for box in boxes:
                        self.assertFalse(segment_hits_box(segment.get_start(), segment.get_end(), box),
                                         f"old shaft run enters a text quiet box at s={s}")


    def test_old_positive_tip_visibility_gates_on_its_own_axis_tip_box(self) -> None:
        """Regression: production indexed a flattened `old_tip_boxes`
        (positive-then-start per axis), so the old y-axis positive tip was judged with
        the x-axis start-tip box and stayed visible while sitting on a live panel near
        hold (s≈16) even though it overlaps the readout there."""
        rig = build_rig()
        for s in (15.999818181818181, 16.0, 16.143749999999997, 17.0):
            update_rig(rig, float(s))
            stage = 2 if s < MOTION_END_S else 3
            panels = [quiet_bounds(rig.readout_post), quiet_bounds(rig.formulas[stage])]
            for name, axis in (("x", rig.old_axes.x_axis), ("y", rig.old_axes.y_axis)):
                tip = axis.get_tip()
                box = quiet_bounds(tip)
                visible = tip.get_fill_opacity() > 0.001 or tip.get_stroke_opacity() > 0.001
                colliding = [idx for idx, panel in enumerate(panels) if overlaps(box, panel)]
                if colliding and mr.ghost_alpha_factor(float(s)) > 0.001:
                    self.assertFalse(visible,
                                     f"old {name}-axis positive tip stays visible on panel {colliding} at s={s}")


    def test_visible_old_shaft_runs_reach_their_native_arrowhead_base(self) -> None:
        """Every visible old endpoint tip must be joined to its carved shaft run.

        A tip whose shaft is cut short by a live text box floats detached from the
        ghost frame, so such a tip has to be wholly hidden instead. The samples cover
        the three windows where the old y-axis positive arrow was detached: the
        `\bar{y}(t)` label at s≈4.2, and the `x^*=(0,0)` label at s≈9.02 and s≈18.9.
        """
        rig = build_rig()
        tol = 0.01  # ~1 px at SCALE 3.30 (101.25 px per scene unit)
        samples = (0.0, 4.185, 4.2, 4.22, 4.29, 5.01, 5.05, 5.1, 5.2, 5.27,
                   9.003, 9.02, 9.037, 16.0, 18.792, 18.9, 18.997, 20.467)
        for s in samples:
            update_rig(rig, float(s))
            for pool, axis, dim in ((rig.old_x_runs, rig.old_axes.x_axis, 0),
                                    (rig.old_y_runs, rig.old_axes.y_axis, 1)):
                for tip, base_index in ((axis.get_tip(), dim), (axis.start_tip, dim + 2)):
                    if tip is None:
                        continue
                    if not (tip.get_fill_opacity() > 0.01 or tip.get_stroke_opacity() > 0.01):
                        continue  # tip is whole-hidden (e.g. targeted hold clearance)
                    visible = [seg for seg in pool if seg.get_stroke_opacity() > 1e-9]
                    self.assertTrue(visible, f"no visible carved run at s={s}")
                    tip_base = bounds(tip)[base_index]
                    if base_index == dim:
                        # positive endpoint: the shaft has to reach up to the arrow base
                        run_far = max(max(seg.get_start()[dim], seg.get_end()[dim]) for seg in visible)
                        self.assertGreaterEqual(
                            run_far, tip_base - tol,
                            f"carved shaft run stops short of the native arrowhead base at s={s}")
                    else:
                        # negative endpoint: the shaft has to reach down to the arrow base
                        run_near = min(min(seg.get_start()[dim], seg.get_end()[dim]) for seg in visible)
                        self.assertLessEqual(
                            run_near, tip_base + tol,
                            f"carved shaft run stops short of the native arrowhead base at s={s}")

    def test_old_start_tips_follow_ghost_alpha_and_frame_panel_clearance(self) -> None:
        rig = build_rig()
        saw_visible = saw_hidden = False
        for s in np.linspace(0.0, TOTAL_S - 1e-3, 81):
            update_rig(rig, float(s))
            readout_phase = 0 if s < MORPH_START_S else 1 if s < MORPH_END_S else 2
            stage = 0 if s < MORPH_START_S else 1 if s < MORPH_END_S else 2 if s < MOTION_END_S else 3
            panels = [bounds((rig.readout_pre, rig.readout_morph, rig.readout_post)[readout_phase]),
                      bounds(rig.formulas[stage])]
            for axis in (rig.old_axes.x_axis, rig.old_axes.y_axis):
                tip = axis.start_tip
                tip_box = bounds(tip)
                inside = (tip_box[0] >= FRAME[0] + 0.08 and tip_box[2] <= FRAME[2] - 0.08
                          and tip_box[1] >= FRAME[1] + 0.08 and tip_box[3] <= FRAME[3] - 0.08)
                panel_clear = not any(overlaps(tip_box, panel) for panel in panels)
                visible = tip.get_fill_opacity() > 0.001 or tip.get_stroke_opacity() > 0.001
                self.assertEqual(visible, inside and panel_clear,
                                 f"negative ghost tip whole-or-hidden at s={s}")
                if visible:
                    saw_visible = True
                    eta = float(np.clip((float(s) - MORPH_START_S) / 4.0, 0.0, 1.0))
                    alpha = (1.0 - (1.0 - mr.OLD_AXES_OPACITY) * min(1.0, eta / 0.35)) * mr.ghost_alpha_factor(float(s))
                    self.assertAlmostEqual(tip.get_fill_opacity(), alpha, places=5)
                else:
                    saw_hidden = True
        self.assertTrue(saw_visible)
        self.assertTrue(saw_hidden)

    def test_no_visible_old_ghost_tip_enters_a_live_panel_near_hold(self) -> None:
        rig = build_rig()
        for s in np.linspace(15.0, TOTAL_S - 1e-3, 56):
            update_rig(rig, float(s))
            panels = [bounds(rig.readout_post),
                      bounds(rig.formulas[2 if float(s) < MOTION_END_S else 3])]
            for axis in (rig.old_axes.x_axis, rig.old_axes.y_axis):
                tip = axis.get_tip()
                if tip is None:
                    continue
                if not (tip.get_fill_opacity() > 0.01 or tip.get_stroke_opacity() > 0.01):
                    continue
                tip_box = bounds(tip)
                for panel in panels:
                    self.assertFalse(overlaps(tip_box, panel),
                                     f"visible old tip enters a panel at s={s}")

    def test_visible_old_y2_label_is_not_bisected_by_the_new_y_axis(self) -> None:
        rig = build_rig()
        saw_crossing = saw_clear = False
        for s in np.linspace(MORPH_START_S, MORPH_END_S, 41):
            update_rig(rig, float(s))
            label = rig.old_axis_labels[1]
            if rig.new_axes.y_axis.get_stroke_opacity() <= 0.02:
                continue
            b = bounds(label)
            straddles = b[0] <= 0.0 <= b[2]
            gap = 0.0 if straddles else min(abs(b[0]), abs(b[2]))
            if straddles:
                saw_crossing = True
                self.assertLess(label.get_fill_opacity(), 0.02,
                                f"old y2 label should be faded while crossing the axis at s={s}")
            elif gap >= QUIET_PAD:
                saw_clear = True
                self.assertGreater(label.get_fill_opacity(), 0.1,
                                   f"old y2 label should return once clear of the axis at s={s}")
            if label.get_fill_opacity() > 0.02:
                self.assertFalse(
                    segment_hits_box(rig.new_axes.y_axis.get_start(), rig.new_axes.y_axis.get_end(), b),
                    f"old y2 label is bisected by the fixed new y-axis at s={s}")
        self.assertTrue(saw_crossing, "label never crossed the new y-axis in the sampled window")
        self.assertTrue(saw_clear, "label never returned after clearing the new y-axis")


    def test_old_y2_label_center_moves_smoothly_through_the_morph(self) -> None:
        rig = build_rig()
        prev = None
        worst = 0.0
        worst_s = None
        for s in np.arange(MORPH_START_S, MORPH_END_S + 1e-9, 0.01):
            update_rig(rig, float(s))
            cx = float(rig.old_axis_labels[1].get_center()[0])
            if prev is not None:
                step = abs(cx - prev)
                if step > worst:
                    worst, worst_s = step, float(s)
            prev = cx
        self.assertLessEqual(worst, 0.01, f"old y2 label teleports at s={worst_s} (max |dx|={worst:.6f})")
    def test_pre_labels_clear_each_other_at_motion_crossings(self) -> None:
        rig = build_rig()
        for s in np.linspace(0.0, 5.0, 101):
            update_rig(rig, float(s))
            if rig.state_label_pre.get_fill_opacity() > 0.02 and rig.reference_label_pre.get_fill_opacity() > 0.02:
                self.assertFalse(overlaps(bounds(rig.state_label_pre), bounds(rig.reference_label_pre)),
                                 f"pre labels overlap at s={s}")
    def test_morph_axis_labels_do_not_overlap_each_other_or_tips_for_both_pairs(self) -> None:
        rig = build_rig()
        for s in np.linspace(5.0, 6.5, 31):
            update_rig(rig, float(s))
            # new labels may be revealing; old ghost labels still visible in window
            for new_label, old_label in ((rig.new_axis_labels[0], rig.old_axis_labels[0]),
                                         (rig.new_axis_labels[1], rig.old_axis_labels[1])):
                if new_label.get_fill_opacity() > 0.02 and old_label.get_fill_opacity() > 0.02:
                    self.assertFalse(overlaps(bounds(new_label), bounds(old_label)),
                                     f"axis labels overlap at s={s}")
            # also clear of their own tips when both visible
            for new_label, new_axis in ((rig.new_axis_labels[0], rig.new_axes.x_axis),
                                        (rig.new_axis_labels[1], rig.new_axes.y_axis)):
                if new_label.get_fill_opacity() > 0.02:
                    tip = new_axis.get_tip()
                    if tip is not None and (tip.get_fill_opacity() > 0.02 or tip.get_stroke_opacity() > 0.02):
                        self.assertFalse(segment_hits_box(new_axis.get_start(), new_axis.get_end(), bounds(new_label)),
                                         f"new axis label overlaps its tip at s={s}")
class PointLabelContractTest(unittest.TestCase):
    def test_point_labels_are_large_and_clear_of_frame_axes_and_each_other(self) -> None:
        rig = build_rig()
        self.assertGreaterEqual(POINT_LABEL_SIZE, 34)
        self.assertLessEqual(POINT_LABEL_SIZE, 40)
        self.assertGreater(rig.state_label_pre.height, 0.30)
        self.assertGreater(rig.reference_label_post.width, 0.9)
        axis_segments = [
            (rig.new_axes.x_axis.get_start(), rig.new_axes.x_axis.get_end()),
            (rig.new_axes.y_axis.get_start(), rig.new_axes.y_axis.get_end()),
        ]
        for s in np.linspace(0.0, TOTAL_S - 1e-3, 121):
            update_rig(rig, float(s))
            for name, label in (("state_pre", rig.state_label_pre), ("ref_pre", rig.reference_label_pre),
                                ("state_post", rig.state_label_post), ("star", rig.reference_label_post)):
                if label.get_fill_opacity() <= 0.02:
                    continue
                box = bounds(label)
                self.assertGreaterEqual(box[0], FRAME[0], f"{name} leaves the frame at {s}")
                self.assertLessEqual(box[2], FRAME[2], f"{name} leaves the frame at {s}")
                self.assertGreaterEqual(box[1], FRAME[1], f"{name} leaves the frame at {s}")
                self.assertLessEqual(box[3], FRAME[3], f"{name} leaves the frame at {s}")
                for start, end in axis_segments:
                    if s >= mr.MORPH_END_S:
                        self.assertFalse(segment_hits_box(start, end, box), f"{name} covers an axis at {s}")
            if rig.state_label_pre.get_fill_opacity() > 0.02 and rig.reference_label_pre.get_fill_opacity() > 0.02:
                self.assertFalse(overlaps(bounds(rig.state_label_pre), bounds(rig.reference_label_pre)))
            if rig.state_label_post.get_fill_opacity() > 0.02 and rig.reference_label_post.get_fill_opacity() > 0.02:
                self.assertFalse(overlaps(bounds(rig.state_label_post), bounds(rig.reference_label_post)))

    def test_point_labels_do_not_cover_the_dots_they_name(self) -> None:
        rig = build_rig()
        for s in np.linspace(0.0, TOTAL_S - 1e-3, 121):
            update_rig(rig, float(s))
            pairs = ((rig.state_label_pre, rig.state_dot), (rig.reference_label_pre, rig.reference_dot),
                     (rig.state_label_post, rig.state_dot), (rig.reference_label_post, rig.reference_dot))
            for label, dot in pairs:
                if label.get_fill_opacity() <= 0.02:
                    continue
                box = bounds(label)
                center = dot.get_center()[:2]
                radius = dot.radius
                self.assertFalse(box[0] - radius <= center[0] <= box[2] + radius
                                 and box[1] - radius <= center[1] <= box[3] + radius,
                                 f"label covers its dot at {s}")

    def test_star_label_clears_the_post_history_and_keeps_end_clearance(self) -> None:
        rig = build_rig()
        update_rig(rig, 19.0)
        star_box = bounds(rig.reference_label_post)
        history = np.array([screen_embedding(x_at(q)) for q in np.linspace(T_STAR, 8.0, 400)])
        self.assertFalse(polyline_hits_box(history, star_box))
        self.assertGreater(star_box[1], -0.5)
        self.assertAlmostEqual(rig.reference_label_post.get_left()[0],
                               float(STAR_LABEL_LOW_LEFT[0]), places=9)
        self.assertAlmostEqual(rig.reference_label_post.get_bottom()[1],
                               float(STAR_LABEL_LOW_LEFT[1]), places=9)
        separation = float(np.min(np.linalg.norm(
            np.array([state_at(q) - np.zeros(2) for q in np.linspace(T_STAR, 8.0, 400)]) * SCALE, axis=1)))
        self.assertGreater(star_box[1], 0.5)
        self.assertGreater(separation, 0.0)
        update_rig(rig, 20.467)
        state_box = bounds(rig.state_label_post)
        self.assertFalse(overlaps(state_box, bounds(rig.reference_label_post)))
        gap = min(abs(state_box[0] - bounds(rig.reference_label_post)[2]),
                  abs(bounds(rig.reference_label_post)[0] - state_box[2]),
                  abs(state_box[1] - bounds(rig.reference_label_post)[3]),
                  abs(bounds(rig.reference_label_post)[1] - state_box[3]))
        self.assertGreater(gap, 0.1)


class HistoryAndReadoutContractTest(unittest.TestCase):
    def test_pre_history_is_true_physical_history_and_fades_before_morph(self) -> None:
        rig = build_rig()
        update_rig(rig, 4.0)
        self.assertGreater(rig.pre_state_history[0].get_stroke_opacity(), 0.0)
        self.assertGreater(rig.pre_reference_history[0].get_stroke_opacity(), 0.0)
        self.assertLessEqual(max(seg.get_stroke_opacity() for seg in rig.pre_state_history), 0.26 + 1e-9)
        tau = tau_of_s(4.0)
        pre_times = history_times(0.0, tau)
        for segment, q in zip(rig.pre_state_history, pre_times[:-1]):
            np.testing.assert_allclose(segment.get_start(), screen_embedding(state_at(float(q))), atol=1e-9)
        np.testing.assert_allclose(rig.pre_state_history[-1].get_end(), screen_embedding(state_at(tau)), atol=1e-9)
        update_rig(rig, PREHISTORY_FADE_START_S)
        initial_opacity = rig.pre_state_history[-1].get_stroke_opacity()
        update_rig(rig, 4.8)
        self.assertLess(rig.pre_state_history[-1].get_stroke_opacity(), initial_opacity)
        update_rig(rig, MORPH_START_S)
        for history in (rig.pre_state_history, rig.pre_reference_history, rig.post_state_history):
            self.assertTrue(all(segment.get_stroke_opacity() < 1e-9 for segment in history))

    def test_post_history_contains_only_true_x_history_from_t_star_to_current_time(self) -> None:
        rig = build_rig()
        update_rig(rig, 14.0)
        tau = tau_of_s(14.0)
        post_times = history_times(T_STAR, tau)
        for segment, q in zip(rig.post_state_history, post_times[:-1]):
            np.testing.assert_allclose(segment.get_start(), screen_embedding(x_at(float(q))), atol=1e-9)
        np.testing.assert_allclose(rig.post_state_history[-1].get_end(), screen_embedding(x_at(tau)), atol=1e-9)
        update_rig(rig, 9.0)
        self.assertTrue(all(segment.get_stroke_opacity() < 1e-9 for segment in rig.post_state_history))
        update_rig(rig, 19.0)
        self.assertTrue(all(segment.get_stroke_opacity() < 1e-9 for segment in rig.pre_state_history))
        self.assertAlmostEqual(tau_of_s(19.0), 8.0)

    def test_readouts_show_current_display_coordinates_through_every_phase(self) -> None:
        rig = build_rig()
        update_rig(rig, 4.0)
        self.assertGreater(block_alpha(rig.readout_pre), 0.99)
        self.assertLess(block_alpha(rig.readout_morph), 0.01)
        self.assertLess(block_alpha(rig.readout_post), 0.01)
        np.testing.assert_allclose(readout_values(rig.readout_pre_state), state_at(tau_of_s(4.0)), atol=1e-9)
        np.testing.assert_allclose(readout_values(rig.readout_pre_reference), reference_point(tau_of_s(4.0)), atol=1e-9)

        update_rig(rig, 5.0)
        self.assertGreater(block_alpha(rig.readout_morph), 0.99)
        np.testing.assert_allclose(readout_values(rig.readout_morph_state), state_at(T_STAR), atol=1e-9)
        np.testing.assert_allclose(readout_values(rig.readout_morph_reference), reference_point(T_STAR), atol=1e-9)

        bar_star = reference_point(T_STAR)
        update_rig(rig, 7.0)
        self.assertAlmostEqual(tau_of_s(7.0), T_STAR)
        np.testing.assert_allclose(readout_values(rig.readout_morph_state), state_at(T_STAR) - 0.5 * bar_star, atol=1e-9)
        np.testing.assert_allclose(readout_values(rig.readout_morph_reference), 0.5 * bar_star, atol=1e-9)
        earlier = readout_values(rig.readout_morph_state)
        update_rig(rig, 8.5)
        self.assertAlmostEqual(tau_of_s(8.5), T_STAR)
        self.assertFalse(np.allclose(readout_values(rig.readout_morph_state), earlier))

        update_rig(rig, 9.0)
        self.assertGreater(block_alpha(rig.readout_post), 0.99)
        np.testing.assert_allclose(readout_values(rig.readout_post_state), x_at(T_STAR), atol=1e-9)
        self.assertEqual(rig.readout_post_star.tex_strings[0], r"x^*=(0,0)")

        update_rig(rig, 14.0)
        np.testing.assert_allclose(readout_values(rig.readout_post_state), x_at(tau_of_s(14.0)), atol=1e-9)
        np.testing.assert_allclose(rig.reference_dot.get_center(), screen_embedding(np.zeros(2)), atol=1e-9)
        update_rig(rig, 20.467)
        np.testing.assert_allclose(readout_values(rig.readout_post_state), x_at(8.0), atol=1e-9)
        numbers = (*rig.readout_pre_state, *rig.readout_pre_reference, *rig.readout_morph_state,
                   *rig.readout_morph_reference, *rig.readout_post_state)
        self.assertEqual([number.num_decimal_places for number in numbers], [READOUT_DECIMALS] * 10)

    def test_readout_labels_use_only_course_symbols(self) -> None:
        rig = build_rig()
        pre_text = tex_text(rig.readout_pre)
        morph_text = tex_text(rig.readout_morph)
        post_text = tex_text(rig.readout_post)
        self.assertIn(r"y(t)", pre_text)
        self.assertIn(r"\bar{y}(t)", pre_text)
        self.assertIn(r"w_\eta(y(t_*))", morph_text)
        self.assertIn(r"w_\eta(\bar{y}(t_*))", morph_text)
        self.assertIn(r"x(t)", post_text)
        self.assertIn(r"x^*=(0,0)", post_text)
        for text in (pre_text, morph_text, post_text):
            self.assertNotIn("z", text)
            self.assertNotIn(r"\bar{x}", text)

    def test_connector_is_visible_with_matching_endpoints_and_does_not_collide_with_labels(self) -> None:
        rig = build_rig()
        for s in (0.0, 3.0, 4.5, 5.0, 5.5):
            update_rig(rig, float(s))
            conn = rig.connection
            # In pre and early morph the connector should be visible per contract
            if s < MORPH_END_S:
                self.assertGreater(conn.get_stroke_opacity(), 0.05,
                                   f"connector should be visible at s={s}")
            # endpoints should be at current displayed reference and state
            ref_c = rig.reference_dot.get_center()
            sta_c = rig.state_dot.get_center()
            self.assertLess(float(np.linalg.norm(conn.get_start() - ref_c)), 0.05,
                            f"connector start not at reference at s={s}")
            self.assertLess(float(np.linalg.norm(conn.get_end() - sta_c)), 0.05,
                            f"connector end not at state at s={s}")
            # no label collides with the connector line (rough segment check)
            for label in (rig.state_label_pre, rig.reference_label_pre,
                          rig.state_label_post, rig.reference_label_post):
                if label.get_fill_opacity() > 0.02:
                    lb = bounds(label)
                    # treat label box vs connector endpoints (conservative)
                    if segment_hits_box(conn.get_start(), conn.get_end(), lb, slack=0.03):
                        self.fail(f"connector collides with label at s={s}")

    def test_physical_time_is_frozen_during_morph_while_display_readouts_change(self) -> None:
        rig = build_rig()
        for s in (5.0, 5.5, 7.0, 8.5, 9.0):
            self.assertAlmostEqual(tau_of_s(s), T_STAR)
        update_rig(rig, 5.0)
        physical_state = state_at(T_STAR)
        physical_reference = reference_point(T_STAR)
        first = readout_values(rig.readout_morph_state)
        update_rig(rig, 7.0)
        np.testing.assert_allclose(state_at(tau_of_s(7.0)), physical_state, atol=1e-12)
        np.testing.assert_allclose(reference_point(tau_of_s(7.0)), physical_reference, atol=1e-12)
        self.assertFalse(np.allclose(readout_values(rig.readout_morph_state), first))

    def test_post_reference_is_the_zero_equilibrium_at_every_post_time(self) -> None:
        rig = build_rig()
        for s in (9.0, 11.0, 14.0, 19.0, 20.467):
            update_rig(rig, s)
            np.testing.assert_allclose(rig.reference_dot.get_center(), screen_embedding(np.zeros(2)), atol=1e-9)
            np.testing.assert_allclose(rig.reference_ring.get_center(), screen_embedding(np.zeros(2)), atol=1e-9)
            self.assertGreater(block_alpha(rig.readout_post), 0.99)
            self.assertEqual(rig.readout_post_star.tex_strings[0], r"x^*=(0,0)")


class AnnotationAndLifecycleTest(unittest.TestCase):
    def test_course_formula_stages_appear_in_the_right_phase(self) -> None:
        rig = build_rig()
        for s, stage in ((0.0, 0), (3.5, 0), (5.0, 1), (7.0, 1), (9.0, 2),
                         (14.0, 2), (19.0, 3), (20.467, 3)):
            update_rig(rig, s)
            self.assertEqual([formula[0].get_fill_opacity() > 0.99 for formula in rig.formulas],
                             [index == stage for index in range(len(rig.formulas))])
        stage0 = tex_text(rig.formulas[0])
        stage1 = tex_text(rig.formulas[1])
        stage2 = tex_text(rig.formulas[2])
        stage3 = tex_text(rig.formulas[3])
        self.assertIn(r"g(t,y)", stage0)
        self.assertIn(r"g(t,\bar{y})", stage0)
        self.assertIn(r"w_\eta", stage1)
        self.assertIn(r"\bar{y}(t_*)", stage1)
        self.assertIn(r"x=y-\bar{y}(t)", stage2)
        self.assertIn(r"g(t,x+\bar{y}(t))", stage2)
        self.assertIn(r"\bar{g}(t,0)=g(t,\bar{y}(t))", stage2)
        self.assertTrue(stage2.rstrip().endswith("=0"))
        self.assertIn(r"x^*=0", stage3)
        all_text = " ".join(tex_text(formula) for formula in rig.formulas)
        self.assertNotIn("z", all_text)
        self.assertNotIn(r"\bar{x}", all_text)

    def test_point_labels_swap_from_physical_to_new_coordinates(self) -> None:
        rig = build_rig()
        for s, pre_alpha, post_alpha in ((0.0, 1.0, 0.0), (5.0, 1.0, 0.0), (5.3, 0.5, 0.0),
                                         (5.6, 0.0, 0.0), (9.0, 0.0, 0.0), (9.2, 0.0, 0.5),
                                         (9.4, 0.0, 1.0), (20.467, 0.0, 1.0)):
            update_rig(rig, s)
            self.assertAlmostEqual(rig.state_label_pre.get_fill_opacity(), pre_alpha, places=6)
            self.assertAlmostEqual(rig.reference_label_pre.get_fill_opacity(), pre_alpha, places=6)
            self.assertAlmostEqual(rig.state_label_post.get_fill_opacity(), post_alpha, places=6)
            self.assertAlmostEqual(rig.reference_label_post.get_fill_opacity(), post_alpha, places=6)
        self.assertEqual(rig.state_label_pre.tex_strings[0], r"y(t)")
        self.assertEqual(rig.reference_label_pre.tex_strings[0], r"\bar{y}(t)")
        self.assertEqual(rig.state_label_post.tex_strings[0], r"x(t)")
        self.assertEqual(rig.reference_label_post.tex_strings[0], r"x^*=0")

    def test_all_annotations_are_prebuilt_and_no_text_mobjects_remain(self) -> None:
        rig = build_rig()
        self.assertFalse(any(isinstance(mob, Text) for mob in rig.dynamic.get_family()))
        with patch("moving_reference.MathTex", side_effect=AssertionError("runtime TeX construction")), \
             patch("manim.mobject.text.numbers.MathTex", side_effect=AssertionError("runtime number glyph")):
            for s in (0.0, 3.5, 4.8, 5.0, 6.4, 9.0, 14.0, 19.0, 20.467):
                update_rig(rig, s)

    def test_text_layers_keep_the_left_zone_and_stay_above_the_lattice(self) -> None:
        rig = build_rig()
        for formula in rig.formulas:
            self.assertLessEqual(formula.get_right()[0], FORMULA_MAX_RIGHT + 1e-9)
            self.assertGreaterEqual(formula.get_bottom()[1], 1.0 - 1e-9)
            self.assertGreaterEqual(formula.get_left()[0], -FRAME_WIDTH / 2)
        for block in (rig.readout_pre, rig.readout_morph, rig.readout_post):
            self.assertGreaterEqual(block.get_left()[0], -FRAME_WIDTH / 2)
            self.assertLessEqual(block.get_right()[0], FRAME_WIDTH / 2)
            self.assertLessEqual(block.get_top()[1], FRAME_HEIGHT / 2)
        grid_z = max(segment.z_index for slots in rig.new_grid for segment in slots)
        for mob in (*rig.formulas, rig.readout, rig.state_label_pre, rig.state_label_post,
                    rig.reference_label_pre, rig.reference_label_post):
            self.assertGreater(mob.z_index, grid_z)

    def test_nonzero_endpoint_markers_remain_distinct(self) -> None:
        rig = build_rig()
        update_rig(rig, 19.0)
        separation = float(np.linalg.norm(rig.state_dot.get_center() - rig.reference_dot.get_center()))
        self.assertGreater(separation, rig.state_dot.radius + rig.reference_dot.radius)
        self.assertGreater(separation - rig.state_dot.radius, REFERENCE_RING_RADIUS)
        np.testing.assert_allclose(rig.reference_dot.get_center(), screen_embedding(np.zeros(2)), atol=1e-9)
        np.testing.assert_allclose(rig.state_dot.get_center(), screen_embedding(x_at(8.0)), atol=1e-9)
        self.assertGreater(float(np.linalg.norm(x_at(8.0))), 0.0)


class SceneLifecycleTest(unittest.TestCase):
    class Probe(MovingReference):
        def __init__(self) -> None:
            super().__init__()
            self.events = []

        def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None):
            self.events.append(("wait", float(duration)))
            return self

        def play(self, *args, **kwargs):
            trackers = [mob for mob in self.mobjects if isinstance(mob, ValueTracker)]
            self.events.append(("play", kwargs["run_time"], trackers[0].get_value()))

        def add(self, *mobjects):
            self.events.append(("add", mobjects))
            return super().add(*mobjects)

    def test_scene_lifecycle_has_one_clock_and_complete_continuous_timeline(self) -> None:
        scene = self.Probe()
        scene.construct()
        kinds = [event[0] for event in scene.events]
        waits = [event[1] for event in scene.events if event[0] == "wait"]
        plays = [event for event in scene.events if event[0] == "play"]
        self.assertEqual(kinds, ["add", "wait", "play", "play", "play", "wait"])
        self.assertEqual(waits, [2.0, HOLD_S])
        self.assertEqual([event[1] for event in plays], [3.0, 4.0, 10.0])
        self.assertEqual(plays[0][2], PRE_MOTION_START_S)
        self.assertAlmostEqual(sum(waits) + sum(event[1] for event in plays), TOTAL_S)
        added = [mob for event in scene.events if event[0] == "add" for mob in event[1]]
        self.assertEqual(sum(mob is scene.rig.dynamic for mob in added), 1)
        self.assertEqual(sum(isinstance(mob, Axes) for mob in added), 0)
        self.assertEqual(sum(isinstance(mob, ValueTracker) for mob in added), 1)

    def test_every_dynamic_object_has_one_common_updater_owner(self) -> None:
        scene = self.Probe()
        scene.construct()
        rig = scene.rig
        members = {id(mob) for mob in rig.dynamic.get_family()}
        for mob in (rig.new_axes, rig.old_axes, rig.old_grid, rig.new_grid, rig.pre_state_history,
                    rig.pre_reference_history, rig.post_state_history, rig.state_dot,
                    rig.reference_dot, rig.readout, *rig.formulas,
                    *rig.new_axis_labels, *rig.old_axis_labels,
                    rig.state_label_pre, rig.state_label_post,
                    rig.reference_label_pre, rig.reference_label_post):
            self.assertIn(id(mob), members)
        self.assertEqual(len(rig.dynamic.updaters), 1)
        self.assertIn("dt", inspect.signature(rig.dynamic.updaters[0]).parameters)
        added = [mob for event in scene.events if event[0] == "add" for mob in event[1]]
        self.assertEqual(sum(mob is rig.dynamic for mob in added), 1)
        self.assertEqual(sum(mob in (rig.new_axes, rig.old_axes, rig.old_grid, rig.new_grid, rig.readout)
                             for mob in added), 0)

    def test_unified_frame_rules_bottom_rail_absent_and_final_state_kept(self) -> None:
        rig = build_rig()
        rail_limit = FRAME_HEIGHT / 2.0 - 0.30
        grid_line_ids = {id(seg) for g in (rig.old_grid, rig.new_grid) for slots in g for seg in slots}
        for s in (0.0, 5.3, 9.0, 14.0, 19.0, 20.467):
            update_rig(rig, float(s))
            shift = mr.shift_of_s(float(s))
            old_oy = -shift[1] * mr.SCALE
            allowed_y = {0.0, round(old_oy, 6)}
            for mob in rig.dynamic.get_family():
                if id(mob) in grid_line_ids:
                    continue
                if isinstance(mob, Line) and mob.get_stroke_opacity() > 1e-9:
                    start, end = mob.get_start(), mob.get_end()
                    if abs(start[1] - end[1]) < 1e-9 and abs(start[1]) <= rail_limit and abs(end[1]) <= rail_limit:
                        if abs(start[0] - end[0]) > 1.5 and round(float(start[1]), 6) not in allowed_y:
                            self.fail("bottom rail present")
        update_rig(rig, MOTION_END_S)
        frozen_readout = readout_values(rig.readout_post_state)
        update_rig(rig, TOTAL_S - 1e-3)
        np.testing.assert_allclose(readout_values(rig.readout_post_state), frozen_readout, atol=1e-12)
        np.testing.assert_allclose(readout_values(rig.readout_post_state), x_at(8.0), atol=1e-9)
        self.assertGreater(rig.state_dot.get_fill_opacity(), 0.99)
        self.assertGreater(rig.reference_dot.get_fill_opacity(), 0.99)
        self.assertGreater(rig.state_label_post.get_fill_opacity(), 0.99)
        self.assertGreater(rig.reference_label_post.get_fill_opacity(), 0.99)
        self.assertGreater(rig.formulas[3][0].get_fill_opacity(), 0.99)
        self.assertGreater(rig.new_axes.x_axis.get_stroke_opacity(), 0.99)
        self.assertGreater(max(segment.get_stroke_opacity() for slots in rig.new_grid for segment in slots),
                           GRID_OPACITY - 1e-9)


if __name__ == "__main__":
    unittest.main()
