"""M03 有限时域连续依赖 —— 模型 / 三遍对照 / 时间线行为测试。

测试直接加载成片源码（m03_continuous_dependence.py）里的模型与场景构件，
断言随片交付的数学与画面行为，而不是在测试里另写一份实现。

运行（仓库根目录）：
    python -m unittest continuous_dependence/test_m03_continuous_dependence.py
或：
    cd continuous_dependence && python -m unittest test_m03_continuous_dependence
"""
from __future__ import annotations

import importlib.util
import math
import sys
import unittest
from pathlib import Path

import numpy as np

# 以文件路径加载场景模块：不依赖目录名与模块名相同，避免命名空间包遮蔽。
# 必须先注册进 sys.modules：dataclass 解析类型注解时会回查 cls.__module__ 对应的模块。
_MODULE_PATH = Path(__file__).with_name("m03_continuous_dependence.py")
_SPEC = importlib.util.spec_from_file_location("m03_scene_module", _MODULE_PATH)
scene = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = scene
_SPEC.loader.exec_module(scene)

TAU_SAMPLES = np.linspace(0.0, scene.T, 41)
SAMPLE_TAUS = (0.0, 1.0, 2.0, scene.T)


def _scene_with_axes():
    s = scene.M03ContinuousDependence()
    s.tau = scene.ValueTracker(0.0)
    return s, s._build_axes()


class ModelContractTest(unittest.TestCase):
    """参数与三个同方向样本：δ、2δ/3、δ/3。"""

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

    def test_initial_samples_share_direction_and_have_one_two_thirds_and_one_third_radii(self):
        offsets = tuple(z0 - scene.Y0 for z0 in (scene.Z0_A, scene.Z0_B, scene.Z0_C))
        for offset, ratio in zip(offsets, (1.0, 2.0 / 3.0, 1.0 / 3.0)):
            self.assertAlmostEqual(float(np.linalg.norm(offset)), ratio * scene.DELTA, places=12)
            np.testing.assert_allclose(offset / scene.DELTA, ratio * scene.U, atol=1e-12)
        np.testing.assert_allclose(offsets[2], 0.5 * offsets[1], atol=1e-15)


class FlowContractTest(unittest.TestCase):
    """闭式流映射与精确误差：‖z(τ) − y(τ)‖ = e^{aτ}·‖z0 − y0‖。"""

    def test_error_identity_against_closed_form_flow_map(self):
        rng = np.random.default_rng(20261029)
        for tau in TAU_SAMPLES:
            y = scene.reference(tau)
            for z0 in rng.uniform(-2.0, 2.0, size=(5, 2)):
                z = scene.flow(tau, z0)
                expected = math.exp(scene.A * tau) * float(
                    np.linalg.norm(z0 - scene.Y0)
                )
                self.assertAlmostEqual(
                    float(np.linalg.norm(z - y)), expected, places=12, msg=f"tau={tau}"
                )

    def test_flow_map_is_exp_aT_times_rotation(self):
        for tau in TAU_SAMPLES:
            expected = math.exp(scene.A * tau) * (
                scene.rotation(scene.OMEGA * tau) @ scene.Y0
            )
            np.testing.assert_allclose(scene.reference(tau), expected, rtol=0, atol=1e-12)

    def test_b_and_c_errors_have_their_initial_offset_ratios_for_the_entire_window(self):
        for tau in TAU_SAMPLES:
            y = scene.reference(tau)
            error_a = float(np.linalg.norm(scene.flow(tau, scene.Z0_A) - y))
            for z0, ratio in ((scene.Z0_B, 2.0 / 3.0), (scene.Z0_C, 1.0 / 3.0)):
                error = float(np.linalg.norm(scene.flow(tau, z0) - y))
                self.assertAlmostEqual(error, ratio * error_a, places=12, msg=f"tau={tau}")

    def test_all_window_end_errors_remain_inside_the_shared_epsilon_bound(self):
        y_end = scene.reference(scene.T)
        errors = tuple(float(np.linalg.norm(scene.flow(scene.T, z0) - y_end)) for z0 in (scene.Z0_A, scene.Z0_B, scene.Z0_C))
        np.testing.assert_allclose(errors, (0.2, 0.4 / 3.0, 0.2 / 3.0), atol=1e-12)
        for tau in TAU_SAMPLES:
            for z0 in (scene.Z0_A, scene.Z0_B, scene.Z0_C):
                error = float(np.linalg.norm(scene.flow(tau, z0) - scene.reference(tau)))
                self.assertLessEqual(error, scene.EPSILON / 2.0 + 1e-12, msg=f"tau={tau}")


