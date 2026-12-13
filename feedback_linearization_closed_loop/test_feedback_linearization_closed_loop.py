"""Behavioral contracts for the feedback-linearization closed-loop scene."""
import re
import unittest
import numpy as np
from numpy.testing import assert_allclose
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from sympy import sympify
import sympy
from manim import (Axes, DashedVMobject, ManimColor, MathTex, ValueTracker,
                   FadeOut, config)
from manim.animation.animation import prepare_animation
import feedback_linearization_closed_loop as scene_module
from feedback_linearization_closed_loop import FeedbackLinearizationClosedLoop
from feedback_linearization_closed_loop import (
    A, SEEDS, X_MIN, X_MAX, Y_MIN, Y_MAX, GRID_SOURCES, GRID_Y_MIN,
    AXES_X_LENGTH, AXES_Y_LENGTH,
    GRID_COLOR, GRID_STEP_X, GRID_STEP_Y, TRAIL_SEGMENTS, TRAIL_WINDOW,
    T_MODEL_MORPH, T_MODEL_END, T_MODEL_START, T_MORPH, T_OPENING, T_REPLAY,
    T_TWISTED_RUN, T_RESTORE, T_FRAME_SHOW, T_TOTAL,
    closed_rhs, phi, phi_inv, alpha, v, analytic_z, analytic_state, F_s, DF_s,
    initial_state, build_trajectory_data, _partial_history,
    make_history_curve, make_recent_trail, make_state_dot, make_warped_net,
    make_warped_x_axis, make_warped_y_axis, make_fs_axis_decor,
    make_formula, make_legend, make_legend_rows, make_z_axes,
    make_z_axis_labels, _stage_opacity, _z_axes_reveal,
    visible_fs_x_endpoint, x_label_position,
    AXES_COLOR, AXIS_LABEL_FONT_SIZE, AXIS_TIP_LENGTH, BOLD_TEX_TEMPLATE,
    Z_AXES_COLOR, LABEL_FRAME_MARGIN, Y_LABEL_OFFSET, FORMULA_CONTENT_CLEARANCE,
    FORMULA_COORD_CHANGE, FORMULA_FRAMES, FORMULA_HOMOTOPY,
    FORMULA_FONT_SIZE, FORMULA_MARGIN, FORMULA_SYSTEM,
)


class FieldRemovalTests(unittest.TestCase):
    def test_no_streamline_layer_remains(self):
        for name in ("make_instantaneous_field", "mapped_minimum_clearance",
                     "_PreparedClearancePaths", "mapped_flow",
                     "DISPLAY_CLEARANCE_SCENE"):
            self.assertFalse(hasattr(scene_module, name), msg=name)


def _vertical_count():
    return sum(1 for src in GRID_SOURCES if np.allclose(src[:, 0], src[0, 0]))


def _horizontal_index(target=0.0):
    """Index of the horizontal source line closest to the given level."""
    indices = [
        i for i, src in enumerate(GRID_SOURCES) if np.allclose(src[:, 1], src[0, 1])
    ]
    return min(indices, key=lambda i: abs(GRID_SOURCES[i][0, 1] - target))


def _data_coords(axes, points):
    """Data coordinates of scene points."""
    out = []
    for p in points:
        p = np.asarray(p, dtype=float)
        if p.shape[0] == 2:
            p = np.append(p, 0.0)
        out.append(axes.point_to_coords(p))
    return np.array(out)


