"""M04 原点归约：固定居中坐标架、平移纸面与真实 MathTex 匹配推导。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import *

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# Export params live in export.py.
film_utils.apply_scene_export(Path(__file__), "OriginReduction")

X_STAR = np.array([2.0, 1.0])
DECAY = 0.3
OMEGA = 1.0
Z0 = np.array([0.6, 0.2])
A_MATRIX = np.array([[-DECAY, -OMEGA], [OMEGA, -DECAY]])

STATIC_RUN, MORPH_RUN, MOTION_RUN, HOLD_RUN = 1.3, 6.0, 6.0, 1.0
MORPH_START = STATIC_RUN
MORPH_END = MORPH_START + MORPH_RUN
MOTION_START = MORPH_END
MOTION_END = MOTION_START + MOTION_RUN
HOLD_END = MOTION_END + HOLD_RUN
FILM_END = HOLD_END
TAU_END = 2.4
TAU_PER_SECOND = TAU_END / MOTION_RUN
TAIL_WINDOW = 2.4
SUBSTITUTION_RUN, SIMPLIFICATION_RUN = 2.0, 2.0

FRAME_WIDTH, FRAME_HEIGHT = film_utils.FRAME_CLASSIC
MODEL_SCALE = 1.8
ORIGIN_SCENE = np.zeros(3)
# 主轴伸到画幅边缘附近，正向箭尖完整落在安全内缩内；轴名放在轴端内侧而不是轴外。
AXIS_END_INSET = 0.28
AXIS_LABEL_GAP = 0.10
X_RANGE = (-(FRAME_WIDTH / 2.0 - AXIS_END_INSET) / MODEL_SCALE, (FRAME_WIDTH / 2.0 - AXIS_END_INSET) / MODEL_SCALE)
Y_RANGE = (-(FRAME_HEIGHT / 2.0 - AXIS_END_INSET) / MODEL_SCALE, (FRAME_HEIGHT / 2.0 - AXIS_END_INSET) / MODEL_SCALE)
GRID_STEP = 0.8
GRID_X_LINES = np.arange(-5.0, 8.01, GRID_STEP)
GRID_Y_LINES = np.arange(-5.0, 5.01, GRID_STEP)
GRID_X_EXTENT, GRID_Y_EXTENT = (-5.0, 8.0), (-5.0, 5.0)
C_STATE, C_AXIS, C_GRID = film_utils.MAGENTA, film_utils.AXIS_INK, film_utils.SLATE
AXIS_STROKE, AXIS_TIP = 3.0, 0.28
OLD_IMAGE_STROKE, DASH_ON, DASH_OFF = 2.2, 0.22, 0.16
GHOST_MAX_PIECES = 7  # 至多 6 个安静区可按不同区间切同一段虚线
GRID_STROKE, GRID_OPACITY = 1.4, 0.55
LABEL_FONT_SIZE, EQUATION_FONT_SIZE, RELATION_FONT_SIZE, EQUATION_MARGIN = 30, 30, 30, 0.28
STATE_R, EQUILIBRIUM_R, ARROW_LENGTH, ARROW_STROKE = 0.075, 0.055, 0.62, 4.0
TAIL_SEGMENTS, TAIL_WIDTH, TAIL_OPACITY = 72, (2.6, 6.0), (0.22, 1.0)
Z_GRID, Z_GHOST, Z_LABEL = 0, 1, 3.5
Z_MAIN_AXES, Z_TAIL, Z_EQUILIBRIUM, Z_ARROW, Z_STATE, Z_EQUATION = 3, 4, 5, 6, 7, 8
ROW_PITCH, EQ_GAP = 0.52, 0.18
PHASE_FADE_OUT, PHASE_TRANSFORM, PHASE_FADE_IN = 0.25, 0.5, 0.25
GRID_KEEPOUT_BUFF = 0.18
GRID_MAX_KEEPOUTS = 6   # 方程、两组轴名、x*、两个坐标对
GRID_MAX_SEGMENTS = GRID_MAX_KEEPOUTS + 1
BAR_STROKE, BAR_WIDTH_RATIO, BAR_LIFT = 1.8, 0.9, 0.035
READOUT_FONT_SIZE = 22
X_STAR_LABEL_FONT_SIZE = 32
READOUT_DECIMALS = 2
READOUT_CELL_WIDTHS = {"open": 0.10, "sign1": 0.15, "int1": 0.11, "dot1": 0.06, "frac1a": 0.11, "frac1b": 0.11,
                       "comma": 0.08, "sign2": 0.15, "int2": 0.11, "dot2": 0.06, "frac2a": 0.11, "frac2b": 0.11,
                       "close": 0.10}
READOUT_CELL_BUFF = 0.015
READOUT_CELL_CANDIDATES = {"open": "(", "sign1": "+-", "int1": "0123456789", "dot1": ".",
                            "frac1a": "0123456789", "frac1b": "0123456789", "comma": ",",
                            "sign2": "+-", "int2": "0123456789", "dot2": ".",
                            "frac2a": "0123456789", "frac2b": "0123456789", "close": ")"}
READOUT_CELLS = ("open", "sign1", "int1", "dot1", "frac1a", "frac1b",
                 "comma", "sign2", "int2", "dot2", "frac2a", "frac2b", "close")
READOUT_EQUILIBRIUM_OFFSET = np.array([-1.00, -0.65, 0.0])
READOUT_X_STAR_OFFSET = np.array([0.24, -0.24, 0.0])
# 几个场景局部的手工槽位；均相对标记点移动，不是屏幕上的固定图例。
READOUT_STATE_OPENING_OFFSET = np.array([0.00, -0.48, 0.0])
READOUT_STATE_RIGHT_OFFSET = np.array([0.95, -0.70, 0.0])
READOUT_STATE_LEFT_OFFSET = np.array([-1.00, 0.50, 0.0])

# 目标坐标行保留与物理行相同的变量 token；bar 是独立 overlay。
BARRED_VARIABLES = {r"x_1", r"x_2", r"\dot{x}_1", r"\dot{x}_2"}


def rotation(theta: float) -> np.ndarray:
    return np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])


def field(x: np.ndarray) -> np.ndarray:
    return A_MATRIX @ (np.asarray(x, dtype=float) - X_STAR)


def flow_z(tau: float, z0: np.ndarray = Z0) -> np.ndarray:
    return float(np.exp(-DECAY * tau)) * (rotation(OMEGA * tau) @ np.asarray(z0, dtype=float))


def flow_x(tau: float, x0: np.ndarray) -> np.ndarray:
    return X_STAR + flow_z(tau, np.asarray(x0, dtype=float) - X_STAR)



def pushforward_field(eta: float, w) -> np.ndarray:
    return A_MATRIX @ (np.asarray(w, dtype=float) - (1.0 - eta) * X_STAR)


def to_scene(point, eta: float = 0.0) -> np.ndarray:
    """单一相机等效映射 S*(x-c_eta)；不再叠加第二次平移。"""
    screen = np.asarray(point, dtype=float) - eta * X_STAR
    return ORIGIN_SCENE + MODEL_SCALE * np.array([screen[0], screen[1], 0.0])


def eta_of_s(s: float) -> float:
    return float(np.clip((s - MORPH_START) / MORPH_RUN, 0.0, 1.0))


def tau_of_s(s: float) -> float:
    return TAU_PER_SECOND * float(np.clip(s - MOTION_START, 0.0, MOTION_RUN))


def _box_of(mobject) -> tuple[float, float, float, float]:
    """轴对齐包围盒 (left, right, bottom, top)，单位是场景单位。"""
    return (
        float(mobject.get_left()[0]),
        float(mobject.get_right()[0]),
        float(mobject.get_bottom()[1]),
        float(mobject.get_top()[1]),
    )


def _pad_box(box: tuple[float, float, float, float], buff: float) -> tuple[float, float, float, float]:
    return (box[0] - buff, box[1] + buff, box[2] - buff, box[3] + buff)


def _free_intervals(low: float, high: float, cuts) -> list[tuple[float, float]]:
    """在 [low, high] 上挖掉 cutouts，返回升序的剩余子区间。"""
    ordered = sorted((max(low, a), min(high, b)) for a, b in cuts if b > low and a < high)
    pieces, cursor = [], low
    for a, b in ordered:
        if a > cursor:
            pieces.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < high:
        pieces.append((cursor, high))
    return pieces


def _tex_parts(mobject):
    """按 ManimCE 的 MathTexPart 结构展开一行或多行 MathTex。"""
    if isinstance(mobject, (Group, VGroup)):
        for submobject in mobject.submobjects:
            yield from _tex_parts(submobject)
    else:
        yield from mobject.submobjects


def _pair_parts(source, target, key_map):
    """按 tex_string 语义配对 token；同名 key 按出现顺序配对，剩余 token 淡入/淡出。"""
    source_parts = list(_tex_parts(source))
    target_parts = list(_tex_parts(target))
    source_by_key, target_by_key = {}, {}
    for part in source_parts:
        source_by_key.setdefault(part.tex_string, []).append(part)
    for part in target_parts:
        target_by_key.setdefault(part.tex_string, []).append(part)
    used_source, used_target, pairs = set(), set(), []

    def pair(source_key, target_key):
        sources = [part for part in source_by_key.get(source_key, []) if id(part) not in used_source]
        targets = [part for part in target_by_key.get(target_key, []) if id(part) not in used_target]
        for source_part, target_part in zip(sources, targets):
            pairs.append((source_part, target_part))
            used_source.add(id(source_part))
            used_target.add(id(target_part))

    for source_key, target_key in (key_map or {}).items():
        pair(source_key, target_key)
    for source_key in source_by_key:
        pair(source_key, source_key)
    unmatched_source = [part for part in source_parts if id(part) not in used_source]
    unmatched_target = [part for part in target_parts if id(part) not in used_target]
    return pairs, unmatched_source, unmatched_target




def _base_x_leaf(part) -> Mobject:
    """返回变量 token 中代表 'x' 的叶节点。

    MathTexPart 的叶顺序与 LaTeX 绘制顺序一致：x_i 的叶 0 是 'x'，叶 1 是下标；
    dot{x}_i 的叶 0 是 dot 点，叶 1 是 'x'，叶 2 是下标。实测这些叶都不携带
    tex_string（只有 MathTexPart 本身携带），因此用**点数最多**的叶来识别 'x'：
    'x' 字形恒为 116 点，下标为 56/72 点，dot 点为 16 点，故最大者即 'x'。
    这比按下标取叶更稳健，不依赖叶顺序。
    """
    leaves = [member for member in part.submobjects if member.get_num_points() > 0]
    return max(leaves, key=lambda member: member.get_num_points())


def _bar_overlay(part) -> Line:
    """在变量 token 的 'x' 字形正上方画一条细横线，模拟 \\bar{x}。"""
    base = _base_x_leaf(part)
    width = float(base.width) * BAR_WIDTH_RATIO
    height = float(base.get_top()[1]) + BAR_LIFT
    center = np.array(base.get_center())
    return Line(
        center + np.array([-width / 2.0, height - float(center[1]), 0.0]),
        center + np.array([width / 2.0, height - float(center[1]), 0.0]),
        color=C_AXIS,
        stroke_width=BAR_STROKE,
    )


def _place_bar_overlay(line: Line, part) -> None:
    """按变量 token 当前的 'x' 字形位置重放 bar，使其跟随形变中的字形。"""
    base = _base_x_leaf(part)
    width = float(base.width) * BAR_WIDTH_RATIO
    height = float(base.get_top()[1]) + BAR_LIFT
    center = np.array(base.get_center())
    line.put_start_and_end_on(
        center + np.array([-width / 2.0, height - float(center[1]), 0.0]),
        center + np.array([width / 2.0, height - float(center[1]), 0.0]),
    )




class _TokenMatching(AnimationGroup):
    """本地 token 级匹配：同名 key 用原生 Transform，未匹配 token 用 FadeIn/FadeOut。

    ManimCE 的 TransformMatchingTex(key_map=...) 走 FadeTransformPieces，后者要求源/目标
    家族的 subobject 数量严格一致；本场景的目标行使用与源行**完全相同**的 token
    （变量保持 x_i / dot{x}_i，bar 由独立 overlay 绘制），因此每一对匹配都是同形的，
    原生 Transform 即可让基础字形全程连续可见。

    每个 2 s 阶段内按 fade-out (0–0.25) → transform (0.25–0.75) → fade-in (0.75–1.0)
    排序，避免新/旧 token 与移动项堆叠。
    """

    def __init__(self, source, target, key_map=None, **kwargs) -> None:
        self.source = source
        self.target = target
        pairs, unmatched_source, unmatched_target = _pair_parts(source, target, key_map)
        self.pairs = pairs
        self.transform_pairs = list(pairs)
        self.fade_copies = []
        self.transform_anims = [Transform(source_part, target_part, **kwargs) for source_part, target_part in self.transform_pairs]
        self.fade_out_anims = [FadeOut(part, **kwargs) for part in unmatched_source]
        self.fade_in_anims = []
        for part in unmatched_target:
            copy = part.copy()
            self.fade_copies.append(copy)
            self.fade_in_anims.append(FadeIn(copy, **kwargs))
        super().__init__(
            *self.transform_anims,
            *self.fade_out_anims,
            *self.fade_in_anims,
            **kwargs,
        )

    def interpolate(self, alpha: float) -> None:
        alpha = float(np.clip(alpha, 0.0, 1.0))
        for animation in self.fade_out_anims:
            animation.interpolate(min(alpha / PHASE_FADE_OUT, 1.0))
        for animation in self.transform_anims:
            animation.interpolate(float(np.clip((alpha - PHASE_FADE_OUT) / PHASE_TRANSFORM, 0.0, 1.0)))
        for animation in self.fade_in_anims:
            animation.interpolate(
                float(np.clip((alpha - PHASE_FADE_OUT - PHASE_TRANSFORM) / PHASE_FADE_IN, 0.0, 1.0))
            )

    def clean_up_from_scene(self, scene) -> None:
        for animation in self.animations:
            animation.interpolate(0)
        self._on_finish(scene)
        scene.remove(self.source)
        for copy in self.fade_copies:
            scene.remove(copy)
        scene.add(self.target)



class _MatchingChain(Animation):
    """本地适配器：顺序播放 token 匹配阶段，并在阶段之间完成场景清理。

    ManimCE 只在整段 play 结束时统一调用子动画的 clean_up_from_scene，因此直接把多个
    匹配动画放进 Succession 会让后一阶段引用尚未进入场景的源对象。这里在每个阶段边界
    显式 finish + cleanup，并按当前场景重算 moving_mobjects，使新加入的目标方程在本帧
    即可被绘制、被移除的源方程不再残留。
    """

    def __init__(self, *stages: tuple[Animation, float], bar_sets=None, **kwargs) -> None:
        self.stages = list(stages)
        # bar_sets[i] 锚定在第 i 组方程行的变量 token 上：0=物理行、1=代入行、2=简化行。
        # 阶段 i 期间在场的是第 i 组行，因此该组的 bar 在阶段末段淡入；阶段结束时
        # 该组行被移除，对应的 bar 也随之移出场景，最后换成简化行的 bar 常驻。
        self.bar_sets = list(bar_sets) if bar_sets is not None else []
        self._scene = None
        self._index = 0
        self._elapsed = 0.0
        kwargs.setdefault("run_time", sum(duration for _, duration in self.stages))
        kwargs.setdefault("rate_func", linear)
        super().__init__(self.stages[0][0].animations[0].source, **kwargs)

    def _bar_opacity(self, index: int, phase: float) -> None:
        """按阶段设置三组 bar 的可见度，任意时刻只有一组可见（硬切换，不出现双 bar）。

        bar_sets[0] 锚定物理行的变量（物理系没有 bar，因此从不显示）；
        bar_sets[1] 锚定代入行的变量（阶段 0 末段淡入、阶段 1 常驻）；
        bar_sets[2] 锚定简化行的变量（阶段 1 结束后常驻）。

        eta<1 时这些 bar 表示目标坐标的代数预览，不是中间坐标 w_eta 的动力学。

        关键约束：bar 只能锚定**当前在场**的行。若在阶段 1 结束后仍显示代入行的 bar，
        那些 bar 的锚点 token 已被移出场景且几何被 Transform.clean_up_from_scene 重置，
        会停在旧位置并压到简化行的下标上。
        """
        if index >= len(self.stages):
            self._final_bar_state()
            return
        if index == 0:
            opacities = (0.0, float(np.clip((phase - 0.75) / 0.25, 0.0, 1.0)), 0.0)
        else:
            opacities = (0.0, 1.0, 0.0)
        for bars, opacity in zip(self.bar_sets, opacities):
            bars.set_opacity(opacity)

    def _final_bar_state(self) -> None:
        """全部阶段结束后，简化行的 bar 常驻（其锚点在场景内，位置有效）。"""
        for index, bars in enumerate(self.bar_sets):
            bars.set_opacity(1.0 if index == len(self.bar_sets) - 1 else 0.0)

    def _setup_scene(self, scene) -> None:
        self._scene = scene

    def begin(self) -> None:
        self._index = 0
        self._elapsed = 0.0
        self._begin_stage(0)

    def _begin_stage(self, index: int) -> None:
        animation, _ = self.stages[index]
        if self._scene is not None:
            self._setup_stage_scene(animation)
        animation.begin()
        if self._scene is not None:
            self._refresh_moving_mobjects()
        # 阶段 0 起始：物理行的 bar 全隐藏；阶段 1 起始：切入代入行的 bar。
        self._bar_opacity(index, 0.0)
        if index >= 1:
            self.bar_sets[0].set_opacity(0.0)

    @staticmethod
    def _iter_animations(animation):
        for child in getattr(animation, "animations", ()):
            yield child
            yield from _MatchingChain._iter_animations(child)

    def _setup_stage_scene(self, animation) -> None:
        animation._setup_scene(self._scene)
        for leaf in self._iter_animations(animation):
            if isinstance(leaf, FadeIn) and leaf.mobject not in self._scene.get_mobject_family_members():
                self._scene.add(leaf.mobject)

    def _finish_stage(self) -> None:
        animation, duration = self.stages[self._index]
        animation.finish()
        if self._scene is not None:
            animation.clean_up_from_scene(self._scene)
            self._refresh_moving_mobjects()
        self._elapsed += duration
        self._index += 1
        if self._index >= len(self.stages):
            # 全部阶段结束：源行已移出场景，改显示最终行的 bar（锚点在场景内）。
            self._final_bar_state()

    def _refresh_moving_mobjects(self) -> None:
        animations = getattr(self._scene, "animations", None)
        if animations is None:
            return
        self._scene.moving_mobjects = self._scene.get_moving_mobjects(*animations)

    def _reposition_bars(self) -> None:
        callback = getattr(self._scene, "_place_bars", None)
        if callback is not None:
            callback()

    def interpolate(self, alpha: float) -> None:
        t = float(np.clip(alpha, 0.0, 1.0)) * self.run_time
        while self._index < len(self.stages):
            animation, duration = self.stages[self._index]
            if t < self._elapsed + duration:
                phase = float(np.clip((t - self._elapsed) / duration, 0.0, 1.0))
                animation.interpolate(phase)
                self._bar_opacity(self._index, phase)
                self._reposition_bars()
                return
            animation.interpolate(1.0)
            self._finish_stage()
            if self._index < len(self.stages):
                self._begin_stage(self._index)
        # 阶段全部结束后的静止读数期：显示简化行的 bar（锚点在场景内）。
        self._final_bar_state()
        self._reposition_bars()

    def finish(self) -> None:
        while self._index < len(self.stages):
            self._finish_stage()
            if self._index < len(self.stages):
                self._begin_stage(self._index)
        self._final_bar_state()
        self._reposition_bars()

class OriginReduction(Scene):
    def construct(self) -> None:
        self.camera.background_color = WHITE
        self.eta, self.tau = ValueTracker(0.0), ValueTracker(0.0)
        self._build_scene()
        self._sync_frame()
        self.old_frame.add_updater(lambda _mob: self._sync_frame())
        self.add(self.old_frame, self.main_axes, self.initial_labels, self.final_labels,
                 *self.physical_eq, *self.bar_sets, self.final_label_bars, self.tail,
                 self.equilibrium, self.state_dot, self.arrow, self.relation_cue, self.x_star_label,
                 *self.readout_values)
        self.wait(STATIC_RUN)
        self.play(self.eta.animate.set_value(1.0), self._build_derivation_chain(),
                  run_time=MORPH_RUN, rate_func=linear)
        self.play(self.tau.animate.set_value(TAU_END), run_time=MOTION_RUN, rate_func=linear)
        self.wait(HOLD_RUN)

    def _build_scene(self) -> None:
        self.grid = self._build_grid()
        self.ghost_axes = self._build_ghost_axes()
        self.main_axes = self._build_cartesian_axes(X_RANGE, Y_RANGE)
        self.initial_labels = self._build_labels(self.main_axes, (r"x_1", r"x_2"))
        self.final_labels = self._build_labels(self.main_axes, (r"x_1", r"x_2"))
        self.final_label_bars = self._build_label_bars(self.final_labels)
        self.final_labels.set_opacity(0.0)
        self.old_frame = VGroup(self.grid, self.ghost_axes)
        self._paper_shift = np.zeros(3)  # 纸面累计平移；用位移增量而不是包围盒中心移动
        self.tail = self._build_tail()
        self.equilibrium = Dot(radius=EQUILIBRIUM_R, color=C_AXIS, fill_opacity=1.0).set_z_index(Z_EQUILIBRIUM)
        self.state_dot = Dot(radius=STATE_R, color=C_STATE, fill_opacity=1.0).set_z_index(Z_STATE)
        self.arrow = self._build_arrow()
        self._build_equations()
        self._layout_equations()
        self._build_bar_sets()
        self._build_readouts()
        self.formula_quiet = self._union_box([*self._equation_mobjects(), *self.bar_sets])
        # 两个轴名相距很远；分别取各自的安静框，避免并成一个巨大的矩形。
        self.axis_label_quiet = tuple(
            self._union_box([self.initial_labels[index], self.final_labels[index],
                             *(line for line, part in self.label_bar_pairs
                               if part in self.final_labels[index].get_family())])
            for index in range(2)
        )

    def _build_grid(self) -> VGroup:
        """等距模型网格：源线覆盖整个视口，段数按安静区数量预分配。

        源线在 eta=0 的映射下定义；每帧用唯一平移把它写到场景坐标，再按安静区切开。
        因此网源格点、映射与纸面位移都来自同一次变换，网格不另行移动或伪平移。
        """
        sources = []
        for x in GRID_X_LINES:
            start, end = to_scene((x, GRID_Y_EXTENT[0])), to_scene((x, GRID_Y_EXTENT[1]))
            sources.append(("vertical", float(start[0]), float(start[1]), float(end[1])))
        for y in GRID_Y_LINES:
            start, end = to_scene((GRID_X_EXTENT[0], y)), to_scene((GRID_X_EXTENT[1], y))
            sources.append(("horizontal", float(start[1]), float(start[0]), float(end[0])))
        segments, self._grid_pool = VGroup(), []
        for orientation, position, low, high in sources:
            pool = []
            for _ in range(GRID_MAX_SEGMENTS):
                line = Line(ORIGIN, ORIGIN + RIGHT * 1e-9, color=C_GRID, stroke_width=GRID_STROKE)
                line.set_stroke(opacity=0.0)
                pool.append(line)
                segments.add(line)
            self._grid_pool.append((orientation, position, low, high, pool))
        return segments.set_z_index(Z_GRID)

    def _build_ghost_axes(self) -> VGroup:
        """旧物理轴的浅色虚线像：虚线段按物理源相位生成，每帧按同一纸面位移写到场景坐标。

        每段虚线预分配 `GHOST_MAX_PIECES` 个子段，用于在文本安静区内几何裁切；
        相位固定在物理源轴上，不随视口重新布点或重排。
        """
        self._ghost_pool = []
        axes = VGroup()
        for orientation, start, end in (
            ("horizontal", to_scene((X_RANGE[0], 0.0)), to_scene((X_RANGE[1], 0.0))),
            ("vertical", to_scene((0.0, Y_RANGE[0])), to_scene((0.0, Y_RANGE[1]))),
        ):
            if orientation == "horizontal":
                fixed, low, high = float(start[1]), float(start[0]), float(end[0])
            else:
                fixed, low, high = float(start[0]), float(start[1]), float(end[1])
            pieces = VGroup()
            position = 0.0
            while position < high - low - 1e-12:
                dash_end = min(position + DASH_ON, high - low)
                pool = []
                for _ in range(GHOST_MAX_PIECES):
                    line = Line(ORIGIN, ORIGIN + RIGHT * 1e-9, color=C_GRID, stroke_width=OLD_IMAGE_STROKE)
                    line.set_stroke(opacity=0.0)
                    pool.append(line)
                    pieces.add(line)
                self._ghost_pool.append((orientation, fixed, low + position, low + dash_end, pool))
                position += DASH_ON + DASH_OFF
            axes.add(pieces)
        return axes.set_z_index(Z_GHOST)

    def _build_cartesian_axes(self, x_range, y_range) -> VGroup:
        def axis(p, q):
            line = Line(to_scene(p), to_scene(q), color=C_AXIS, stroke_width=AXIS_STROKE)
            line.add_tip(tip_length=AXIS_TIP, tip_width=AXIS_TIP)
            return line
        return VGroup(axis((x_range[0], 0.0), (x_range[1], 0.0)), axis((0.0, y_range[0]), (0.0, y_range[1]))).set_z_index(Z_MAIN_AXES)

    def _build_labels(self, axes, tex_pair) -> VGroup:
        """轴名放在轴端内侧：x_1 在水平轴线上方；x_2 在竖直轴左侧并让开箭尖半宽。"""
        x1 = MathTex(tex_pair[0], font_size=LABEL_FONT_SIZE, color=C_AXIS)
        x2 = MathTex(tex_pair[1], font_size=LABEL_FONT_SIZE, color=C_AXIS)
        x_end, y_end = np.array(axes[0].get_end()), np.array(axes[1].get_end())
        x1.move_to(x_end + np.array([-AXIS_TIP - AXIS_LABEL_GAP - x1.width / 2.0,
                                     x1.height / 2.0 + AXIS_LABEL_GAP, 0.0]))
        # 竖直箭尖的半宽是 AXIS_TIP/2；x_2 的右缘须再左移一个半宽加净空，避免下标压到箭尖。
        x2.move_to(y_end + np.array([-x2.width / 2.0 - AXIS_LABEL_GAP - AXIS_TIP / 2.0,
                                     -x2.height / 2.0 - AXIS_LABEL_GAP, 0.0]))
        return VGroup(x1, x2).set_z_index(Z_LABEL)

    def _build_label_bars(self, labels) -> VGroup:
        bars, pairs = VGroup(), []
        for label in labels:
            for part in label.submobjects:
                if part.tex_string in BARRED_VARIABLES:
                    line = _bar_overlay(part)
                    bars.add(line)
                    pairs.append((line, part))
        bars.set_opacity(0.0).set_z_index(Z_LABEL)
        self.label_bar_pairs = pairs
        return bars

    def _build_arrow(self) -> Arrow:
        return Arrow(ORIGIN, RIGHT * ARROW_LENGTH, buff=0, color=C_STATE, stroke_width=ARROW_STROKE,
                     max_stroke_width_to_length_ratio=10, tip_length=0.16).set_z_index(Z_ARROW)

    def _build_tail(self) -> VGroup:
        segments = VGroup(*[Line(ORIGIN, ORIGIN + RIGHT * 1e-9, color=C_STATE, stroke_width=TAIL_WIDTH[0]) for _ in range(TAIL_SEGMENTS)])
        for segment in segments:
            segment.set_stroke(opacity=0.0)
        return segments.set_z_index(Z_TAIL)

    def _math_row(self, *tokens: str, font_size: float = EQUATION_FONT_SIZE) -> MathTex:
        """一行方程：所有 token（含子部件）都提到 Z_EQUATION；背景网格只在安静区外绘制。"""
        row = MathTex(*tokens, font_size=font_size, color=C_AXIS)
        row.set_z_index(Z_EQUATION, family=True)
        return row

    def _build_equations(self) -> None:
        self.physical_eq = (
            self._math_row(r"\dot{x}_1", "=", "-0.3", "(", "x_1", "-2", ")", "-", "(", "x_2", "-1", ")"),
            self._math_row(r"\dot{x}_2", "=", "(", "x_1", "-2", ")", "-", "0.3", "(", "x_2", "-1", ")"),
        )
        self.substituted_eq = (
            self._math_row(r"\dot{x}_1", "=", "-0.3", "(", "x_1", "+2", "-2", ")", "-", "(", "x_2", "+1", "-1", ")"),
            self._math_row(r"\dot{x}_2", "=", "(", "x_1", "+2", "-2", ")", "-", "0.3", "(", "x_2", "+1", "-1", ")"),
        )
        self.simplified_eq = (
            self._math_row(r"\dot{x}_1", "=", "-0.3", "x_1", "-", "x_2"),
            self._math_row(r"\dot{x}_2", "=", "x_1", "-", "0.3", "x_2"),
        )
        self.relation_cue = self._math_row(r"\bar{x}", "=", "x", "-", "x^*", font_size=RELATION_FONT_SIZE).set_z_index(Z_EQUATION)

    def _equation_rows(self):
        yield from self.physical_eq
        yield from self.substituted_eq
        yield from self.simplified_eq

    def _equation_mobjects(self):
        yield from self._equation_rows()
        yield self.relation_cue

    def _layout_equations(self) -> None:
        left, top = -FRAME_WIDTH / 2.0 + EQUATION_MARGIN, FRAME_HEIGHT / 2.0 - EQUATION_MARGIN
        for rows in (self.physical_eq, self.substituted_eq, self.simplified_eq):
            for index, row in enumerate(rows):
                row.move_to(np.array([left + row.width / 2.0, top - index * ROW_PITCH - row.height / 2.0, 0.0]))
        cue_top = top - ROW_PITCH * 2.0 - EQ_GAP
        self.relation_cue.move_to(np.array([left + self.relation_cue.width / 2.0, cue_top - self.relation_cue.height / 2.0, 0.0]))

    def _build_bar_sets(self) -> None:
        self.bar_sets, self.bar_pairs = [], []
        for rows in (self.physical_eq, self.substituted_eq, self.simplified_eq):
            bars, pairs = VGroup(), []
            for row in rows:
                for part in row.submobjects:
                    if part.tex_string in BARRED_VARIABLES:
                        line = _bar_overlay(part)
                        bars.add(line)
                        pairs.append((line, part))
            bars.set_opacity(0.0).set_z_index(Z_EQUATION)
            self.bar_sets.append(bars)
            self.bar_pairs.append(pairs)

    def _build_readouts(self) -> None:
        self.x_star_label = MathTex(r"x^*", font_size=X_STAR_LABEL_FONT_SIZE, color=C_AXIS).set_z_index(Z_LABEL)
        self.readout_glyphs = {character: MathTex(character, font_size=READOUT_FONT_SIZE, color=C_AXIS)
                               for character in "+-0123456789.,()"}
        # 每个读数是一个坐标对 "(a, b)"：单行，符号槽固定，两个分量各有独立格位。
        self.readout_cells = tuple(
            {cell: self._cell_glyphs(cell) for cell in READOUT_CELLS}
            for _ in range(2)
        )
        self.readout_values = tuple(VGroup(*(glyph for cell in READOUT_CELLS for glyph in self.readout_cells[index][cell]))
                                    .set_z_index(Z_LABEL)
                                    for index in range(2))
        digit = self.readout_glyphs["0"].copy()
        self._digit_math_axis_lift = float(digit.get_center()[1]) - float(digit.get_bottom()[1])

    def _cell_glyphs(self, cell: str) -> list:
        """一个读数字槽：候选字形全部预编译，并各自归一化到同一个参考点。

        参考点：数字槽用**基线**（字形底边），符号槽用**数学轴**（字形中心）。
        归一化后同一槽内所有候选字形共享同一个参考点，于是逐帧只切换可见性时，
        可见字形永远落在同一个格位上，不会因为字形宽度不同而左右抖动。
        """
        glyphs = [self.readout_glyphs[character].copy() for character in READOUT_CELL_CANDIDATES[cell]]
        for glyph in glyphs:
            glyph.set_opacity(0.0)
            if cell.startswith("sign"):
                glyph.shift(np.array([-float(glyph.get_center()[0]), -float(glyph.get_center()[1]), 0.0]))
            else:
                glyph.shift(np.array([-float(glyph.get_center()[0]), -float(glyph.get_bottom()[1]), 0.0]))
        return glyphs

    @staticmethod
    def _union_box(mobjects) -> tuple[float, float, float, float]:
        boxes = [_box_of(mobject) for mobject in mobjects]
        return (min(box[0] for box in boxes), max(box[1] for box in boxes),
                min(box[2] for box in boxes), max(box[3] for box in boxes))

    def _quiet_boxes(self) -> list[tuple[float, float, float, float]]:
        """需要挖空网格的安静区：方程、两组轴名，以及随点移动的读数与 x*。"""
        boxes = [self.formula_quiet, *self.axis_label_quiet]
        boxes.extend(_box_of(mobject) for mobject in (*self.readout_values, self.x_star_label))
        return [_pad_box(box, GRID_KEEPOUT_BUFF) for box in boxes]

    def _sync_grid(self, boxes) -> None:
        """把预分配线段按当前纸面平移写到场景坐标，并切掉安静区。"""
        shift = self._paper_shift
        for orientation, position, low, high, pool in self._grid_pool:
            fixed, varying = (shift[0], shift[1]) if orientation == "vertical" else (shift[1], shift[0])
            line_position = position + fixed
            if orientation == "vertical":
                cuts = [(box[2], box[3]) for box in boxes if box[0] <= line_position <= box[1]]
            else:
                cuts = [(box[0], box[1]) for box in boxes if box[2] <= line_position <= box[3]]
            pieces = _free_intervals(low + varying, high + varying, cuts)
            for index, segment in enumerate(pool):
                if index >= len(pieces):
                    segment.set_stroke(opacity=0.0)
                    continue
                a, b = pieces[index]
                if orientation == "vertical":
                    start, end = np.array([line_position, a, 0.0]), np.array([line_position, b, 0.0])
                else:
                    start, end = np.array([a, line_position, 0.0]), np.array([b, line_position, 0.0])
                segment.put_start_and_end_on(start, end)
                segment.set_stroke(opacity=GRID_OPACITY)

    def _sync_ghost(self, boxes) -> None:
        """旧轴虚影：按同一纸面位移写到场景坐标，并用同一组安静区几何裁切。"""
        shift = self._paper_shift
        for orientation, fixed_local, low, high, pool in self._ghost_pool:
            fixed, varying = (shift[1], shift[0]) if orientation == "horizontal" else (shift[0], shift[1])
            line_position = fixed_local + fixed
            if orientation == "horizontal":
                cuts = [(box[0], box[1]) for box in boxes if box[2] <= line_position <= box[3]]
            else:
                cuts = [(box[2], box[3]) for box in boxes if box[0] <= line_position <= box[1]]
            pieces = _free_intervals(low + varying, high + varying, cuts)
            for index, segment in enumerate(pool):
                if index >= len(pieces):
                    segment.set_stroke(opacity=0.0)
                    continue
                a, b = pieces[index]
                if orientation == "horizontal":
                    start, end = np.array([a, line_position, 0.0]), np.array([b, line_position, 0.0])
                else:
                    start, end = np.array([line_position, a, 0.0]), np.array([line_position, b, 0.0])
                segment.put_start_and_end_on(start, end)
                segment.set_stroke(opacity=1.0)


    def _build_derivation_chain(self) -> _MatchingChain:
        first = AnimationGroup(*(_TokenMatching(a, b, run_time=SUBSTITUTION_RUN) for a, b in zip(self.physical_eq, self.substituted_eq)))
        second = AnimationGroup(*(_TokenMatching(a, b, run_time=SIMPLIFICATION_RUN) for a, b in zip(self.substituted_eq, self.simplified_eq)))
        return _MatchingChain((first, SUBSTITUTION_RUN), (second, SIMPLIFICATION_RUN), bar_sets=self.bar_sets, run_time=MORPH_RUN)
    def _set_cell(self, index: int, cell: str, character: str) -> None:
        """切换读数字槽显示的字形：候选字形全部预编译，逐帧只改透明度。"""
        for glyph in self.readout_cells[index][cell]:
            glyph.set_opacity(1.0 if glyph.tex_string == character else 0.0)

    def _layout_cells(self, index: int, anchor) -> None:
        """按固定格宽排布读数的各字槽（括号、符号、整数位、小数点、两位小数、逗号）。

        每个字槽占一个固定格宽，槽内所有候选字形都已归一化到同一参考点
        （符号槽用数学轴，其余用基线），因此换字符时位置完全不动。
        """
        cells = self.readout_cells[index]
        widths = [READOUT_CELL_WIDTHS[cell] for cell in READOUT_CELLS]
        total_width = sum(widths) + READOUT_CELL_BUFF * (len(widths) - 1)
        cursor = float(anchor[0]) - total_width / 2.0
        baseline = float(anchor[1])
        math_axis = baseline + self._digit_math_axis_lift
        for cell, width in zip(READOUT_CELLS, widths):
            for glyph in cells[cell]:
                if cell.startswith("sign"):
                    glyph.shift(np.array([cursor + width / 2.0 - float(glyph.get_center()[0]),
                                          math_axis - float(glyph.get_center()[1]), 0.0]))
                else:
                    glyph.shift(np.array([cursor + width / 2.0 - float(glyph.get_center()[0]),
                                          baseline - float(glyph.get_bottom()[1]), 0.0]))
            cursor += width + READOUT_CELL_BUFF

    def _sync_readouts(self, eta: float, tau: float) -> None:
        equilibrium_coord = (1.0 - eta) * X_STAR
        state_coord = X_STAR + flow_z(tau, Z0) - eta * X_STAR
        pairs = (equilibrium_coord, state_coord)
        state_offset = (READOUT_STATE_OPENING_OFFSET if eta < 0.18
                        else READOUT_STATE_LEFT_OFFSET if tau >= 1.3
                        else READOUT_STATE_RIGHT_OFFSET)
        anchors = (self.equilibrium.get_center() + READOUT_EQUILIBRIUM_OFFSET,
                   self.state_dot.get_center() + state_offset)
        self.readout_anchors = anchors
        self.x_star_label.move_to(self.equilibrium.get_center() + READOUT_X_STAR_OFFSET)
        for index, (pair, anchor) in enumerate(zip(pairs, anchors)):
            self._set_cell(index, "open", "(")
            self._set_cell(index, "comma", ",")
            self._set_cell(index, "close", ")")
            for suffix, value in zip(("1", "2"), pair):
                magnitude = abs(float(value))
                whole = int(magnitude)
                hundredths = int(round((magnitude - whole) * 100.0))
                if hundredths == 100:
                    whole += 1
                    hundredths = 0
                self._set_cell(index, f"sign{suffix}", "+" if value >= 0.0 else "-")
                self._set_cell(index, f"int{suffix}", str(whole))
                self._set_cell(index, f"dot{suffix}", ".")
                self._set_cell(index, f"frac{suffix}a", str(hundredths // 10))
                self._set_cell(index, f"frac{suffix}b", str(hundredths % 10))
            self._layout_cells(index, anchor)

    def _place_bars(self) -> None:
        """bar 跟随其变量字形当前位置（字形在形变中时也保持贴合）。"""
        for pairs in self.bar_pairs:
            for line, part in pairs:
                _place_bar_overlay(line, part)

    def _sync_frame(self) -> None:
        eta, tau = float(self.eta.get_value()), float(self.tau.get_value())
        shift = -eta * MODEL_SCALE * np.array([X_STAR[0], X_STAR[1], 0.0])
        # 网格与旧轴虚影都由 _sync_grid/_sync_ghost 用同一位移写到场景坐标；
        # 每帧重切会改变包围盒，所以不按组中心 move_to，也不整组平移。
        self._paper_shift = shift
        self.initial_labels.set_opacity(1.0 if eta <= 1e-9 else 0.0)
        self.final_labels.set_opacity(1.0 if eta >= 1.0 - 1e-9 else 0.0)
        self.final_label_bars.set_opacity(1.0 if eta >= 1.0 - 1e-9 else 0.0)
        self._place_bars()
        for line, part in self.label_bar_pairs:
            _place_bar_overlay(line, part)
        z = flow_z(tau, Z0)
        state_scene = to_scene(X_STAR + z, eta)
        self.state_dot.move_to(state_scene)
        self.equilibrium.move_to(to_scene(X_STAR, eta))
        self._place_arrow(state_scene, field(X_STAR + z))
        self._place_tail(tau, state_scene, eta)
        self._sync_readouts(eta, tau)
        boxes = self._quiet_boxes()
        self._sync_grid(boxes)
        self._sync_ghost(boxes)

    def _place_arrow(self, start: np.ndarray, vector: np.ndarray) -> None:
        norm = float(np.linalg.norm(vector))
        if norm <= 1e-12:
            self.arrow.set_opacity(0.0)
            return
        direction = np.array([vector[0], vector[1], 0.0]) / norm
        self.arrow.set_opacity(1.0)
        self.arrow.put_start_and_end_on(start, start + ARROW_LENGTH * direction)

    def _place_tail(self, tau: float, state_scene: np.ndarray, eta: float) -> None:
        if tau <= 1e-12:
            for segment in self.tail:
                segment.set_stroke(opacity=0.0)
            return
        times = np.linspace(max(0.0, tau - TAIL_WINDOW), tau, TAIL_SEGMENTS + 1)
        points = np.array([to_scene(X_STAR + flow_z(t, Z0), eta) for t in times])
        for index, segment in enumerate(self.tail):
            segment.put_start_and_end_on(points[index], points[index + 1])
            age = (index + 1) / TAIL_SEGMENTS
            segment.set_stroke(width=TAIL_WIDTH[0] + (TAIL_WIDTH[1] - TAIL_WIDTH[0]) * age,
                               opacity=TAIL_OPACITY[0] + (TAIL_OPACITY[1] - TAIL_OPACITY[0]) * age)
        self.tail[-1].put_start_and_end_on(points[-2], state_scene)