class PassGeometryTest(unittest.TestCase):
    """三遍对照共用同一 τ 的状态点、连接线、ε 圆与重置。"""

    def setUp(self):
        self.scene, self.axes = _scene_with_axes()
        self.passes = tuple(self.scene._build_pass(self.axes, z0, reference_history=index == 0) for index, z0 in enumerate((scene.Z0_A, scene.Z0_B, scene.Z0_C)))

    def _update_at(self, tau):
        self.scene.tau.set_value(tau)
        for p in self.passes:
            self.scene._update_pass(p)

    @staticmethod
    def _connector_length(p):
        return float(np.linalg.norm(np.array(p.connector.get_end()) - np.array(p.connector.get_start())))

    def test_all_states_connectors_and_epsilon_circles_track_the_shared_clock(self):
        radius = scene.EPSILON * scene.MODEL_SCALE
        for tau in SAMPLE_TAUS:
            self._update_at(tau)
            ref_pos = np.array(self.axes.c2p(*scene.reference(tau)))
            for p, z0 in zip(self.passes, (scene.Z0_A, scene.Z0_B, scene.Z0_C)):
                pert_pos = np.array(self.axes.c2p(*scene.flow(tau, z0)))
                np.testing.assert_allclose(np.array(p.ref_dot.get_center()), ref_pos, atol=1e-9)
                np.testing.assert_allclose(np.array(p.pert_dot.get_center()), pert_pos, atol=1e-9)
                np.testing.assert_allclose(np.array(p.connector.get_start()), ref_pos, atol=1e-9)
                np.testing.assert_allclose(np.array(p.connector.get_end()), pert_pos, atol=1e-9)
                self.assertAlmostEqual(self._connector_length(p), np.linalg.norm(pert_pos - ref_pos), places=9)
                for dash in p.eps_circle:
                    for point in (dash.get_start(), dash.get_end()):
                        self.assertAlmostEqual(float(np.linalg.norm(np.array(point) - ref_pos)), radius, places=9)

    def test_connector_lengths_preserve_third_sample_error_ratio(self):
        for tau in SAMPLE_TAUS:
            self._update_at(tau)
            error_a = scene.DELTA * math.exp(scene.A * tau) * scene.MODEL_SCALE
            for p, ratio in zip(self.passes, (1.0, 2.0 / 3.0, 1.0 / 3.0)):
                self.assertAlmostEqual(self._connector_length(p), ratio * error_a, places=9, msg=f"tau={tau}")

    def test_three_pairs_reset_to_their_opening_frames(self):
        self._update_at(0.0)
        opening = [(np.array(p.ref_dot.get_center()), np.array(p.pert_dot.get_center()), self._connector_length(p)) for p in self.passes]
        self._update_at(scene.T)
        self._update_at(0.0)
        for p, (ref0, pert0, length0) in zip(self.passes, opening):
            np.testing.assert_allclose(np.array(p.ref_dot.get_center()), ref0, atol=1e-9)
            np.testing.assert_allclose(np.array(p.pert_dot.get_center()), pert0, atol=1e-9)
            self.assertAlmostEqual(self._connector_length(p), length0, places=9)

    def test_equal_solid_dots_keep_C_opening_pair_resolvable(self):
        radii = [dot.radius for p in self.passes for dot in (p.ref_dot, p.pert_dot)]
        self.assertTrue(all(radius == scene.STATE_R for radius in radii))
        self.assertLess(scene.STATE_R, 0.045)
        c_opening_separation = self._connector_length(self.passes[2]) * 100
        self.assertGreater(c_opening_separation, 2 * scene.STATE_R * 100)
        self.assertEqual(self.passes[2].connector.z_index, 6)

    def test_fresh_passes_start_with_empty_history(self):
        for p in self.passes:
            for reveal in (p.ref_reveal, p.pert_reveal):
                if reveal is not None:
                    self.assertFalse(any(segment.get_stroke_opacity() > 0.0 for segment in reveal.segments))
                    self.assertEqual(reveal.tip.get_stroke_opacity(), 0.0)


class SegmentBoxIntersectionTest(unittest.TestCase):
    """线段–矩形相交的直接几何回归（不依赖被测辅助函数自身）。"""

    @staticmethod
    def _hits(start, end, box):
        return scene._segments_hit_box(
            np.array([[start[0], start[1]]]),
            np.array([[end[0], end[1]]]),
            box,
        )

    def test_horizontal_segment_parallel_to_box_edges(self):
        # 与矩形上下边平行的线段：穿过 x 区间即相交，整体在上/下方则不相交。
        self.assertTrue(self._hits((-1.0, 0.2), (1.0, 0.2), (0.0, 1.0, 0.0, 0.4)))
        self.assertFalse(self._hits((-1.0, -0.5), (1.0, -0.5), (0.0, 1.0, 0.0, 0.4)))
        self.assertFalse(self._hits((-1.0, 0.9), (1.0, 0.9), (0.0, 1.0, 0.0, 0.4)))

    def test_vertical_segment_parallel_to_box_edges(self):
        self.assertTrue(self._hits((0.0, -1.0), (0.0, 1.0), (-0.4, 0.4, 0.0, 1.0)))
        self.assertFalse(self._hits((-2.0, -1.0), (-2.0, 1.0), (-0.4, 0.4, 0.0, 1.0)))
        self.assertFalse(self._hits((0.9, -1.0), (0.9, 1.0), (-0.4, 0.4, 0.0, 1.0)))

    def test_crossing_and_degenerate_segments(self):
        self.assertTrue(self._hits((0.0, 0.0), (10.0, 0.0), (-1.0, 1.0, -1.0, 1.0)))
        self.assertTrue(self._hits((0.0, 0.0), (10.0, 10.0), (4.0, 6.0, 4.0, 6.0)))
        self.assertFalse(self._hits((0.0, 0.0), (0.0, 10.0), (5.0, 6.0, 5.0, 6.0)))
        self.assertTrue(self._hits((0.0, 0.0), (0.0, 0.0), (-1.0, 1.0, -1.0, 1.0)))
        self.assertFalse(self._hits((9.0, 9.0), (9.0, 9.0), (-1.0, 1.0, -1.0, 1.0)))