def _chord_deviation(points):
    """Distance of the polyline midpoint from the chord through its endpoints."""
    pts = np.asarray(points)
    mid = pts[len(pts) // 2]
    start, end = pts[0], pts[-1]
    chord = end - start
    norm = np.linalg.norm(chord)
    if norm < 1e-9:
        return 0.0
    return float(np.linalg.norm(np.cross(chord, mid - start)) / norm)


class FeedbackLinearizationMathTests(unittest.TestCase):
    def test_coordinate_roundtrips_and_compensation(self):
        for x in (np.array([-1.2, .7]), np.array([.4, -1.3]), np.array([1.7, .2])):
            assert_allclose(phi_inv(phi(x)), x, atol=1e-13)
            z = phi(x)
            self.assertAlmostEqual(alpha(x) + v(z), -2 * x[0] * z[1] - z[0] - .8 * z[1])

    def test_feedback_is_nonzero_and_responds_to_both_coordinates(self):
        values = [v(np.array([z1, z2])) for z1, z2 in ((1., .4), (1., 1.1), (-.7, .4))]
        self.assertTrue(all(abs(q) > 1e-8 for q in values))
        self.assertNotAlmostEqual(values[0], values[1])
        self.assertNotAlmostEqual(values[0], values[2])

    def test_transformed_closed_rhs_is_the_requested_linear_system(self):
        for x in (np.array([-.8, .1]), np.array([.6, -1.]), np.array([1.1, .3])):
            z = phi(x)
            numerical = np.array([[1., 0.], [2 * x[0], 1.]]) @ closed_rhs(x)
            assert_allclose(numerical, A @ z, atol=1e-12)

    def test_analytic_solution_matches_independent_solvers(self):
        for a, b in SEEDS:
            x0 = initial_state(a, b)
            z0 = np.array([a, b])
            assert_allclose(phi(x0), z0, atol=1e-13)
            for t in (0., .31, 1.7, 4.5, T_MODEL_MORPH):
                expected_expm = expm(A * t) @ z0
                expected_ivp = (
                    solve_ivp(lambda tau, z: A @ z, (0., t), z0, rtol=1e-11, atol=1e-12).y[:, -1]
                    if t else z0
                )
                assert_allclose(analytic_z(t, z0), expected_expm, rtol=1e-11, atol=1e-12)
                assert_allclose(analytic_z(t, z0), expected_ivp, rtol=1e-9, atol=1e-10)
                x = analytic_state(t, x0)
                assert_allclose(phi(x), expected_expm, rtol=1e-11, atol=1e-12)
                assert_allclose(phi_inv(analytic_z(t, z0)), x, atol=1e-12)

    def test_f_s_and_differential(self):
        x = np.array([.73, -.41])
        for s in (0., .3, 1.):
            assert_allclose(F_s(x, s), [x[0], x[1] + s * x[0]**2])
            assert_allclose(DF_s(x, s), [[1., 0.], [2 * s * x[0], 1.]])

    def test_history_has_no_future_and_exact_current_endpoint(self):
        md = build_trajectory_data()[0]
        for t in (.21, 1.11, T_MODEL_MORPH):
            history = np.asarray(_partial_history(md, t))
            assert_allclose(history[-1], analytic_state(t, md['x0']), atol=1e-12)
            self.assertLessEqual(md['times'][np.searchsorted(md['times'], t, side='right') - 1], t)
            self.assertEqual(len(history), np.searchsorted(md['times'], t, side='right') + 1)


class CoordinateNetTests(unittest.TestCase):
    """The background net and the coordinate frame share one F_s homotopy."""

    def setUp(self):
        self.axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False,
        )

    def test_source_lattice_spans_the_viewport_for_every_warp(self):
        self.assertLess(GRID_Y_MIN, Y_MIN)
        xs = np.unique([src[0, 0] for src in GRID_SOURCES if np.allclose(src[:, 0], src[0, 0])])
        ys = np.unique([src[0, 1] for src in GRID_SOURCES if np.allclose(src[:, 1], src[0, 1])])
        self.assertAlmostEqual(xs.min(), X_MIN)
        self.assertAlmostEqual(xs.max(), X_MAX)
        self.assertAlmostEqual(ys.max(), Y_MAX)
        self.assertLessEqual(np.max(np.diff(xs)), GRID_STEP_X + 1e-9)
        self.assertLessEqual(np.max(np.diff(ys)), GRID_STEP_Y + 1e-9)
        # Every picture point must fall inside a cell of the warped lattice.
        for px in np.linspace(X_MIN, X_MAX, 17):
            for py in np.linspace(Y_MIN, Y_MAX, 13):
                source = np.array([px, py - px**2])  # F_1^{-1}(picture point)
                self.assertLessEqual(np.min(np.abs(xs - source[0])), GRID_STEP_X / 2 + 1e-9)
                self.assertLessEqual(np.min(np.abs(ys - source[1])), GRID_STEP_Y / 2 + 1e-9)

    def test_net_is_mapped_by_f_s_and_bends_with_the_frame(self):
        warp = ValueTracker(1.0)
        net = make_warped_net(self.axes, warp)
        net.update(0)
        source = GRID_SOURCES[0]
        assert_allclose(
            net[0].get_all_points()[0][:2],
            self.axes.c2p(*F_s(source[0], 1.0))[:2], atol=1e-6,
        )
        # A horizontal source line must leave the picture as a parabola.
        index = _horizontal_index()
        bent = _chord_deviation(net[index].get_all_points())
        self.assertGreater(bent, 0.5)
        warp.set_value(0.0)
        net.update(0)
        straight = _chord_deviation(net[index].get_all_points())
        self.assertLess(straight, 1e-6)

    def test_net_moves_with_the_warp_instead_of_staying_static(self):
        warp = ValueTracker(1.0)
        net = make_warped_net(self.axes, warp)
        net.update(0)
        before = [mob.get_all_points().copy() for mob in net]
        warp.set_value(0.45)
        net.update(0)
        after = [mob.get_all_points() for mob in net]
        moved = 0
        for b, a in zip(before, after):
            if np.linalg.norm(b - a) > 1e-3:
                moved += 1
        self.assertGreater(moved, len(net) // 2)

    def test_bent_frame_and_bent_net_agree_on_the_same_map(self):
        warp = ValueTracker(1.0)
        net = make_warped_net(self.axes, warp)
        axis = make_warped_x_axis(self.axes, warp)
        net.update(0)
        axis.update(0)
        # Both the frame line and the net follow z2 = s*x1^2 on their sources.
        for s in (0.6, 1.0):
            warp.set_value(s)
            net.update(0)
            axis.update(0)
            limit = visible_fs_x_endpoint(s)
            tip = axis.get_all_points()[-1][:2]
            expected = self.axes.c2p(*F_s((limit, 0.0), s))
            assert_allclose(tip, expected[:2], atol=1e-5)
            index = _horizontal_index()
            level = GRID_SOURCES[index][0, 1]
            points = net[index].get_all_points()[:, :2]
            data = _data_coords(self.axes, points)
            # tolerance covers the polyline discretisation of the parabola
            assert_allclose(data[:, 1], level + s * data[:, 0]**2, atol=2e-3)

    def test_bent_x_axis_stays_inside_the_visible_frame(self):
        warp = ValueTracker(1.0)
        axis = make_warped_x_axis(self.axes, warp)
        for s in (0., .25, .5, .75, 1.):
            warp.set_value(s)
            axis.update(0)
            points = axis.get_all_points()[:, :2]
            data = _data_coords(self.axes, points)
            self.assertLessEqual(data[:, 1].max(), Y_MAX + 1e-9)
            self.assertLessEqual(np.abs(data[:, 0]).max(), X_MAX + 1e-9)
            self.assertLessEqual(np.abs(data[:, 1]).min(), Y_MAX + 1e-9)

    def test_vertical_frame_line_is_fixed_by_the_warp(self):
        warp = ValueTracker(1.0)
        y_axis = make_warped_y_axis(self.axes, warp)
        warp.set_value(0.3)
        y_axis.update(0)
        points = y_axis.get_all_points()[:, :2]
        data = _data_coords(self.axes, points)
        assert_allclose(data[:, 0], 0., atol=1e-6)
        self.assertAlmostEqual(data[:, 1].max(), Y_MAX, places=6)


class AxisLabelLayoutTests(unittest.TestCase):
    """The coordinate labels stay inside the canvas and off the frame tips."""

    def setUp(self):
        self.axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False,
        )
        self.half_w = config.frame_width / 2
        self.half_h = config.frame_height / 2

    def _label(self, tex):
        return MathTex(tex, color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)

    def _inside_frame(self, points):
        return (points[:, 0].min() >= -self.half_w + LABEL_FRAME_MARGIN
                and points[:, 0].max() <= self.half_w - LABEL_FRAME_MARGIN
                and points[:, 1].min() >= -self.half_h + LABEL_FRAME_MARGIN
                and points[:, 1].max() <= self.half_h - LABEL_FRAME_MARGIN)

    def test_x_label_stays_inside_the_frame_for_every_warp(self):
        label = self._label("x_1")
        for s in np.linspace(0., 1., 21):
            label.move_to(x_label_position(self.axes, float(s)))
            with self.subTest(s=round(float(s), 3)):
                self.assertTrue(self._inside_frame(label.get_all_points()))

    def test_x_label_never_sits_on_the_frame_tip(self):
        label = self._label("x_1")
        for s in np.linspace(0., 1., 21):
            s = float(s)
            label.move_to(x_label_position(self.axes, s))
            box = label.get_all_points()[:, :2]
            left, right = box[:, 0].min(), box[:, 0].max()
            bottom, top = box[:, 1].min(), box[:, 1].max()
            x = visible_fs_x_endpoint(s)
            start = F_s((max(0.0, x - AXIS_TIP_LENGTH), 0.0), s)
            end = F_s((x, 0.0), s)
            for t in np.linspace(0., 1., 41):
                point = self.axes.c2p(*(start + t * (end - start)))
                with self.subTest(s=round(s, 3)):
                    self.assertFalse(
                        left <= point[0] <= right and bottom <= point[1] <= top,
                        "the x label overlaps the axis tip arrow",
                    )

    def test_y_label_stays_inside_the_frame_and_off_the_tip(self):
        label = self._label("x_2")
        label.move_to(self.axes.c2p(*(np.array([0.0, Y_MAX]) + Y_LABEL_OFFSET)))
        points = label.get_all_points()
        self.assertTrue(self._inside_frame(points))
        left, right = points[:, 0].min(), points[:, 0].max()
        bottom, top = points[:, 1].min(), points[:, 1].max()
        for t in np.linspace(0., 1., 41):
            point = self.axes.c2p(0., Y_MAX - AXIS_TIP_LENGTH + t * AXIS_TIP_LENGTH)
            self.assertFalse(
                left <= point[0] <= right and bottom <= point[1] <= top,
                "the y label overlaps the axis tip arrow",
            )

    def test_x_label_never_sits_on_the_bent_axis(self):
        label = self._label("x_1")
        warp = ValueTracker(1.0)
        axis = make_warped_x_axis(self.axes, warp)
        for s in np.linspace(0., 1., 21):
            s = float(s)
            warp.set_value(s)
            axis.update(0)
            label.move_to(x_label_position(self.axes, s))
            box = label.get_all_points()[:, :2]
            left, right = box[:, 0].min(), box[:, 0].max()
            bottom, top = box[:, 1].min(), box[:, 1].max()
            for point in axis.get_all_points()[:, :2]:
                with self.subTest(s=round(s, 3)):
                    self.assertFalse(
                        left <= point[0] <= right and bottom <= point[1] <= top,
                        "the x label overlaps the bent x-axis",
                    )

    def test_x_label_clears_the_moving_trajectories(self):
        label = self._label("x_1")
        for s in np.linspace(0., 1., 21):
            s = float(s)
            label.move_to(x_label_position(self.axes, s))
            box = label.get_all_points()[:, :2]
            left, right = box[:, 0].min(), box[:, 0].max()
            bottom, top = box[:, 1].min(), box[:, 1].max()
            for md in build_trajectory_data():
                for t in np.linspace(0., T_MODEL_MORPH, 101):
                    point = self.axes.c2p(*F_s(analytic_state(t, md['x0']), s))
                    with self.subTest(s=round(s, 3)):
                        self.assertFalse(
                            left <= point[0] <= right and bottom <= point[1] <= top,
                            "the x label overlaps a trajectory point",
                        )


