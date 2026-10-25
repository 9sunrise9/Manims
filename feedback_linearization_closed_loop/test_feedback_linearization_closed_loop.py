"""Behavioral contracts for the feedback-linearization closed-loop scene."""
import re
import unittest
import numpy as np
from numpy.testing import assert_allclose
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from sympy import sympify
import sympy
from manim import Axes, MathTex, ValueTracker, FadeIn, FadeOut, config
from manim.animation.animation import prepare_animation
import feedback_linearization_closed_loop as scene_module
from feedback_linearization_closed_loop import FeedbackLinearizationClosedLoop
from feedback_linearization_closed_loop import (
    A, SEEDS, X_MIN, X_MAX, Y_MIN, Y_MAX, GRID_SOURCES, GRID_Y_MIN,
    AXES_X_LENGTH, AXES_Y_LENGTH,
    GRID_COLOR, GRID_STEP_X, GRID_STEP_Y, TRAIL_SEGMENTS, TRAIL_WINDOW,
    T_MODEL_MORPH, T_MODEL_END, T_MODEL_START, T_MORPH, T_OPENING, T_REPLAY,
    T_TWISTED_RUN, T_RESTORE, T_LABEL_SWITCH_SHARE_IN, T_LABEL_SWITCH_SHARE_OUT,
    closed_rhs, phi, phi_inv, alpha, v, analytic_z, analytic_state, F_s, DF_s,
    initial_state, build_trajectory_data, _partial_history, make_instantaneous_field,
    mapped_minimum_clearance, DISPLAY_CLEARANCE_SCENE,
    make_history_curve, make_recent_trail, make_state_dot, make_warped_net,
    make_warped_x_axis, make_warped_y_axis, make_fs_axis_decor,
    make_formula, visible_fs_x_endpoint, x_label_position,
    AXES_COLOR, AXIS_LABEL_FONT_SIZE, AXIS_TIP_LENGTH, BOLD_TEX_TEMPLATE,
    LABEL_FRAME_MARGIN, Y_LABEL_OFFSET, FORMULA_CONTENT_CLEARANCE,
    FORMULA_COORD_CHANGE, FORMULA_FRAMES,
    FORMULA_FONT_SIZE, FORMULA_MARGIN, FORMULA_REL_FONT_SIZE, FORMULA_REL_OPACITY,
    FORMULA_SYSTEM,
)