class StateLabelTest(unittest.TestCase):
    """当前两点的标签同钟跟随、避让、复位，冻结历史不带标签。"""

    @staticmethod
    def _box(mob):
        return (mob.get_left()[0], mob.get_right()[0], mob.get_bottom()[1], mob.get_top()[1])

    @staticmethod
    def _outside(box, point, margin=0.0):
        x, y = point[:2]
        return x < box[0] - margin or x > box[1] + margin or y < box[2] - margin or y > box[3] + margin
    @staticmethod
    def _axis_clearance(box, axis):
        start, end = axis.get_start(), axis.get_end()
        if abs(start[1] - end[1]) < 1e-9:
            if box[1] < min(start[0], end[0]) or box[0] > max(start[0], end[0]):
                return float("inf")
            return box[2] - start[1] if box[2] > start[1] else start[1] - box[3] if box[3] < start[1] else 0.0
        if box[3] < min(start[1], end[1]) or box[2] > max(start[1], end[1]):
            return float("inf")
        return box[0] - start[0] if box[0] > start[0] else start[0] - box[1] if box[1] < start[0] else 0.0


    def test_labels_stay_clear_of_visible_trajectories(self):
        """标签字框不得压在当前已显影的参考轨/扰动轨上。"""
        s, axes = _scene_with_axes()
        for index, z0 in enumerate((scene.Z0_A, scene.Z0_B, scene.Z0_C)):
            p = s._build_pass(axes, z0, reference_history=index == 0)
            s._activate(p)
            for tau in np.linspace(1.65, 1.75, 11):
                s.tau.set_value(tau)
                p.group.update(0.0)
                for label in (p.ref_label, p.pert_label):
                    box = self._box(label)
                    for reveal in (p.ref_reveal, p.pert_reveal):
                        if reveal is None:
                            continue
                        length = float(np.interp(tau, p.taus, reveal.cum))
                        starts, ends = s._visible_path_segments(reveal, length)
                        self.assertFalse(
                            scene._segments_hit_box(starts, ends, box),
                            f"label/trajectory collision pass={index} tau={tau}",
                        )
            s._clear_frame()

    def test_labels_clear_epsilon_circle_at_reviewed_times(self):
        s, axes = _scene_with_axes()
        for index, z0 in enumerate((scene.Z0_A, scene.Z0_B, scene.Z0_C)):
            p = s._build_pass(axes, z0, reference_history=index == 0)
            s._activate(p)
            for tau in (1.68, scene.T):
                s.tau.set_value(tau)
                p.group.update(0.0)
                center = np.array(p.eps_circle.get_center())
                radius = scene.EPSILON * scene.MODEL_SCALE + scene.STATE_LABEL_CIRCLE_CLEARANCE
                for label in (p.ref_label, p.pert_label):
                    left, right, bottom, top = self._box(label)
                    dx = max(left - center[0], 0.0, center[0] - right)
                    dy = max(bottom - center[1], 0.0, center[1] - top)
                    self.assertGreaterEqual(np.hypot(dx, dy) + 1e-9, radius, f"epsilon-circle collision pass={index} tau={tau}")
            s._clear_frame()

    def test_labels_follow_each_pass_and_remain_clear_at_sampled_times(self):
        s, axes = _scene_with_axes()
        names = s._build_axis_names(axes)
        for index, z0 in enumerate((scene.Z0_A, scene.Z0_B, scene.Z0_C)):
            p = s._build_pass(axes, z0, reference_history=index == 0)
            s._activate(p)
            labels = (p.ref_label, p.pert_label)
            leaders = (p.ref_leader, p.pert_leader)
            self.assertEqual([tuple(label.tex_strings) for label in labels], [(r"y(\tau)",), (r"z(\tau)",)])
            for label, color in zip(labels, (scene.C_REFERENCE, scene.C_PERTURBED)):
                self.assertEqual(label.get_color(), scene.ManimColor(color))
                self.assertIn(label, p.group.get_family())
            opening = None
            critical_taus = (0.0, 0.076, 1.45, 1.68, 3.2)
            for tau in critical_taus:
                s.tau.set_value(tau)
                p.group.update(0.0)
                for label in (p.ref_label, p.pert_label):
                    box = self._box(label)
                    for axis in (axes.x_axis, axes.y_axis):
                        self.assertGreaterEqual(self._axis_clearance(box, axis) + 1e-9, 0.04, f"axis collision pass={index} tau={tau}")
            for tau in np.linspace(0.0, scene.T, 121):
                s.tau.set_value(tau)
                p.group.update(0.0)
                points = (axes.c2p(*scene.reference(tau)), axes.c2p(*scene.flow(tau, z0)))
                boxes = [self._box(label) for label in labels]
                for label, leader, point, box in zip(labels, leaders, points, boxes):
                    np.testing.assert_allclose(leader.get_start(), point, atol=1e-8)
                    self.assertLess(np.linalg.norm(leader.get_end() - point), 6.0, f"leader distance pass={index} tau={tau}")
                    self.assertFalse(self._outside(box, leader.get_end(), margin=0.03))
                    self.assertTrue(all(self._outside(box, dot, margin=scene.STATE_R + 0.01) for dot in points), f"label/state-dot collision pass={index} tau={tau}")
                    self.assertTrue(all(self._outside(box, points[0] + t * (points[1] - points[0]), margin=0.03) for t in np.linspace(0, 1, 11)), f"label/connector collision pass={index} tau={tau}")
                    for axis in (axes.x_axis, axes.y_axis):
                        self.assertGreaterEqual(self._axis_clearance(box, axis) + 1e-9, scene.STATE_LABEL_AXIS_CLEARANCE, f"axis clearance pass={index} tau={tau}")
                    self.assertGreater(box[0], -scene.FRAME_WIDTH / 2 + 0.1)
                    self.assertLess(box[1], scene.FRAME_WIDTH / 2 - 0.1)
                    self.assertGreater(box[2], -scene.FRAME_HEIGHT / 2 + 0.1)
                    self.assertLess(box[3], scene.FRAME_HEIGHT / 2 - 0.1)
                    panel = self._box(p.panel)
                    self.assertTrue(box[1] + 0.05 < panel[0] or box[0] - 0.05 > panel[1] or box[3] + 0.05 < panel[2] or box[2] - 0.05 > panel[3], f"label/panel collision pass={index} tau={tau}")
                    for name in names:
                        name_box = self._box(name)
                        self.assertTrue(box[1] + 0.05 < name_box[0] or box[0] - 0.05 > name_box[1] or box[3] + 0.05 < name_box[2] or box[2] - 0.05 > name_box[3], f"label/axis-name collision pass={index} tau={tau}")
                a, b = boxes
                self.assertTrue(a[1] + 0.05 < b[0] or b[1] + 0.05 < a[0] or a[3] + 0.05 < b[2] or b[3] + 0.05 < a[2], f"labels collide pass={index} tau={tau}")
                if opening is None:
                    opening = [label.get_center().copy() for label in labels]
            s.tau.set_value(0.0)
            p.group.update(0.0)
            for label, pos in zip(labels, opening):
                np.testing.assert_allclose(label.get_center(), pos, atol=1e-8)
            ghost = s._freeze_pass(p)
            self.assertTrue(all(label not in ghost.get_family() for label in labels))
            self.assertTrue(all(leader not in ghost.get_family() for leader in leaders))
            s._clear_frame()