class TrajectoryAndTrailTests(unittest.TestCase):
    def setUp(self):
        self.axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False,
        )
        self.md = build_trajectory_data()[0]

    def test_history_curve_tracks_the_analytic_state(self):
        clock, warp = ValueTracker(0.), ValueTracker(1.)
        curve = make_history_curve(self.axes, self.md, clock, warp)
        for t in (0., 2.5, T_MODEL_MORPH):
            clock.set_value(t)
            curve.update(0)
            points = curve.get_all_points()
            assert_allclose(
                points[-1][:2],
                self.axes.c2p(*F_s(analytic_state(t, self.md['x0']), 1.0))[:2], atol=1e-5,
            )

    def test_trail_shares_endpoints_and_never_shows_the_future(self):
        clock, warp = ValueTracker(3.0), ValueTracker(1.)
        trail = make_recent_trail(self.axes, self.md, clock, warp)
        trail.update(0)
        self.assertEqual(len(trail), TRAIL_SEGMENTS)
        for k in range(TRAIL_SEGMENTS - 1):
            end = trail[k].get_all_points()[-1][:2]
            start = trail[k + 1].get_all_points()[0][:2]
            assert_allclose(end, start, atol=1e-6)
        head = trail[0].get_all_points()[0][:2]
        dot = make_state_dot(self.axes, self.md, clock, warp)
        dot.update(0)
        assert_allclose(head, dot.get_center()[:2], atol=1e-6)
        # The tail may only reach TRAIL_WINDOW model time into the past.
        tail = trail[-1].get_all_points()[-1][:2]
        oldest = _data_coords(self.axes, [tail])[0]
        expected = F_s(analytic_state(3.0 - TRAIL_WINDOW, self.md['x0']), 1.0)
        assert_allclose(oldest, expected, atol=1e-5)
        # Age ramp: the newest segment is the widest and the most opaque.
        self.assertGreater(trail[0].get_stroke_width(), trail[-1].get_stroke_width())
        self.assertGreater(trail[0].get_stroke_opacity(), trail[-1].get_stroke_opacity())

    def test_trail_stays_empty_before_the_state_moves(self):
        clock, warp = ValueTracker(0.), ValueTracker(1.)
        trail = make_recent_trail(self.axes, self.md, clock, warp)
        trail.update(0)
        for k in range(1, TRAIL_SEGMENTS):
            self.assertAlmostEqual(trail[k].get_stroke_opacity(), 0.)

    def test_state_dot_follows_the_warped_analytic_state(self):
        clock, warp = ValueTracker(1.2), ValueTracker(.4)
        dot = make_state_dot(self.axes, self.md, clock, warp)
        for t, s in ((1.2, .4), (T_MODEL_MORPH, .75), (T_MODEL_MORPH, 0.)):
            clock.set_value(t)
            warp.set_value(s)
            dot.update(0)
            assert_allclose(
                dot.get_center()[:2],
                self.axes.c2p(*F_s(analytic_state(t, self.md['x0']), s))[:2], atol=1e-6,
            )

    def test_all_seed_histories_remain_inside_viewport_through_morph(self):
        for md in build_trajectory_data():
            for t in np.linspace(0., T_MODEL_MORPH, 301):
                x = analytic_state(t, md['x0'])
                for s in (0., .5, 1.):
                    p = F_s(x, s)
                    self.assertGreaterEqual(p[0], X_MIN - 1e-9)
                    self.assertLessEqual(p[0], X_MAX + 1e-9)
                    self.assertGreaterEqual(p[1], Y_MIN - 1e-9)
                    self.assertLessEqual(p[1], Y_MAX + 1e-9)

    def test_z_run_ends_near_origin(self):
        for md in build_trajectory_data():
            z = analytic_z(T_MODEL_MORPH, md['z0'])
            self.assertLess(np.linalg.norm(z), 0.05)

    def test_warped_frame_endpoint_helpers(self):
        mid = np.array([1.4, 0.0])
        assert_allclose(F_s(mid, 1.0), [mid[0], mid[0] ** 2], atol=1e-12)
        assert_allclose(F_s(mid, 0.0), mid, atol=1e-12)
        self.assertGreater(abs(F_s(mid, 1.0)[1] - F_s(mid, 0.0)[1]), 0.1)
        self.assertAlmostEqual(visible_fs_x_endpoint(0.0), X_MAX)
        self.assertLessEqual(visible_fs_x_endpoint(1.0), X_MAX)
        self.assertLessEqual(visible_fs_x_endpoint(1.0) ** 2, Y_MAX)

    def test_timing_contract(self):
        self.assertGreater(T_MORPH, 8.)
        self.assertGreater(T_RESTORE, 8.)
        self.assertGreater(T_REPLAY, 5.)
        self.assertGreater(T_TWISTED_RUN, 5.)
        self.assertGreater(T_OPENING, 5.)
        self.assertAlmostEqual(T_MODEL_END, T_MODEL_MORPH)


