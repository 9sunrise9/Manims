"""Independent math and production-mobject behavior tests for the coordinate-warp scene."""
import inspect
import unittest
import numpy as np
from numpy.testing import assert_allclose
from manim import Axes, ValueTracker, VMobject, Transform, config
import feedback_linearization_warp as scene_module
from feedback_linearization_warp import (
    open_rhs, closed_rhs, alpha, phi, phi_inv, F_s, DF_s,
    pushforward_field, closed_state, c_from_state, SEEDS,
    build_trajectory_data, make_closed_trajectory_curve, make_closed_dot, make_z_axis_labels,
    make_coordinate_formula, GRID_SOURCES, make_warped_strokes, make_axis_decorations,
    visible_x_axis_endpoint, GRID_COLOR, ARROW_ANCHORS, X_MIN, X_MAX, Y_MIN, Y_MAX,
    GRID_Y_MIN, T_MODEL_OPENING, T_MODEL_MORPH, T_MODEL_END, T_OPENING, T_MORPH,
    T_PRE_MORPH_HOLD, ARROW_LEN,
)
 
 
class TestSourceContract(unittest.TestCase):
    def test_no_switchable_open_field_or_gain_narrative(self):
        source = inspect.getsource(scene_module)
        for token in ("feedback_active", "OPEN_ARROW_COLOR", "T_FIELD_CHANGE"):
            self.assertNotIn(token, source)
        for token in ("k1", "k_1", "k2", "k_2"):
            self.assertNotIn(token, source)
        self.assertNotIn("open_rhs(", inspect.getsource(scene_module.FeedbackLinearizationWarp))

    def test_scene_keeps_closed_field_and_clock_frozen_during_morph(self):
        from unittest.mock import patch
        from manim.animation.animation import prepare_animation

        observed = {}

        axes_holder = {}

        def tracked_c2p(axes, *coords, **kwargs):
            axes_holder["axes"] = axes
            return original_c2p(axes, *coords, **kwargs)

        original_c2p = scene_module.Axes.c2p

        def arrow_geometry(scene, s):
            arrows = [mob for mob in scene.get_mobject_family_members()
                      if isinstance(mob, scene_module.Arrow)]
            axes = axes_holder["axes"]
            best = None
            for anchor in ARROW_ANCHORS:
                base = F_s(anchor, s)
                expected_start = axes.c2p(*base)
                pushed = DF_s(anchor, s) @ closed_rhs(anchor)
                expected_end = axes.c2p(
                    *(base + ARROW_LEN * pushed / np.linalg.norm(pushed)))
                arrow = min(arrows, key=lambda mob: np.linalg.norm(mob.get_start() - expected_start))
                distance = np.linalg.norm(arrow.get_start() - expected_start)
                if best is None or distance < best[0]:
                    best = (distance, arrow, expected_start, expected_end)
            _, arrow, expected_start, expected_end = best
            return arrow.get_start(), arrow.get_end(), expected_start, expected_end

        def dry_play(scene, *builders, **kwargs):
            animations = [prepare_animation(builder) for builder in builders]
            runtime = kwargs.get("run_time")
            for animation in animations:
                animation.begin()
            if runtime == T_OPENING:
                observed["model_clock"] = animations[0].mobject
                for animation in animations:
                    animation.interpolate(1.0)
            elif runtime == T_MORPH:
                observed["warp"] = animations[0].mobject
                observed["warp_at_morph_start"] = observed["warp"].get_value()
                for animation in animations:
                    animation.interpolate(0.5)
                scene.update_mobjects(0)
                observed["clock_mid_morph"] = observed["model_clock"].get_value()
                observed["warp_mid_morph"] = observed["warp"].get_value()
                observed["arrow_mid"] = arrow_geometry(scene, observed["warp_mid_morph"])
                for animation in animations:
                    animation.interpolate(1.0)
                scene.update_mobjects(0)
                observed["clock_end_morph"] = observed["model_clock"].get_value()
                observed["arrow_end"] = arrow_geometry(scene, observed["warp"].get_value())
            elif runtime == T_PRE_MORPH_HOLD and "model_clock" in observed:
                for animation in animations:
                    animation.interpolate(0.5)
                observed["clock_during_pre_morph_hold"] = observed["model_clock"].get_value()
                for animation in animations:
                    animation.interpolate(1.0)
            else:
                for animation in animations:
                    animation.interpolate(1.0)
            for animation in animations:
                animation.finish()

        with patch.object(scene_module.Axes, "c2p", tracked_c2p), \
                patch.object(scene_module.Scene, "play", dry_play), \
                patch.object(scene_module.Scene, "wait", lambda *args, **kwargs: None):
            scene_module.FeedbackLinearizationWarp().construct()

        self.assertAlmostEqual(observed["clock_during_pre_morph_hold"], T_MODEL_MORPH)
        self.assertAlmostEqual(observed["clock_mid_morph"], T_MODEL_MORPH)
        self.assertAlmostEqual(observed["warp_at_morph_start"], 0.0)
        self.assertAlmostEqual(observed["warp_mid_morph"], 0.5)
        self.assertAlmostEqual(observed["clock_end_morph"], T_MODEL_MORPH)
        for sample in ("arrow_mid", "arrow_end"):
            actual_start, actual_end, expected_start, expected_end = observed[sample]
            assert_allclose(actual_start, expected_start, atol=1e-6)
            assert_allclose(actual_end, expected_end, atol=1e-6)