class HistoryTest(unittest.TestCase):
    """轨迹只显示已走过的弧长，前沿精确停在当前 τ，实线轨迹连续。"""

    def setUp(self):
        self.scene, self.axes = _scene_with_axes()
        self.p = self.scene._build_pass(self.axes, scene.Z0_A, reference_history=True)

    def test_no_segment_reaching_past_the_current_model_time_is_visible(self):
        for tau in (0.5, 1.0, 2.0):
            self.scene.tau.set_value(tau)
            self.scene._update_pass(self.p)
            for reveal in (self.p.ref_reveal, self.p.pert_reveal):
                path_length = float(np.interp(tau, self.p.taus, reveal.cum))
                for end, segment in zip(reveal.ends, reveal.segments):
                    if end > path_length + 1e-9:
                        self.assertEqual(
                            segment.get_stroke_opacity(),
                            0.0,
                            msg=f"tau={tau} end={end}",
                        )
                straddling = [
                    start
                    for start, end in zip(reveal.starts, reveal.ends)
                    if start < path_length < end
                ]
                if straddling:
                    # 当前未走完的那一段只由 tip 显示，且 tip 停在当前 τ
                    self.assertGreater(
                        reveal.tip.get_stroke_opacity(), 0.0, msg=f"tau={tau}"
                    )
                    np.testing.assert_allclose(
                        np.array(reveal.tip.get_start()),
                        np.array(scene.point_at(reveal.points, reveal.cum, straddling[0])),
                        atol=1e-9,
                    )
                    np.testing.assert_allclose(
                        np.array(reveal.tip.get_end()),
                        np.array(scene.point_at(reveal.points, reveal.cum, path_length)),
                        atol=1e-9,
                    )
                else:
                    # 当前 τ 落在虚线段之间的空隙或正好在段边界上：没有部分段可画
                    self.assertEqual(
                        reveal.tip.get_stroke_opacity(), 0.0, msg=f"tau={tau}"
                    )

    def test_perturbed_history_is_one_continuous_curve(self):
        segments = list(self.p.pert_reveal.segments)
        self.assertGreater(len(segments), 1)
        for left, right in zip(segments, segments[1:]):
            np.testing.assert_allclose(
                np.array(left.get_end()), np.array(right.get_start()), atol=1e-9
            )


