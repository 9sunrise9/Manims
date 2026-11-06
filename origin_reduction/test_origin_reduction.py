"""Behavioral contract tests for the origin-reduction scene.

The suite loads the shipped scene source (``origin_reduction.py``) and asserts the
mathematical and on-screen behaviour it promises: the single camera-equivalent
translation, the centered display chart frame with tips inside the safe inset, the
translating old-axis ghost, the full-viewport grid that is cut around text quiet
zones instead of covered by an opaque panel, the frozen morph clock, the shared
motion clock, the real past history, the token-level MathTex matching lifecycle, and
the fact that the film does not end on a blank frame.

Run from the repository root:
    /opt/miniconda3/bin/python -m unittest origin_reduction/test_origin_reduction.py
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from manim import AnimationGroup, MathTex, Scene, Transform, ValueTracker, config, linear
from manim.animation.animation import prepare_animation

_MEDIA_ROOT = Path(__file__).with_name("media")
config.media_dir = str(_MEDIA_ROOT)
config.video_dir = str(_MEDIA_ROOT / "videos")
config.images_dir = str(_MEDIA_ROOT / "images")
config.text_dir = str(_MEDIA_ROOT / "texts")
config.tex_dir = str(_MEDIA_ROOT / "Tex")
_SPEC = importlib.util.spec_from_file_location("origin_scene_module", Path(__file__).with_name("origin_reduction.py"))
scene = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = scene
_SPEC.loader.exec_module(scene)

ETA_SAMPLES = (0.0, 0.25, 0.5, 0.75, 1.0)
X_STAR_SCENE = np.array([*scene.X_STAR, 0.0])


def opacity_of(mobject) -> float:
    """Largest visible opacity among family members that actually carry points.

    MathTexPart containers have no points but can retain stroke opacity; counting them
    would report an invisible MathTex as visible. Only point-bearing members render.
    """
    values = []
    for member in mobject.get_family():
        if member.get_num_points() == 0:
            continue
        for getter in ("get_fill_opacity", "get_stroke_opacity"):
            try:
                values.append(float(getattr(member, getter)()))
            except (AttributeError, IndexError, ValueError):
                continue
    return max(values) if values else 0.0


def bbox_of(mobject) -> tuple[float, float, float, float]:
    return (
        float(mobject.get_left()[0]),
        float(mobject.get_right()[0]),
        float(mobject.get_bottom()[1]),
        float(mobject.get_top()[1]),
    )


# Manim 的 put_start_and_end_on 经缩放/旋转实现，端点回舍量实测 ≤ 7e-16 场景单位；
# 只有真正穿入安静区超过该数值容差才算裁切缺陷，贴边/回舍不算。
GEOMETRY_EPS = 1e-9


def segment_hits_box(segment, box) -> bool:
    """轴对齐线段是否以超过浮点容差的长度穿入安静区（贴边不算进入）。"""
    start, end = np.array(segment.get_start()), np.array(segment.get_end())
    if abs(float(start[0] - end[0])) <= 1e-12:  # 竖线
        fixed = 0.5 * float(start[0] + end[0])
        low, high = sorted((float(start[1]), float(end[1])))
        overlap = min(high, box[3]) - max(low, box[2])
        return box[0] + GEOMETRY_EPS < fixed < box[1] - GEOMETRY_EPS and overlap > GEOMETRY_EPS
    fixed = 0.5 * float(start[1] + end[1])
    low, high = sorted((float(start[0]), float(end[0])))
    overlap = min(high, box[1]) - max(low, box[0])
    return box[2] + GEOMETRY_EPS < fixed < box[3] - GEOMETRY_EPS and overlap > GEOMETRY_EPS


# ── 模型与时钟契约 ──────────────────────────────────────────────────────────
class ModelContractTest(unittest.TestCase):
    def test_exact_flow_matches_matrix_exponential(self):
        for tau in np.linspace(0.0, scene.TAU_END, 13):
            np.testing.assert_allclose(scene.flow_z(tau), expm(scene.A_MATRIX * tau) @ scene.Z0, atol=1e-12)
            np.testing.assert_allclose(
                scene.flow_x(tau, scene.X_STAR + scene.Z0), scene.X_STAR + scene.flow_z(tau), atol=1e-12
            )

    def test_equilibrium_is_fixed_and_centered_by_the_single_translation(self):
        np.testing.assert_allclose(scene.field(scene.X_STAR), np.zeros(2), atol=1e-15)
        for tau in np.linspace(0.0, scene.TAU_END, 5):
            np.testing.assert_allclose(scene.flow_x(tau, scene.X_STAR), scene.X_STAR, atol=1e-15)
        for eta in ETA_SAMPLES:
            np.testing.assert_allclose(
                scene.to_scene(scene.X_STAR, eta),
                scene.ORIGIN_SCENE + (1.0 - eta) * scene.MODEL_SCALE * X_STAR_SCENE,
                atol=1e-12,
            )
        np.testing.assert_allclose(scene.to_scene((0.0, 0.0), 0.0), scene.ORIGIN_SCENE, atol=1e-12)
        np.testing.assert_allclose(scene.to_scene(scene.X_STAR, 1.0), scene.ORIGIN_SCENE, atol=1e-12)

    def test_screen_map_is_one_isometric_translation(self):
        rng = np.random.default_rng(11)
        dx = scene.to_scene((1.0, 0.0)) - scene.to_scene((0.0, 0.0))
        dy = scene.to_scene((0.0, 1.0)) - scene.to_scene((0.0, 0.0))
        self.assertAlmostEqual(float(np.linalg.norm(dx)), float(np.linalg.norm(dy)), places=12)
        self.assertAlmostEqual(float(np.dot(dx, dy)), 0.0, places=12)
        for eta in ETA_SAMPLES:
            for _ in range(6):
                p, q = rng.uniform(-3.0, 3.0, size=(2, 2))
                np.testing.assert_allclose(
                    scene.to_scene(p, eta) - scene.to_scene(q, eta),
                    scene.MODEL_SCALE * np.append(p - q, 0.0),
                    atol=1e-12,
                )
            # 只发生一次平移：屏幕位移与 eta 无关，且恰为 -eta·S·x*。
            np.testing.assert_allclose(
                scene.to_scene((0.0, 0.0), eta) - scene.to_scene((0.0, 0.0), 0.0),
                -eta * scene.MODEL_SCALE * X_STAR_SCENE,
                atol=1e-12,
            )

    def test_pushforward_field_and_no_chart_velocity(self):
        rng = np.random.default_rng(7)
        for eta in ETA_SAMPLES:
            for w in rng.uniform(-2.0, 2.0, size=(6, 2)):
                np.testing.assert_allclose(
                    scene.pushforward_field(eta, w), scene.field(w + eta * scene.X_STAR), atol=1e-14
                )
        h = 1e-6
        frozen = scene.X_STAR + scene.flow_z(0.4)
        for eta in (0.2, 0.5, 0.8):
            derivative = (scene.to_scene(frozen, eta + h) - scene.to_scene(frozen, eta - h)) / (2 * h)
            np.testing.assert_allclose(derivative, -scene.MODEL_SCALE * X_STAR_SCENE, atol=1e-7)

    def test_two_clocks_with_concurrent_derivation(self):
        self.assertEqual(scene.MORPH_RUN, 6.0)
        self.assertEqual(scene.SUBSTITUTION_RUN + scene.SIMPLIFICATION_RUN, 4.0)
        self.assertEqual(scene.MOTION_RUN, 6.0)
        self.assertAlmostEqual(scene.FILM_END, 14.3)
        self.assertAlmostEqual(scene.FILM_END * 30, 429)
        self.assertAlmostEqual(scene.eta_of_s(scene.MORPH_START), 0.0)
        self.assertAlmostEqual(scene.eta_of_s(scene.MORPH_START + 3.0), 0.5)
        self.assertAlmostEqual(scene.eta_of_s(scene.MORPH_END), 1.0)
        for s in (0.0, scene.MORPH_START, scene.MORPH_START + 3.0, scene.MORPH_END):
            self.assertAlmostEqual(scene.tau_of_s(s), 0.0)
        self.assertAlmostEqual(scene.TAU_PER_SECOND, 0.4)
        self.assertAlmostEqual(scene.tau_of_s(scene.MOTION_END), scene.TAU_END)
        self.assertAlmostEqual(scene.tau_of_s(scene.HOLD_END), scene.TAU_END)

# ── 画面几何（生产 builder + 生产逐帧同步）────────────────────────────────
class _StubCamera:
    use_z_index = True

    def __init__(self) -> None:
        self.background_color = None


class _StubRenderer:
    def __init__(self) -> None:
        self.camera = _StubCamera()


def _bare_scene() -> scene.OriginReduction:
    obj = scene.OriginReduction.__new__(scene.OriginReduction)
    obj.mobjects = []
    obj.foreground_mobjects = []
    obj.moving_mobjects = []
    obj.meshes = []
    obj.renderer = _StubRenderer()
    obj.eta = ValueTracker(0.0)
    obj.tau = ValueTracker(0.0)
    obj._build_scene()
    return obj


class GeometryContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = _bare_scene()

    def at(self, eta: float, tau: float = 0.0) -> None:
        self.s.eta.set_value(eta)
        self.s.tau.set_value(tau)
        self.s._sync_frame()

    def test_main_axes_are_centered_and_never_move(self):
        for eta in ETA_SAMPLES:
            self.at(eta)
            np.testing.assert_allclose(np.array(self.s.main_axes.get_center()), scene.ORIGIN_SCENE, atol=1e-9)
            for index, (p, q) in enumerate((((scene.X_RANGE[0], 0.0), (scene.X_RANGE[1], 0.0)),
                                            ((0.0, scene.Y_RANGE[0]), (0.0, scene.Y_RANGE[1])))):
                axis = self.s.main_axes[index]
                np.testing.assert_allclose(np.array(axis.get_start()), scene.to_scene(p), atol=1e-9)
                np.testing.assert_allclose(np.array(axis.get_end()), scene.to_scene(q), atol=1e-9)
            self.assertAlmostEqual(opacity_of(self.s.main_axes), 1.0)
        self.assertNotIn(self.s.main_axes, self.s.old_frame.get_family())
        self.at(0.0)

    def test_axis_labels_are_phase_correct_and_hidden_during_morph(self):
        self.at(0.0)
        self.assertAlmostEqual(opacity_of(self.s.initial_labels), 1.0)
        self.assertAlmostEqual(opacity_of(self.s.final_labels), 0.0)
        self.assertEqual(tuple(label.tex_string for label in self.s.initial_labels), (r"x_1", r"x_2"))
        self.assertEqual(tuple(label.tex_string for label in self.s.final_labels), (r"x_1", r"x_2"))
        self.assertGreater(len(self.s.final_label_bars), 0)
        for eta in (0.25, 0.5, 0.75):
            self.at(eta)
            self.assertAlmostEqual(opacity_of(self.s.initial_labels), 0.0)
            self.assertAlmostEqual(opacity_of(self.s.final_labels), 0.0)
        self.at(1.0)
        self.assertAlmostEqual(opacity_of(self.s.initial_labels), 0.0)
        self.assertAlmostEqual(opacity_of(self.s.final_labels), 1.0)
        # 标签锚定在固定居中的主轴端点，而不是随纸面平移。
        self.at(0.0)
        np.testing.assert_allclose(
            np.array(self.s.initial_labels[0].get_left()), np.array(self.s.final_labels[0].get_left()), atol=1e-12
        )
        np.testing.assert_allclose(
            np.array(self.s.initial_labels[1].get_bottom()), np.array(self.s.final_labels[1].get_bottom()), atol=1e-12
        )
        # 轴名在轴端内侧：不越过箭尖，也不越过画幅边缘。
        self.assertLess(float(self.s.initial_labels[0].get_right()[0]), float(self.s.main_axes[0].get_end()[0]))
        self.assertLess(float(self.s.initial_labels[1].get_top()[1]), float(self.s.main_axes[1].get_end()[1]))
        for label in (*self.s.initial_labels, *self.s.final_labels):
            self.assertGreaterEqual(float(label.get_left()[0]), -scene.FRAME_WIDTH / 2)
            self.assertLessEqual(float(label.get_right()[0]), scene.FRAME_WIDTH / 2)
            self.assertGreaterEqual(float(label.get_bottom()[1]), -scene.FRAME_HEIGHT / 2)
            self.assertLessEqual(float(label.get_top()[1]), scene.FRAME_HEIGHT / 2)

    def test_vertical_axis_label_clears_the_arrow_tip_including_bar(self):
        tip = bbox_of(self.s.main_axes[1].tip)
        bars = [line for line, part in self.s.label_bar_pairs
                if part in self.s.final_labels[1].get_family()]
        self.assertGreater(len(bars), 0)
        for eta, label in ((0.0, self.s.initial_labels[1]), (1.0, self.s.final_labels[1])):
            self.at(eta)
            box = bbox_of(label)
            for bar in bars:
                part = bbox_of(bar)
                box = (min(box[0], part[0]), max(box[1], part[1]),
                       min(box[2], part[2]), max(box[3], part[3]))
            self.assertGreaterEqual(tip[0] - box[1], scene.AXIS_LABEL_GAP - 1e-6)
        # 水平轴名保持原位：右缘仍停在箭尖内侧的既有净空处。
        x1 = self.s.initial_labels[0]
        self.assertAlmostEqual(
            float(x1.get_right()[0]),
            float(self.s.main_axes[0].get_end()[0]) - scene.AXIS_TIP - scene.AXIS_LABEL_GAP,
            places=9,
        )
        self.at(0.0)

    @staticmethod
    def _first_visible_ghost_start(entry) -> np.ndarray:
        piece = next(segment for segment in entry[4] if segment.get_stroke_opacity() > 0.0)
        return np.array(piece.get_start())

    def test_ghost_dashes_keep_the_physical_source_translation(self):
        self.at(0.0)
        self.assertAlmostEqual(opacity_of(self.s.ghost_axes), 1.0)
        self.assertGreater(len(self.s.ghost_axes[0]), 1)
        self.assertGreater(len(self.s.ghost_axes[1]), 1)
        np.testing.assert_allclose(
            np.array(self.s.ghost_axes[0][0].get_start()), np.array(self.s.main_axes[0].get_start()), atol=1e-9
        )
        first = self.s._ghost_pool[0]
        base = self._first_visible_ghost_start(first)
        for eta in (1.0 / 3.0, 0.5, 1.0):
            self.at(eta)
            shift = -eta * scene.MODEL_SCALE * X_STAR_SCENE
            np.testing.assert_allclose(self._first_visible_ghost_start(first) - base, shift, atol=1e-9)
            np.testing.assert_allclose(np.array(self.s.main_axes.get_center()), scene.ORIGIN_SCENE, atol=1e-9)
        self.at(0.0)

    def test_ghost_dash_phase_is_attached_to_the_physical_source(self):
        cycle = scene.DASH_ON + scene.DASH_OFF
        for orientation, low_point, high_point in (
            ("horizontal", (scene.X_RANGE[0], 0.0), (scene.X_RANGE[1], 0.0)),
            ("vertical", (0.0, scene.Y_RANGE[0]), (0.0, scene.Y_RANGE[1])),
        ):
            varying = 0 if orientation == "horizontal" else 1
            start = float(scene.to_scene(low_point)[varying])
            end = float(scene.to_scene(high_point)[varying])
            entries = [entry for entry in self.s._ghost_pool if entry[0] == orientation]
            self.assertGreater(len(entries), 0)
            for index, entry in enumerate(entries):
                self.assertAlmostEqual(entry[2], start + index * cycle, places=9)
                self.assertAlmostEqual(entry[3], min(start + index * cycle + scene.DASH_ON, end), places=9)
                self.assertEqual(len(entry[4]), scene.GHOST_MAX_PIECES)

    def test_ghost_dashes_are_clipped_clear_of_every_text_quiet_box(self):
        samples = ((1.0 / 3.0, 0.0), (0.0, 0.0), (0.5, 0.0), (2.0 / 3.0, 0.0), (1.0, 0.0),
                   (1.0, 0.6), (1.0, 1.2), (1.0, scene.TAU_END))
        for eta, tau in samples:
            with self.subTest(eta=eta, tau=tau):
                self.at(eta, tau)
                boxes = self.s._quiet_boxes()
                for entry in self.s._ghost_pool:
                    for segment in entry[4]:
                        if segment.get_stroke_opacity() <= 0.0:
                            continue
                        for quiet in boxes:
                            self.assertFalse(segment_hits_box(segment, quiet))
        self.at(0.0)

    def test_ghost_dashes_clear_the_second_substituted_row_at_3_3_seconds(self):
        """P2 回归：s=3.3（eta=1/3）时竖虚线不得插进代入式第二行的 - 与 1) 之间。"""
        self.at(1.0 / 3.0, 0.0)
        quiet = scene._pad_box(bbox_of(self.s.substituted_eq[1]), scene.GRID_KEEPOUT_BUFF)
        for entry in self.s._ghost_pool:
            for segment in entry[4]:
                if segment.get_stroke_opacity() <= 0.0:
                    continue
                self.assertFalse(segment_hits_box(segment, quiet))

    def test_paper_state_and_equilibrium_share_one_translation(self):
        self.at(0.0)
        ghost_entry = self.s._ghost_pool[0]
        ghost_base = self._first_visible_ghost_start(ghost_entry)
        first_line = self.s._grid_pool[0]
        grid_base = np.array([first_line[1], first_line[2], 0.0])
        base_state = np.array(self.s.state_dot.get_center())
        base_equilibrium = np.array(self.s.equilibrium.get_center())
        shift = -0.5 * scene.MODEL_SCALE * X_STAR_SCENE
        self.at(0.5)
        np.testing.assert_allclose(self._first_visible_ghost_start(ghost_entry) - ghost_base, shift, atol=1e-9)
        np.testing.assert_allclose(np.array(self.s.state_dot.get_center()) - base_state, shift, atol=1e-9)
        np.testing.assert_allclose(np.array(self.s.equilibrium.get_center()) - base_equilibrium, shift, atol=1e-9)
        # 网格端点同样来自这个平移；不按重切后的网格包围盒中心判定。
        segment = next(piece for piece in first_line[4] if piece.get_stroke_opacity() > 0.0)
        np.testing.assert_allclose(np.array(segment.get_start()) - grid_base, shift, atol=1e-9)
        self.at(0.0)

    def test_state_equilibrium_and_current_position_follow_the_flow(self):
        for tau in (0.0, 0.6, 1.2, scene.TAU_END):
            self.at(1.0, tau)
            np.testing.assert_allclose(
                np.array(self.s.state_dot.get_center()),
                scene.to_scene(scene.X_STAR + scene.flow_z(tau), 1.0),
                atol=1e-9,
            )
            np.testing.assert_allclose(np.array(self.s.equilibrium.get_center()), scene.ORIGIN_SCENE, atol=1e-9)
            self.assertAlmostEqual(
                float(np.linalg.norm(np.array(self.s.state_dot.get_center()) - np.array(self.s.equilibrium.get_center()))),
                float(np.linalg.norm(scene.flow_z(tau))) * scene.MODEL_SCALE,
                places=9,
            )
        self.at(0.0)

    def test_arrow_starts_at_state_and_follows_true_field(self):
        for tau in (0.0, 0.6, 1.2, 1.8, scene.TAU_END):
            self.at(1.0, tau)
            z = scene.flow_z(tau)
            expected = scene.field(scene.X_STAR + z)
            expected = expected / np.linalg.norm(expected)
            start = np.array(self.s.arrow.get_start())
            end = np.array(self.s.arrow.get_end())
            np.testing.assert_allclose(start, np.array(self.s.state_dot.get_center()), atol=1e-9)
            self.assertAlmostEqual(float(np.linalg.norm(end - start)), scene.ARROW_LENGTH, places=9)
            np.testing.assert_allclose((end - start) / np.linalg.norm(end - start), np.append(expected, 0.0), atol=1e-9)
        self.at(0.0)

    def test_arrow_keeps_direction_during_morph(self):
        self.at(0.0, 0.0)
        direction_zero = np.array(self.s.arrow.get_end()) - np.array(self.s.arrow.get_start())
        self.at(0.6, 0.0)
        direction_mid = np.array(self.s.arrow.get_end()) - np.array(self.s.arrow.get_start())
        np.testing.assert_allclose(
            direction_mid / np.linalg.norm(direction_mid),
            direction_zero / np.linalg.norm(direction_zero),
            atol=1e-9,
        )
        self.at(0.0)

    def test_no_history_before_motion_starts(self):
        self.at(1.0, 1.2)
        self.at(1.0, 0.0)
        for segment in self.s.tail:
            self.assertEqual(segment.get_stroke_opacity(), 0.0)

    def test_tail_is_the_exact_elapsed_past(self):
        for tau in (0.5, 1.2, scene.TAU_END):
            self.at(1.0, tau)
            t0 = max(0.0, tau - scene.TAIL_WINDOW)
            times = np.linspace(t0, tau, scene.TAIL_SEGMENTS + 1)
            expected = np.array([scene.to_scene(scene.X_STAR + scene.flow_z(t), 1.0) for t in times])
            for index, segment in enumerate(self.s.tail):
                np.testing.assert_allclose(np.array(segment.get_start()), expected[index], atol=1e-9)
                np.testing.assert_allclose(np.array(segment.get_end()), expected[index + 1], atol=1e-9)
                self.assertGreater(segment.get_stroke_opacity(), 0.0)
            np.testing.assert_allclose(
                np.array(self.s.tail[0].get_start()), scene.to_scene(scene.X_STAR + scene.Z0, 1.0), atol=1e-9
            )
            np.testing.assert_allclose(
                np.array(self.s.tail[-1].get_end()), np.array(self.s.state_dot.get_center()), atol=1e-9
            )
        self.at(0.0)

    def test_equations_are_two_single_line_math_rows(self):
        rows = (*self.s.physical_eq, *self.s.substituted_eq, *self.s.simplified_eq)
        self.assertEqual(len(rows), 6)
        for rows_in_system in (self.s.physical_eq, self.s.substituted_eq, self.s.simplified_eq):
            self.assertEqual(len(rows_in_system), 2)
            for row in rows_in_system:
                self.assertIsInstance(row, MathTex)
                self.assertGreater(len(row.submobjects), 1)
                self.assertAlmostEqual(row.font_size, scene.EQUATION_FONT_SIZE, places=2)
        self.assertIn(r"x_1", self.s.physical_eq[0].tex_strings)
        self.assertIn(r"x_2", self.s.physical_eq[0].tex_strings)
        self.assertIn(r"x_1", self.s.substituted_eq[0].tex_strings)
        self.assertIn("+2", self.s.substituted_eq[0].tex_strings)
        self.assertIn("-2", self.s.substituted_eq[0].tex_strings)
        self.assertIn("+1", self.s.substituted_eq[0].tex_strings)
        self.assertIn("-1", self.s.substituted_eq[0].tex_strings)
        self.assertIn(r"x_1", self.s.simplified_eq[0].tex_strings)
        self.assertNotIn("[", self.s.simplified_eq[0].tex_strings)
        self.assertEqual(tuple(self.s.relation_cue.tex_strings), (r"\bar{x}", "=", "x", "-", "x^*"))
        self.assertAlmostEqual(self.s.relation_cue.font_size, scene.RELATION_FONT_SIZE, places=2)

    def test_equation_rows_remain_left_aligned_and_consistently_pitched(self):
        left = -scene.FRAME_WIDTH / 2 + scene.EQUATION_MARGIN
        top = scene.FRAME_HEIGHT / 2 - scene.EQUATION_MARGIN
        for system in (self.s.physical_eq, self.s.substituted_eq, self.s.simplified_eq):
            for index, row in enumerate(system):
                self.assertAlmostEqual(float(row.get_left()[0]), left, places=9)
                self.assertAlmostEqual(float(row.get_top()[1]), top - index * scene.ROW_PITCH, places=9)
        self.assertAlmostEqual(float(self.s.relation_cue.get_left()[0]), left, places=9)

    def test_formula_quiet_box_covers_every_equation_stage_bar_and_cue(self):
        # 网格是裁切而不是白底板：安静区必须覆盖三阶段方程、bar 和关系式。
        self.assertFalse(hasattr(self.s, "equation_backing"))
        box = self.s.formula_quiet
        for mobject in (*self.s._equation_mobjects(), *self.s.bar_sets):
            part = bbox_of(mobject)
            self.assertLessEqual(box[0], part[0])
            self.assertGreaterEqual(box[1], part[1])
            self.assertLessEqual(box[2], part[2])
            self.assertGreaterEqual(box[3], part[3])

    def test_axis_label_quiet_boxes_cover_both_label_sets(self):
        self.assertEqual(len(self.s.axis_label_quiet), 2)
        for index, box in enumerate(self.s.axis_label_quiet):
            for mobject in (self.s.initial_labels[index], self.s.final_labels[index]):
                part = bbox_of(mobject)
                self.assertLessEqual(box[0], part[0])
                self.assertGreaterEqual(box[1], part[1])
                self.assertLessEqual(box[2], part[2])
                self.assertGreaterEqual(box[3], part[3])
            bars = [line for line, part in self.s.label_bar_pairs
                    if part in self.s.final_labels[index].get_family()]
            self.assertGreater(len(bars), 0)
            for bar in bars:
                part = bbox_of(bar)
                self.assertLessEqual(box[0], part[0])
                self.assertGreaterEqual(box[1], part[1])
                self.assertLessEqual(box[2], part[2])
                self.assertGreaterEqual(box[3], part[3])

    def test_derivation_uses_two_row_token_matching(self):
        chain = self.s._build_derivation_chain()
        self.assertEqual(len(chain.stages), 2)
        self.assertEqual([duration for _, duration in chain.stages], [2.0, 2.0])
        for stage, _ in chain.stages:
            self.assertIsInstance(stage, AnimationGroup)
            self.assertEqual(len(stage.animations), 2)
            for matcher in stage.animations:
                self.assertIsInstance(matcher, scene._TokenMatching)
                self.assertTrue(any(type(animation) is Transform for animation in matcher.animations))
        substitution = chain.stages[0][0].animations[0]
        simplification = chain.stages[1][0].animations[0]
        self.assertIs(substitution.source, self.s.physical_eq[0])
        self.assertIs(substitution.target, self.s.substituted_eq[0])
        self.assertIs(simplification.source, self.s.substituted_eq[0])
        self.assertIs(simplification.target, self.s.simplified_eq[0])
        self.assertIn("+2", self.s.substituted_eq[0].tex_strings)
        self.assertIn("-1", self.s.substituted_eq[0].tex_strings)

    def test_readouts_show_current_display_coordinates(self):
        for eta, tau in ((0.0, 0.0), (0.5, 0.0), (1.0, 0.0), (1.0, scene.TAU_END)):
            self.at(eta, tau)
            equilibrium = (1.0 - eta) * scene.X_STAR
            state = scene.X_STAR + scene.flow_z(tau) - eta * scene.X_STAR
            expected = []
            for pair in (equilibrium, state):
                components = []
                for value in pair:
                    sign = "+" if value >= 0.0 else "-"
                    components.append(f"{sign}{abs(value):.{scene.READOUT_DECIMALS}f}")
                expected.append(f"({components[0]},{components[1]})")
            actual = [_visible_readout(cells) for cells in self.s.readout_cells]
            self.assertEqual(actual, expected)

    def test_readout_slots_do_not_jitter_when_values_change_sign(self):
        self.at(1.0, 0.0)
        widths = [float(value.width) for value in self.s.readout_values]
        self.at(1.0, scene.TAU_END)
        for value, width in zip(self.s.readout_values, widths):
            self.assertAlmostEqual(float(value.width), width, places=9)

    def test_readouts_follow_marker_relative_offsets(self):
        for eta, tau in ((0.0, 0.0), (0.5, 0.0), (1.0, 0.0), (1.0, 1.2), (1.0, scene.TAU_END)):
            self.at(eta, tau)
            state_offset = (scene.READOUT_STATE_OPENING_OFFSET if eta < 0.18
                            else scene.READOUT_STATE_LEFT_OFFSET if tau >= 1.3
                            else scene.READOUT_STATE_RIGHT_OFFSET)
            expected = (self.s.equilibrium.get_center() + scene.READOUT_EQUILIBRIUM_OFFSET,
                        self.s.state_dot.get_center() + state_offset)
            for index, anchor in enumerate(expected):
                np.testing.assert_allclose(self.s.readout_anchors[index], anchor, atol=1e-9)
                widths = [scene.READOUT_CELL_WIDTHS[cell] for cell in scene.READOUT_CELLS]
                cursor = anchor[0] - (sum(widths) + scene.READOUT_CELL_BUFF * (len(widths) - 1)) / 2
                for cell, width in zip(scene.READOUT_CELLS, widths):
                    visible = [glyph for glyph in self.s.readout_cells[index][cell] if opacity_of(glyph) > 0.5]
                    self.assertEqual(len(visible), 1)
                    self.assertAlmostEqual(float(visible[0].get_center()[0]), cursor + width / 2, places=6)
                    cursor += width + scene.READOUT_CELL_BUFF
                box = bbox_of(self.s.readout_values[index])
                self.assertGreater(box[0], -scene.FRAME_WIDTH / 2)
                self.assertLess(box[1], scene.FRAME_WIDTH / 2)
                self.assertGreater(box[2], -scene.FRAME_HEIGHT / 2)
                self.assertLess(box[3], scene.FRAME_HEIGHT / 2)
        self.assertFalse(hasattr(self.s, "readout_leaders"))
        self.assertFalse(hasattr(self.s, "readout_backing"))

    def test_x_star_identifier_follows_equilibrium(self):
        for eta in (0.0, 0.5, 1.0):
            self.at(eta)
            np.testing.assert_allclose(self.s.x_star_label.get_center(),
                                       self.s.equilibrium.get_center() + scene.READOUT_X_STAR_OFFSET,
                                       atol=1e-9)
        self.assertEqual(tuple(self.s.x_star_label.tex_strings), (r"x^*",))

    def test_x_star_identifier_is_nearest_to_equilibrium_during_motion(self):
        for tau in (0.0, 0.6, 1.2, 1.8, scene.TAU_END):
            with self.subTest(tau=tau):
                self.at(1.0, tau)
                label_center = self.s.x_star_label.get_center()
                equilibrium_distance = np.linalg.norm(label_center - self.s.equilibrium.get_center())
                state_distance = np.linalg.norm(label_center - self.s.state_dot.get_center())
                self.assertLess(equilibrium_distance, state_distance)

    def test_main_axis_tips_are_complete_inside_the_safe_inset(self):
        x_axis, y_axis = self.s.main_axes[0], self.s.main_axes[1]
        for axis in (x_axis, y_axis):
            self.assertTrue(axis.has_tip())
            self.assertFalse(axis.has_start_tip())
        self.assertAlmostEqual(float(x_axis.get_right()[0]), scene.FRAME_WIDTH / 2 - scene.AXIS_END_INSET, places=9)
        self.assertAlmostEqual(float(y_axis.get_top()[1]), scene.FRAME_HEIGHT / 2 - scene.AXIS_END_INSET, places=9)
        self.assertGreaterEqual(float(x_axis.get_left()[0]), -scene.FRAME_WIDTH / 2)
        self.assertGreaterEqual(float(y_axis.get_bottom()[1]), -scene.FRAME_HEIGHT / 2)

    def test_formula_quiet_region_stays_left_of_the_central_axis(self):
        self.assertLess(self.s.formula_quiet[1], 0.0)
        for row in self.s._equation_rows():
            self.assertLess(float(row.get_right()[0]), 0.0)




    def test_bar_overlay_sits_just_above_the_base_x_glyph(self):
        obj = self.s
        for rows in (obj.physical_eq, obj.substituted_eq, obj.simplified_eq):
            for row in rows:
                for part in row.submobjects:
                    if part.tex_string not in scene.BARRED_VARIABLES:
                        continue
                    base = scene._base_x_leaf(part)
                    line = scene._bar_overlay(part)
                    self.assertGreater(float(line.get_start()[1]), float(base.get_top()[1]))
                    self.assertLess(
                        float(line.get_start()[1]) - float(base.get_top()[1]), 0.12
                    )

    def test_grid_source_reaches_beyond_every_viewport_edge_for_all_eta(self):
        half_w, half_h = scene.FRAME_WIDTH / 2.0, scene.FRAME_HEIGHT / 2.0
        vertical = [entry for entry in self.s._grid_pool if entry[0] == "vertical"]
        horizontal = [entry for entry in self.s._grid_pool if entry[0] == "horizontal"]
        # 网源格点仍由同一个 to_scene 映射产生（不含额外平移）。
        np.testing.assert_allclose(
            [entry[1] for entry in vertical],
            [float(scene.to_scene((x, 0.0))[0]) for x in scene.GRID_X_LINES],
            atol=1e-12,
        )
        np.testing.assert_allclose(
            [entry[1] for entry in horizontal],
            [float(scene.to_scene((0.0, y))[1]) for y in scene.GRID_Y_LINES],
            atol=1e-12,
        )
        for eta in ETA_SAMPLES:
            with self.subTest(eta=eta):
                shift = -eta * scene.MODEL_SCALE * X_STAR_SCENE
                self.assertLessEqual(min(entry[1] for entry in vertical) + shift[0], -half_w)
                self.assertGreaterEqual(max(entry[1] for entry in vertical) + shift[0], half_w)
                self.assertLessEqual(min(entry[1] for entry in horizontal) + shift[1], -half_h)
                self.assertGreaterEqual(max(entry[1] for entry in horizontal) + shift[1], half_h)
                for _, _, low, high, _ in vertical:
                    self.assertLessEqual(low + shift[1], -half_h)
                    self.assertGreaterEqual(high + shift[1], half_h)
                for _, _, low, high, _ in horizontal:
                    self.assertLessEqual(low + shift[0], -half_w)
                    self.assertGreaterEqual(high + shift[0], half_w)

    def test_visible_grid_segments_lie_on_the_mapped_source_lines(self):
        for eta in (0.0, 0.5, 1.0):
            self.at(eta)
            shift = self.s._paper_shift
            for orientation, position, low, high, pool in self.s._grid_pool:
                fixed, varying = (0, 1) if orientation == "vertical" else (1, 0)
                for segment in pool:
                    if segment.get_stroke_opacity() <= 0.0:
                        continue
                    start, end = np.array(segment.get_start()), np.array(segment.get_end())
                    self.assertAlmostEqual(float(start[fixed]), position + shift[fixed], places=9)
                    self.assertAlmostEqual(float(end[fixed]), position + shift[fixed], places=9)
                    self.assertGreaterEqual(float(start[varying]), low + shift[varying] - 1e-9)
                    self.assertLessEqual(float(end[varying]), high + shift[varying] + 1e-9)
        self.at(0.0)

    def test_visible_grid_keeps_clear_of_every_quiet_box(self):
        samples = ((0.0, 0.0), (0.5, 0.0), (1.0, 0.0), (1.0, 0.6), (1.0, 1.2), (1.0, scene.TAU_END))
        for eta, tau in samples:
            with self.subTest(eta=eta, tau=tau):
                self.at(eta, tau)
                boxes = self.s._quiet_boxes()
                for _, _, _, _, pool in self.s._grid_pool:
                    for segment in pool:
                        if segment.get_stroke_opacity() <= 0.0:
                            continue
                        for quiet in boxes:
                            self.assertFalse(segment_hits_box(segment, quiet))
        self.at(0.0)




def _visible_readout(cells) -> str:
    """读数的可见字形串：每个字槽只显示当前字符。"""
    text = ""
    for cell in scene.READOUT_CELLS:
        visible = [glyph.tex_string for glyph in cells[cell] if glyph.get_fill_opacity() > 0.5]
        text += visible[0] if visible else "?"
    return text

# ── 真实 construct 生命周期 ────────────────────────────────────────────────
def _snapshot(obj) -> dict:
    family = {id(member) for member in obj.get_mobject_family_members()}
    cue_in_scene = id(obj.relation_cue) in family
    return {
        "eta": float(obj.eta.get_value()),
        "tau": float(obj.tau.get_value()),
        "state": np.array(obj.state_dot.get_center()),
        "equilibrium": np.array(obj.equilibrium.get_center()),
        "equilibrium_display_coord": (1.0 - float(obj.eta.get_value())) * scene.X_STAR,
        "state_display_coord": scene.X_STAR + scene.flow_z(float(obj.tau.get_value())) - float(obj.eta.get_value()) * scene.X_STAR,
        "readout_values": tuple(_visible_readout(obj.readout_cells[index]) for index in range(2)),
        "arrow_start": np.array(obj.arrow.get_start()),
        "arrow_end": np.array(obj.arrow.get_end()),
        "tail_opacity": [segment.get_stroke_opacity() for segment in obj.tail],
        "tail_starts": [np.array(segment.get_start()) for segment in obj.tail],
        "tail_ends": [np.array(segment.get_end()) for segment in obj.tail],
        "main_axes_center": np.array(obj.main_axes.get_center()),
        "main_axes_opacity": opacity_of(obj.main_axes),
        "initial_labels_opacity": opacity_of(obj.initial_labels),
        "final_labels_opacity": opacity_of(obj.final_labels),
        "bar_opacity": [opacity_of(bars) for bars in obj.bar_sets],
        "relation_cue_text": "".join(obj.relation_cue.tex_strings),
        "ghost_opacity": opacity_of(obj.ghost_axes),
        "cue_in_scene": cue_in_scene,
        "cue_opacity": opacity_of(obj.relation_cue),
        "formula_quiet": obj.formula_quiet,
        "physical_in_scene": id(obj.physical_eq[0]) in family,
        "substituted_in_scene": id(obj.substituted_eq[0]) in family,
        "simplified_in_scene": id(obj.simplified_eq[0]) in family,
        "physical_in_moving": obj.physical_eq[0] in obj.moving_mobjects,
        "substituted_in_moving": obj.substituted_eq[0] in obj.moving_mobjects,
        "simplified_in_moving": obj.simplified_eq[0] in obj.moving_mobjects,
    }


def _run_construct():
    obj = scene.OriginReduction.__new__(scene.OriginReduction)
    obj.mobjects = []
    obj.foreground_mobjects = []
    obj.moving_mobjects = []
    obj.meshes = []
    obj.renderer = _StubRenderer()
    plays: list[dict] = []
    waits: list[dict] = []

    def wait(self, duration=1.0, **kwargs):
        self.update_mobjects(0)
        waits.append({"duration": duration, "snapshot": _snapshot(self)})

    def play(self, *animations, run_time=None, rate_func=None, **kwargs):
        built = [prepare_animation(animation) for animation in animations]
        for animation in built:
            if run_time is not None:
                animation.run_time = run_time
            if rate_func is not None:
                animation.rate_func = rate_func
        self.animations = built
        self.add_mobjects_from_animations(built)
        self.moving_mobjects, self.static_mobjects = self.get_moving_and_static_mobjects(built)
        for animation in built:
            animation._setup_scene(self)
            animation.begin()
        total = max(animation.run_time for animation in built)
        record = {"run_time": total, "rate_func": rate_func, "samples": [_snapshot(self)]}
        for fraction in (0.25, 0.5, 0.75, 1.0):
            t = fraction * total
            for animation in built:
                animation.interpolate(t / animation.run_time)
            self.update_mobjects(0)
            record["samples"].append(_snapshot(self))
        for animation in built:
            animation.finish()
            animation.clean_up_from_scene(self)
        plays.append(record)

    original_wait, original_play = Scene.wait, Scene.play
    Scene.wait, Scene.play = wait, play
    try:
        obj.construct()
    finally:
        Scene.wait, Scene.play = original_wait, original_play
    return obj, plays, waits


class TimelineLifecycleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene, cls.plays, cls.waits = _run_construct()

    def test_target_algebra_bars_preview_during_translation(self):
        samples = self.plays[0]["samples"]
        self.assertAlmostEqual(max(samples[0]["bar_opacity"]), 0.0, places=9)
        self.assertLess(samples[2]["eta"], 1.0)
        self.assertGreater(max(samples[2]["bar_opacity"]), 0.9)
        for sample in samples:
            self.assertLessEqual(sum(opacity > 0.05 for opacity in sample["bar_opacity"]), 1)
        self.assertGreater(samples[3]["bar_opacity"][-1], 0.9)
        self.assertGreater(self.plays[1]["samples"][-1]["bar_opacity"][-1], 0.9)

    def test_relation_cue_states_the_coordinate_relation_throughout(self):
        for play in self.plays:
            for sample in play["samples"]:
                self.assertEqual(sample["relation_cue_text"], "\\bar{x}=x-x^*")
                self.assertGreater(sample["cue_opacity"], 0.9)

    def test_construct_runs_the_full_14_3_second_film(self):
        self.assertEqual([play["run_time"] for play in self.plays], [6.0, 6.0])
        self.assertEqual([wait["duration"] for wait in self.waits], [1.3, 1.0])
        total = sum(play["run_time"] for play in self.plays) + sum(wait["duration"] for wait in self.waits)
        self.assertAlmostEqual(total, 14.3, places=12)
        for boundary in (1.3, 7.3, 13.3, 14.3):
            self.assertAlmostEqual(boundary * 30.0, round(boundary * 30.0), places=9)
        for required in (self.scene.old_frame, self.scene.main_axes, *self.scene.simplified_eq,
                         self.scene.tail, self.scene.equilibrium, self.scene.state_dot):
            self.assertIn(required, self.scene.mobjects)
        self.assertNotIn(self.scene.physical_eq[0], self.scene.mobjects)
        self.assertNotIn(self.scene.substituted_eq[0], self.scene.mobjects)
    def test_morph_freezes_physical_time_and_advances_only_eta(self):
        morph = self.plays[0]
        self.assertIs(morph["rate_func"], linear)
        for sample in morph["samples"]:
            self.assertAlmostEqual(sample["tau"], 0.0, places=12)
            self.assertLessEqual(sample["eta"], 1.0)
            self.assertGreaterEqual(sample["eta"], 0.0)
        self.assertAlmostEqual(morph["samples"][0]["eta"], 0.0, places=12)
        self.assertAlmostEqual(morph["samples"][-1]["eta"], 1.0, places=12)
        self.assertAlmostEqual(
            float(np.linalg.norm(morph["samples"][-1]["equilibrium"] - scene.ORIGIN_SCENE)), 0.0, places=9
        )

    def test_derivation_runs_during_translation_then_settles(self):
        samples = self.plays[0]["samples"]
        for sample in samples:
            self.assertAlmostEqual(sample["tau"], 0.0)
            self.assertTrue(sample["cue_in_scene"])
            self.assertGreater(sample["cue_opacity"], 0.9)
        self.assertTrue(samples[0]["physical_in_scene"])
        self.assertTrue(samples[2]["substituted_in_scene"])
        for sample in samples[3:]:
            self.assertTrue(sample["simplified_in_scene"])
            self.assertFalse(sample["physical_in_scene"])
            self.assertFalse(sample["substituted_in_scene"])
        for sample in self.plays[0]["samples"]:
            np.testing.assert_allclose(sample["main_axes_center"], scene.ORIGIN_SCENE, atol=1e-12)
            self.assertAlmostEqual(sample["main_axes_opacity"], 1.0)
            self.assertAlmostEqual(sample["ghost_opacity"], 1.0)


    def test_morph_keeps_axes_centered_and_hides_intermediate_labels(self):
        samples = self.plays[0]["samples"]
        for sample in samples:
            np.testing.assert_allclose(sample["main_axes_center"], scene.ORIGIN_SCENE, atol=1e-12)
        for sample in samples[1:4]:
            self.assertAlmostEqual(sample["initial_labels_opacity"], 0.0)
            self.assertAlmostEqual(sample["final_labels_opacity"], 0.0)
        self.assertAlmostEqual(samples[4]["initial_labels_opacity"], 0.0)
        self.assertAlmostEqual(samples[4]["final_labels_opacity"], 1.0)
        self.assertAlmostEqual(samples[0]["initial_labels_opacity"], 1.0)
        self.assertAlmostEqual(samples[0]["final_labels_opacity"], 0.0)

    def test_motion_advances_the_shared_clock_at_point_four(self):
        motion = self.plays[1]
        self.assertIs(motion["rate_func"], linear)
        for index, sample in enumerate(motion["samples"]):
            self.assertAlmostEqual(sample["eta"], 1.0, places=12)
            self.assertAlmostEqual(sample["tau"], scene.TAU_END * index / 4.0, places=9)
            np.testing.assert_allclose(
                sample["state"], scene.to_scene(scene.X_STAR + scene.flow_z(sample["tau"]), 1.0), atol=1e-9
            )
            np.testing.assert_allclose(sample["equilibrium"], scene.ORIGIN_SCENE, atol=1e-9)
            np.testing.assert_allclose(sample["main_axes_center"], scene.ORIGIN_SCENE, atol=1e-12)
            self.assertTrue(sample["simplified_in_scene"])
            self.assertFalse(sample["physical_in_scene"])
            self.assertFalse(sample["substituted_in_scene"])
            self.assertTrue(sample["cue_in_scene"])
            self.assertAlmostEqual(sample["cue_opacity"], 1.0)
            self.assertAlmostEqual(sample["final_labels_opacity"], 1.0)

    def test_motion_tail_is_the_past_window_of_the_same_clock(self):
        for sample in self.plays[1]["samples"]:
            tau = sample["tau"]
            if tau <= 1e-12:
                self.assertTrue(all(opacity == 0.0 for opacity in sample["tail_opacity"]))
                continue
            t0 = max(0.0, tau - scene.TAIL_WINDOW)
            times = np.linspace(t0, tau, scene.TAIL_SEGMENTS + 1)
            expected = np.array([scene.to_scene(scene.X_STAR + scene.flow_z(t), 1.0) for t in times])
            for index in range(scene.TAIL_SEGMENTS):
                np.testing.assert_allclose(sample["tail_starts"][index], expected[index], atol=1e-9)
                np.testing.assert_allclose(sample["tail_ends"][index], expected[index + 1], atol=1e-9)
            np.testing.assert_allclose(sample["tail_ends"][-1], sample["state"], atol=1e-9)
            np.testing.assert_allclose(sample["arrow_start"], sample["state"], atol=1e-9)

    def test_hold_freezes_both_clocks_and_keeps_the_final_scene(self):
        self.assertEqual(len(self.waits), 2)
        hold = self.waits[1]["snapshot"]
        self.assertAlmostEqual(hold["eta"], 1.0, places=12)
        self.assertAlmostEqual(hold["tau"], scene.TAU_END, places=12)
        self.assertAlmostEqual(hold["initial_labels_opacity"], 0.0)
        self.assertAlmostEqual(hold["final_labels_opacity"], 1.0)
        self.assertTrue(hold["cue_in_scene"])
        self.assertAlmostEqual(hold["cue_opacity"], 1.0)
        np.testing.assert_allclose(hold["main_axes_center"], scene.ORIGIN_SCENE, atol=1e-12)
        self.assertTrue(hold["simplified_in_scene"])
        self.assertFalse(hold["physical_in_scene"])
        self.assertFalse(hold["substituted_in_scene"])
        self.assertGreater(hold["tail_opacity"][-1], 0.0)

    def test_film_does_not_end_on_a_blank_white_frame(self):
        last = self.waits[-1]["snapshot"]
        np.testing.assert_allclose(
            last["state"], scene.to_scene(scene.X_STAR + scene.flow_z(scene.TAU_END), 1.0), atol=1e-9
        )
        self.assertGreater(opacity_of(self.scene.tail), 0.0)
        self.assertGreater(opacity_of(self.scene.main_axes), 0.0)
        self.assertGreater(opacity_of(self.scene.state_dot), 0.0)
        self.assertTrue(last["simplified_in_scene"])


if __name__ == "__main__":
    unittest.main()