class TestWarpMathAndBehavior(unittest.TestCase):
    def test_exact_feedback_model_and_coordinate_map(self):
        x = np.array([-0.83, 0.21])
        c = c_from_state(x)
        assert_allclose(open_rhs(x), [x[1] + x[0] ** 2, 0.0])
        self.assertAlmostEqual(alpha(x), -2.0 * x[0] * c)
        assert_allclose(closed_rhs(x), [c, -2.0 * x[0] * c])
        assert_allclose(phi_inv(phi(x)), x, atol=1e-12)
        assert_allclose(DF_s(x, 1.0) @ closed_rhs(x), [c, 0.0], atol=1e-12)

    def test_closed_seeds_span_signs_and_opening_is_curved(self):
        data = build_trajectory_data()
        self.assertLess(min(item[0] for item in SEEDS), 0.0)
        self.assertGreater(max(item[0] for item in SEEDS), 0.0)
        for item in data:
            states = item["closed_phys"]
            self.assertGreater(np.ptp(states[:, 0]), 1.5)
            self.assertGreater(np.ptp(states[:, 1]), 0.15)
            assert_allclose(states[:, 1], item["c"] - states[:, 0] ** 2, atol=1e-12)
            self.assertLess(np.max(np.abs(states)), 2.2)
            assert_allclose(states[0], item["x0"], atol=1e-12)

    def test_intermediate_homotopy_preserves_point_correspondence(self):
        item = build_trajectory_data()[0]
        states = item["closed_phys"][::20]
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            mapped = np.array([F_s(state, s) for state in states])
            expected_y = item["c"] - (1.0 - s) * states[:, 0] ** 2
            assert_allclose(mapped[:, 1], expected_y, atol=1e-12)
            if s == 1.0:
                assert_allclose(mapped[:, 1], item["c"], atol=1e-12)

    def test_pushforward_is_differential_of_same_closed_field(self):
        x = np.array([-0.91, 0.13])
        field = closed_rhs(x)
        for s in np.linspace(0.0, 1.0, 5):
            h = 1e-6
            finite_difference = (F_s(x + h * field, s) - F_s(x - h * field, s)) / (2.0 * h)
            assert_allclose(pushforward_field(x, s, field), finite_difference, atol=1e-8)
        assert_allclose(pushforward_field(x, 1.0, field), [c_from_state(x), 0.0], atol=1e-12)

    def test_z_motion_is_horizontal_and_keeps_physical_invariant(self):
        item = build_trajectory_data()[1]
        times = np.linspace(T_MODEL_MORPH, T_MODEL_END, 31)
        z_states = np.array([phi(closed_state(t, item["x0"], item["c"])) for t in times])
        self.assertGreater(np.ptp(z_states[:, 0]), 0.2)
        assert_allclose(z_states[:, 1], item["c"], atol=1e-12)

    def test_grid_covers_extended_source_and_actual_updater_maps_points(self):
        for source in GRID_SOURCES:
            self.assertTrue(np.all(source[:, 0] >= X_MIN))
            self.assertTrue(np.all(source[:, 0] <= X_MAX))
            self.assertTrue(np.all(source[:, 1] >= GRID_Y_MIN))
            self.assertTrue(np.all(source[:, 1] <= Y_MAX))
        self.assertAlmostEqual(GRID_Y_MIN, Y_MIN - X_MAX ** 2)
        self.assertTrue(any(np.isclose(source[:, 1], GRID_Y_MIN).all() for source in GRID_SOURCES))
        self.assertTrue(any(np.isclose(source[:, 1], Y_MAX).all() for source in GRID_SOURCES))
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=9.3, y_length=6.6, tips=False)
        warp = ValueTracker(0.0)
        grid = make_warped_strokes(axes, GRID_SOURCES, warp, GRID_COLOR,
                                   stroke_width=0.9, stroke_opacity=0.38)
        for s in (0.0, 0.35, 0.7, 1.0):
            warp.set_value(s)
            grid.update(0)
            for line, source in zip(grid, GRID_SOURCES):
                anchors = np.vstack((line.get_start_anchors(), line.get_end_anchors()[-1:]))
                assert_allclose(anchors, np.array([axes.c2p(*F_s(p, s)) for p in source]),
                                atol=1e-6)

    def test_axis_tips_and_labels_track_visible_warped_axis_endpoints(self):
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=9.3, y_length=6.6, tips=False)
        warp = ValueTracker(0.0)
        x_tip, y_tip, x_label, y_label = make_axis_decorations(axes, warp)
        for s in (0.0, 0.35, 0.75, 1.0):
            warp.set_value(s)
            for mob in (x_tip, y_tip, x_label, y_label):
                mob.update(0)
            endpoint = F_s((visible_x_axis_endpoint(s), 0), s)
            assert_allclose(x_tip.get_end(), axes.c2p(*endpoint), atol=1e-6)
            assert_allclose(y_tip.get_end(), axes.c2p(0, Y_MAX), atol=1e-6)
            self.assertGreater(x_label.get_center()[0], axes.c2p(0, 0)[0])
            self.assertGreater(y_label.get_center()[1], axes.c2p(0, 0)[1])
        self.assertEqual(x_label.text, "x₁")
        self.assertEqual(y_label.text, "x₂")
        z_x, z_y = make_z_axis_labels(axes, warp)
        self.assertEqual(z_x.text, "z₁")
        self.assertEqual(z_y.text, "z₂")
        assert_allclose(z_x.get_center(), x_label.get_center(), atol=1e-6)
        assert_allclose(z_y.get_center(), y_label.get_center(), atol=1e-6)
        x_transition, y_transition = Transform(x_label, z_x), Transform(y_label, z_y)
        x_transition.begin()
        y_transition.begin()
        x_transition.interpolate(1.0)
        y_transition.interpolate(1.0)
        x_transition.finish()
        y_transition.finish()
        x_label.clear_updaters()
        y_label.clear_updaters()
        assert_allclose(x_label.get_all_points(),
                        x_transition.target_copy.get_all_points(), atol=1e-6)
        assert_allclose(y_label.get_all_points(),
                        y_transition.target_copy.get_all_points(), atol=1e-6)

    def test_coordinate_formula_is_fixed_position_annotation(self):
        formula = make_coordinate_formula()
        self.assertIn("z₁", formula.text)
        self.assertIn("x₁", formula.text)
        self.assertIn("z₂", formula.text)
        self.assertIn("x₂", formula.text)
        self.assertIn("x₁²", formula.text)
        frame = config.frame_width, config.frame_height
        center, half = formula.get_center(), formula.width / 2
        self.assertGreaterEqual(center[0] - half, -frame[0] / 2)
        self.assertLessEqual(center[0] + half, frame[0] / 2)
        self.assertGreaterEqual(center[1], -frame[1] / 2)
        self.assertLessEqual(center[1], frame[1] / 2)
        self.assertFalse(formula.updaters)

    def test_opening_travel_and_model_rate_regressions(self):
        self.assertGreater(T_MODEL_MORPH, 2.10)
        model_rate = (T_MODEL_MORPH - T_MODEL_OPENING) / T_OPENING
        self.assertGreater(model_rate, 1.75 / 5)
        self.assertLessEqual(T_OPENING, 5.0)
        for item in build_trajectory_data():
            opening = closed_state(T_MODEL_MORPH, item["x0"], item["c"])
            start = closed_state(T_MODEL_OPENING, item["x0"], item["c"])
            total_before_morph = abs(opening[0] - item["x0"][0])
            active_opening = abs(opening[0] - start[0])
            self.assertGreater(total_before_morph, 1.8)
            self.assertGreater(active_opening, 1.6)


    def test_longer_exact_paths_and_full_frame_arrow_lattice(self):
        data = build_trajectory_data()
        self.assertEqual(len(data), 3)
        self.assertLess(min(seed[0] for seed in SEEDS), 0.0)
        self.assertGreater(max(seed[0] for seed in SEEDS), 0.0)
        for item in data:
            self.assertGreater(np.ptp(item["closed_phys"][:, 0]), 1.0)
            self.assertTrue(np.max(np.abs(item["closed_phys"])) < 3.2)
            assert_allclose(item["closed_phys"][:, 1],
                            item["c"] - item["closed_phys"][:, 0] ** 2, atol=1e-12)
        self.assertGreater(len(ARROW_ANCHORS), 300)
        for s in (0.0, 0.5, 1.0):
            bases = np.array([F_s(anchor, s) for anchor in ARROW_ANCHORS])
            visible = ((bases[:, 0] >= X_MIN) & (bases[:, 0] <= X_MAX)
                       & (bases[:, 1] >= Y_MIN) & (bases[:, 1] <= Y_MAX))
            self.assertGreater(np.count_nonzero(visible), 100)
            frame = bases[visible]
            self.assertLess(frame[:, 0].min(), X_MIN + 0.5)
            self.assertGreater(frame[:, 0].max(), X_MAX - 0.5)
            self.assertLess(frame[:, 1].min(), Y_MIN + 0.5)
            self.assertGreater(frame[:, 1].max(), Y_MAX - 0.5)

    def test_trajectory_and_arrow_geometry_remains_bounded(self):
        data = build_trajectory_data()
        for item in data:
            for state in item["closed_phys"]:
                for s in np.linspace(0.0, 1.0, 21):
                    mapped = F_s(state, s)
                    self.assertGreaterEqual(mapped[0], X_MIN)
                    self.assertLessEqual(mapped[0], X_MAX)
                    self.assertGreaterEqual(mapped[1], Y_MIN)
                    self.assertLessEqual(mapped[1], Y_MAX)
        self.assertTrue(ARROW_ANCHORS)
        self.assertGreater(len(ARROW_ANCHORS), 300)


    def test_actual_trail_updater_stays_synchronized_through_z_finish(self):
        item = build_trajectory_data()[0]
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=9.3, y_length=6.6, tips=False)
        clock = ValueTracker(T_MODEL_OPENING)
        warp = ValueTracker(0.0)
        trail = make_closed_trajectory_curve(axes, item, clock, warp)
        dot = make_closed_dot(axes, item, clock, warp)
        self.assertIsInstance(trail, VMobject)
        for t, s in ((T_MODEL_OPENING, 0.0), (0.83, 0.5),
                     (T_MODEL_MORPH, 1.0), (T_MODEL_END, 1.0)):
            clock.set_value(t)
            warp.set_value(s)
            trail.update(0)
            dot.update(0)
            assert_allclose(trail.get_end(), dot.get_center(), atol=1e-6)
            self.assertAlmostEqual(trail.get_fill_opacity(), 0.0, places=6)
        self.assertAlmostEqual(phi(closed_state(T_MODEL_END, item["x0"], item["c"]))[1], item["c"])




if __name__ == "__main__":
    unittest.main(verbosity=2)