class GhostContextTest(unittest.TestCase):
    """B 遍开始时，A 已完成的轨迹冻结为极淡背景，且不带状态点/ε 圆/连接线。"""

    def setUp(self):
        self.scene, self.axes = _scene_with_axes()
        self.p = self.scene._build_pass(self.axes, scene.Z0_A, reference_history=True)
        self.scene.tau.set_value(scene.T)
        self.scene._update_pass(self.p)

    def test_ghost_keeps_both_histories_but_no_states(self):
        ghost = self.scene._freeze_pass(self.p)
        family = ghost.get_family()
        lines = [m for m in family if isinstance(m, scene.Line)]
        self.assertFalse(any(isinstance(m, scene.Dot) for m in family))
        reference = scene.ManimColor(scene.C_REFERENCE)
        perturbed = scene.ManimColor(scene.C_PERTURBED)
        colors = [line.get_stroke_color() for line in lines]
        self.assertIn(reference, colors)
        self.assertIn(perturbed, colors)
        for line in lines:
            # 只剩两条轨迹的身份色：没有 ε 圆（暖金）也没有连接线（灰蓝）
            self.assertIn(line.get_stroke_color(), (reference, perturbed))
            self.assertAlmostEqual(
                line.get_stroke_opacity(), scene.GHOST_OPACITY, places=12
            )

    def test_ghost_does_not_follow_the_clock_after_freezing(self):
        ghost = self.scene._freeze_pass(self.p)
        family = ghost.get_family()
        before = [np.array(m.points, dtype=float) for m in family]
        self.scene.tau.set_value(0.0)
        ghost.update(0.0)
        for m, points in zip(family, before):
            np.testing.assert_array_equal(np.array(m.points, dtype=float), points)


class ReadoutTest(unittest.TestCase):
    """左上实时读数：显示值 = 同一 τ 的闭式解；固定宽度、无 -0.00、各遍共用一个 y。"""

    def setUp(self):
        self.scene, self.axes = _scene_with_axes()
        self.pass_a = self.scene._build_pass(
            self.axes, scene.Z0_A, reference_history=True
        )
        self.pass_b = self.scene._build_pass(
            self.axes, scene.Z0_B, reference_history=False
        )

    @staticmethod
    def _drawn(readout):
        """按槽位上实际显示的字形重建读数文本（符号 + 个位 + 两位小数）。"""
        texts = []
        for slots in readout.fields:
            chars = [slot.char for slot in slots]
            texts.append(f"{chars[0]}{chars[1]}.{chars[2]}{chars[3]}")
        return tuple(texts)

    def _update_at(self, tau):
        self.scene.tau.set_value(tau)
        for p in (self.pass_a, self.pass_b):
            self.scene._update_pass(p)

    def test_readout_shows_the_current_coordinates_of_both_passes(self):
        for tau in SAMPLE_TAUS:
            self._update_at(tau)
            y = scene.reference(tau)
            expected_y = (scene.format_coordinate(y[0]), scene.format_coordinate(y[1]))
            for p in (self.pass_a, self.pass_b):
                self.assertEqual(self._drawn(p.readout_y), expected_y, msg=f"tau={tau}")
            for p, z0 in ((self.pass_a, scene.Z0_A), (self.pass_b, scene.Z0_B)):
                z = scene.flow(tau, z0)
                expected_z = (
                    scene.format_coordinate(z[0]),
                    scene.format_coordinate(z[1]),
                )
                self.assertEqual(self._drawn(p.readout_z), expected_z, msg=f"tau={tau}")

    def test_every_slot_draws_the_glyph_of_its_character(self):
        for tau in (0.0, 0.63, 1.7, scene.T):
            self._update_at(tau)
            for p in (self.pass_a, self.pass_b):
                for readout in (p.readout_y, p.readout_z):
                    for slots in readout.fields:
                        for slot in slots:
                            glyph = scene.glyph_pool()[slot.char]
                            np.testing.assert_allclose(
                                slot.mob.points - slot.mob.get_center(),
                                glyph.points - glyph.get_center(),
                                atol=1e-9,
                                err_msg=f"tau={tau} char={slot.char}",
                            )

    def test_readout_is_fixed_width_and_never_shows_negative_zero(self):
        self.assertEqual(scene.format_coordinate(0.0), "+0.00")
        self.assertEqual(scene.format_coordinate(-0.0), "+0.00")
        self.assertEqual(scene.format_coordinate(-0.0001), "+0.00")
        for value in (-2.31, -1.0, 0.004, 0.994, 1.0, 2.43, -0.005):
            self.assertRegex(scene.format_coordinate(value), r"^[+-]\d\.\d\d$")

    def test_y_readout_is_shared_and_z_readout_follows_each_sample(self):
        self._update_at(scene.T)
        self.assertEqual(
            self._drawn(self.pass_a.readout_y), self._drawn(self.pass_b.readout_y)
        )
        self.assertNotEqual(
            self._drawn(self.pass_a.readout_z), self._drawn(self.pass_b.readout_z)
        )


