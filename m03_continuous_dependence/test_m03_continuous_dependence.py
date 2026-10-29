"""M03 有限时域连续依赖 —— 数学契约 / 时钟契约测试。

测试直接加载成片源码里的模型常量与函数（m03_continuous_dependence.py），
因此断言的是随片交付的那份数学，而不是测试里的复写。

运行（仓库根目录）：
    python -m unittest m03_continuous_dependence/test_m03_continuous_dependence.py
或：
    cd m03_continuous_dependence && python -m unittest test_m03_continuous_dependence
"""
from __future__ import annotations

import importlib.util
import math
import unittest
from pathlib import Path

import numpy as np

# 以文件路径加载场景模块：目录名与模块名同名，避免命名空间包遮蔽
_MODULE_PATH = Path(__file__).with_name("m03_continuous_dependence.py")
_SPEC = importlib.util.spec_from_file_location("m03_scene_module", _MODULE_PATH)
scene = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(scene)

TAU_SAMPLES = np.linspace(0.0, scene.T, 41)


class ModelParameterTest(unittest.TestCase):
    """参数钉死：a = 0.2，ω = 1，T = 4，ε = 0.4，y0 = (1, 0)。"""

    def test_parameters_are_pinned(self):
        self.assertEqual(scene.A, 0.2)
        self.assertEqual(scene.OMEGA, 1.0)
        self.assertEqual(scene.T, 4.0)
        self.assertEqual(scene.EPSILON, 0.4)
        np.testing.assert_allclose(scene.Y0, np.array([1.0, 0.0]))

    def test_delta_is_half_epsilon_exp_minus_aT(self):
        expected = 0.5 * scene.EPSILON * math.exp(-scene.A * scene.T)
        self.assertAlmostEqual(scene.DELTA, expected, places=15)
        self.assertAlmostEqual(scene.DELTA, 0.08986579, places=8)

    def test_representative_initials_lie_on_delta_circle(self):
        for z0 in scene.representative_initials():
            self.assertAlmostEqual(float(np.linalg.norm(z0 - scene.Y0)), scene.DELTA, places=12)


class FlowContractTest(unittest.TestCase):
    """‖z(τ) − y(τ)‖ = e^{aτ}·‖z0 − y0‖。"""

    def test_error_identity_against_closed_form_flow_map(self):
        rng = np.random.default_rng(20261029)
        for tau in TAU_SAMPLES:
            y = scene.reference(tau)
            for z0 in rng.uniform(-2.0, 2.0, size=(5, 2)):
                z = scene.flow(tau, z0)
                expected = math.exp(scene.A * tau) * float(np.linalg.norm(z0 - scene.Y0))
                self.assertAlmostEqual(
                    float(np.linalg.norm(z - y)), expected, places=12, msg=f"tau={tau}"
                )

    def test_flow_map_is_exp_aT_times_rotation(self):
        for tau in TAU_SAMPLES:
            expected = math.exp(scene.A * tau) * (
                scene.rotation(scene.OMEGA * tau) @ scene.Y0
            )
            np.testing.assert_allclose(scene.reference(tau), expected, rtol=0, atol=1e-12)

    def test_error_grows_with_time_despite_dependence(self):
        """扩张旋转：误差随 τ 增长，但被 δ 选得足够小。"""
        z0 = scene.Y0 + np.array([scene.DELTA, 0.0])
        for tau in TAU_SAMPLES:
            err = float(np.linalg.norm(scene.flow(tau, z0) - scene.reference(tau)))
            self.assertAlmostEqual(err, scene.DELTA * math.exp(scene.A * tau), places=12)
            self.assertLessEqual(err, scene.EPSILON / 2 + 1e-12)


