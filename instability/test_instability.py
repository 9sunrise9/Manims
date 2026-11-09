"""Core mathematical, clock, and scene-lifecycle contracts for M09."""

from __future__ import annotations

import importlib.util
import math
import sys
import unittest
from pathlib import Path

import numpy as np

from manim.mobject.geometry.tips import ArrowTip

_MODULE_PATH = Path(__file__).with_name("instability.py")
_SPEC = importlib.util.spec_from_file_location("instability_scene_module", _MODULE_PATH)
scene = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = scene
_SPEC.loader.exec_module(scene)


class ModelContractTest(unittest.TestCase):
    def test_exact_flow_satisfies_the_ode_and_norm_growth_law(self):
        step = 1e-6
        for initial in (np.array([0.2, 0.0]), np.array([0.0, -0.13])):
            for tau in (0.25, 1.7, 7.5):
                point = scene.flow(tau, initial)
                derivative = (scene.flow(tau + step, initial) - scene.flow(tau - step, initial)) / (2 * step)
                np.testing.assert_allclose(derivative, scene.rhs(point), atol=2e-8)
                self.assertAlmostEqual(
                    float(np.linalg.norm(point)),
                    float(np.linalg.norm(initial)) * math.exp(0.2 * tau),
                    places=12,
                )

    def test_flow_has_semigroup_identity_and_zero_is_equilibrium(self):
        initial = np.array([0.17, -0.08])
        np.testing.assert_allclose(
            scene.flow(2.4, scene.flow(1.3, initial)), scene.flow(3.7, initial), atol=1e-14
        )
        np.testing.assert_array_equal(scene.flow(9.0, np.zeros(2)), np.zeros(2))
        np.testing.assert_array_equal(scene.rhs(np.zeros(2)), np.zeros(2))

    def test_arbitrarily_small_nonzero_initial_radius_has_a_finite_exit(self):
        for delta in (1e-1, 1e-6, 1e-80):
            radius = min(delta / 2.0, 0.4)
            touch = scene.touch_time(radius)
            self.assertGreater(radius, 0.0)
            self.assertLess(radius, delta)
            self.assertAlmostEqual(scene.radius_at(touch, radius), 0.8, places=12)
            self.assertLess(scene.radius_at(touch - 1e-7, radius), 0.8)
            self.assertGreater(scene.radius_at(touch + 1e-7, radius), 0.8)

    def test_three_sample_radii_exit_later_and_end_outside_without_stopping_at_touch(self):
        expected_norms = (0.8963378, 0.9025015, 0.9087073)
        touches = tuple(scene.touch_time(experiment.radius) for experiment in scene.EXPERIMENTS)
        self.assertLess(touches[0], touches[1])
        self.assertLess(touches[1], touches[2])
        for experiment, expected in zip(scene.EXPERIMENTS, expected_norms):
            self.assertGreater(experiment.tau_end, scene.touch_time(experiment.radius))
            self.assertAlmostEqual(
                scene.radius_at(experiment.tau_end, experiment.radius), expected, delta=1e-6
            )

    def test_mapping_is_isotropic_and_full_histories_keep_marker_margin(self):
        origin = scene.to_scene(np.zeros(2))
        for vector in (np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.array([1.0, 1.0])):
            mapped = scene.to_scene(vector) - origin
            self.assertAlmostEqual(
                float(np.linalg.norm(mapped)), scene.SCALE * float(np.linalg.norm(vector)), places=12
            )
        half_width = scene.config.frame_width / 2
        half_height = scene.config.frame_height / 2
        for experiment in scene.EXPERIMENTS:
            _, states = scene.sampled_history(experiment.radius, experiment.tau_end)
            points = scene.to_scene(states)
            self.assertTrue(np.all(np.abs(points[:, 0]) + scene.DOT_RADIUS < half_width))
            self.assertTrue(np.all(np.abs(points[:, 1]) + scene.DOT_RADIUS < half_height))
            self.assertGreater(
                float(np.linalg.norm(states[-1])), scene.EPSILON + 2 * scene.DOT_RADIUS / scene.SCALE
            )

    def test_histories_are_sampled_past_the_crossing_and_never_include_future_samples(self):
        for experiment in scene.EXPERIMENTS:
            taus, states = scene.sampled_history(experiment.radius, experiment.tau_end)
            self.assertEqual(taus[0], 0.0)
            self.assertAlmostEqual(taus[-1], experiment.tau_end, places=12)
            np.testing.assert_allclose(states[0], [experiment.radius, 0.0], atol=0)
            self.assertGreater(float(np.linalg.norm(states[-1])), scene.EPSILON)

    def test_grid_is_model_unit_spaced_and_covers_the_whole_frame(self):
        grid = scene.grid_lines()
        half_width = scene.config.frame_width / 2
        half_height = scene.config.frame_height / 2
        step = scene.SCALE * scene.GRID_STEP
        horizontals = [line for line in grid.submobjects
                       if np.isclose(line.get_start()[1], line.get_end()[1])]
        verticals = [line for line in grid.submobjects
                     if np.isclose(line.get_start()[0], line.get_end()[0])]
        self.assertEqual(len(verticals) + len(horizontals), len(grid.submobjects))
        columns = sorted(float(line.get_start()[0]) for line in verticals)
        rows = sorted(float(line.get_start()[1]) for line in horizontals)
        for positions, half in ((columns, half_width), (rows, half_height)):
            np.testing.assert_allclose(np.diff(positions), step, atol=1e-9)
            self.assertLess(abs(positions[0]), half)
            self.assertLess(abs(positions[-1]), half)
            self.assertGreaterEqual(positions[-1] - positions[0], 2 * half - 2 * step - 1e-9)
        for line in verticals:
            np.testing.assert_allclose(
                [line.get_start()[1], line.get_end()[1]], [-half_height, half_height], atol=1e-9
            )
        for line in horizontals:
            np.testing.assert_allclose(
                [line.get_start()[0], line.get_end()[0]], [-half_width, half_width], atol=1e-9
            )

    def test_axes_carry_native_tips_at_the_positive_ends_inside_the_frame(self):
        horizontal, vertical = scene.build_axes()
        half_width = scene.config.frame_width / 2
        half_height = scene.config.frame_height / 2
        for axis, expected_tip in (
            (horizontal, [scene.AXIS_HALF_X, 0.0, 0.0]),
            (vertical, [0.0, scene.AXIS_HALF_Y, 0.0]),
        ):
            tips = [child for child in axis.submobjects if isinstance(child, ArrowTip)]
            self.assertEqual(len(tips), 1)
            np.testing.assert_allclose(tips[0].tip_point, expected_tip, atol=1e-9)
            points = axis.get_all_points()
            self.assertGreaterEqual(float(points[:, 0].min()), -half_width)
            self.assertLessEqual(float(points[:, 0].max()), half_width - 0.2)
            self.assertGreaterEqual(float(points[:, 1].min()), -half_height)
            self.assertLessEqual(float(points[:, 1].max()), half_height - 0.2)