class DryPlayScene(FeedbackLinearizationClosedLoop):
    """Runs `construct` without rendering, recording what each play() does."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.morph_physics_frozen = False
        self.saw_twisted_run = False
        self.saw_restore = False
        self.model_clock = None
        self.replay_clock = None
        self.saw_replay = False
        self.snapshots = []
        self.plays = []
        self.readout = None

    def play(self, *animations, **kwargs):
        animations = [prepare_animation(animation) for animation in animations]
        value_animations = [
            animation for animation in animations
            if isinstance(getattr(animation, "mobject", None), ValueTracker)
        ]
        initial_values = {
            id(animation): animation.mobject.get_value()
            for animation in value_animations
        }
        self.add(*(animation.mobject for animation in animations))
        for animation in animations:
            animation.begin()
        for animation in animations:
            animation.interpolate(1.0)
        self.update_mobjects(0.0)

        record = {"restore": False, "marker_fade": False}
        for animation in value_animations:
            target = getattr(animation, "target_mobject", None)
            if target is None:
                continue
            target_value = target.get_value()
            init = initial_values[id(animation)]
            # First clock → T_MODEL_MORPH: twisted-coord motion
            if np.isclose(target_value, T_MODEL_MORPH):
                if self.model_clock is None:
                    self.model_clock = animation.mobject
                    self.saw_twisted_run = True
                else:
                    # Second set_value(T_MODEL_MORPH) is the Euclidean replay
                    self.replay_clock = animation.mobject
                    self.saw_replay = True
            # Restore morph warp 1→0 must happen with clock frozen at T_MODEL_MORPH
            if (np.isclose(init, 1.0) and np.isclose(target_value, 0.0)):
                assert self.model_clock is not None, "restore before twisted run"
                assert_allclose(self.model_clock.get_value(), T_MODEL_MORPH)
                self.morph_physics_frozen = True
                self.saw_restore = True
                record["restore"] = True

        for animation in animations:
            if isinstance(animation, FadeOut):
                record["marker_fade"] = True
            animation.finish()
        if self.readout is not None:
            # which system the card shows while this play runs (the card is
            # driven by the chart parameter, so its own opacity is the state)
            record["z_opacity"] = float(
                self.readout.z_system.get_stroke_opacity())
            record["x_opacity"] = float(
                self.readout.x_system.get_stroke_opacity())
        self.plays.append(record)
        self.update_mobjects(0.0)
        self.snapshots.append(self._net_geometry())

    def _net_geometry(self):
        """Chord deviation of the net's horizontal strokes, in scene units."""
        from manim.utils.color import ManimColor
        for mob in self.mobjects:
            if not mob.submobjects:
                continue
            try:
                colors = {ManimColor(sub.get_color()).to_hex() for sub in mob.submobjects}
            except (AttributeError, TypeError):
                continue
            if colors != {ManimColor(GRID_COLOR).to_hex()}:
                continue
            horizontal = mob.submobjects[_vertical_count():]
            return [_chord_deviation(sub.get_all_points()) for sub in horizontal]
        return []

    def wait(self, duration=1.0, stop_condition=None, frozen_frame=None):
        self.update_mobjects(0.0)


