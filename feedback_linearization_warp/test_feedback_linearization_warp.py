"""Independent math and production-mobject behavior tests for the coordinate-warp scene."""
import inspect
import unittest
import numpy as np
from numpy.testing import assert_allclose
from manim import (Axes, DashedVMobject, ManimColor, ValueTracker, VMobject,
                   config)
import feedback_linearization_warp as scene_module
from feedback_linearization_warp import (
    open_rhs, closed_rhs, alpha, phi, phi_inv, F_s, DF_s,
    pushforward_field, closed_state, c_from_state, SEEDS,
    build_trajectory_data, make_closed_trajectory_curve, make_closed_dot,
    make_z_axis_labels, make_z_axes, make_legend_rows, _stage_opacity,
    _z_axes_reveal, make_formula_panel,
    FORMULA_X_SYSTEM, FORMULA_Z_SYSTEM, FORMULA_HOMOTOPY, FORMULA_FONT_SIZE,
    Z_AXES_COLOR, AXES_COLOR, MODEL_RATE,
    GRID_SOURCES, make_warped_strokes, make_axis_decorations,
    visible_x_axis_endpoint, GRID_COLOR, X_MIN, X_MAX, Y_MIN, Y_MAX,
    GRID_Y_MIN, T_MODEL_OPENING, T_MODEL_MORPH, T_MODEL_END, T_OPENING, T_MORPH,
    T_PRE_MORPH_HOLD, T_Z, T_TOTAL, T_AXES_SHOW,
)