class LayoutTest(unittest.TestCase):
    """原点居中、各向同性：内容包络、网格、左上面板与轴名互不碰撞并落在画幅内。"""

    def setUp(self):
        self.scene, self.axes = _scene_with_axes()
        self.passes = tuple(self.scene._build_pass(self.axes, z0, reference_history=index == 0) for index, z0 in enumerate((scene.Z0_A, scene.Z0_B, scene.Z0_C)))
        self.panel = self.passes[0].panel
        self.grid = self.scene._build_grid(self.axes, self.panel)
        self.names = self.scene._build_axis_names(self.axes)

    def _content_envelope(self):
        circle = scene.EPSILON * scene.MODEL_SCALE
        xs, ys = [], []
        for tau in np.linspace(0.0, scene.T, 401):
            ref = np.array(self.axes.c2p(*scene.reference(tau)))
            xs += [ref[0] - circle, ref[0] + circle]
            ys += [ref[1] - circle, ref[1] + circle]
            for z0 in (scene.Z0_A, scene.Z0_B, scene.Z0_C):
                z = np.array(self.axes.c2p(*scene.flow(tau, z0)))
                xs.append(float(z[0]))
                ys.append(float(z[1]))
        pad = scene.STATE_R
        return (
            min(xs) - pad,
            max(xs) + pad,
            min(ys) - pad,
            max(ys) + pad,
        )

    @staticmethod
    def _box(mob):
        return (
            float(mob.get_left()[0]),
            float(mob.get_right()[0]),
            float(mob.get_bottom()[1]),
            float(mob.get_top()[1]),
        )

    def test_origin_is_centered_and_the_scale_is_isotropic(self):
        np.testing.assert_allclose(
            np.array(self.axes.c2p(0.0, 0.0)), scene.ORIGIN_SCENE, atol=1e-12
        )
        np.testing.assert_allclose(scene.ORIGIN_SCENE, np.zeros(3), atol=1e-12)
        x_unit = np.array(self.axes.c2p(1.0, 0.0)) - np.array(self.axes.c2p(0.0, 0.0))
        y_unit = np.array(self.axes.c2p(0.0, 1.0)) - np.array(self.axes.c2p(0.0, 0.0))
        self.assertAlmostEqual(float(x_unit[0]), scene.MODEL_SCALE, places=12)
        self.assertAlmostEqual(float(y_unit[1]), scene.MODEL_SCALE, places=12)
        self.assertAlmostEqual(float(x_unit[1]), 0.0, places=12)
        self.assertAlmostEqual(float(y_unit[0]), 0.0, places=12)

    def test_content_envelope_stays_inside_the_axes(self):
        left, right, bottom, top = self._content_envelope()
        axis_left = float(self.axes.c2p(scene.X_RANGE[0], 0.0)[0])
        axis_right = float(self.axes.c2p(scene.X_RANGE[1], 0.0)[0])
        axis_bottom = float(self.axes.c2p(0.0, scene.Y_RANGE[0])[1])
        axis_top = float(self.axes.c2p(0.0, scene.Y_RANGE[1])[1])
        self.assertGreater(left, axis_left)
        self.assertLess(right, axis_right)
        self.assertGreater(bottom, axis_bottom)
        self.assertLess(top, axis_top)

    def test_panel_keeps_curve_envelopes_clear_after_typography_growth(self):
        panel_left, panel_right, panel_bottom, panel_top = self._box(self.panel)
        radius = scene.EPSILON * scene.MODEL_SCALE

        def rect_circle_gap(center: np.ndarray, extent: float) -> float:
            """面板矩形到参考 ε 圆 / 扰动点的真实最短距离（场景单位）。"""
            dx = max(center[0] - panel_right, panel_left - center[0], 0.0)
            dy = max(center[1] - panel_top, panel_bottom - center[1], 0.0)
            return float(np.hypot(dx, dy)) - extent

        for tau in np.linspace(0.0, scene.T, 4001):
            reference = np.array(self.axes.c2p(*scene.reference(tau)))
            perturbed = np.array(self.axes.c2p(*scene.flow(tau, scene.Z0_A)))
            for center, extent in ((reference, radius), (perturbed, 0.0)):
                self.assertGreaterEqual(
                    rect_circle_gap(center, extent) + 1e-9,
                    0.14,
                    f"panel/orbit clearance at tau={tau}",
                )
        for mob in self.names:
            p_left, p_right, p_bottom, p_top = self._box(mob)
            self.assertTrue(
                p_right <= panel_left or p_left >= panel_right or p_top <= panel_bottom or p_bottom >= panel_top,
                msg="轴名与面板相交",
            )
        for axis in (self.axes.x_axis, self.axes.y_axis):
            xs = [axis.get_start()[0], axis.get_end()[0]]
            ys = [axis.get_start()[1], axis.get_end()[1]]
            self.assertTrue(
                max(xs) <= panel_left or min(xs) >= panel_right or max(ys) <= panel_bottom or min(ys) >= panel_top,
                msg="轴线与面板相交",
            )

    def test_panel_is_anchored_at_top_left_with_requested_margin(self):
        left, _, _, top = self._box(self.panel)
        self.assertAlmostEqual(left, -scene.FRAME_WIDTH / 2.0 + scene.PANEL_BUFF, places=6)
        self.assertAlmostEqual(top, scene.FRAME_HEIGHT / 2.0 - scene.PANEL_BUFF, places=6)

    def test_everything_fits_the_frame(self):
        half_width = scene.FRAME_WIDTH / 2.0
        half_height = scene.FRAME_HEIGHT / 2.0
        left, right, bottom, top = self._content_envelope()
        self.assertGreater(left, -half_width)
        self.assertLess(right, half_width)
        self.assertGreater(bottom, -half_height)
        self.assertLess(top, half_height)
        for mob in (self.panel, *self.names, self.axes):
            m_left, m_right, m_bottom, m_top = self._box(mob)
            self.assertGreater(m_left, -half_width, msg=type(mob).__name__)
            self.assertLess(m_right, half_width, msg=type(mob).__name__)
            self.assertGreater(m_bottom, -half_height, msg=type(mob).__name__)
            self.assertLess(m_top, half_height, msg=type(mob).__name__)

    def test_grid_has_half_unit_steps_and_avoids_the_panel(self):
        vertical, horizontal = set(), set()
        clearance = scene.GRID_CLEARANCE * scene.MODEL_SCALE
        panel_left, panel_right, panel_bottom, panel_top = self._box(self.panel)
        cut = (
            panel_left - clearance,
            panel_right + clearance,
            panel_bottom - clearance,
            panel_top + clearance,
        )
        for line in self.grid:
            start = np.array(line.get_start())
            end = np.array(line.get_end())
            if abs(start[0] - end[0]) < 1e-9:
                model = float(self.axes.p2c(start)[0])
                self.assertAlmostEqual(model * 2, round(model * 2), places=9)
                vertical.add(round(model, 6))
            else:
                self.assertLess(abs(start[1] - end[1]), 1e-9)
                model = float(self.axes.p2c(start)[1])
                self.assertAlmostEqual(model * 2, round(model * 2), places=9)
                horizontal.add(round(model, 6))
            self.assertTrue(
                max(start[0], end[0]) <= cut[0] + 1e-9
                or min(start[0], end[0]) >= cut[1] - 1e-9
                or max(start[1], end[1]) <= cut[2] + 1e-9
                or min(start[1], end[1]) >= cut[3] - 1e-9,
                msg=f"格线与面板相交: {start} → {end}",
            )
        self.assertEqual(vertical, {-3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0})
        self.assertEqual(horizontal, {-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0})

    def test_grid_segments_reach_frame_edges_except_at_panel_keepout(self):
        panel_left, panel_right, panel_bottom, panel_top = self._box(self.panel)
        margin = scene.GRID_CLEARANCE * scene.MODEL_SCALE
        cut_left, cut_right = panel_left - margin, panel_right + margin
        cut_bottom, cut_top = panel_bottom - margin, panel_top + margin
        vertical, horizontal = {}, {}
        for line in self.grid:
            start, end = line.get_start(), line.get_end()
            if abs(start[0] - end[0]) < 1e-9:
                vertical.setdefault(round(float(start[0]), 6), []).append((float(start[1]), float(end[1])))
            else:
                horizontal.setdefault(round(float(start[1]), 6), []).append((float(start[0]), float(end[0])))

        for coordinate, segments in vertical.items():
            expected = [(-5.4, 5.4)]
            if cut_left <= coordinate <= cut_right:
                expected = [(-5.4, cut_bottom), (cut_top, 5.4)]
            expected = [segment for segment in expected if segment[0] < segment[1]]
            np.testing.assert_allclose(sorted(segments), expected, atol=1e-6)
        for coordinate, segments in horizontal.items():
            expected = [(-7.2, 7.2)]
            if cut_bottom <= coordinate <= cut_top:
                expected = [(-7.2, cut_left), (cut_right, 7.2)]
            expected = [segment for segment in expected if segment[0] < segment[1]]
            np.testing.assert_allclose(sorted(segments), expected, atol=1e-6)

    def test_axes_reach_the_frame_edges_with_whole_tips(self):
        half_width = scene.FRAME_WIDTH / 2.0
        half_height = scene.FRAME_HEIGHT / 2.0
        left, right, bottom, top = self._box(self.axes)
        for gap in (
            half_width - right,
            half_width + left,
            half_height - top,
            half_height + bottom,
        ):
            self.assertGreater(gap, 0.05, msg="箭尖被画幅裁切")
            self.assertLessEqual(gap, 0.25, msg="轴没有延伸到画幅近边")

    def test_axis_names_sit_inside_the_frame_clear_of_axes_and_content(self):
        half_width = scene.FRAME_WIDTH / 2.0
        half_height = scene.FRAME_HEIGHT / 2.0
        x_name, y_name = (self._box(name) for name in self.names)
        for box in (x_name, y_name):
            self.assertGreater(box[0], -half_width)
            self.assertLess(box[1], half_width)
            self.assertGreater(box[2], -half_height)
            self.assertLess(box[3], half_height)
        # x_1 在 x 轴右段下方、x_2 在 y 轴上方左侧：整块字框不压轴线、不骑箭尖
        self.assertLess(x_name[3], 0.0)
        self.assertGreater(x_name[0], 0.0)
        self.assertLess(y_name[1], 0.0)
        self.assertGreater(y_name[2], 0.0)
        for name_box, axis in zip((x_name, y_name), (self.axes.x_axis, self.axes.y_axis)):
            tip_box = self._box(axis.get_tip())
            self.assertFalse(
                name_box[0] < tip_box[1]
                and name_box[1] > tip_box[0]
                and name_box[2] < tip_box[3]
                and name_box[3] > tip_box[2],
                msg="轴名压到箭尖",
            )
        # 安静位置：轴名在运动内容（轨迹 ∪ ε 圆）包络之外
        _, env_right, _, env_top = self._content_envelope()
        self.assertGreater(x_name[0], env_right)
        self.assertGreater(y_name[2], env_top)

    def test_panel_carries_the_system_equations_and_both_readouts(self):
        strings = {
            part
            for mob in self.panel.get_family()
            if isinstance(mob, scene.MathTex)
            for part in mob.tex_strings
        }
        for equation in scene.SYSTEM_EQUATIONS_TEX:
            self.assertIn(equation, strings)
        self.assertIn(r"y(\tau)", strings)
        self.assertIn(r"z(\tau)", strings)