def _displayed_rows(system_tex):
    """(left, right) tex of each row of the cases system that is typeset on screen."""
    body = system_tex.split(r"\begin{cases}")[1].split(r"\end{cases}")[0]
    return [tuple(row.split("=", 1)) for row in body.split(r"\\[2pt]")]


def alpha_sym(x1, z1, z2):
    """Feedback compensation alpha(x) written with the change of coordinates."""
    return -2 * x1 * z2


def v_sym(z1, z2):
    """Outer loop v(z) with the gains this scene uses."""
    return -z1 - sympy.Rational(8, 10) * z2


def _sympify(tex, frame):
    """Symbolic value of a displayed row of the system written in `frame`."""
    text = tex.replace(r"\,", "*").replace(r"\cdot", "*")
    for tex_name, sym_name in (
        (r"\dot " + frame + "_1", "d" + frame + "1"),
        (r"\dot " + frame + "_2", "d" + frame + "2"),
        (frame + "_1", frame + "1"),
        (frame + "_2", frame + "2"),
    ):
        text = text.replace(tex_name, sym_name)
    # LaTeX juxtaposes a coefficient with its symbol; sympify needs the operator.
    text = re.sub(r"(\d)\s*([a-zA-Z])", r"\1*\2", text)
    return sympify(text)