class InstantaneousFieldTests(unittest.TestCase):
    def test_segment_clearance_detects_crossings(self):
        from feedback_linearization_closed_loop import _polyline_segment_distance
        self.assertAlmostEqual(_polyline_segment_distance(
            np.array([[-1., 0.], [1., 0.]]),
            np.array([[0., -1.], [0., 1.]]),
        ), 0.0)

    def test_field_uses_frozen_pushforward_and_mapped_source_geometry(self):
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False)
        warp, clock = ValueTracker(1.), ValueTracker(2.)
        data = build_trajectory_data()
        field = make_instantaneous_field(axes, warp, clock, data)
        self.assertGreater(field.streamline_count, 0)
        sample = np.array([0.7, -0.3])
        expected = DF_s(sample, 1.) @ closed_rhs(sample)
        z2 = sample[1] + sample[0] ** 2
        assert_allclose(expected, [z2, -sample[0] - .8 * z2], atol=1e-12)
        before = np.asarray(field[0].get_all_points()).copy()
        warp.set_value(.4)
        field.update(0)
        after = np.asarray(field[0].get_all_points()).copy()
        self.assertFalse(np.allclose(before, after))
        self.assertEqual(clock.get_value(), 2.)

    def test_local_layer_increases_near_trajectory_coverage_without_crossings(self):
        from stability_flow_field import polyline_distance
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False)
        data = build_trajectory_data()
        field = make_instantaneous_field(axes, ValueTracker(1.), ValueTracker(0.), data)
        background = field.background_field.source_lines
        local = field.near_trajectory_field.source_lines
        self.assertGreater(len(local), 0)
        self.assertLessEqual(len(local), len(background) * 2.0)
        self.assertEqual(field.near_trajectory_field.streamline_count, len(local))
        paths = [np.asarray(md["states"]) for md in data]
        prepared_paths = scene_module._PreparedClearancePaths(paths, axes)
        clearances = {
            id(line): mapped_minimum_clearance(
                np.asarray(line.points)[:, :2], paths, axes, prepared_paths,
            )
            for line in (*background, *local)
        }
        self.assertTrue(all(
            clearance >= DISPLAY_CLEARANCE_SCENE
            for clearance in clearances.values()
        ))
        self.assertTrue(all(clearances[id(line)] < 1.5 for line in local))
        # Measure unique path samples reached by nearby filaments. Local
        # coverage must be substantial, while the sparse background stays sparse.
        def mapped_polyline(points, s):
            return np.asarray([axes.c2p(*F_s(point, s))[:2] for point in points])

        def covered_fraction(lines, radius, s):
            covered = total = 0
            for path in paths:
                sample = mapped_polyline(path[::20], s)
                total += len(sample)
                for point in sample:
                    covered += min(float(np.min(polyline_distance(
                        point[None, :], mapped_polyline(line.points[:, :2], s)
                    ))) for line in lines) <= radius
            return covered / total

        for s in (0.0, 0.5, 1.0):
            self.assertGreaterEqual(covered_fraction(local, 0.45, s), 0.25)
            self.assertGreater(covered_fraction(local, 0.45, s),
                               covered_fraction(background, 0.45, s))
    def test_field_uses_frozen_pushforward_and_mapped_source_geometry(self):
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False)
        warp, clock = ValueTracker(1.), ValueTracker(2.)
        data = build_trajectory_data()
        field = make_instantaneous_field(axes, warp, clock, data)
        self.assertGreater(field.streamline_count, 0)
        sample = np.array([0.7, -0.3])
        expected = DF_s(sample, 1.) @ closed_rhs(sample)
        z2 = sample[1] + sample[0] ** 2
        assert_allclose(expected, [z2, -sample[0] - .8 * z2], atol=1e-12)
        before = np.asarray(field[0][0].get_all_points()).copy()
        warp.set_value(.4)
        field.update(0)
        after = np.asarray(field[0][0].get_all_points()).copy()
        self.assertFalse(np.allclose(before, after))
        self.assertEqual(clock.get_value(), 2.)
    def test_formula_relation_matches_system_size_and_opacity(self):
        formula = make_formula("z")
        self.assertEqual(FORMULA_REL_FONT_SIZE, FORMULA_FONT_SIZE)
        self.assertEqual(FORMULA_REL_OPACITY, 1.)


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
        label = self._label("z_1")
        for s in np.linspace(0., 1., 21):
            label.move_to(x_label_position(self.axes, float(s)))
            with self.subTest(s=round(float(s), 3)):
                self.assertTrue(self._inside_frame(label.get_all_points()))

    def test_x_label_never_sits_on_the_frame_tip(self):
        label = self._label("z_1")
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
        label = self._label("z_2")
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
        label = self._label("z_1")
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
        label = self._label("z_1")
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
        self.x1_label = None
        self.x1_target_center = None
        self.snapshots = []
        self.plays = []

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

        record = {"x1_label": False, "restore": False, "formula_in": set(),
                  "formula_out": set()}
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
            target = getattr(animation, "target_mobject", None)
            if isinstance(target, MathTex) and getattr(target, "tex_string", "") == "x_1":
                self.x1_label = animation.mobject
                self.x1_target_center = target.get_center().copy()
                record["x1_label"] = True
            if isinstance(animation, FadeOut):
                frame = _formula_frame(animation.mobject)
                if frame is not None:
                    record["formula_out"].add(frame)
            if isinstance(animation, FadeIn):
                frame = _formula_frame(animation.mobject)
                if frame is not None:
                    record["formula_in"].add(frame)
            animation.finish()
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


