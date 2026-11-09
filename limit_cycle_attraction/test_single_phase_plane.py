"""Scene-level contract for the one-phase-plane Slidev animation."""
import unittest
from unittest.mock import patch
import numpy as np

from manim import Axes, Dot, ManimColor, VMobject

from limit_cycle_attraction import LimitCycleAttraction
from limit_cycle_attraction.limit_cycle_attraction import (
    C_CYCLE, C_TRAJECTORY, INITIALS, LAUNCH_TIMES, field_streamlines,
    last_complete_cycle, field_segment_profile, field_segment_strokes,
)
import limit_cycle_attraction.limit_cycle_attraction as scene_module


class LimitCycleSceneContractTest(unittest.TestCase):
    def test_initial_state_set_and_launch_visibility_contract(self) -> None:
        expected = ((0.25, 0.0), (-1.0, -0.5), (3.0, 0.0), (-3.0, 0.0),
                    (0.0, 3.0), (0.0, -3.0), (-3.0, 3.0))
        self.assertEqual(INITIALS, expected)
        np.testing.assert_allclose(LAUNCH_TIMES, np.linspace(0.0, 14.0, 7))

        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()
        self.assertEqual(len(scene.state_markers), 7)
        for marker, launch_time in zip(scene.state_markers, LAUNCH_TIMES):
            scene.clock.set_value(launch_time - 0.01)
            marker.update(0)
            self.assertEqual(marker.get_fill_opacity(), 0.0)
        self.assertTrue(all(x < 0.0 and v > 0.0 for x, v in INITIALS[-1:]))
        self.assertLess(abs(INITIALS[-1][0]), 4.5)
        self.assertLess(abs(INITIALS[-1][1]), 3.5)

    def test_delayed_state_is_hidden_until_launch_then_moves(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()

        marker = scene.state_markers[-1]
        initial_position = marker.get_center().copy()
        latest_launch = LAUNCH_TIMES[-1]
        scene.clock.set_value(latest_launch - 0.01)
        marker.update(0)
        self.assertEqual(marker.get_fill_opacity(), 0.0)
        np.testing.assert_allclose(marker.get_center(), initial_position)

        scene.clock.set_value(latest_launch)
        marker.update(0)
        self.assertGreater(marker.get_fill_opacity(), 0.0)
        np.testing.assert_allclose(marker.get_center(), initial_position)

        scene.clock.set_value(latest_launch + 1.5)
        marker.update(0)
        self.assertGreater(marker.get_fill_opacity(), 0.0)
        self.assertGreater(np.linalg.norm(marker.get_center() - initial_position), 0.01)
    def test_each_marker_holds_for_one_second_after_its_staggered_launch(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()
        for marker, initial, launch_time in zip(scene.state_markers, INITIALS, LAUNCH_TIMES):
            initial_position = scene.axes.c2p(*initial)
            for scene_time in (launch_time, launch_time + 0.5,
                               launch_time + 0.99, launch_time + 1.0):
                scene.clock.set_value(scene_time)
                marker.update(0)
                self.assertGreater(marker.get_fill_opacity(), 0.0)
                np.testing.assert_allclose(marker.get_center(), initial_position, atol=1e-12)
            scene.clock.set_value(launch_time + 1.5)
            marker.update(0)
            self.assertGreater(np.linalg.norm(marker.get_center() - initial_position), 0.01)

    def test_background_density_switches_at_scene_time_30(self) -> None:
        self.assertEqual(scene_module.field_density_scale(29.99), 1.0)
        self.assertEqual(scene_module.field_density_scale(30.0), 4.0)

    def test_scene_reveals_fourfold_field_density_exactly_at_time_30(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()
        groups = [root for root in scene.mobjects
                  if isinstance(root, scene_module.VGroup)
                  and len(root) > 0
                  and root[0].get_stroke_color() == ManimColor(scene_module.C_FIELD)]
        low_count = len(field_streamlines())
        high_count = low_count + len(field_streamlines(dense=True))
        self.assertEqual(low_count, 24)
        self.assertEqual(high_count, 96)
        self.assertGreater(high_count, 48)

        scene.clock.set_value(29.999)
        for group in groups:
            group.update(0)
        visible_before = sum(any(piece.get_stroke_opacity() > 0 for piece in group)
                             for group in groups)
        self.assertEqual(visible_before, low_count)

        scene.clock.set_value(30.0)
        for group in groups:
            group.update(0)
        visible_at_switch = sum(any(piece.get_stroke_opacity() > 0 for piece in group)
                                for group in groups)
        self.assertEqual(visible_at_switch, high_count)
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()
        groups = [root for root in scene.mobjects
                  if isinstance(root, scene_module.VGroup)
                  and len(root) > 0
                  and root[0].get_stroke_color() == ManimColor(scene_module.C_FIELD)]
        low_count = len(field_streamlines())
        high_count = low_count + len(field_streamlines(dense=True))
        self.assertEqual(high_count, 4 * low_count)

        scene.clock.set_value(29.999)
        for group in groups:
            group.update(0)
        visible_before = sum(any(piece.get_stroke_opacity() > 0 for piece in group)
                             for group in groups)
        self.assertEqual(visible_before, low_count)

        scene.clock.set_value(30.0)
        for group in groups:
            group.update(0)
        visible_at_switch = sum(any(piece.get_stroke_opacity() > 0 for piece in group)
                                for group in groups)
        self.assertEqual(visible_at_switch, high_count)

    def test_launched_history_remains_unfilled_with_visible_stroke(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()

        history = next(member for member in scene.mobjects
                       if isinstance(member, VMobject)
                       and member.get_stroke_color() == ManimColor(C_TRAJECTORY))
        scene.clock.set_value(2.1)
        history.update(0)
        self.assertEqual(history.get_fill_opacity(), 0.0)
        self.assertGreater(history.get_stroke_opacity(), 0.0)

    def test_gold_cycle_uses_reference_initial_state(self) -> None:
        integrated_paths = []
        integrate = scene_module.integrate_vdp

        def record_path(initial):
            path = integrate(initial)
            integrated_paths.append((initial, path))
            return path

        with patch.object(scene_module, "integrate_vdp", side_effect=record_path):
            scene = LimitCycleAttraction()
            scene.play = lambda *args, **kwargs: None
            scene.wait = lambda *args, **kwargs: None
            scene.construct()

        family = [member for mobject in scene.mobjects for member in mobject.get_family()]
        gold_cycle = next(member for member in family
                          if isinstance(member, VMobject)
                          and member.get_stroke_color() == ManimColor(C_CYCLE))
        axes = next(member for member in family if isinstance(member, Axes))
        reference_path = next(path for initial, path in integrated_paths
                              if initial == (3.0, 0.0))
        reference = last_complete_cycle(reference_path)
        expected = VMobject().set_points_as_corners(
            [axes.c2p(x, v) for x, v in reference]
        )
        expected.close_path()

        np.testing.assert_allclose(gold_cycle.points, expected.points)
    def test_scene_contains_exactly_one_phase_plane(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None

        scene.construct()

        family = {id(member): member for mobject in scene.mobjects
                  for member in mobject.get_family()}
        axes_count = sum(isinstance(member, Axes) for member in family.values())
        self.assertEqual(axes_count, 1, "the scene must contain exactly one phase plane")
        dots = sum(isinstance(member, Dot) for member in family.values())
        self.assertEqual(dots, 7, "the scene must contain seven live representative states")
        arrows = sum(member.__class__.__name__ == "Arrow" for member in family.values())
        self.assertEqual(arrows, 0, "state dots and trajectories must not carry arrows")
        axes = next(member for member in family.values() if isinstance(member, Axes))
        self.assertIsNotNone(axes.x_axis.tip)
        self.assertIsNotNone(axes.y_axis.tip)
        self.assertEqual((LAUNCH_TIMES[0], LAUNCH_TIMES[-1]), (0.0, 14.0))
        traces = field_streamlines()
        self.assertEqual(len(traces), 24, "the background must use 24 sparse, balanced streamlines")
        seeds = [points[np.argmin(np.abs(times))] for points, times in traces]
        self.assertTrue(all(np.linalg.norm(seed) > 0.0 for seed in seeds))
        for seed in seeds:
            self.assertTrue(any(np.allclose(other, -seed) for other in seeds),
                            f"seed {seed} is missing its inversion-symmetric partner")
        for points, _ in traces:
            self.assertGreater(np.linalg.norm(np.diff(points, axis=0), axis=1).sum(),
                               1e-6, "every streamline must have nonzero geometric length")
    def test_precomputed_field_profile_tracks_clock_without_changing_geometry(self) -> None:
        times = np.linspace(-2.0, 5.0, 117)
        profile = field_segment_profile(times)
        widths_start, opacity_start = field_segment_strokes(profile, 0.0, 0.37)
        widths_later, opacity_later = field_segment_strokes(profile, 0.23, 0.37)

        np.testing.assert_array_equal(profile[0], 0.5 * (times[:-1] + times[1:]))
        self.assertTrue(np.any(widths_start != widths_later))
        self.assertTrue(np.any(opacity_start != opacity_later))
        self.assertTrue(np.all((opacity_start >= 0.0) & (opacity_start <= 0.390001)))
        self.assertTrue(np.all((opacity_later >= 0.0) & (opacity_later <= 0.390001)))
        np.testing.assert_array_equal(profile[0], 0.5 * (times[:-1] + times[1:]))

    def test_streamline_geometry_is_fixed_and_segment_strokes_follow_smooth_crest(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()

        family = [member for root in scene.mobjects for member in root.get_family()]
        field_mobjects = [member for member in family if isinstance(member, VMobject)
                          and member.get_stroke_color() == ManimColor(scene_module.C_FIELD)]
        expected_lines = field_streamlines() + field_streamlines(dense=True)
        self.assertEqual(len(field_mobjects), sum(len(points) - 1 for points, _ in expected_lines))
        fixed_geometry = [member.points.copy() for member in field_mobjects]
        initial_strokes = [(member.get_stroke_width(), member.get_stroke_opacity())
                           for member in field_mobjects]

        field_groups = [root for root in scene.mobjects
                        if isinstance(root, scene_module.VGroup)
                        and len(root) > 0
                        and root[0].get_stroke_color() == ManimColor(scene_module.C_FIELD)]
        scene.clock.set_value(0.0)
        for group in field_groups:
            group.update(0)
        zero_strokes = [(member.get_stroke_width(), member.get_stroke_opacity())
                        for member in field_mobjects]
        scene.clock.set_value(0.01)
        for group in field_groups:
            group.update(0)
        next_strokes = [(member.get_stroke_width(), member.get_stroke_opacity())
                        for member in field_mobjects]
        scene.clock.set_value(100.0)
        for group in field_groups:
            group.update(0)
        end_strokes = [(member.get_stroke_width(), member.get_stroke_opacity())
                       for member in field_mobjects]

        self.assertTrue(any(width > 1.4 for width, _ in zero_strokes))
        self.assertTrue(any(abs(a[1] - b[1]) > 1e-6 or abs(a[0] - b[0]) > 1e-6
                            for a, b in zip(zero_strokes, next_strokes)))
        self.assertLess(max(abs(a[1] - b[1]) for a, b in zip(zero_strokes, next_strokes)),
                        0.01)
        self.assertTrue(all(np.array_equal(member.points, original)
                            for member, original in zip(field_mobjects, fixed_geometry)))
        self.assertTrue(all(0.0 <= opacity <= 0.390001
                            for _, opacity in end_strokes))
    def test_streamline_updates_profile_once_per_line_with_fixed_geometry(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()

        field_groups = [root for root in scene.mobjects
                        if isinstance(root, scene_module.VGroup)
                        and len(root) > 0
                        and root[0].get_stroke_color() == ManimColor(scene_module.C_FIELD)]
        self.assertEqual(len(field_groups), len(field_streamlines()) + len(field_streamlines(dense=True)))
        line = field_groups[0]
        geometry = [piece.points.copy() for piece in line]
        before = [(piece.get_stroke_width(), piece.get_stroke_opacity()) for piece in line]

        with patch.object(scene_module, "field_segment_strokes",
                          wraps=scene_module.field_segment_strokes) as calculate:
            scene.clock.set_value(0.01)
            line.update(0)

        after = [(piece.get_stroke_width(), piece.get_stroke_opacity()) for piece in line]
        self.assertEqual(calculate.call_count, 1)
        self.assertTrue(any(a != b for a, b in zip(before, after)))
        self.assertTrue(all(np.array_equal(piece.points, original)
                            for piece, original in zip(line, geometry)))


    def test_streamline_segment_ends_fade_to_zero(self) -> None:
        scene = LimitCycleAttraction()
        scene.play = lambda *args, **kwargs: None
        scene.wait = lambda *args, **kwargs: None
        scene.construct()
        family = [member for root in scene.mobjects for member in root.get_family()]
        field_mobjects = [member for member in family if isinstance(member, VMobject)
                          and member.get_stroke_color() == ManimColor(scene_module.C_FIELD)]
        traces = field_streamlines()
        first_line_count = len(traces[0][0]) - 1
        first_line = field_mobjects[:first_line_count]
        self.assertEqual(first_line[0].get_stroke_opacity(), 0.0)
        self.assertEqual(first_line[-1].get_stroke_opacity(), 0.0)


    def test_streamline_keeps_backward_event_endpoint_before_first_sample(self) -> None:
        seed = np.array((-3.6, -2.4))
        seed_trace = None
        for points, times in field_streamlines():
            zero_indices = np.flatnonzero(np.isclose(times, 0.0, atol=1e-12))
            if zero_indices.size and np.allclose(points[zero_indices[0]], seed):
                seed_trace = (points, times)
                break

        self.assertIsNotNone(seed_trace, "streamline must retain its seed at model time zero")
        points, times = seed_trace
        self.assertLess(times[0], 0.0, "backward streamline must retain the clipping endpoint")
        boundary_gap = min(3.95 - abs(points[0, 0]), 3.20 - abs(points[0, 1]))
        self.assertAlmostEqual(boundary_gap, 0.0, delta=1e-5)


if __name__ == "__main__":
    unittest.main()
