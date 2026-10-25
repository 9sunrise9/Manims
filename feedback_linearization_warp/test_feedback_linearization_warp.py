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
    build_trajectory_data, make_mapped_fields, make_closed_trajectory_curve, make_closed_dot, make_z_axis_labels,
    make_coordinate_formula, GRID_SOURCES, make_warped_strokes, make_axis_decorations,
    visible_x_axis_endpoint, GRID_COLOR, X_MIN, X_MAX, Y_MIN, Y_MAX,
    GRID_Y_MIN, T_MODEL_OPENING, T_MODEL_MORPH, T_MODEL_END, T_OPENING, T_MORPH,
    T_PRE_MORPH_HOLD, T_Z, T_TOTAL, T_LABEL_SWITCH,
    DISPLAY_CLEARANCE_SCENE, mapped_minimum_clearance,
)
from mapped_flow_field import mapped_streamline_group
 
 

class TestSourceContract(unittest.TestCase):
    def test_segment_clearance_detects_crossings(self):
        from feedback_linearization_warp import _polyline_segment_distance
        self.assertAlmostEqual(_polyline_segment_distance(
            np.array([[-1., 0.], [1., 0.]]),
            np.array([[0., -1.], [0., 1.]]),
        ), 0.0)

    def test_no_switchable_open_field_or_gain_narrative(self):
        source = inspect.getsource(scene_module)
        for token in ("feedback_active", "OPEN_ARROW_COLOR", "T_FIELD_CHANGE"):
            self.assertNotIn(token, source)
        for token in ("k1", "k_1", "k2", "k_2"):
            self.assertNotIn(token, source)
        self.assertNotIn("open_rhs(", inspect.getsource(scene_module.FeedbackLinearizationWarp))

    def test_scene_keeps_closed_field_clock_frozen_during_morph(self):
        from unittest.mock import patch
        from manim.animation.animation import prepare_animation

        observed = {}

        def dry_play(scene, *builders, **kwargs):
            animations = [prepare_animation(builder) for builder in builders]
            runtime = kwargs.get("run_time")
            for animation in animations:
                animation.begin()
            if runtime == T_OPENING:
                observed["clock"] = animations[0].mobject
                for animation in animations:
                    animation.interpolate(1.0)
            elif runtime == T_MORPH:
                observed["warp"] = animations[0].mobject
                for animation in animations:
                    animation.interpolate(0.5)
                scene.update_mobjects(0)
                observed["clock_mid"] = observed["clock"].get_value()
                observed["warp_mid"] = observed["warp"].get_value()
                for animation in animations:
                    animation.interpolate(1.0)
                scene.update_mobjects(0)
                observed["clock_end"] = observed["clock"].get_value()
            else:
                for animation in animations:
                    animation.interpolate(1.0)
            for animation in animations:
                animation.finish()

        with patch.object(scene_module.Scene, "play", dry_play), \
                patch.object(scene_module.Scene, "wait", lambda *args, **kwargs: None):
            scene_module.FeedbackLinearizationWarp().construct()

        self.assertAlmostEqual(observed["clock_mid"], T_MODEL_MORPH)
        self.assertAlmostEqual(observed["clock_end"], T_MODEL_MORPH)
        self.assertAlmostEqual(observed["warp_mid"], 0.5)


    def test_z_phase_runtime_is_bound_to_t_z_and_the_model_endpoint(self):
        from unittest.mock import patch
        from manim.animation.animation import prepare_animation

        plays, waits = [], []

        def dry_play(scene, *builders, **kwargs):
            animations = [prepare_animation(builder) for builder in builders]
            runtime = kwargs.get("run_time")
            for animation in animations:
                animation.begin()
            # Manim's Mobject.__getattr__ fabricates getters for any name, so
            # duck typing on "get_value" breaks on MathTex; check the type.
            before = [a.mobject.get_value() if isinstance(a.mobject, ValueTracker) else None
                      for a in animations]
            for animation in animations:
                animation.interpolate(1.0)
            after = [a.mobject.get_value() if isinstance(a.mobject, ValueTracker) else None
                     for a in animations]
            for animation in animations:
                animation.finish()
            plays.append({
                "runtime": runtime,
                "mobjects": [a.mobject for a in animations],
                "before": before,
                "after": after,
            })

        def dry_wait(scene, duration=0.0, *args, **kwargs):
            waits.append(duration)

        with patch.object(scene_module.Scene, "play", dry_play), \
                patch.object(scene_module.Scene, "wait", dry_wait):
            scene_module.FeedbackLinearizationWarp().construct()

        def tracker_values(play):
            return [(mobject, start, end)
                    for mobject, start, end
                    in zip(play["mobjects"], play["before"], play["after"])
                    if isinstance(mobject, ValueTracker)]

        # The model clock is the tracker that reaches the frozen morph model
        # time; the warp tracker runs 0 -> 1 and never holds that value.
        candidates = []
        for play in plays:
            for mobject, start, end in tracker_values(play):
                if end == T_MODEL_MORPH and not any(mobject is c for c in candidates):
                    candidates.append(mobject)
        self.assertEqual(len(candidates), 1)
        tracker = candidates[0]

        def clock_span(play):
            for mobject, start, end in zip(play["mobjects"], play["before"], play["after"]):
                if mobject is tracker:
                    return start, end
            return None

        morph_index = next(i for i, play in enumerate(plays) if play["runtime"] == T_MORPH)
        morph_play = plays[morph_index]
        self.assertTrue(any(abs(end - 1.0) < 1e-12
                            for _, start, end in tracker_values(morph_play)))
        self.assertFalse(any(mobject is tracker
                             for mobject, _, _ in tracker_values(morph_play)))
        z_plays = plays[morph_index + 1:]
        self.assertEqual(len(z_plays), 2)
        runtimes = [play["runtime"] for play in z_plays]
        self.assertEqual(sorted(runtimes), sorted([T_LABEL_SWITCH, T_Z - T_LABEL_SWITCH]))
        self.assertAlmostEqual(sum(runtimes), T_Z, places=9)

        first_start = clock_span(z_plays[0])[0]
        last_end = clock_span(z_plays[-1])[1]
        self.assertAlmostEqual(first_start, T_MODEL_MORPH)
        self.assertAlmostEqual(last_end, T_MODEL_END)
        rate = (T_MODEL_END - T_MODEL_MORPH) / T_Z
        for play in z_plays:
            start, end = clock_span(play)
            self.assertAlmostEqual((end - start) / play["runtime"], rate, places=9)

        total = sum(play["runtime"] for play in plays) + sum(waits)
        self.assertAlmostEqual(total, T_TOTAL, places=9)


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
            # The physical x2 coordinate leaves the x-chart for large |x1|; the
            # displayed post-morph chart is z = (x1, c) and must stay in view.
            self.assertLess(np.max(np.abs(states[:, 0])), X_MAX)
            z_states = np.array([phi(state) for state in states])
            self.assertTrue(np.all(np.abs(z_states[:, 0]) < X_MAX - 0.4))
            self.assertTrue(np.all(np.abs(z_states[:, 1]) <= Y_MAX))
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
        for item in build_trajectory_data():
            times = np.linspace(T_MODEL_MORPH, T_MODEL_END, 31)
            z_states = np.array([phi(closed_state(t, item["x0"], item["c"])) for t in times])
            # The extended z phase must move further than the previous 1.0
            # bound: |c| * (4.45 - 2.65) >= 1.26 for every seed.
            self.assertGreater(np.ptp(z_states[:, 0]), 1.25)
            endpoints = np.array([z_states[0, 0], z_states[-1, 0]])
            self.assertTrue(np.all(np.abs(endpoints) < X_MAX - 0.4))
            assert_allclose(z_states[:, 1], item["c"], atol=1e-12)

    def test_post_morph_model_interval_is_extended_at_the_same_rate(self):
        self.assertAlmostEqual(T_MODEL_MORPH, 2.65)
        self.assertAlmostEqual(T_MODEL_END, 4.45)
        self.assertAlmostEqual(T_Z, 9.0)
        self.assertAlmostEqual(T_TOTAL, 31.15)
        # The established simulation rate (0.2 model units per video second)
        # is unchanged; only the simulated interval is longer.
        self.assertAlmostEqual((T_MODEL_END - T_MODEL_MORPH) / T_Z, 0.2, places=9)
        self.assertGreaterEqual(T_MODEL_END - T_MODEL_MORPH, 1.8)
        self.assertGreater(T_MODEL_END, 4.25)
        for item in build_trajectory_data():
            start = closed_state(T_MODEL_MORPH, item["x0"], item["c"])
            end = closed_state(T_MODEL_END, item["x0"], item["c"])
            self.assertAlmostEqual(end[0] - start[0],
                                   item["c"] * (T_MODEL_END - T_MODEL_MORPH), places=9)
            z_end = phi(end)
            self.assertLess(abs(z_end[0]), X_MAX - 0.4)
            self.assertLessEqual(abs(z_end[1]), Y_MAX)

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

    def test_coordinate_formula_is_bold_fixed_position_math(self):
        formula = make_coordinate_formula()
        self.assertEqual(formula.tex_string, r"z_1=x_1,\quad z_2=x_2+x_1^2")
        self.assertAlmostEqual(formula.font_size, scene_module.FORMULA_FONT_SIZE)
        self.assertFalse(formula.updaters)
        frame = config.frame_width, config.frame_height
        center, half = formula.get_center(), formula.width / 2
        self.assertGreaterEqual(center[0] - half, -frame[0] / 2)
        self.assertLessEqual(center[0] + half, frame[0] / 2)
        self.assertGreaterEqual(center[1], -frame[1] / 2)
        self.assertLessEqual(center[1], frame[1] / 2)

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


    def test_longer_exact_paths_remain_on_the_invariant_parabolas(self):
        data = build_trajectory_data()
        self.assertEqual(len(data), 3)
        self.assertLess(min(seed[0] for seed in SEEDS), 0.0)
        self.assertGreater(max(seed[0] for seed in SEEDS), 0.0)
        for item in data:
            self.assertGreater(np.ptp(item["closed_phys"][:, 0]), 1.0)
            # The physical parabola leaves the x-chart for large |x1|; the
            # displayed charts are the x-chart before the morph and the
            # horizontal z-chart (z1 = x1, z2 = c) afterwards.
            self.assertTrue(np.max(np.abs(item["closed_phys"][:, 0])) < X_MAX)
            z_states = np.array([phi(state) for state in item["closed_phys"]])
            self.assertTrue(np.all(np.abs(z_states[:, 0]) < X_MAX - 0.4))
            self.assertTrue(np.all(np.abs(z_states[:, 1]) <= Y_MAX))
            assert_allclose(item["closed_phys"][:, 1],
                            item["c"] - item["closed_phys"][:, 0] ** 2, atol=1e-12)

    def test_mapped_streamlines_follow_f_s_and_fill_trajectory_neighborhoods(self):
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=12.7, y_length=7.4, tips=False,
        )
        warp, clock = ValueTracker(0.), ValueTracker(0.7)
        field = mapped_streamline_group(
            axes, closed_rhs, pushforward_field, F_s, warp, clock,
            source_half=(abs(X_MIN), abs(GRID_Y_MIN)),
            cell=(2.15, 1.9), clip=(abs(X_MIN), abs(Y_MAX)),
            line_key=c_from_state, key_spacing=.22,
            excluded_keys=tuple(c for _, c in SEEDS), exclusion_radius=.08,
        )
        self.assertGreater(field.streamline_count, 3)
        field_keys = [c_from_state(line.seed[:2]) for line in field.source_lines]
        self.assertEqual(len({int(np.floor(key / .22)) for key in field_keys}), len(field_keys))
        self.assertGreater(len(field_keys), 2 * len(SEEDS))
        for key in field_keys:
            self.assertTrue(all(abs(key - c) > .08 for _, c in SEEDS))
        _, source, pieces = field.line_records[0]
        piece = pieces[0]
        assert_allclose(piece.get_start(), axes.c2p(*F_s(source.points[0], 0.)), atol=1e-6)
        assert_allclose(piece.get_end(), axes.c2p(*F_s(source.points[1], 0.)), atol=1e-6)
        before = piece.get_all_points().copy()
        warp.set_value(.5)
        field.update(0)
        assert_allclose(piece.get_start(), axes.c2p(*F_s(source.points[0], .5)), atol=1e-6)
        assert_allclose(piece.get_end(), axes.c2p(*F_s(source.points[1], .5)), atol=1e-6)
        self.assertGreater(np.linalg.norm(piece.get_all_points() - before), 1e-5)

        index = next(
            i for i, source_line in enumerate(field.source_lines)
            if np.linalg.norm(closed_rhs(source_line.seed[:2])) > .01
        )
        source_line = field.source_lines[index]
        mapped = np.asarray([F_s(point[:2], .5) for point in source_line.points])
        ds = np.linalg.norm(np.diff(mapped, axis=0), axis=1)
        speed = np.asarray([
            np.linalg.norm(pushforward_field(point[:2], .5, closed_rhs(point[:2])))
            for point in source_line.points
        ])
        expected_tau = np.sum(.5 * ds * (1. / speed[:-1] + 1. / speed[1:]))
        self.assertAlmostEqual(field.travel_times[index][-1], expected_tau, places=8)
    def test_local_family_layer_is_denser_near_paths_without_crossing(self):
        from stability_flow_field import polyline_distance
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=12.7, y_length=7.4, tips=False,
        )
        fields = make_mapped_fields(axes, ValueTracker(0.0), ValueTracker(0.7))
        background = fields.background_field
        local = fields.near_trajectory_field
        self.assertGreaterEqual(local.streamline_count, 12)
        paths = [item["closed_phys"] for item in build_trajectory_data()]
        prepared_paths = scene_module._PreparedClearancePaths(paths, axes)
        for layer in (background, local):
            for line in layer.source_lines:
                clearance = mapped_minimum_clearance(
                    np.asarray(line.points)[:, :2], paths, axes, prepared_paths,
                )
                self.assertGreaterEqual(clearance, DISPLAY_CLEARANCE_SCENE)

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
            local_coverage = covered_fraction(local.source_lines, 0.75, s)
            background_coverage = covered_fraction(
                background.source_lines, 0.75, s,
            )
            self.assertGreaterEqual(local_coverage, 0.65)
            self.assertGreater(local_coverage, background_coverage)
        for line in local.source_lines:
            key = c_from_state(line.seed[:2])
            gap = min(abs(key - c) for _, c in SEEDS)
            self.assertGreater(gap, 0.08)
            self.assertLessEqual(gap, 0.55)
            self.assertLess(
                mapped_minimum_clearance(
                    np.asarray(line.points)[:, :2], paths, axes, prepared_paths,
                ),
                1.5,
            )
    def test_trajectory_geometry_remains_bounded(self):
        for item in build_trajectory_data():
            for state, t in zip(item["closed_phys"], item["times"]):
                # Before the morph the whole homotopy may be applied to the
                # frozen state; afterwards the display is already the z-chart.
                warp_values = (np.linspace(0.0, 1.0, 21) if t <= T_MODEL_MORPH
                               else (1.0,))
                for s in warp_values:
                    mapped = F_s(state, s)
                    self.assertGreaterEqual(mapped[0], X_MIN)
                    self.assertLessEqual(mapped[0], X_MAX)
                    self.assertGreaterEqual(mapped[1], Y_MIN)
                    self.assertLessEqual(mapped[1], Y_MAX)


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