class TestSourceContract(unittest.TestCase):
    def test_no_streamline_layer_remains(self):
        """The background field is gone; the scene draws grid, axes, paths."""
        for name in ("make_mapped_fields", "mapped_minimum_clearance",
                     "_PreparedClearancePaths", "mapped_streamline_group",
                     "DISPLAY_CLEARANCE_SCENE"):
            self.assertFalse(hasattr(scene_module, name), msg=name)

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


    def test_the_model_rate_is_the_same_before_and_after_the_homotopy(self):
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
        # Exactly one z-phase play, sized by T_Z; the label switch is gone
        # because the labels never change identity.
        z_plays = plays[morph_index + 1:]
        self.assertEqual(len(z_plays), 1)
        self.assertAlmostEqual(z_plays[0]["runtime"], T_Z, places=9)
        start, end = clock_span(z_plays[0])
        self.assertAlmostEqual(start, T_MODEL_MORPH, places=9)
        self.assertAlmostEqual(end, T_MODEL_END, places=9)
        # the same model rate before and after the homotopy, so the dots
        # never appear to change speed because the coordinates did
        self.assertAlmostEqual((end - start) / z_plays[0]["runtime"],
                               MODEL_RATE, places=9)
        opening_play = next(play for play in plays
                            if play["runtime"] == T_OPENING)
        opening_start, opening_end = clock_span(opening_play)
        self.assertAlmostEqual((opening_end - opening_start) / T_OPENING,
                               MODEL_RATE, places=9)
        self.assertGreater(opening_end, T_MODEL_END * 0.5)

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
        self.assertAlmostEqual(T_TOTAL, 38.75, places=9)
        # One model rate for the whole film: the same 0.2 model units per
        # video second before and after the coordinate homotopy.
        self.assertAlmostEqual((T_MODEL_END - T_MODEL_MORPH) / T_Z,
                               MODEL_RATE, places=9)
        self.assertAlmostEqual((T_MODEL_MORPH - T_MODEL_OPENING) / T_OPENING,
                               MODEL_RATE, places=9)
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
        # The black labels are the *mapped original* axes at every warp; they
        # are never transformed into z labels.
        self.assertEqual(x_label.text, "x₁")
        self.assertEqual(y_label.text, "x₂")
        for s in (0.0, 0.35, 0.75, 1.0):
            warp.set_value(s)
            x_label.update(0)
            # the label rides the right-hand normal of the bent axis at its
            # tip, so it keeps the same clearance from the sloped line
            endpoint = F_s((visible_x_axis_endpoint(s), 0), s)
            tangent = DF_s(np.array([visible_x_axis_endpoint(s), 0.0]), s) \
                @ np.array([1.0, 0.0])
            normal = np.array([tangent[1], -tangent[0]])
            normal = normal / np.linalg.norm(normal)
            wanted = axes.c2p(*(endpoint + scene_module.X_LABEL_NORMAL_OFFSET * normal))
            assert_allclose(x_label.get_center(), wanted, atol=1e-6)
        # The blue labels ride the *true* straight z axes and never move.
        z1, z2 = make_z_axis_labels(axes)
        self.assertEqual(z1.tex_string, "z_1")
        self.assertEqual(z2.tex_string, "z_2")
        z1_data = axes.p2c(z1.get_center())
        z2_data = axes.p2c(z2.get_center())
        self.assertLess(abs(z1_data[1]), 0.4)          # beside z2 = 0
        self.assertLess(abs(z2_data[0]), 0.5)          # beside z1 = 0
        self.assertEqual(z1.get_color(), ManimColor(Z_AXES_COLOR))
        # and neither label ever covers a trajectory point
        for label in (z1, z2):
            box = label.get_all_points()
            data = np.array([axes.p2c(np.array([*p[:2], 0.0]))[:2] for p in box])
            left, right = data[:, 0].min(), data[:, 0].max()
            bottom, top = data[:, 1].min(), data[:, 1].max()
            for item in build_trajectory_data():
                for t in np.linspace(T_MODEL_OPENING, T_MODEL_END, 121):
                    state = closed_state(t, item["x0"], item["c"])
                    for s in np.linspace(0.0, 1.0, 41):
                        point = F_s(state, s)
                        inside = (left <= point[0] <= right
                                  and bottom <= point[1] <= top)
                        self.assertFalse(inside,
                                         msg=f"a z label covers the motion at s={s}")

    def test_formula_panel_stages_are_the_endpoints_and_the_homotopy(self):
        clock = ValueTracker(T_MODEL_OPENING)
        warp = ValueTracker(0.0)
        panel = make_formula_panel(clock, warp)
        self.assertEqual(panel.x_system.tex_string, FORMULA_X_SYSTEM)
        self.assertEqual(panel.z_system.tex_string, FORMULA_Z_SYSTEM)
        self.assertEqual(panel.q_system.tex_string, FORMULA_HOMOTOPY)
        # the endpoint systems are exactly the ATT's equations
        self.assertIn(r"\dot x_1=x_2+x_1^2", FORMULA_X_SYSTEM)
        self.assertIn(r"\dot x_2=-2x_1\,(x_2+x_1^2)", FORMULA_X_SYSTEM)
        self.assertIn(r"\dot z_1=z_2", FORMULA_Z_SYSTEM)
        self.assertIn(r"\dot z_2=v=0", FORMULA_Z_SYSTEM)
        self.assertNotIn("u=0", FORMULA_Z_SYSTEM)
        self.assertIn(r"q_1=x_1", FORMULA_HOMOTOPY)
        self.assertIn(r"q_2=x_2+s\,x_1^2", FORMULA_HOMOTOPY)
        # the stages are exclusive: x only at s=0, z only at s=1, q strictly
        # between -- including arbitrarily close to the endpoints
        for s, shown in ((0.0, (1.0, 0.0, 0.0)),
                         (0.001, (0.0, 1.0, 0.0)),
                         (0.5, (0.0, 1.0, 0.0)),
                         (0.999, (0.0, 1.0, 0.0)),
                         (1.0, (0.0, 0.0, 1.0))):
            warp.set_value(s)
            panel.update(0)
            actual = (float(panel.x_system.get_stroke_opacity()),
                      float(panel.q_system.get_stroke_opacity()),
                      float(panel.z_system.get_stroke_opacity()))
            with self.subTest(s=s):
                assert_allclose(actual, shown, atol=1e-9)
        for s in (0.001, 0.2, 0.5, 0.8, 0.999):
            self.assertAlmostEqual(_stage_opacity(s, "x"), 0.0)
            self.assertAlmostEqual(_stage_opacity(s, "z"), 0.0)
            self.assertAlmostEqual(_stage_opacity(s, "q"), 1.0)

    def test_panel_readout_shows_frozen_model_time_and_live_s(self):
        clock = ValueTracker(T_MODEL_OPENING)
        warp = ValueTracker(0.0)
        panel = make_formula_panel(clock, warp)
        self.assertAlmostEqual(panel.t_value.get_value(), T_MODEL_OPENING)
        self.assertAlmostEqual(panel.s_value.get_value(), 0.0)
        clock.set_value(T_MODEL_MORPH)
        warp.set_value(0.37)
        panel.update(0)
        self.assertAlmostEqual(panel.t_value.get_value(), T_MODEL_MORPH)
        self.assertAlmostEqual(panel.s_value.get_value(), 0.37)
        # the frozen-time marker is shown exactly while 0 < s < 1, next to
        # the live (held) t readout
        self.assertAlmostEqual(float(panel.t_const.get_stroke_opacity()), 1.0)
        # after every update the digit family is still above the card
        self.assertGreaterEqual(float(panel.t_value.get_z_index()),
                                scene_module.FORMULA_Z_INDEX - 1)
        self.assertGreaterEqual(float(panel.s_value.get_z_index()),
                                scene_module.FORMULA_Z_INDEX - 1)
        for leaf in panel.t_value.family_members_with_points():
            self.assertGreaterEqual(float(leaf.get_z_index()),
                                    scene_module.FORMULA_Z_INDEX - 1)
        # during the homotopy the clock does not move: only s does
        warp.set_value(0.82)
        panel.update(0)
        self.assertAlmostEqual(panel.t_value.get_value(), T_MODEL_MORPH)
        self.assertAlmostEqual(panel.s_value.get_value(), 0.82)
        self.assertAlmostEqual(float(panel.t_const.get_stroke_opacity()), 1.0)
        # at the endpoints the marker is hidden again
        for s in (0.0, 1.0):
            warp.set_value(s)
            panel.update(0)
            self.assertAlmostEqual(float(panel.t_const.get_stroke_opacity()), 0.0)

    def test_panel_card_stays_inside_the_frame_and_clears_the_motion(self):
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=12.7, y_length=7.4, tips=False)
        panel = make_formula_panel(ValueTracker(T_MODEL_OPENING),
                                   ValueTracker(0.0))
        points = panel.card.get_all_points()
        left, right = points[:, 0].min(), points[:, 0].max()
        bottom, top = points[:, 1].min(), points[:, 1].max()
        self.assertGreaterEqual(left, -config.frame_width / 2)
        self.assertLessEqual(right, config.frame_width / 2)
        self.assertGreaterEqual(bottom, -config.frame_height / 2)
        self.assertLessEqual(top, config.frame_height / 2)
        # the card never covers a trajectory point
        for md in build_trajectory_data():
            for t in np.linspace(T_MODEL_OPENING, T_MODEL_END, 81):
                state = closed_state(t, md["x0"], md["c"])
                for s in np.linspace(0.0, 1.0, 11):
                    point = axes.c2p(*F_s(state, s))[:2]
                    inside = (left <= point[0] <= right
                              and bottom <= point[1] <= top)
                    self.assertFalse(inside, msg=f"card covers the motion at s={s}")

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
                         ManimColor(GRID_COLOR))
        self.assertIn(r"F_s(\text{source grid})", grid_row[1].tex_string)
        for mob in (x_row[1], z_row[1], grid_row[1]):
            self.assertAlmostEqual(mob.font_size, scene_module.LEGEND_FONT_SIZE)
        self.assertEqual(scene_module.AXES_COLOR, "#333333")

    def test_z_axes_are_the_true_straight_chart_axes(self):
        axes = Axes(x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
                    x_length=12.7, y_length=7.4, tips=False)
        warp = ValueTracker(1.0)
        group = make_z_axes(axes, warp)
        z1, z2 = group[0], group[1]
        self.assertIsInstance(z1, DashedVMobject)
        z1_data = np.array([axes.p2c(np.array([*p[:2], 0.0]))[:2]
                            for p in z1.get_all_points()])
        z2_data = np.array([axes.p2c(np.array([*p[:2], 0.0]))[:2]
                            for p in z2.get_all_points()])
        # z1 is the horizontal line z2 = 0, not the parabola image of x1
        assert_allclose(z1_data[:, 1], 0.0, atol=1e-9)
        self.assertAlmostEqual(float(z1_data[:, 0].min()), X_MIN, places=6)
        self.assertAlmostEqual(float(z1_data[:, 0].max()), X_MAX, places=6)
        # z2 is the vertical line z1 = 0
        assert_allclose(z2_data[:, 0], 0.0, atol=1e-9)
        self.assertAlmostEqual(float(z2_data[:, 1].min()), Y_MIN, places=6)
        self.assertAlmostEqual(float(z2_data[:, 1].max()), Y_MAX, places=6)
        # the mapped original x1 image is a parabola and differs from z1
        x_axis, y_axis = scene_module.make_warped_axes(axes, warp)
        x_axis.update(0)
        x_data = np.array([axes.p2c(np.array([*p[:2], 0.0]))[:2]
                           for p in x_axis.get_all_points()])
        self.assertGreater(float(np.max(np.abs(x_data[:, 1]))), 0.5)
        # the mapped x2 image coincides with z2
        y_axis.update(0)
        y_data = np.array([axes.p2c(np.array([*p[:2], 0.0]))[:2]
                           for p in y_axis.get_all_points()])
        assert_allclose(y_data[:, 0], 0.0, atol=1e-9)
        # the reveal: hidden at s=0, fully shown at s=1, monotone between
        self.assertAlmostEqual(_z_axes_reveal(0.0), 0.0)
        self.assertAlmostEqual(_z_axes_reveal(1.0), 1.0)
        # the z frame belongs to the z chart only: hidden at every interior
        # parameter, however close to s = 1, shown only at s = 1
        for s in (0.0, 0.5, 0.9, 0.999):
            self.assertAlmostEqual(_z_axes_reveal(s), 0.0)
        self.assertAlmostEqual(_z_axes_reveal(1.0), 1.0)
        for s, opacity in ((0.0, 0.0), (0.5, 0.0), (0.999, 0.0), (1.0, 1.0)):
            warp.set_value(s)
            group.update(0)
            self.assertAlmostEqual(float(z1.get_stroke_opacity()), opacity,
                                   places=6)

    def test_opening_travel_and_model_rate_regressions(self):
        self.assertGreater(T_MODEL_MORPH, 2.10)
        model_rate = (T_MODEL_MORPH - T_MODEL_OPENING) / T_OPENING
        self.assertAlmostEqual(model_rate, MODEL_RATE, places=9)
        # the opening is sized by the model interval it shows, not capped
        # at a fixed wall time
        self.assertAlmostEqual(T_OPENING, 11.5, places=9)
        self.assertGreater(T_AXES_SHOW, 0.0)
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