class FormulaReadoutTests(unittest.TestCase):
    """The top-left readout states the closed loop in the frame on screen."""

    def setUp(self):
        self.axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False,
        )

    def _content_envelope(self):
        """Scene-space extent of the histories, trails and state dots over the run."""
        xs, ys = [], []
        for s in (0., .25, .5, .75, 1.):
            for md in build_trajectory_data():
                for t in np.linspace(T_MODEL_START, T_MODEL_MORPH, 201):
                    point = self.axes.c2p(*F_s(analytic_state(t, md['x0']), s))
                    xs.append(point[0])
                    ys.append(point[1])
        return min(xs), max(xs), min(ys), max(ys)

    def test_systems_are_written_without_a_left_hand_vector_prefix(self):
        for frame in FORMULA_FRAMES:
            tex = FORMULA_SYSTEM[frame]
            with self.subTest(frame=frame):
                self.assertTrue(tex.startswith(r"\begin{cases}"))
                self.assertNotIn(r"\dot " + frame + "=", tex)
                self.assertEqual(tex.count(r"\begin{cases}"), 1)
                self.assertEqual(tex.count(r"\end{cases}"), 1)

    def test_displayed_z_system_is_the_linear_closed_loop(self):
        rows = _displayed_rows(FORMULA_SYSTEM['z'])
        self.assertEqual(len(rows), 2)
        z1, z2, dz1, dz2 = sympy.symbols('z1 z2 dz1 dz2')
        self.assertEqual([_sympify(left, 'z') for left, _ in rows], [dz1, dz2])
        closed = sympy.Matrix(A) * sympy.Matrix([z1, z2])
        for displayed, expected in zip(
                (_sympify(right, 'z') for _, right in rows), closed):
            self.assertEqual(sympy.simplify(displayed - expected), 0)

    def test_displayed_x_system_is_the_same_loop_in_physical_coordinates(self):
        x1, x2, dx1, dx2 = sympy.symbols('x1 x2 dx1 dx2')
        z1, z2 = x1, x2 + x1**2
        closed = [z2, alpha_sym(x1, z1, z2) + v_sym(z1, z2)]
        rows = _displayed_rows(FORMULA_SYSTEM['x'])
        self.assertEqual(len(rows), 2)
        self.assertEqual([_sympify(left, 'x') for left, _ in rows], [dx1, dx2])
        for displayed, expected in zip(
                (_sympify(right, 'x') for _, right in rows), closed):
            self.assertEqual(sympy.simplify(displayed - expected), 0)
        # The printed x-system is the field the scene actually integrates.
        for x in (np.array([-.8, .1]), np.array([.6, -1.]), np.array([1.1, .3])):
            assert_allclose(
                closed_rhs(x),
                [float(expr.subs({x1: x[0], x2: x[1]})) for expr in closed],
                atol=1e-12,
            )

    def test_panel_stages_are_the_endpoints_and_the_homotopy(self):
        clock, warp = ValueTracker(T_MODEL_START), ValueTracker(1.0)
        panel = make_formula(clock, warp)
        self.assertEqual(panel.z_system.tex_string, FORMULA_SYSTEM['z'])
        self.assertEqual(panel.x_system.tex_string, FORMULA_SYSTEM['x'])
        self.assertEqual(panel.q_system.tex_string, FORMULA_HOMOTOPY)
        self.assertEqual(panel.relation.tex_string, FORMULA_COORD_CHANGE)
        # the stages are exclusive: z only at s=1, x only at s=0, q strictly
        # between -- including arbitrarily close to the endpoints
        for s, shown in ((1.0, (1.0, 0.0, 0.0)),
                         (0.999, (0.0, 1.0, 0.0)),
                         (0.5, (0.0, 1.0, 0.0)),
                         (0.001, (0.0, 1.0, 0.0)),
                         (0.0, (0.0, 0.0, 1.0))):
            warp.set_value(s)
            panel.update(0)
            actual = (float(panel.z_system.get_stroke_opacity()),
                      float(panel.q_system.get_stroke_opacity()),
                      float(panel.x_system.get_stroke_opacity()))
            with self.subTest(s=s):
                assert_allclose(actual, shown, atol=1e-9)
        # mid-restore the endpoint ODEs are hidden and the clock is frozen
        for s in (0.001, 0.2, 0.5, 0.8, 0.999):
            self.assertAlmostEqual(_stage_opacity(s, 'z'), 0.0)
            self.assertAlmostEqual(_stage_opacity(s, 'x'), 0.0)
            self.assertAlmostEqual(_stage_opacity(s, 'q'), 1.0)
        # the frozen-time marker rides next to the live held t exactly while
        # 0 < s < 1, and the digit family stays above the opaque card
        clock.set_value(T_MODEL_MORPH)
        warp.set_value(0.5)
        panel.update(0)
        self.assertAlmostEqual(float(panel.t_const.get_stroke_opacity()), 1.0)
        self.assertGreaterEqual(float(panel.t_value.get_z_index()),
                                scene_module.FORMULA_Z_INDEX - 1)
        for leaf in panel.t_value.family_members_with_points():
            self.assertGreaterEqual(float(leaf.get_z_index()),
                                    scene_module.FORMULA_Z_INDEX - 1)
        for s in (0.0, 1.0):
            warp.set_value(s)
            panel.update(0)
            self.assertAlmostEqual(float(panel.t_const.get_stroke_opacity()), 0.0)

    def test_panel_readout_tracks_the_clock_and_the_chart_parameter(self):
        clock, warp = ValueTracker(T_MODEL_START), ValueTracker(1.0)
        panel = make_formula(clock, warp)
        clock.set_value(T_MODEL_MORPH)
        warp.set_value(0.44)
        panel.update(0)
        self.assertAlmostEqual(panel.t_value.get_value(), T_MODEL_MORPH)
        self.assertAlmostEqual(panel.s_value.get_value(), 0.44)
        # mid-restore only s moves: the readout shows the frozen model time
        warp.set_value(0.11)
        panel.update(0)
        self.assertAlmostEqual(panel.t_value.get_value(), T_MODEL_MORPH)
        self.assertAlmostEqual(panel.s_value.get_value(), 0.11)

    def test_readout_and_legend_stay_out_of_the_motion_envelope(self):
        min_x, max_x, min_y, max_y = self._content_envelope()
        half_w, half_h = config.frame_width / 2, config.frame_height / 2
        points = make_formula(ValueTracker(T_MODEL_START),
                              ValueTracker(1.0)).card.get_all_points()
        left, right = points[:, 0].min(), points[:, 0].max()
        bottom, top = points[:, 1].min(), points[:, 1].max()
        # the card carries the panel padding, so allow for it on every edge
        self.assertGreaterEqual(left, -half_w + FORMULA_MARGIN
                                - 2 * scene_module.FORMULA_PANEL_PADDING)
        self.assertLessEqual(right, half_w - FORMULA_MARGIN + 1e-9)
        self.assertLessEqual(top, half_h + 2 * scene_module.FORMULA_PANEL_PADDING)
        # The readout sits fully above the moving trajectories, tails and
        # dots, so it never occludes them.
        self.assertGreaterEqual(bottom, max_y + FORMULA_CONTENT_CLEARANCE)
        overlaps = (left <= max_x and right >= min_x
                    and bottom <= max_y and top >= min_y)
        self.assertFalse(overlaps, "readout overlaps the motion envelope")
        # and the legend card is on its own paper below the readout
        legend = make_legend(ValueTracker(1.0))
        points = legend.card.get_all_points()
        left, right = points[:, 0].min(), points[:, 0].max()
        bottom, top = points[:, 1].min(), points[:, 1].max()
        # the card carries the panel padding, so allow for it here
        self.assertGreaterEqual(left, -half_w + FORMULA_MARGIN
                                - 2 * scene_module.FORMULA_PANEL_PADDING)
        self.assertLessEqual(right, half_w - FORMULA_MARGIN + 1e-9)
        self.assertGreaterEqual(bottom, -half_h + FORMULA_MARGIN - 1e-9)
        self.assertLessEqual(top, half_h - FORMULA_MARGIN + 1e-9)
        self.assertLessEqual(right, min_x, "legend overlaps the motion envelope")

    def test_readout_switches_with_the_coordinate_frame(self):
        scene = DryPlayScene()
        scene.construct()
        restores = [i for i, record in enumerate(scene.plays) if record["restore"]]
        self.assertEqual(len(restores), 1)
        fades = [i for i, record in enumerate(scene.plays) if record["marker_fade"]]
        self.assertEqual(len(fades), 1)
        self.assertEqual(fades[0], restores[0] + 1,
                         "the twisted-chart markers leave after the restore")
        # the readout is driven by the chart parameter itself: the z system
        # is on the card during the twisted run, the x system during the
        # replay, and the two never share a play
        self.assertAlmostEqual(scene.plays[0]["z_opacity"], 1.0)
        self.assertAlmostEqual(scene.plays[0]["x_opacity"], 0.0)
        self.assertAlmostEqual(scene.plays[-1]["x_opacity"], 1.0)
        self.assertAlmostEqual(scene.plays[-1]["z_opacity"], 0.0)
        for record in scene.plays:
            z, x = record.get("z_opacity"), record.get("x_opacity")
            if z is not None:
                self.assertNotAlmostEqual(z, x)

    def test_the_label_switch_window_is_gone(self):
        """The frame labels never swap: they are mapped-original throughout."""
        self.assertFalse(hasattr(scene_module, "T_LABEL_SWITCH"))
        self.assertFalse(hasattr(scene_module, "T_LABEL_SWITCH_SHARE_OUT"))
        self.assertFalse(hasattr(scene_module, "T_LABEL_SWITCH_SHARE_IN"))
        self.assertGreater(T_FRAME_SHOW, 0.0)


