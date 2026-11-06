"""Behavioral contracts for the current four-orbit LTV scene."""

from __future__ import annotations

import importlib.util
import math
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

_MODULE_PATH = Path(__file__).with_name("ltv_counterexample.py")
_SPEC = importlib.util.spec_from_file_location("ltv_scene_module", _MODULE_PATH)
scene = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = scene
_SPEC.loader.exec_module(scene)


def make_rig():
    holder = scene.LTVCounterexample()
    holder.tau = scene.ValueTracker(0.0)
    return holder, holder._build_rig()


def sync(holder, rig, tau):
    holder.tau.set_value(tau)
    rig.group.update(0.0)


def overlap(a, b):
    return (a.get_left()[0] < b.get_right()[0] and b.get_left()[0] < a.get_right()[0]
            and a.get_bottom()[1] < b.get_top()[1] and b.get_bottom()[1] < a.get_top()[1])


def segment_intersects_label(start, end, label, margin=0.04):
    bounds = ((label.get_left()[0] - margin, label.get_right()[0] + margin),
              (label.get_bottom()[1] - margin, label.get_top()[1] + margin))
    lower, upper = 0.0, 1.0
    for axis, (minimum, maximum) in enumerate(bounds):
        delta = end[axis] - start[axis]
        if abs(delta) < 1e-12:
            if not minimum <= start[axis] <= maximum:
                return False
        else:
            a, b = sorted(((minimum - start[axis]) / delta, (maximum - start[axis]) / delta))
            lower, upper = max(lower, a), min(upper, b)
            if lower > upper:
                return False
    return True

class ModelContractTest(unittest.TestCase):
    def test_exact_solution_satisfies_nonautonomous_ode_at_two_times(self):
        step = 1e-6
        for t0 in (0.0, 0.35):
            for tau in (0.25, 1.1):
                x0 = np.array([0.1, -0.07])
                derivative = (scene.flow(tau + step, x0, t0) - scene.flow(tau - step, x0, t0)) / (2 * step)
                np.testing.assert_allclose(derivative, scene.system_matrix(t0 + tau) @ scene.flow(tau, x0, t0), atol=1e-8)

    def test_exact_solution_matches_independent_integrator(self):
        x0 = np.array([-0.04, 0.08])
        result = solve_ivp(lambda t, x: scene.system_matrix(t) @ x, (0.0, 2.0), x0, rtol=1e-12, atol=1e-14)
        np.testing.assert_allclose(scene.flow(2.0, x0), result.y[:, -1], atol=1e-11)

    def test_stable_axis_and_growth_sign_invariants(self):
        for sign in (-1.0, 1.0):
            stable = scene.flow(2.0, np.array([sign * 0.1, 0.0]))
            self.assertEqual(stable[1], 0.0)
            self.assertAlmostEqual(stable[0], sign * 0.1 * math.exp(-2))
            unstable = scene.flow(2.0, np.array([0.0, sign * 0.1]))
            self.assertEqual(math.copysign(1, unstable[0]), sign)
            self.assertAlmostEqual(unstable[1], sign * 0.1 * math.exp(-2))

    def test_four_requested_initial_conditions_and_actual_endpoints_fit_view(self):
        np.testing.assert_allclose(scene.INITIAL_STATES, [[0, .1], [0, -.1], [.1, 0], [-.1, 0]])
        self.assertEqual(len(scene.INITIAL_STATES), 4)
        for x0 in scene.INITIAL_STATES:
            for tau in np.linspace(0, scene.TAU_END, 101):
                self.assertTrue(scene.in_field_view(scene.flow(float(tau), x0)))

    def test_model_to_scene_mapping_uses_explicit_independent_axis_scales(self):
        np.testing.assert_allclose(scene.to_scene(np.array([1.0, 1.0]))[:2],
                                   [scene.MODEL_SCALE_X, scene.MODEL_SCALE_Y])
        self.assertAlmostEqual(scene.MODEL_SCALE_X, 15.0)
        self.assertAlmostEqual(scene.AXIS_Y_HALF / scene.MODEL_SCALE_Y, 0.14)
        self.assertNotAlmostEqual(scene.MODEL_SCALE_X, scene.MODEL_SCALE_Y)
 


