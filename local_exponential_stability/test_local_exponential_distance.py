"""Model and drawn-geometry contracts for the synchronized distance film."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np
from manim import ValueTracker, linear
from scipy.integrate import solve_ivp

_SOURCE = Path(__file__).with_name("local_exponential_stability.py")
_SPEC = importlib.util.spec_from_file_location("local_es_distance_model", _SOURCE)
model = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = model
_SPEC.loader.exec_module(model)

_DISTANCE_SOURCE = Path(__file__).with_name("local_exponential_distance.py")
_DISTANCE_SPEC = importlib.util.spec_from_file_location("local_es_distance_scene", _DISTANCE_SOURCE)
distance = importlib.util.module_from_spec(_DISTANCE_SPEC)
sys.modules[_DISTANCE_SPEC.name] = distance
_DISTANCE_SPEC.loader.exec_module(distance)


class DistanceContractTest(unittest.TestCase):
    def test_both_scenes_share_the_same_time_partition(self):
        self.assertEqual(
            (distance.T_STATIC, distance.T_MOTION, distance.T_HOLD, distance.TAU_END),
            (model.T_STATIC, model.T_MOTION, model.T_HOLD, model.TAU_END),
        )
        for video_second in (0.0, model.T_STATIC, 2.7, 4.2,
                             model.T_STATIC + model.T_MOTION, model.FILM_END):
            self.assertAlmostEqual(model.tau_of_s(video_second),
                                   model.tau_of_s(video_second), places=14)
            self.assertAlmostEqual(distance.TAU_END, model.TAU_END, places=14)
            self.assertAlmostEqual(distance.T_STATIC, model.T_STATIC, places=14)
    def test_actual_norm_matches_independent_solver_and_fixed_reference(self):
        t0, r0, theta0 = model.TRIALS[-1]
        solution = solve_ivp(
            lambda _t, z: model.rhs(z, t0, _t), (0.0, model.TAU_END),
            model.state_at(t0, r0, theta0, 0.0), method="DOP853",
            t_eval=np.linspace(0.0, model.TAU_END, 12), rtol=1e-12, atol=1e-14,
        )
        self.assertTrue(solution.success, solution.message)
        for tau, state in zip(solution.t, solution.y.T):
            radius = float(np.linalg.norm(state))
            self.assertAlmostEqual(distance.actual_radius(float(tau)), radius, places=10)
            self.assertAlmostEqual(distance.baseline_radius(float(tau)),
                                   r0 * np.exp(-model.LAMBDA * tau), places=14)
            if tau > 0.0:
                self.assertLess(distance.actual_radius(float(tau)), distance.baseline_radius(float(tau)))

    def test_relative_decay_rate_and_asymptotic_statement_are_not_superexponential(self):
        t0, r0, theta0 = model.TRIALS[-1]
        q0 = (1.0 - r0 * r0) / (1.0 + r0 * r0)
        self.assertGreater(q0, model.LAMBDA)
        for tau in (0.0, 0.5, 1.75, model.TAU_END):
            radius = distance.actual_radius(tau)
            q = (1.0 - radius * radius) / (1.0 + radius * radius)
            self.assertGreaterEqual(q, q0 - 1e-14)
            self.assertLess(q, 1.0)
        self.assertAlmostEqual(
            distance.actual_radius(model.TAU_END) * np.exp(model.TAU_END),
            r0 / (1.0 - r0 * r0), delta=0.2,
        )


    def test_actual_label_clears_curves_axes_and_frame_across_model_time(self):
        tau = ValueTracker(0.0)
        static, dynamic = distance.build_layers(tau)
        labels = distance.build_labels(static, dynamic, tau)
        baseline_label = labels.baseline_label
        for now in np.linspace(0.0, model.TAU_END, 21):
            tau.set_value(float(now))
            dynamic.update(0.0)
            labels.update(0.0)
            label = labels.actual_label
            expected = distance._point(float(now), distance.actual_radius(float(now)))
            baseline_point = distance._point(float(now), distance.baseline_radius(float(now)))
            expected_y = max(expected[1], baseline_point[1]) + label.height / 2 + 0.14
            np.testing.assert_allclose(label.get_center(), np.array([
                expected[0] + label.width / 2 + distance.DOT_RADIUS + 0.12,
                expected_y,
                expected[2],
            ]), atol=1e-12)
            left, right = label.get_left()[0], label.get_right()[0]
            bottom, top = label.get_bottom()[1], label.get_top()[1]
            self.assertGreaterEqual(left, -distance.FRAME_WIDTH / 2 + 0.05)
            self.assertLessEqual(right, distance.FRAME_WIDTH / 2 - 0.05)
            self.assertGreaterEqual(bottom, -distance.BOTTOM_FRAME_HEIGHT / 2 + 0.05)
            self.assertLessEqual(top, distance.BOTTOM_FRAME_HEIGHT / 2 - 0.05)
            bleft, bright = baseline_label.get_left()[0], baseline_label.get_right()[0]
            bbottom, btop = baseline_label.get_bottom()[1], baseline_label.get_top()[1]
            self.assertTrue(right + 0.05 <= bleft or bright + 0.05 <= left or top + 0.05 <= bbottom or btop + 0.05 <= bottom)
            self.assertGreaterEqual(left, distance.PLOT_CENTER[0] + distance.LEFT + distance.DOT_RADIUS + 0.10)
            self.assertGreaterEqual(bottom, distance.PLOT_CENTER[1] + distance.BOTTOM + distance.DOT_RADIUS + 0.10)
            endpoint = dynamic.endpoint.get_center()
            if label.get_center()[0] > endpoint[0]:
                self.assertGreaterEqual(left - endpoint[0], distance.DOT_RADIUS + 0.10)
            else:
                self.assertGreaterEqual(endpoint[0] - right, distance.DOT_RADIUS + 0.10)
            self.assertGreaterEqual(bottom - max(expected[1], baseline_point[1]), 0.13)
            curve_points = np.asarray(dynamic.actual_curve.get_anchors())
            if label.get_center()[0] > endpoint[0]:
                self.assertGreaterEqual(left, curve_points[:, 0].max() + 0.10)
            else:
                self.assertLessEqual(right, curve_points[:, 0].min() - 0.10)

    def test_y_axis_label_clears_arrowhead_and_stays_in_frame(self):
        tau = ValueTracker(0.0)
        static, dynamic = distance.build_layers(tau)
        labels = distance.build_labels(static, dynamic, tau)
        label = labels.y_axis_label
        axis_tip = static.axes[1].get_tip()
        tip_points = np.asarray(axis_tip.get_all_points())
        left, right = label.get_left()[0], label.get_right()[0]
        bottom, top = label.get_bottom()[1], label.get_top()[1]
        tip_left, tip_right = tip_points[:, 0].min(), tip_points[:, 0].max()
        tip_bottom, tip_top = tip_points[:, 1].min(), tip_points[:, 1].max()

        self.assertLessEqual(right, distance.PLOT_CENTER[0] + distance.LEFT - 0.40)
        self.assertTrue(right + 0.15 <= tip_left or tip_right + 0.15 <= left)
        self.assertGreaterEqual(tip_bottom - top, 0.15)
        self.assertGreaterEqual(left, -distance.FRAME_WIDTH / 2 + 0.05)
        self.assertLessEqual(right, distance.FRAME_WIDTH / 2 - 0.05)
        self.assertGreaterEqual(bottom, -distance.BOTTOM_FRAME_HEIGHT / 2 + 0.05)
        self.assertLessEqual(top, distance.BOTTOM_FRAME_HEIGHT / 2 - 0.05)
        baseline = labels.baseline_label
        bleft, bright = baseline.get_left()[0], baseline.get_right()[0]
        bbottom, btop = baseline.get_bottom()[1], baseline.get_top()[1]
        self.assertTrue(right + 0.05 <= bleft or bright + 0.05 <= left or top + 0.05 <= bbottom or btop + 0.05 <= bottom)
    def test_actual_curve_label_tracks_the_revealed_endpoint(self):
        tau = ValueTracker(0.0)
        static, dynamic = distance.build_layers(tau)
        labels = distance.build_labels(static, dynamic, tau)
        for now in (0.0, 0.8, 1.75, model.TAU_END):
            tau.set_value(now)
            dynamic.update(0.0)
            labels.update(0.0)
            self.assertTrue(np.all(np.isfinite(labels.actual_label.get_center())))
            self.assertLessEqual(
                np.asarray(dynamic.actual_curve.get_anchors())[:, 0].max(),
                distance._point(now, distance.actual_radius(now))[0] + 1e-12,
            )
    def test_plot_geometry_shares_mapping_and_actual_endpoint_is_exact(self):
        tau = ValueTracker(0.0)
        static, dynamic = distance.build_layers(tau)
        initial_signature = np.round(static.baseline.get_all_points(), 10).copy()
        for now in (0.0, 0.8, 1.75, model.TAU_END):
            tau.set_value(now)
            dynamic.update(0.0)
            endpoint = dynamic.endpoint.get_center()
            np.testing.assert_allclose(endpoint, distance._point(now, distance.actual_radius(now)), atol=1e-11)
            points = dynamic.actual_curve.get_anchors()
            np.testing.assert_allclose(points[-1], endpoint, atol=1e-11)
            points_model = np.array([
                [distance.TAU_MIN + (point[0] - distance.PLOT_CENTER[0] - distance.LEFT)
                 / distance.PLOT_WIDTH * model.TAU_END,
                 distance.R_MIN + (point[1] - distance.PLOT_CENTER[1] - distance.BOTTOM)
                 / distance.PLOT_HEIGHT * (distance.R_MAX - distance.R_MIN)]
                for point in points
            ])
            self.assertGreaterEqual(points_model[:, 0].min(), -1e-12)
            self.assertLessEqual(points_model[:, 0].max(), now + 1e-12)
            for point in points_model:
                self.assertAlmostEqual(point[1], distance.actual_radius(point[0]), delta=1e-10)
        full_curve_points = static.baseline.full_curve.points
        np.testing.assert_allclose(full_curve_points[0], distance._point(0.0, distance.baseline_radius(0.0)), atol=1e-12)
        np.testing.assert_allclose(
            full_curve_points[-1],
            distance._point(model.TAU_END, distance.baseline_radius(model.TAU_END)), atol=1e-12,
        )
        np.testing.assert_array_equal(
            np.round(static.baseline.get_all_points(), 10),
            initial_signature,
        )

    def test_construct_uses_same_static_motion_hold_and_frozen_curve(self):
        from manim.animation.animation import prepare_animation

        scene_obj = distance.LocalExponentialDistance()
        events, marks = [], {}

        def find_dynamic():
            return next(m for m in scene_obj.mobjects if hasattr(m, "actual_curve"))

        def fake_play(*animations, **kwargs):
            events.append(("play", kwargs["run_time"], kwargs["rate_func"]))
            for animation in animations:
                prepared = prepare_animation(animation)
                prepared.begin()
                prepared.interpolate(1.0)
                prepared.finish()
            scene_obj.update_mobjects(0.0)
            dynamic = find_dynamic()
            marks["after"] = (dynamic.actual_curve.points.copy(), dynamic.endpoint.get_center().copy())
            marks["trackers"] = [m for m in scene_obj.mobjects if isinstance(m, ValueTracker)]

        def fake_wait(duration=1.0, **kwargs):
            events.append(("wait", duration))
            scene_obj.update_mobjects(0.0)
            dynamic = find_dynamic()
            marks.setdefault("waits", []).append((dynamic.actual_curve.points.copy(),
                                                   dynamic.endpoint.get_center().copy()))

        scene_obj.play, scene_obj.wait = fake_play, fake_wait
        scene_obj.construct()
        self.assertEqual([event[0] for event in events], ["wait", "play", "wait"])
        self.assertEqual(events[1][2], linear)
        self.assertEqual([event[1] for event in events], [model.T_STATIC, model.T_MOTION, model.T_HOLD])
        self.assertEqual(len(marks["trackers"]), 1)
        self.assertAlmostEqual(marks["trackers"][0].get_value(), model.TAU_END)
        np.testing.assert_array_equal(marks["waits"][-1][0], marks["after"][0])
        np.testing.assert_array_equal(marks["waits"][-1][1], marks["after"][1])


if __name__ == "__main__":
    unittest.main()