class DualAxisTests(unittest.TestCase):
    """Black mapped axes keep their identity; the blue dashed frame is z."""

    def setUp(self):
        self.axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                         x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False)

    def _data(self, mob):
        return np.array([self.axes.p2c(np.array([*p[:2], 0.0]))[:2]
                         for p in mob.get_all_points()])

    def test_z_axes_are_the_true_straight_chart_axes(self):
        warp = ValueTracker(1.0)
        group = make_z_axes(self.axes, warp)
        z1, z2 = group[0], group[1]
        self.assertIsInstance(z1, DashedVMobject)
        z1_data = self._data(z1)
        z2_data = self._data(z2)
        # z1 is the horizontal line z2 = 0, not the bent image of x1
        assert_allclose(z1_data[:, 1], 0.0, atol=1e-9)
        self.assertAlmostEqual(float(z1_data[:, 0].min()), X_MIN, places=6)
        self.assertAlmostEqual(float(z1_data[:, 0].max()), X_MAX, places=6)
        # z2 is the vertical line z1 = 0
        assert_allclose(z2_data[:, 0], 0.0, atol=1e-9)
        self.assertAlmostEqual(float(z2_data[:, 1].min()), Y_MIN, places=6)
        self.assertAlmostEqual(float(z2_data[:, 1].max()), Y_MAX, places=6)
        # the mapped x1 image is the parabola z2 = z1^2 at s=1, so it is
        # never relabelled as z1; the x2 image coincides with z2
        x_axis = make_warped_x_axis(self.axes, warp)
        x_axis.update(0)
        self.assertGreater(float(np.max(np.abs(self._data(x_axis)[:, 1]))), 0.5)
        y_axis = make_warped_y_axis(self.axes, warp)
        y_axis.update(0)
        assert_allclose(self._data(y_axis)[:, 0], 0.0, atol=1e-9)
        # the blue labels sit on the true axes
        z1_label, z2_label = make_z_axis_labels(self.axes)
        self.assertLess(abs(float(self.axes.p2c(z1_label.get_center())[1])), 0.4)
        self.assertLess(abs(float(self.axes.p2c(z2_label.get_center())[0])), 0.5)
        self.assertEqual(z1_label.get_color(), ManimColor(Z_AXES_COLOR))
        # and neither label ever covers a trajectory point
        for label in (z1_label, z2_label):
            box = label.get_all_points()
            data = np.array([self.axes.p2c(np.array([*p[:2], 0.0]))[:2] for p in box])
            left, right = data[:, 0].min(), data[:, 0].max()
            bottom, top = data[:, 1].min(), data[:, 1].max()
            for md in build_trajectory_data():
                for t in np.linspace(T_MODEL_START, T_MODEL_MORPH, 121):
                    state = analytic_state(t, md['x0'])
                    for s in np.linspace(0.0, 1.0, 41):
                        point = F_s(state, s)
                        inside = (left <= point[0] <= right
                                  and bottom <= point[1] <= top)
                        self.assertFalse(inside,
                                         msg=f"a z label covers the motion at s={s}")

    def test_the_z_frame_leaves_with_the_restore(self):
        warp = ValueTracker(1.0)
        group = make_z_axes(self.axes, warp)
        z1 = group[0]
        self.assertAlmostEqual(_z_axes_reveal(1.0), 1.0)
        self.assertAlmostEqual(_z_axes_reveal(0.0), 0.0)
        # the z frame belongs to the twisted chart only: shown at s = 1,
        # hidden at every interior parameter, however close to s = 1
        for s in (0.0, 0.03, 0.5, 0.9, 0.999):
            self.assertAlmostEqual(_z_axes_reveal(s), 0.0)
        self.assertAlmostEqual(_z_axes_reveal(1.0), 1.0)
        for s, opacity in ((1.0, 1.0), (0.5, 0.0), (0.0, 0.0)):
            warp.set_value(s)
            group.update(0)
            self.assertAlmostEqual(float(z1.get_stroke_opacity()), opacity,
                                   places=6)

    def test_legend_separates_black_mapped_axes_from_blue_new_coordinates(self):
        x_row, z_row, grid_row = make_legend_rows()
        self.assertEqual(x_row[0].get_stroke_color(), ManimColor(AXES_COLOR))
        self.assertNotIsInstance(x_row[0], DashedVMobject)
        # the black entry names the mapped axis set, not scalar coordinates
        self.assertIn(r"F_s(x\text{-axes})", x_row[1].tex_string)
        self.assertIsInstance(z_row[0], DashedVMobject)
        self.assertEqual(z_row[0].get_stroke_color(), ManimColor(Z_AXES_COLOR))
        self.assertEqual(z_row[1].tex_string, r"z_1,\ z_2")
        # the faint mapped source grid is named on its own row
        self.assertEqual(grid_row[0].get_stroke_color(),
                         ManimColor(scene_module.GRID_COLOR))
        self.assertIn(r"F_s(\text{source grid})", grid_row[1].tex_string)
        for mob in (x_row[1], z_row[1], grid_row[1]):
            self.assertAlmostEqual(mob.font_size, scene_module.LEGEND_FONT_SIZE)

    def test_legend_hides_its_blue_row_when_the_z_frame_leaves(self):
        warp = ValueTracker(1.0)
        legend = make_legend(warp)
        z_row = legend.rows[1]
        warp.set_value(0.0)
        legend.update(0)
        self.assertAlmostEqual(float(z_row.get_stroke_opacity()), 0.0)
        warp.set_value(1.0)
        legend.update(0)
        self.assertAlmostEqual(float(z_row.get_stroke_opacity()), 1.0)
        self.assertAlmostEqual(float(legend.rows[0].get_stroke_opacity()), 1.0)