class FrozenFieldTest(unittest.TestCase):
    def test_frozen_integral_curve_is_tangent_to_same_time_matrix_field(self):
        eps = 1e-6
        for t in (0.4, 1.8):
            seed = np.array([0.07, -0.11])
            for q in (-0.12, 0.09):
                point = scene.frozen_flow(q, seed, t)
                tangent = (scene.frozen_flow(q + eps, seed, t) - scene.frozen_flow(q - eps, seed, t)) / (2 * eps)
                np.testing.assert_allclose(tangent, scene.system_matrix(t) @ point, atol=2e-8)

    def test_frozen_streamline_uses_bounded_geometric_parameter(self):
        for seed in scene.FIELD_SEEDS:
            span = scene.streamline_span(np.array(seed), 1.7)
            self.assertLessEqual(span, scene.FIELD_Q_MAX)
            arc = scene.frozen_arc_length(np.array(seed), 1.7, span)
            self.assertAlmostEqual(arc, scene.FIELD_ARC_LENGTH, delta=0.02)
            points = [scene.frozen_flow(q, np.array(seed), 1.7) for q in np.linspace(-span, span, scene.FIELD_Q_SAMPLES)]
            self.assertTrue(all(np.isfinite(point).all() for point in points))

    def test_frozen_streamlines_are_clipped_to_the_viewport_in_the_scene(self):
        holder, rig = make_rig()
        for tau in (0.0, 1.0, scene.TAU_END):
            sync(holder, rig, tau)
            for curve in rig.field:
                if curve.get_stroke_opacity() > 0:
                    for point in curve.points:
                        self.assertTrue(abs(point[0]) <= scene.AXIS_X_HALF + 1e-6)
                        self.assertTrue(abs(point[1]) <= scene.AXIS_Y_HALF + 1e-6)

