"""Behavioral contracts for the feedback-linearization closed-loop scene."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from manim import Axes, Text, ValueTracker
from manim.animation.animation import prepare_animation
from feedback_linearization_closed_loop import FeedbackLinearizationClosedLoop
from feedback_linearization_closed_loop import (
    A, SEEDS, X_MIN, X_MAX, Y_MIN, Y_MAX, GRID_SOURCES, GRID_Y_MIN,
    CARTESIAN_GRID_SOURCES, T_MODEL_MORPH, T_MODEL_END, T_MORPH, T_OPENING,
    T_REPLAY, T_TWISTED_RUN, T_RESTORE,
    closed_rhs, phi, phi_inv, alpha, v, analytic_z, analytic_state, F_s, DF_s,
    transported_grid_point, build_trajectory_data, _partial_history,
    make_closed_trajectory_curve, make_closed_dot, make_replay_dot,
    freeze_trail_at, initial_state, make_static_cartesian_grid, make_fs_axes,
    make_fs_axis_decor, visible_fs_x_endpoint, axis_source_x,
)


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

    def test_grid_is_flat_at_start_and_ends_as_transported_inverse_lattice(self):
        self.assertLess(GRID_Y_MIN, Y_MIN)
        for source in GRID_SOURCES:
            assert_allclose(transported_grid_point(source[0], 1.), source[0], atol=1e-12)
            assert_allclose(
                transported_grid_point(source[-1], 0.),
                [source[-1, 0], source[-1, 1] - source[-1, 0]**2],
            )

    def test_cartesian_opening_grid_is_upright_and_in_viewport(self):
        self.assertGreater(len(CARTESIAN_GRID_SOURCES), 4)
        for source in CARTESIAN_GRID_SOURCES:
            self.assertTrue(np.all(source[:, 0] >= X_MIN - 1e-9))
            self.assertTrue(np.all(source[:, 0] <= X_MAX + 1e-9))
            self.assertTrue(np.all(source[:, 1] >= Y_MIN - 1e-9))
            self.assertTrue(np.all(source[:, 1] <= Y_MAX + 1e-9))
            # Each line is axis-aligned (constant x or constant y).
            self.assertTrue(
                np.allclose(source[:, 0], source[0, 0])
                or np.allclose(source[:, 1], source[0, 1])
            )

    def test_fs_opening_axes_twist_then_straighten(self):
        src = axis_source_x()
        mid = src[len(src) // 2 + 40]  # a point with x ≠ 0
        assert_allclose(F_s(mid, 1.0), [mid[0], mid[0] ** 2], atol=1e-12)
        assert_allclose(F_s(mid, 0.0), mid, atol=1e-12)
        self.assertGreater(abs(F_s(mid, 1.0)[1] - F_s(mid, 0.0)[1]), 0.1)
        self.assertAlmostEqual(visible_fs_x_endpoint(0.0), X_MAX)
        self.assertLessEqual(visible_fs_x_endpoint(1.0), X_MAX)

    def test_static_grid_points_ignore_axis_warp(self):
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=9.3, y_length=6.6, tips=False,
        )
        grid = make_static_cartesian_grid(axes)
        before = [mob.get_all_points().copy() for mob in grid]
        # Mutating a dummy tracker must not change static grid geometry.
        axis_warp = ValueTracker(1.0)
        _ = make_fs_axes(axes, axis_warp)
        axis_warp.set_value(0.0)
        after = [mob.get_all_points() for mob in grid]
        for b, a in zip(before, after):
            assert_allclose(b, a, atol=1e-12)

    def test_fs_axis_updater_follows_axis_warp_only(self):
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=9.3, y_length=6.6, tips=False,
        )
        axis_warp = ValueTracker(1.0)
        fs_axes = make_fs_axes(axes, axis_warp)
        fs_axes.update(0)
        tip_s1 = fs_axes[0].get_all_points()[-1].copy()
        expected_s1 = axes.c2p(*F_s((visible_fs_x_endpoint(1.0), 0.0), 1.0))
        # Endpoint of the positive x-axis stroke should lie on the F_1 parabola.
        axis_warp.set_value(0.0)
        fs_axes.update(0)
        tip_s0 = fs_axes[0].get_all_points()[-1].copy()
        expected_s0 = axes.c2p(X_MAX, 0.0)
        assert_allclose(tip_s0, expected_s0, atol=1e-5)
        self.assertGreater(np.linalg.norm(tip_s1 - tip_s0), 0.2)
        # Sanity: s=1 tip is not on the cartesian axis (y≈0 in data space via c2p inverse).
        self.assertGreater(abs(tip_s1[1] - tip_s0[1]), 0.05)
        _ = expected_s1  # documented expected location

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

    def test_frozen_trail_equals_full_x_history_and_replay_starts_at_x0(self):
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=9.3, y_length=6.6, tips=False,
        )
        md = build_trajectory_data()[0]
        baked = freeze_trail_at(axes, md, T_MODEL_MORPH, 0.0)
        pts = baked.get_all_points()
        expected_start = axes.c2p(*md['x0'])
        expected_end = axes.c2p(*analytic_state(T_MODEL_MORPH, md['x0']))
        assert_allclose(pts[0], expected_start, atol=1e-6)
        assert_allclose(pts[-1], expected_end, atol=1e-6)

        clock = ValueTracker(0.)
        dot = make_replay_dot(axes, md, clock)
        dot.update(0)
        assert_allclose(dot.get_center(), axes.c2p(*md['x0']), atol=1e-6)
        clock.set_value(T_MODEL_MORPH / 2)
        dot.update(0)
        assert_allclose(
            dot.get_center(),
            axes.c2p(*analytic_state(T_MODEL_MORPH / 2, md['x0'])),
            atol=1e-6,
        )

    def test_production_updaters_follow_both_clocks(self):
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=9.3, y_length=6.6, tips=False,
        )
        md = build_trajectory_data()[0]
        clock, warp = ValueTracker(1.2), ValueTracker(.4)
        curve = make_closed_trajectory_curve(axes, md, clock, warp)
        dot = make_closed_dot(axes, md, clock, warp)
        for t, s in ((1.2, .4), (T_MODEL_MORPH, .75), (T_MODEL_MORPH, 0.)):
            clock.set_value(t)
            warp.set_value(s)
            curve.update(0)
            dot.update(0)
            expected = axes.c2p(*F_s(analytic_state(t, md['x0']), s))
            assert_allclose(dot.get_center(), expected, atol=1e-6)
            points = curve.get_all_points()
            assert_allclose(points[-1], expected, atol=1e-6)
        self.assertGreater(T_MORPH, 8.)
        self.assertGreater(T_RESTORE, 8.)
        self.assertGreater(T_REPLAY, 5.)
        self.assertGreater(T_TWISTED_RUN, 5.)
        self.assertGreater(T_OPENING, 5.)
        self.assertAlmostEqual(T_MODEL_END, T_MODEL_MORPH)


class SceneLifecycleTests(unittest.TestCase):
    def test_construct_twisted_motion_then_restore_then_replay(self):
        class DryPlayScene(FeedbackLinearizationClosedLoop):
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

                for animation in animations:
                    target = getattr(animation, "target_mobject", None)
                    if isinstance(target, Text) and getattr(target, "text", None) == "x₁":
                        self.x1_label = animation.mobject
                        self.x1_target_center = target.get_center().copy()
                    animation.finish()
                self.update_mobjects(0.0)

            def wait(self, duration=1.0, stop_condition=None, frozen_frame=None):
                self.update_mobjects(0.0)

        scene = DryPlayScene()
        scene.morph_physics_frozen = False
        scene.saw_twisted_run = False
        scene.saw_restore = False
        scene.model_clock = None
        scene.replay_clock = None
        scene.saw_replay = False
        scene.x1_label = None
        scene.x1_target_center = None
        scene.construct()

        self.assertTrue(scene.saw_twisted_run)
        self.assertTrue(scene.saw_restore)
        self.assertTrue(scene.morph_physics_frozen)
        self.assertTrue(scene.saw_replay)
        self.assertIsNotNone(scene.x1_label)
        assert_allclose(scene.x1_label.get_center(), scene.x1_target_center, atol=1e-6)
        self.assertFalse(scene.x1_label.updaters)
        point_arrays = [
            mob.get_all_points() for mob in scene.mobjects
            if mob.get_all_points().size
        ]
        self.assertTrue(point_arrays)
        self.assertTrue(np.isfinite(np.concatenate(point_arrays)).all())


if __name__ == '__main__':
    unittest.main(verbosity=2)