class FlowImageContainmentTest(unittest.TestCase):
    """真实流像截面：半径 δ·e^{aτ}，恒 ≤ ε/2，且恒在固定 ε 圆内。"""

    def test_flow_radius_never_exceeds_half_epsilon(self):
        for tau in TAU_SAMPLES:
            self.assertLessEqual(scene.flow_image_radius(tau), scene.EPSILON / 2 + 1e-12)

    def test_flow_radius_equals_half_epsilon_at_window_end(self):
        self.assertAlmostEqual(scene.flow_image_radius(scene.T), scene.EPSILON / 2, places=12)

    def test_flow_image_circle_contained_in_epsilon_circle(self):
        # Centres coincide by model definition (both at reference(tau)); test the radius bound directly.
        for tau in TAU_SAMPLES:
            self.assertLessEqual(scene.flow_image_radius(tau), scene.EPSILON + 1e-12)

    def test_epsilon_circle_updater_keeps_radius_fixed_and_moves_centre(self):
        """Lightweight test of delivered epsilon-circle updater (fixed radius, moving centre)."""
        s = scene.M03ContinuousDependence()
        s.tau = scene.ValueTracker(0.0)
        axes = s._build_axes()
        circle = s._build_eps_circle(axes)
        initial_width = circle.width
        initial_centre = np.array(circle.get_center())
        s.tau.set_value(scene.T)
        s._update_eps_circle(circle)
        self.assertAlmostEqual(circle.width, initial_width, places=8)
        expected = np.array(axes.c2p(*scene.reference(scene.T)))
        actual = np.array(circle.get_center())
        # small tolerance accounts for VGroup bounding-box centre vs exact construction point
        np.testing.assert_allclose(actual, expected, atol=1e-3)



class RepresentativePointTest(unittest.TestCase):
    """3 个代表扰动点始终落在当前流像边界上，且与参考解同一 τ。"""

    def test_points_stay_on_flow_image_boundary(self):
        for tau in TAU_SAMPLES:
            radius = scene.flow_image_radius(tau)
            for z0 in scene.representative_initials():
                z = scene.flow(tau, z0)
                distance = float(np.linalg.norm(z - scene.reference(tau)))
                self.assertAlmostEqual(distance, radius, places=12, msg=f"tau={tau}")

    def test_points_share_the_same_clock_as_reference(self):
        """代表点与参考解同 τ：同一初值被同一 e^{aτ}R(ωτ) 推进，角速度一致。"""
        for tau in TAU_SAMPLES:
            for z0 in scene.representative_initials():
                angle_now = math.atan2(scene.flow(tau, z0)[1], scene.flow(tau, z0)[0])
                angle_0 = math.atan2(z0[1], z0[0])
                self.assertAlmostEqual(
                    (angle_now - angle_0) % (2 * math.pi),
                    (scene.OMEGA * tau) % (2 * math.pi),
                    places=10,
                )
                angle_ref = math.atan2(scene.reference(tau)[1], scene.reference(tau)[0])
                angle_ref_0 = math.atan2(scene.Y0[1], scene.Y0[0])
                self.assertAlmostEqual(
                    (angle_ref - angle_ref_0) % (2 * math.pi),
                    (scene.OMEGA * tau) % (2 * math.pi),
                    places=10,
                )


class ClockContractTest(unittest.TestCase):
    """影片秒 s ↔ 模型时间 τ 的线性映射与分相边界。"""

    def test_linear_mapping_on_motion_segment(self):
        for s in np.linspace(scene.MOTION_START, scene.MOTION_END, 81):
            self.assertAlmostEqual(scene.tau_from_time(float(s)), 0.5 * (s - 1.2), places=12)

    def test_tau_reaches_window_end_at_motion_end(self):
        self.assertAlmostEqual(scene.tau_from_time(scene.MOTION_END), 4.0, places=12)

    def test_clock_is_frozen_outside_motion_segment(self):
        self.assertAlmostEqual(scene.tau_from_time(0.0), 0.0, places=12)
        self.assertAlmostEqual(scene.tau_from_time(scene.OPEN_HOLD), 0.0, places=12)
        self.assertAlmostEqual(scene.tau_from_time(scene.WHITE_START), scene.T, places=12)
        self.assertAlmostEqual(scene.tau_from_time(scene.FILM_END), scene.T, places=12)

    def test_phase_boundaries(self):
        self.assertAlmostEqual(scene.OPEN_HOLD, 1.2, places=12)
        self.assertAlmostEqual(scene.MOTION_END, 9.2, places=12)
        self.assertAlmostEqual(scene.WHITE_START, 10.2, places=12)
        self.assertAlmostEqual(scene.FILM_END, 11.0, places=12)

    def test_phase_durations_sum_to_film_length(self):
        self.assertAlmostEqual(scene.MOTION_RUN, 8.0, places=12)
        self.assertAlmostEqual(scene.HOLD_RUN, 1.0, places=12)
        self.assertAlmostEqual(scene.WHITE_RUN, 0.8, places=12)
        total = scene.OPEN_HOLD + scene.MOTION_RUN + scene.HOLD_RUN + scene.WHITE_RUN
        self.assertAlmostEqual(total, scene.FILM_END, places=12)

if __name__ == "__main__":
    unittest.main()