class SceneSynchronizationTest(unittest.TestCase):
    def test_axes_are_centered_with_requested_independent_axis_scales(self):
        _, rig = make_rig()
        horizontal, vertical = rig.axes[:2]
        center_x = 0.5 * (horizontal.get_start()[0] + horizontal.get_end()[0])
        center_y = 0.5 * (vertical.get_start()[1] + vertical.get_end()[1])
        self.assertAlmostEqual(center_x, 0.0, places=9)
        self.assertAlmostEqual(center_y, 0.0, places=9)
        self.assertAlmostEqual(horizontal.get_end()[0] - horizontal.get_start()[0],
                               2 * scene.AXIS_X_HALF, places=9)
        self.assertAlmostEqual(vertical.get_end()[1] - vertical.get_start()[1],
                               2 * scene.AXIS_Y_HALF, places=9)
        self.assertAlmostEqual(horizontal.get_end()[0] / scene.AXIS_X_HALF, 1.0, places=9)
        self.assertAlmostEqual(vertical.get_end()[1] / scene.AXIS_Y_HALF, 1.0, places=9)
        self.assertLessEqual(abs(float(horizontal.get_start()[1])), 1e-9)
        self.assertLessEqual(abs(float(horizontal.get_end()[1])), 1e-9)
        self.assertLessEqual(abs(float(vertical.get_start()[0])), 1e-9)
        self.assertLessEqual(abs(float(vertical.get_end()[0])), 1e-9)
        self.assertAlmostEqual(scene.AXIS_Y_HALF / scene.MODEL_SCALE_Y, scene.MODEL_Y_HALF)

    def test_clock_drives_matrix_and_coordinates_at_actual_state_dots(self):
        holder, rig = make_rig()
        right_edge = None
        for tau in (0.0, 0.7, 2.0):
            sync(holder, rig, tau)
            self.assertAlmostEqual(rig.matrix_value.get_value(), math.exp(2 * (scene.T0 + tau)), places=10)
            if right_edge is None:
                right_edge = rig.matrix_value.get_right()[0]
            self.assertAlmostEqual(rig.matrix_value.get_right()[0], right_edge, places=9)
            for datum in rig.family:
                expected = scene.flow(tau, datum.x0, scene.T0)
                np.testing.assert_allclose(datum.dot.get_center()[:2], scene.to_scene(expected)[:2], atol=1e-9)
                self.assertAlmostEqual(datum.values[0].get_value(), expected[0], places=10)
                self.assertAlmostEqual(datum.values[1].get_value(), expected[1], places=10)
                np.testing.assert_allclose(datum.x0, scene.INITIAL_STATES[datum.index - 1], atol=0)
                self.assertTrue(all(str(value.color) == str(datum.color) for value in datum.values))
                self.assertLess(np.linalg.norm(datum.label.get_center() - datum.dot.get_center()), 1.6)

    def test_formula_panel_clears_initial_states_and_keeps_resampled_seed_view(self):
        _, rig = make_rig()
        formula = rig.panel
        self.assertEqual(rig.matrix_value.num_decimal_places, 2)
        for datum in rig.family:
            initial = scene.to_scene(datum.x0)
            self.assertFalse(initial[0] + scene.STATE_RADIUS >= formula.get_left()[0]
                             and initial[0] - scene.STATE_RADIUS <= formula.get_right()[0]
                             and initial[1] + scene.STATE_RADIUS >= formula.get_bottom()[1]
                             and initial[1] - scene.STATE_RADIUS <= formula.get_top()[1])
        self.assertEqual(len(scene.FIELD_SEEDS), 32)
        self.assertEqual({y for _, y in scene.FIELD_SEEDS},
                         {-0.125, -0.095, -0.065, -0.035, 0.035, 0.065, 0.095, 0.125})
        self.assertTrue(all(-scene.MODEL_Y_HALF <= y <= scene.MODEL_Y_HALF
                            for _, y in scene.FIELD_SEEDS))
        self.assertEqual({x for x, _ in scene.FIELD_SEEDS}, {-0.32, -0.11, 0.11, 0.32})

    def test_coordinate_labels_are_separated_and_inside_frame(self):
        holder, rig = make_rig()
        for tau in (0.0, 0.5, 1.0, 1.5, scene.TAU_END):
            sync(holder, rig, tau)
            labels = [datum.label for datum in rig.family]
            for label in labels:
                self.assertGreater(label.get_left()[0], -scene.config.frame_width / 2)
                self.assertLess(label.get_right()[0], scene.config.frame_width / 2)
                self.assertGreater(label.get_bottom()[1], -scene.config.frame_height / 2)
                self.assertFalse(overlap(label, rig.panel))
                for axis_label in rig.axes[2:]:
                    self.assertFalse(overlap(label, axis_label))
            for i, label in enumerate(labels):
                for other in labels[i + 1:]:
                    self.assertFalse(overlap(label, other))

    def test_labels_clear_axes_and_visible_histories_on_every_motion_frame(self):
        holder, rig = make_rig()
        # This regression concerns state/label geometry, not field regeneration.
        rig.field = ()
        rig.field_bands = ()
        for frame in range(round(scene.MOTION_RUN * scene.FPS) + 1):
            tau = scene.TAU_END * frame / (scene.MOTION_RUN * scene.FPS)
            sync(holder, rig, tau)
            for datum in rig.family:
                label = datum.label
                self.assertGreater(label.get_left()[0], -scene.config.frame_width / 2)
                self.assertLess(label.get_right()[0], scene.config.frame_width / 2)
                self.assertGreater(label.get_bottom()[1], -scene.config.frame_height / 2)
                self.assertLess(label.get_top()[1], scene.config.frame_height / 2)
                self.assertFalse(label.get_left()[0] <= 0 <= label.get_right()[0], (frame, datum.index, "vertical axis"))
                self.assertFalse(label.get_bottom()[1] <= 0 <= label.get_top()[1], (frame, datum.index, "horizontal axis"))
                for other in rig.family:
                    if other is not datum:
                        self.assertFalse(overlap(label, other.label), (frame, datum.index, other.index))
                    for segment in (*other.history.segments, other.history.tip):
                        if segment.get_stroke_opacity() > 0:
                            self.assertFalse(segment_intersects_label(segment.get_start(), segment.get_end(), label),
                                             (frame, datum.index, other.index))

    def test_frozen_field_highlights_advance_downstream_and_freeze_with_clock(self):
        holder, rig = make_rig()
        phase = 0.13
        q = 0.19
        delta = 0.07
        self.assertAlmostEqual(scene.field_band_crest(q, 0.4, phase),
                               scene.field_band_crest(q + delta, 0.4 + delta, phase), places=12)
        self.assertNotAlmostEqual(scene.field_band_crest(q, 0.4, phase),
                                  scene.field_band_crest(q, 0.4 + delta, phase), places=6)
        self.assertEqual(scene.field_endpoint_fade(0.0), 0.0)
        self.assertEqual(scene.field_endpoint_fade(1.0), 0.0)
        sync(holder, rig, 0.5)
        middle = [[piece.get_stroke_opacity() for piece in line] for line in rig.field_bands]
        sync(holder, rig, scene.TAU_END)
        frozen = [[piece.get_stroke_opacity() for piece in line] for line in rig.field_bands]
        self.assertTrue(any(not np.allclose(a, b) for a, b in zip(middle, frozen)))
        rig.group.update(1.0)
        for line, before in zip(rig.field_bands, frozen):
            np.testing.assert_allclose([piece.get_stroke_opacity() for piece in line], before, atol=1e-12)

    def test_field_curves_change_with_model_clock_and_freeze_at_hold(self):
        holder, rig = make_rig()
        sync(holder, rig, 0.5)
        middle = [np.array(curve.points) for curve in rig.field]
        sync(holder, rig, scene.TAU_END)
        end = [np.array(curve.points) for curve in rig.field]
        self.assertTrue(any(a.shape != b.shape or not np.allclose(a, b) for a, b in zip(middle, end)))
        frozen = [np.array(curve.points) for curve in rig.field]
        rig.group.clear_updaters()
        rig.group.update(1.0)
        for curve, before in zip(rig.field, frozen):
            np.testing.assert_allclose(curve.points, before, atol=1e-12)

    def test_streamline_geometry_matches_exact_frozen_flow_at_two_clock_times(self):
        holder, rig = make_rig()
        for tau in (0.4, 1.8):
            sync(holder, rig, tau)
            t = scene.T0 + tau
            for curve in rig.field:
                if curve.get_stroke_opacity() > 0:
                    seed = curve.streamline_seed
                    expected = np.array([scene.frozen_flow(float(q), seed, t)
                                         for q in curve.streamline_q])
                    np.testing.assert_allclose(curve.streamline_model, expected, atol=1e-12)
                    anchors = np.asarray(curve.get_anchors())[:, :2]
                    scene_points = scene.to_scene(expected)[:, :2]
                    distances = np.linalg.norm(
                        scene_points[:, None, :] - anchors[None, :, :], axis=2
                    )
                    self.assertLess(float(distances.min(axis=1).max()), 1e-6)

    def test_frozen_streamline_tangent_matches_same_time_field_at_two_times(self):
        eps = 1e-6
        for t in (0.4, 1.8):
            seed = np.array([0.07, -0.11])
            for q in (-0.12, 0.09):
                point = scene.frozen_flow(q, seed, t)
                tangent = (scene.frozen_flow(q + eps, seed, t) - scene.frozen_flow(q - eps, seed, t)) / (2 * eps)
                np.testing.assert_allclose(tangent, scene.system_matrix(t) @ point, atol=2e-8)

    def test_history_front_matches_current_dot_and_hold_preserves_all_geometry(self):
        holder, rig = make_rig()
        for tau in (0.5, 1.3, scene.TAU_END):
            sync(holder, rig, tau)
            for datum in rig.family:
                expected = scene.to_scene(scene.flow(tau, datum.x0))
                np.testing.assert_allclose(datum.dot.get_center(), expected, atol=1e-9)
                self.assertGreater(np.linalg.norm(scene.flow(tau, datum.x0)), 0.0)
        rig.group.clear_updaters()
        frozen = [np.array(mob.points) for mob in rig.group.get_family()]
        rig.group.update(1.0)
        for mob, before in zip(rig.group.get_family(), frozen):
            np.testing.assert_allclose(mob.points, before, atol=1e-12)