class TimelineTest(unittest.TestCase):
    def test_one_linear_model_rate_maps_each_replay_and_white_reset(self):
        self.assertEqual(
            scene.MOTION_INTERVALS,
            ((1.00, 4.75, 7.5), (5.05, 10.55, 11.0), (10.85, 18.10, 14.5)),
        )
        for start, end, tau_end in scene.MOTION_INTERVALS:
            self.assertAlmostEqual(tau_end, scene.TAU_PER_SECOND * (end - start), places=9)
            self.assertGreater(start, 0.0)
        self.assertEqual(
            scene.white_intervals(),
            ((4.75, 5.05), (10.55, 10.85)),
        )
        self.assertEqual(scene.FILM_END, 20.10)

    def test_construct_reuses_one_tracker_clears_between_replays_and_ends_on_frozen_state(self):
        class Probe(scene.Instability):
            def __init__(self) -> None:
                super().__init__()
                self.events: list[tuple] = []

            def play(self, *args, **kwargs):
                animation = args[0]
                target = next(record.args[0] for record in animation.methods
                              if record.method.__name__ == "set_value")
                self.events.append(("motion", kwargs["run_time"], self.model_time.get_value(), target))
                self.model_time.set_value(target)
                return self

            def add(self, *mobjects):
                for mobject in mobjects:
                    if isinstance(mobject, scene.Rectangle):
                        self.events.append(("cover", self.model_time.get_value()))
                    elif isinstance(mobject, scene.VGroup) and any(
                            isinstance(child, scene.Dot) for child in mobject.submobjects):
                        self.events.append(("replay", self.model_time.get_value()))
                return super().add(*mobjects)

            def wait(self, duration=1.0, *args, **kwargs):
                self.events.append(("wait", duration, self.model_time.get_value()))
                return self

        probe = Probe()
        probe.construct()
        self.assertEqual(sum(isinstance(mob, scene.ValueTracker) for mob in probe.mobjects), 1)
        self.assertEqual(
            [event[0] for event in probe.events],
            ["replay", "wait", "motion", "cover", "wait", "replay", "motion",
             "cover", "wait", "replay", "motion", "wait"],
        )
        motions = [event[1:] for event in probe.events if event[0] == "motion"]
        np.testing.assert_allclose([motion[0] for motion in motions], (3.75, 5.5, 7.25), atol=1e-12)
        np.testing.assert_allclose([motion[1] for motion in motions], (0.0, 0.0, 0.0), atol=0)
        np.testing.assert_allclose([motion[2] for motion in motions], (7.5, 11.0, 14.5), atol=0)
        waits = [event[1] for event in probe.events if event[0] == "wait"]
        np.testing.assert_allclose(waits, (1.0, 0.30, 0.30, 2.0), atol=1e-9)
        self.assertEqual(sum(event[0] == "cover" for event in probe.events), 2)
        self.assertFalse(any(isinstance(mob, scene.Rectangle) for mob in probe.mobjects))
        self.assertTrue(any(
            isinstance(mob, scene.VGroup) and any(isinstance(child, scene.Dot) for child in mob.submobjects)
            for mob in probe.mobjects
        ))
        self.assertEqual(probe.events[-1], ("wait", 2.0, 14.5))
        self.assertAlmostEqual(probe.model_time.get_value(), 14.5, places=12)


if __name__ == "__main__":
    unittest.main()