class FrameResetTest(unittest.TestCase):
    """Synchronous scene rebuilds remove the prior pass without scheduling a blank interval."""

    def test_clear_frame_removes_all_current_mobjects_synchronously(self):
        s, axes = _scene_with_axes()
        p = s._build_pass(axes, scene.Z0_A, reference_history=True)
        s.add(p.group)
        old_mobjects = tuple(s.mobjects)
        s._clear_frame()
        self.assertEqual(s.mobjects, [])
        self.assertEqual(old_mobjects, (p.group,))

    def test_construct_schedules_only_replay_phases_without_cut_waits(self):
        from types import SimpleNamespace

        s = scene.M03ContinuousDependence()
        events = []
        passes = iter((SimpleNamespace(group=scene.VGroup(), panel=scene.VGroup()), SimpleNamespace(group=scene.VGroup(), panel=scene.VGroup()), SimpleNamespace(group=scene.VGroup(), panel=scene.VGroup())))
        s._build_axes = lambda: scene.Axes()
        s._build_axis_names = lambda axes: scene.VGroup()
        s._build_pass = lambda axes, z0, reference_history: next(passes)
        s._build_grid = lambda axes, panel: scene.VGroup()
        s._activate = lambda p: events.append(("activate", p))
        s._freeze_pass = lambda p: scene.VGroup()
        s.add = lambda *mobjects: events.append(("add",))
        s._clear_frame = lambda: events.append(("clear",))
        s.wait = lambda duration=1.0, *args, **kwargs: events.append(("wait", duration))
        s._play_pass = lambda hold: events.append(("play-pass", hold))

        s.construct()

        self.assertEqual(
            [event for event in events if event[0] == "wait"],
            [("wait", scene.A_STATIC_RUN), ("wait", scene.B_STATIC_RUN), ("wait", scene.C_STATIC_RUN)],
        )
        self.assertEqual(
            [event[0] for event in events],
            ["activate", "add", "wait", "play-pass", "clear", "activate", "add", "wait", "play-pass", "clear", "activate", "add", "wait", "play-pass"],
        )