def _formula_frame(mob):
    """Coordinate frame of the readout carried by `mob`, or None."""
    for sub in mob.get_family():
        tex = getattr(sub, "tex_string", None)
        for frame, system_tex in FORMULA_SYSTEM.items():
            if tex == system_tex:
                return frame
    return None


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

    def _readout_tex(self, block):
        return {sub.tex_string for sub in block.get_family()
                if getattr(sub, "tex_string", None)}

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

    def test_each_version_carries_only_its_own_system(self):
        for frame in FORMULA_FRAMES:
            block = make_formula(frame)
            tex = self._readout_tex(block)
            self.assertEqual(tex, {FORMULA_COORD_CHANGE, FORMULA_SYSTEM[frame]})
            font_sizes = [sub.font_size for sub in block.get_family()
                          if getattr(sub, "tex_string", None)
                          and hasattr(sub, "font_size")]
            self.assertEqual(len(font_sizes), 2)
            for actual, expected in zip(sorted(font_sizes),
                                        sorted((FORMULA_REL_FONT_SIZE,
                                                FORMULA_FONT_SIZE))):
                self.assertAlmostEqual(actual, expected)

    def test_both_versions_share_one_top_left_anchor(self):
        anchors = []
        for frame in FORMULA_FRAMES:
            points = make_formula(frame).get_all_points()
            anchors.append([points[:, 0].min(), points[:, 1].max()])
        for anchor in anchors[1:]:
            assert_allclose(anchor, anchors[0], atol=1e-9)

    def test_readout_fits_the_frame_and_clears_the_motion(self):
        min_x, max_x, min_y, max_y = self._content_envelope()
        half_w, half_h = config.frame_width / 2, config.frame_height / 2
        for frame in FORMULA_FRAMES:
            points = make_formula(frame).get_all_points()
            left, right = points[:, 0].min(), points[:, 0].max()
            bottom, top = points[:, 1].min(), points[:, 1].max()
            with self.subTest(frame=frame):
                self.assertGreaterEqual(left, -half_w + FORMULA_MARGIN - 1e-9)
                self.assertLessEqual(right, half_w - FORMULA_MARGIN + 1e-9)
                self.assertLessEqual(top, half_h - FORMULA_MARGIN + 1e-9)
                self.assertGreaterEqual(bottom, -half_h + FORMULA_MARGIN - 1e-9)
                # The readout sits fully above the moving trajectories, tails
                # and dots, so it never occludes them. The enlarged picture
                # moves the motion band, so the contract is stated as a
                # vertical separation plus a real box non-overlap.
                self.assertGreaterEqual(bottom, max_y + FORMULA_CONTENT_CLEARANCE)
                overlaps = (left <= max_x and right >= min_x
                            and bottom <= max_y and top >= min_y)
                self.assertFalse(overlaps, "readout overlaps the motion envelope")

    def test_readout_switches_with_the_coordinate_frame(self):
        scene = DryPlayScene()
        scene.construct()
        switches = [i for i, record in enumerate(scene.plays) if record["x1_label"]]
        self.assertEqual(len(switches), 1, "exactly one z→x frame switch expected")
        index = switches[0]
        restores = [i for i, record in enumerate(scene.plays) if record["restore"]]
        self.assertEqual(len(restores), 1)
        self.assertLess(restores[0], index, "readout must switch after the restore")
        # The twisted stage reads the z system, the replay reads the x system.
        self.assertEqual(scene.plays[0]["formula_in"], {"z"})
        for record in scene.plays[:index]:
            self.assertNotIn("x", record["formula_in"])
            self.assertNotIn("z", record["formula_out"])
        # The z system leaves with the frame labels, the x system arrives right
        # after: the two coordinate frames are never on screen together.
        self.assertEqual(scene.plays[index]["formula_out"], {"z"})
        self.assertEqual(scene.plays[index]["formula_in"], set())
        self.assertEqual(scene.plays[index + 1]["formula_in"], {"x"})
        self.assertEqual(scene.plays[index + 1]["formula_out"], set())
        for record in scene.plays[index + 1:]:
            self.assertNotIn("z", record["formula_in"])

    def test_readout_swap_shares_the_label_switch_window(self):
        self.assertAlmostEqual(
            T_LABEL_SWITCH_SHARE_OUT + T_LABEL_SWITCH_SHARE_IN, 1.)
        for share in (T_LABEL_SWITCH_SHARE_OUT, T_LABEL_SWITCH_SHARE_IN):
            self.assertGreater(share, 0.)


class SceneLifecycleTests(unittest.TestCase):
    def test_construct_twisted_motion_then_restore_then_replay(self):
        scene = DryPlayScene()
        scene.construct()

        self.assertTrue(scene.saw_twisted_run)
        self.assertTrue(scene.saw_restore)
        self.assertTrue(scene.morph_physics_frozen)
        self.assertTrue(scene.saw_replay)
        self.assertIsNotNone(scene.x1_label)
        assert_allclose(scene.x1_label.get_center(), scene.x1_target_center, atol=1e-6)
        self.assertFalse(scene.x1_label.updaters)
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