class SceneLifecycleTests(unittest.TestCase):
    def test_construct_twisted_motion_then_restore_then_replay(self):
        scene = DryPlayScene()
        scene.construct()

        self.assertTrue(scene.saw_twisted_run)
        self.assertTrue(scene.saw_restore)
        self.assertTrue(scene.morph_physics_frozen)
        self.assertTrue(scene.saw_replay)
        # the frame labels are the mapped original axes from the first frame
        # and never change identity: the readout, not the labels, switches
        self.assertFalse(hasattr(scene_module, "T_LABEL_SWITCH"))
        self.assertEqual(scene.frame_labels[0].tex_string, "x_1")
        self.assertEqual(scene.frame_labels[1].tex_string, "x_2")
        self.assertFalse(scene.frame_labels[0].updaters)
        self.assertFalse(scene.frame_labels[1].updaters)
        # The background net bends with the twisted frame and straightens with it.
        deviations = [max(snap) for snap in scene.snapshots if snap]
        self.assertTrue(deviations, "no background-net snapshots captured")
        self.assertGreater(max(deviations), 0.5)
        self.assertLess(min(deviations), 1e-6)
        point_arrays = [
            mob.get_all_points() for mob in scene.mobjects
            if mob.get_all_points().size
        ]
        self.assertTrue(point_arrays)
        self.assertTrue(np.isfinite(np.concatenate(point_arrays)).all())


if __name__ == '__main__':
    unittest.main(verbosity=2)