class TimelineTest(unittest.TestCase):
    """Replay phases touch directly; each replay still covers the same τ window."""

    FPS = 30.0

    def test_each_pass_covers_the_same_window_in_whole_frames(self):
        self.assertAlmostEqual(scene.TAU_PER_SECOND * scene.MOTION_RUN, scene.T, places=12)
        phases = (scene.A_STATIC_RUN, scene.MOTION_RUN, scene.A_HOLD_RUN,
            scene.B_STATIC_RUN, scene.MOTION_RUN, scene.B_HOLD_RUN,
            scene.C_STATIC_RUN, scene.MOTION_RUN, scene.C_HOLD_RUN)
        for duration in phases:
            self.assertAlmostEqual(duration * self.FPS, round(duration * self.FPS), places=9)
        self.assertAlmostEqual(sum(phases), scene.FILM_END, places=12)
        self.assertEqual(round(scene.FILM_END * self.FPS), 438)
        self.assertAlmostEqual(scene.B_START, 5.2)
        self.assertAlmostEqual(scene.B_MOTION_START, 5.7)
        self.assertAlmostEqual(scene.B_MOTION_END, 9.2)
        self.assertAlmostEqual(scene.C_START, 9.9)
        self.assertAlmostEqual(scene.C_MOTION_START, 10.4)
        self.assertAlmostEqual(scene.C_MOTION_END, 13.9)
        self.assertAlmostEqual(scene.FILM_END, 14.6)


if __name__ == "__main__":
    unittest.main()