def text_boxes(rig, margin):
    boxes = [(float(rig.panel.get_left()[0]) - margin, float(rig.panel.get_right()[0]) + margin,
              float(rig.panel.get_bottom()[1]) - margin, float(rig.panel.get_top()[1]) + margin)]
    for mob in (*[datum.label for datum in rig.family], *rig.axes[2:]):
        boxes.append((float(mob.get_left()[0]) - margin, float(mob.get_right()[0]) + margin,
                      float(mob.get_bottom()[1]) - margin, float(mob.get_top()[1]) + margin))
    return boxes


class CoordinateGridTest(unittest.TestCase):
    def test_grid_is_model_spaced_through_the_scene_mapping_and_spans_the_frame(self):
        holder, rig = make_rig()
        sync(holder, rig, 0.8)
        half_width = scene.config.frame_width / 2.0
        half_height = scene.config.frame_height / 2.0
        vertical, horizontal = [], []
        for line in rig.grid:
            start, end = line.start, line.end
            if abs(float(start[0]) - float(end[0])) < 1e-9:
                vertical.append(float(start[0]))
                self.assertAlmostEqual(float(start[1]), -half_height, places=9)
                self.assertAlmostEqual(float(end[1]), half_height, places=9)
                self.assertAlmostEqual(float(end[0]), float(start[0]), places=9)
            else:
                horizontal.append(float(start[1]))
                self.assertAlmostEqual(float(start[0]), -half_width, places=9)
                self.assertAlmostEqual(float(end[0]), half_width, places=9)
                self.assertAlmostEqual(float(end[1]), float(start[1]), places=9)
        self.assertGreaterEqual(len(vertical), 2)
        self.assertGreaterEqual(len(horizontal), 2)
        spacings = {}
        for values, scale, half in ((vertical, scene.MODEL_SCALE_X, half_width),
                                    (horizontal, scene.MODEL_SCALE_Y, half_height)):
            model = np.sort(np.array(values) / scale)
            cells = model / scene.GRID_SPACING_MODEL
            np.testing.assert_allclose(cells, np.round(cells), atol=1e-9)
            steps = np.diff(model)
            np.testing.assert_allclose(steps, scene.GRID_SPACING_MODEL, atol=1e-9)
            spacings[scale] = float(model[1] - model[0]) * scale
            self.assertLessEqual(half - float(np.max(np.abs(values))),
                                 scene.GRID_SPACING_MODEL * scale + 1e-9)
        # 屏幕间距不同正是已批准的各向异性：模型间距相同，屏幕比例随轴映射。
        self.assertNotAlmostEqual(spacings[scene.MODEL_SCALE_X], spacings[scene.MODEL_SCALE_Y])

    def test_grid_segments_keep_a_clear_gap_around_every_text_box(self):
        holder, rig = make_rig()
        margin = scene.LABEL_KEEPOUT_MARGIN
        for tau in (0.0, 0.9, scene.TAU_END):
            sync(holder, rig, tau)
            boxes = text_boxes(rig, margin * 0.999)
            drawn = 0
            for line in rig.grid:
                for part in line.parts:
                    if part.get_stroke_opacity() <= 0:
                        continue
                    start = np.asarray(part.get_start())[:2]
                    end = np.asarray(part.get_end())[:2]
                    drawn += 1
                    self.assertGreater(float(np.linalg.norm(end - start)), 0.0)
                    for box in boxes:
                        self.assertFalse(scene.segment_hits_rect(start, end, box),
                                         (tau, start, end, box))
            self.assertGreater(drawn, 0)

    def test_masking_draws_every_visible_run_not_only_the_longest(self):
        start = np.array([-7.0, 0.0, 0.0])
        end = np.array([7.0, 0.0, 0.0])
        margin = scene.LABEL_KEEPOUT_MARGIN
        keepouts = [(-6.5, -5.5, -1.0, 1.0), (5.5, 6.5, -1.0, 1.0)]
        runs = scene.grid_visible_runs(start, end, keepouts, margin)
        self.assertEqual(len(runs), 3)
        points = [(start[:2] + (end[:2] - start[:2]) * low,
                   start[:2] + (end[:2] - start[:2]) * high) for low, high in runs]
        self.assertAlmostEqual(float(points[0][0][0]), -7.0, places=9)
        self.assertAlmostEqual(float(points[0][1][0]), -6.5 - margin, places=9)
        self.assertAlmostEqual(float(points[1][0][0]), -5.5 + margin, places=9)
        self.assertAlmostEqual(float(points[1][1][0]), 5.5 - margin, places=9)
        self.assertAlmostEqual(float(points[2][0][0]), 6.5 + margin, places=9)
        self.assertAlmostEqual(float(points[2][1][0]), 7.0, places=9)
        visible = sum(float(high - low) for low, high in runs) * 14.0
        self.assertAlmostEqual(visible, 14.0 - 2.0 * (1.0 + 2.0 * margin), places=9)
        self.assertGreater(points[1][1][0] - points[1][0][0],
                           points[0][1][0] - points[0][0][0])

    def test_grid_masking_keeps_perpendicular_clearance_beside_a_text_box(self):
        margin = scene.LABEL_KEEPOUT_MARGIN
        box = (2.0, 4.0, 1.0, 2.0)
        # 水平线只在盒子上方半个净空处：垂直净空不足 margin，必须被切开。
        start = np.array([-7.0, 2.0 + 0.5 * margin, 0.0])
        end = np.array([7.0, 2.0 + 0.5 * margin, 0.0])
        runs = scene.grid_visible_runs(start, end, [box], margin)
        self.assertEqual(len(runs), 2)
        self.assertAlmostEqual(float(start[0] + (end[0] - start[0]) * runs[0][1]),
                               2.0 - margin, places=9)
        self.assertAlmostEqual(float(start[0] + (end[0] - start[0]) * runs[1][0]),
                               4.0 + margin, places=9)
        # 竖线紧贴盒子左边：同样在盒子上、下各留出 margin 的缺口。
        start = np.array([2.0 - 0.5 * margin, -5.4, 0.0])
        end = np.array([2.0 - 0.5 * margin, 5.4, 0.0])
        runs = scene.grid_visible_runs(start, end, [box], margin)
        self.assertEqual(len(runs), 2)
        self.assertAlmostEqual(float(start[1] + (end[1] - start[1]) * runs[0][1]),
                               1.0 - margin, places=9)
        self.assertAlmostEqual(float(start[1] + (end[1] - start[1]) * runs[1][0]),
                               2.0 + margin, places=9)

    def test_initial_rig_already_has_masked_grid_before_any_clock_sync(self):
        _, rig = make_rig()
        drawn = [part for line in rig.grid for part in line.parts
                 if part.get_stroke_opacity() > 0]
        self.assertTrue(drawn)
        boxes = text_boxes(rig, scene.LABEL_KEEPOUT_MARGIN * 0.999)
        for part in drawn:
            start = np.asarray(part.get_start())[:2]
            end = np.asarray(part.get_end())[:2]
            for box in boxes:
                self.assertFalse(scene.segment_hits_rect(start, end, box),
                                 (start, end, box))

    def test_grid_is_the_lowest_layer_and_moves_with_the_shared_group_updater(self):
        holder, rig = make_rig()
        family = rig.group.get_family()
        for line in rig.grid:
            for part in line.parts:
                self.assertLess(part.z_index, scene.FIELD_Z)
                self.assertIn(id(part), {id(mob) for mob in family})
        self.assertTrue(rig.group.updaters)
        sync(holder, rig, 0.0)
        before = [np.array(part.points) for line in rig.grid for part in line.parts]
        rig.group.clear_updaters()
        rig.group.update(1.0)
        for part, points in zip((p for line in rig.grid for p in line.parts), before):
            np.testing.assert_allclose(part.points, points, atol=1e-12)


class PointLabelCacheTest(unittest.TestCase):
    def test_bold_glyph_cache_is_frozen_while_the_clock_runs(self):
        holder, rig = make_rig()
        scene.prewarm_numeric_glyphs()
        keys_before = set(scene.BOLD_GLYPH_MAP)
        for tau in np.linspace(0.0, scene.TAU_END, 21):
            sync(holder, rig, float(tau))
        self.assertEqual(keys_before, set(scene.BOLD_GLYPH_MAP))

    def test_bold_point_labels_do_not_reach_the_plain_panel_cache(self):
        holder, rig = make_rig()
        sync(holder, rig, scene.TAU_END)
        # The numeric matrix slot keeps using Manim's shared plain glyph cache;
        # only the point-coordinate digits come from the separate bold cache.
        self.assertFalse(any(isinstance(mob, scene.BoldMathTex)
                             for mob in rig.matrix_value.submobjects))
        for datum in rig.family:
            self.assertTrue(all(isinstance(value, scene.BoldDecimalNumber)
                                for value in datum.values))


if __name__ == "__main__":
    unittest.main()
