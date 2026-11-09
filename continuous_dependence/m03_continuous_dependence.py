"""M03 · 有限时域连续依赖 —— 白底相平面，三遍同窗对照。

数学契约
    ẋ = (a·I + ω·J)·x，a = 0.2，ω = 1，J = [[0,−1],[1,0]]
    闭式流映射 φ(τ; x0) = e^{aτ}·R(ωτ)·x0，R 为逆时针旋转
    参考初值 y0 = (1, 0)，参考解 y(τ) = e^{0.2τ}(cos τ, sin τ)
    窗长 T = 4，容差 ε = 0.4，δ = (ε/2)·e^{−aT} = 0.2·e^{−0.8} ≈ 0.08986579
    扰动方向 u = (1, 1)/√2
    A 遍初值 z_A0 = y0 + δ·u，精确误差 ‖z_A(τ) − y(τ)‖ = δ·e^{aτ}，窗末 = 0.2 = ε/2
    B 遍初值 z_B0 = y0 + (2/3)δ·u，误差 e_B(τ) = (2/3)·e_A(τ)，窗末 = 0.4/3
    C 遍初值 z_C0 = y0 + (1/3)δ·u，误差 e_C(τ) = (1/3)·e_A(τ)，窗末 = 0.2/3

时钟契约（影片秒 s；边界皆为 1/30 s 的整数倍）
    0.0 – 1.2   A 静置，τ = 0
    1.2 – 4.7   A 运动，τ = (8/7)(s − 1.2)：0 → 4
    4.7 – 5.2   A 冻结，τ = 4
    5.2 – 5.7   B 静置，τ = 0（A 终态直接切换；A 历史作极淡背景）
    5.7 – 9.2   B 运动，τ = (8/7)(s − 5.7)：0 → 4
    9.2 – 9.9   B 冻结，τ = 4
    9.9 – 10.4  C 静置，τ = 0（B 终态直接切换；A、B 历史作极淡背景）
    10.4 – 13.9 C 运动，τ = (8/7)(s − 10.4)：0 → 4
    13.9 – 14.6 C 冻结，τ = 4（片尾保留完整终态，不追加白场）

遍次边界通过同步 clear / τ 复位 / rebuild 切换，不插入等待、白帧或合成的物理运动。

三遍只画“当前同 τ 截面”；后续样本分别为 (2/3)δ·u 与 (1/3)δ·u，历史轨迹冻结淡出。
画幅 14.4 × 10.8 场景单位（1440 × 1080 px ⇒ 100 px/单位），4:3，白底；数学原点落在画幅中心。
画面 = 铺满画幅的坐标网格 + 延伸到画幅近边的数学轴名 x₁/x₂（箭尖完整可见、轴名在画内）
+ 左上公式/读数面板（用户本场景明确要求）：两行分量系统方程，以及随 τ 实时更新的
y(τ)、z(τ) 两位小数读数；读数用预生成字形替换，逐帧不编译 TeX。
无标题/字幕，无进度轨/终点帽/进度标记。
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from manim import *
from manim.utils.tex import TexTemplate
from manim.utils.tex_templates import TexTemplateLibrary

# ── 数学契约常量 ────────────────────────────────────────────────────────────
A = 0.2
OMEGA = 1.0
T = 4.0
EPSILON = 0.4
DELTA = 0.5 * EPSILON * float(np.exp(-A * T))
Y0 = np.array([1.0, 0.0])
U = np.array([1.0, 1.0]) / np.sqrt(2.0)
Z0_A = Y0 + DELTA * U
Z0_B = Y0 + (2.0 / 3.0) * DELTA * U
Z0_C = Y0 + (1.0 / 3.0) * DELTA * U

# ── 时钟契约常量（全部由 τ 速率与相位时长推出）──────────────────────────────
TAU_PER_SECOND = 8.0 / 7.0
MOTION_RUN = T / TAU_PER_SECOND  # 3.5 s：τ 从 0 线性推进到 T
A_STATIC_RUN = 1.2
A_HOLD_RUN = 0.5
B_STATIC_RUN = 0.5
B_HOLD_RUN = 0.7
C_STATIC_RUN = 0.5
C_HOLD_RUN = 0.7
A_MOTION_START = A_STATIC_RUN
A_MOTION_END = A_MOTION_START + MOTION_RUN
B_START = A_MOTION_END + A_HOLD_RUN
B_MOTION_START = B_START + B_STATIC_RUN
B_MOTION_END = B_MOTION_START + MOTION_RUN
B_HOLD_END = B_MOTION_END + B_HOLD_RUN
C_START = B_HOLD_END
C_MOTION_START = C_START + C_STATIC_RUN
C_MOTION_END = C_MOTION_START + MOTION_RUN
FILM_END = C_MOTION_END + C_HOLD_RUN

# 画幅（与 continuous_dependence/manim.cfg 一致；100 px / 场景单位）
FRAME_WIDTH = 14.4
FRAME_HEIGHT = 10.8


# ── 构图常量（场景单位；x/y 共用 MODEL_SCALE ⇒ 各向同性）────────────────────
# 数学原点放在画幅中心，轴范围关于 0 对称：内容包络 = 参考/扰动轨 ∪ ε 圆
# x∈[−2.312, 1.420]、y∈[−2.084, 1.797]（模型单位）落在轴内。
MODEL_SCALE = 2.2
# 轴箭尖顶点到画幅边的场景余量（2026-11-01 统一规范：轴延伸到画幅近边，
# 箭尖完整可见、不被裁切）。轴范围由画幅反推，保持关于 0 对称与各向同性；
# 箭尖顶点即 Axes 端点，故 bbox 到画幅边恰好留 AXIS_TIP_MARGIN。
AXIS_TIP_MARGIN = 0.20
_AXIS_HALF_X = (FRAME_WIDTH / 2.0 - AXIS_TIP_MARGIN) / MODEL_SCALE
_AXIS_HALF_Y = (FRAME_HEIGHT / 2.0 - AXIS_TIP_MARGIN) / MODEL_SCALE
X_RANGE = (-_AXIS_HALF_X, _AXIS_HALF_X, 1)
Y_RANGE = (-_AXIS_HALF_Y, _AXIS_HALF_Y, 1)
ORIGIN_SCENE = np.zeros(3)

# ── 身份色（全局表；集合一律不填色）────────────────────────────────────────
C_REFERENCE = "#70877B"
C_PERTURBED = "#AB4A98"
C_CONNECTOR = "#718087"
C_EPSILON = "#C49A35"
C_AXIS = "#333333"
C_GRID = "#DFE4E7"

# ── 排版模板：全片数学文字统一使用真粗体（\boldmath，非描边伪造）───────────
BOLD_TEX_TEMPLATE = TexTemplate(
    preamble=TexTemplateLibrary.default.preamble + "\n" + r"\usepackage{bm}",
    post_doc_commands=r"\boldmath",
)

# ── 线型与几何（场景单位）──────────────────────────────────────────────────
REF_DASH_ON = 0.24
REF_DASH_OFF = 0.16
REF_STROKE = 4.0
PERT_STROKE = 4.2
CONNECTOR_STROKE = 3.6
EPS_DASH_ON = 0.12
EPS_DASH_OFF = 0.10
EPS_STROKE = 2.8
STATE_R = 0.026
PERT_SEGMENT = 0.1
GHOST_OPACITY = 0.2
AXIS_TIP_WIDTH = 0.28
AXIS_TIP_HEIGHT = 0.28
TRAJ_SAMPLES = 4001

# ── 坐标网格与轴名 ─────────────────────────────────────────────────────────
GRID_STEP = 0.5
GRID_STROKE = 1.0
GRID_CLEARANCE = 0.12  # 面板外扩净空：与面板相交的格线段整段剔除
AXIS_STROKE_WIDTH = 2.9
AXIS_LABEL_FONT_SIZE = 44
AXIS_NAME_EDGE_MARGIN = 0.30  # 轴名字框到画幅边的净空
AXIS_NAME_AXIS_GAP = 0.24  # 轴名字框到轴线（含箭尖）的净空

# ── 左上公式 / 实时读数面板 ────────────────────────────────────────────────
EQUATION_FONT_SIZE = 39
READOUT_FONT_SIZE = 36
STATE_LABEL_FONT_SIZE = 39
STATE_LABEL_OFFSET = 0.72
STATE_LABEL_AXIS_CLEARANCE = 0.05
STATE_LABEL_CIRCLE_CLEARANCE = 0.12
STATE_LABEL_PATH_CLEARANCE = 0.06
STATE_LABEL_MAX_LEADER = 1.8
STATE_LABEL_ANGLES = tuple(float(angle) for angle in np.arange(32) * np.pi / 16)
STATE_LABEL_LEADER_STROKE = 1.8
READOUT_DECIMALS = 2
PANEL_BLOCK_GAP = 0.10
PANEL_BUFF = 0.30
PANEL_CORNER = UL
PANEL_LINE_GAP = 0.05
PANEL_CURVE_CLEARANCE = 0.12
SYSTEM_EQUATIONS_TEX = (
    r"\dot{x}_1 = 0.2\,x_1 - x_2",
    r"\dot{x}_2 = x_1 + 0.2\,x_2",
)
# 读数模板：一行 = 前缀 + "=" + "(±d.dd, ±d.dd)"；除符号槽与数字槽外全部是固定字形。
READOUT_TAIL = (
    "=",
    "(",
    "+",
    "8",
    ".",
    "8",
    "8",
    ",",
    "+",
    "8",
    ".",
    "8",
    "8",
    ")",
)
# 两个坐标字段在模板 submobject 中的索引：符号 + 个位 + 十分位 + 百分位。
READOUT_FIELD_ARGS = ((3, 4, 6, 7), (9, 10, 12, 13))
READOUT_GLYPHS = "0123456789+-"

# ── 模型层（可被测试直接调用）──────────────────────────────────────────────
def rotation(theta: float) -> np.ndarray:
    """逆时针旋转矩阵 R(θ)."""
    return np.array(
        [[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]]
    )


def flow(tau: float, x0: np.ndarray) -> np.ndarray:
    """闭式流映射 φ(τ; x0) = e^{aτ}·R(ωτ)·x0."""
    return float(np.exp(A * tau)) * (
        rotation(OMEGA * tau) @ np.asarray(x0, dtype=float)
    )


def reference(tau: float) -> np.ndarray:
    """参考解 y(τ) = e^{aτ}·R(ωτ)·y0."""
    return flow(tau, Y0)


def dashed_circle(
    center: np.ndarray,
    radius: float,
    pattern: tuple[tuple[float, bool], ...],
    color: str,
    stroke_width: float,
) -> VGroup:
    """按循环 pattern（弧长, 是否描画）把圆周切成虚线段（不填色）。"""
    circumference = 2 * np.pi * radius
    group = VGroup()
    position = 0.0
    index = 0
    while position < circumference - 1e-12:
        length, drawn = pattern[index % len(pattern)]
        end = min(position + length, circumference)
        if drawn and end > position + 1e-12:
            a0, a1 = position / radius, end / radius
            group.add(
                Line(
                    center + radius * np.array([np.cos(a0), np.sin(a0), 0.0]),
                    center + radius * np.array([np.cos(a1), np.sin(a1), 0.0]),
                    color=color,
                    stroke_width=stroke_width,
                )
            )
        position = end
        index += 1
    return group


# ── 弧长几何（一次预计算，逐帧只做标量查表）────────────────────────────────
def cumulative_length(points: np.ndarray) -> np.ndarray:
    """折线累计弧长（场景单位）。"""
    steps = np.linalg.norm(np.diff(points, axis=0), axis=1)
    return np.concatenate(([0.0], np.cumsum(steps)))


def point_at(points: np.ndarray, cum: np.ndarray, scene_length: float) -> np.ndarray:
    """弧长 → 场景点（在预计算折线上做一次线性插值）。"""
    index = int(np.searchsorted(cum, scene_length, side="right")) - 1
    index = min(max(index, 0), len(cum) - 2)
    span = float(cum[index + 1] - cum[index])
    weight = 0.0 if span <= 0.0 else (scene_length - cum[index]) / span
    return points[index] + weight * (points[index + 1] - points[index])


def uniform_segments(
    total: float, length: float
) -> tuple[np.ndarray, np.ndarray]:
    """把 [0, total] 等分成首尾相接的实线小段。"""
    count = max(1, int(np.ceil(total / length)))
    edges = np.linspace(0.0, total, count + 1)
    return edges[:-1], edges[1:]


def dash_segments(
    total: float, on: float, off: float
) -> tuple[np.ndarray, np.ndarray]:
    """按弧长锚定的虚线段：每 on 画一段，空 off，末段可截断。"""
    starts = np.arange(0.0, total, on + off)
    return starts, np.minimum(starts + on, total)


def _subtract_span(
    lo: float, hi: float, cut: tuple[float, float]
) -> list[tuple[float, float]]:
    """从 [lo, hi] 里扣掉开区间 cut；返回剩余的一到两段（全扣掉则为空）。"""
    if cut[1] <= lo or cut[0] >= hi:
        return [(lo, hi)]
    spans = []
    if cut[0] > lo:
        spans.append((lo, cut[0]))
    if cut[1] < hi:
        spans.append((cut[1], hi))
    return spans

def _segments_hit_box(
    starts: np.ndarray, ends: np.ndarray, box: tuple[float, float, float, float]
) -> bool:
    """一批线段是否与轴对齐矩形相交（向量化 Liang–Barsky 裁剪）。"""
    if len(starts) == 0:
        return False
    left, right, bottom, top = box
    x0, y0 = starts[:, 0], starts[:, 1]
    dx, dy = ends[:, 0] - x0, ends[:, 1] - y0
    t_enter = np.zeros(len(starts))
    t_exit = np.ones(len(starts))
    alive = np.ones(len(starts), dtype=bool)
    for p, q in (
        (-dx, x0 - left),
        (dx, right - x0),
        (-dy, y0 - bottom),
        (dy, top - y0),
    ):
        # 约束形式 p·t ≤ q：p > 0 收 t_exit，p < 0 抬 t_enter；
        # p == 0 时该约束要么恒成立（q ≥ 0），要么整段落在半平面外（q < 0）。
        parallel = np.abs(p) < 1e-12
        alive &= ~(parallel & (q < 0.0))
        ratio = q / np.where(parallel, 1.0, p)
        entering = p < 0.0
        update = alive & ~parallel
        t_enter = np.where(update & entering, np.maximum(t_enter, ratio), t_enter)
        t_exit = np.where(update & ~entering, np.minimum(t_exit, ratio), t_exit)
        alive &= t_enter <= t_exit
    return bool(alive.any())


# ── 实时读数（预生成字形 + 槽位替换：逐帧不编译 TeX）────────────────────────
def format_coordinate(value: float) -> str:
    """定点读数：始终带符号、固定 5 字符（例如 +1.02 / -2.31，绝不出现 -0.00）。"""
    rounded = round(float(value), READOUT_DECIMALS)
    if rounded == 0.0:
        rounded = 0.0  # 归掉 -0.0，避免读数出现 -0.00
    return f"{rounded:+.{READOUT_DECIMALS}f}"


@lru_cache(maxsize=None)
def glyph_pool() -> dict[str, MathTex]:
    """全部会变化的字形（0–9 与 ±）只编译一次，整片复用。"""
    return {
        char: MathTex(
            char, font_size=READOUT_FONT_SIZE, color=C_AXIS, tex_template=BOLD_TEX_TEMPLATE
        )
        for char in READOUT_GLYPHS
    }


@lru_cache(maxsize=1)
def state_label_templates() -> tuple[MathTex, MathTex]:
    """状态字形只生成一次，三遍各持独立副本。"""
    return (
        MathTex(
            r"y(\tau)",
            font_size=STATE_LABEL_FONT_SIZE,
            color=C_REFERENCE,
            tex_template=BOLD_TEX_TEMPLATE,
        ),
        MathTex(
            r"z(\tau)",
            font_size=STATE_LABEL_FONT_SIZE,
            color=C_PERTURBED,
            tex_template=BOLD_TEX_TEMPLATE,
        ),
    )


@dataclass(eq=False)
class _GlyphSlot:
    """一个会变化的字形槽：位置锚在模板占位字形上，内容按当前值替换。"""

    mob: MathTex
    char: str
    anchor: Mobject


@dataclass(eq=False)
class _Readout:
    """一行向量读数：两个坐标字段，每字段 4 个槽（符号 + 三位数字）。"""

    fields: list[list[_GlyphSlot]]
    last: tuple[str, str] | None = None


def build_readout(prefix: str) -> tuple[MathTex, _Readout]:
    """建一行读数模板：固定字形留在原位，可变的符号/数字槽用预生成字形覆盖。"""
    template = MathTex(
        prefix,
        *READOUT_TAIL,
        font_size=READOUT_FONT_SIZE,
        color=C_AXIS,
        tex_template=BOLD_TEX_TEMPLATE,
    )
    fields = []
    for indexes in READOUT_FIELD_ARGS:
        slots = []
        for index in indexes:
            anchor = template.submobjects[index]
            char = READOUT_TAIL[index - 1]  # submobject 0 是前缀
            anchor.set_opacity(0.0)
            glyph = glyph_pool()[char].copy()
            template.add(glyph)
            glyph.move_to(anchor.get_center())
            slots.append(_GlyphSlot(mob=glyph, char=char, anchor=anchor))
        fields.append(slots)
    return template, _Readout(fields=fields)


def set_readout(readout: _Readout, x: float, y: float) -> None:
    """按当前 (x, y) 刷新一行读数；只有字符真的变化时才替换字形。"""
    texts = (format_coordinate(x), format_coordinate(y))
    if texts == readout.last:
        return
    readout.last = texts
    for text, slots in zip(texts, readout.fields):
        for char, slot in zip((text[0], text[1], text[3], text[4]), slots):
            if char == slot.char:
                continue
            slot.char = char
            slot.mob.become(glyph_pool()[char])
            slot.mob.move_to(slot.anchor.get_center())


@dataclass(eq=False)
class _PathReveal:
    """一条轨迹的渐进显影状态：静态段 + 一个负责裁剪前沿的 tip 线。"""

    segments: VGroup
    tip: Line
    starts: np.ndarray
    ends: np.ndarray
    points: np.ndarray
    cum: np.ndarray
    seg_start_pts: np.ndarray
    seg_end_pts: np.ndarray
    shown: int = 0


@dataclass(eq=False)
class _Pass:
    """一遍对照的全部构件与几何缓存（单一 τ 驱动）。"""

    axes: Axes
    z0: np.ndarray
    taus: np.ndarray
    ref_dot: Dot
    pert_dot: Dot
    connector: Line
    ref_label: MathTex
    pert_label: MathTex
    ref_leader: Line
    pert_leader: Line
    eps_circle: VGroup
    eps_offset: np.ndarray
    pert_reveal: _PathReveal
    panel: VGroup
    readout_y: _Readout
    readout_z: _Readout
    group: VGroup
    ref_reveal: _PathReveal | None = None


class M03ContinuousDependence(Scene):
    """有限时域连续依赖：同窗三初值，误差同比例更小（≠ 稳定）。"""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        self.tau = ValueTracker(0.0)

        axes = self._build_axes()
        axis_names = self._build_axis_names(axes)

        # 先加带 updater 的活动组、再加静态构件：本帧全部对象逐帧重绘，
        # 避免 manim 把轴烘成静态底图后 ε 圆（更低 z）反压到轴线上。
        pass_a = self._build_pass(axes, Z0_A, reference_history=True)
        grid = self._build_grid(axes, pass_a.panel)
        self._activate(pass_a)
        self.add(grid, axes, axis_names)
        self.wait(A_STATIC_RUN)
        self._play_pass(A_HOLD_RUN)

        # 直接剪辑复位：同步替换活动遍，输出中不生成中间白帧。
        self._clear_frame()
        # B 遍：(2/3)δ 样本；A 已完成的轨迹降为极淡背景，参考轨不重复画满不透明
        self.tau.set_value(0.0)
        pass_b = self._build_pass(axes, Z0_B, reference_history=False)
        ghosts = self._freeze_pass(pass_a)
        self._activate(pass_b)
        self.add(grid, axes, axis_names, ghosts)
        self.wait(B_STATIC_RUN)
        self._play_pass(B_HOLD_RUN)

        # 直接剪辑复位：同步替换活动遍，输出中不生成中间白帧。
        self._clear_frame()
        self.tau.set_value(0.0)
        pass_c = self._build_pass(axes, Z0_C, reference_history=False)
        ghosts_b = self._freeze_pass(pass_b)
        ghosts = VGroup(ghosts, ghosts_b)
        self._activate(pass_c)
        self.add(grid, axes, axis_names, ghosts)
        self.wait(C_STATIC_RUN)
        self._play_pass(C_HOLD_RUN)

    # ── 时间线 ──────────────────────────────────────────────────────────────
    def _play_pass(self, hold_run: float) -> None:
        """一遍运动：τ 从 0 线性推进到 T，随后冻结 hold。"""
        self.play(self.tau.animate.set_value(T), run_time=MOTION_RUN, rate_func=linear)
        self.wait(hold_run)

    def _clear_frame(self) -> None:
        self.remove(*list(self.mobjects))

    # ── 静态构件 ────────────────────────────────────────────────────────────
    def _build_axes(self) -> Axes:
        axes = Axes(
            x_range=list(X_RANGE),
            y_range=list(Y_RANGE),
            x_length=(X_RANGE[1] - X_RANGE[0]) * MODEL_SCALE,
            y_length=(Y_RANGE[1] - Y_RANGE[0]) * MODEL_SCALE,
            tips=True,
            axis_config={
                "color": C_AXIS,
                "stroke_width": AXIS_STROKE_WIDTH,
                "include_numbers": False,
                "include_ticks": False,
                # 轴尖按轴配置收小：manim 会自动把轴线末端收到箭尖根部（无缝隙、无重叠）
                "tip_width": AXIS_TIP_WIDTH,
                "tip_height": AXIS_TIP_HEIGHT,
            },
        )
        # 把模型原点 (0,0) 放到指定的场景点，而不是硬编码 move_to
        axes.shift(ORIGIN_SCENE - axes.c2p(0, 0))
        axes.set_z_index(2)
        return axes

    def _build_axis_names(self, axes: Axes) -> VGroup:
        """轴名放在画幅内的安静位置：x_1 在 x 轴右段下方，x_2 在 y 轴上方左侧。

        轴延伸到画幅近边后，箭头外侧已经没有空间，故轴名改放轴内侧：
        只按画幅内缩与轴线间隔定位，整块字框留在画幅内、不压轴线与箭尖。
        """
        x1 = MathTex(
            r"x_1",
            font_size=AXIS_LABEL_FONT_SIZE,
            color=C_AXIS,
            tex_template=BOLD_TEX_TEMPLATE,
        )
        x2 = MathTex(
            r"x_2",
            font_size=AXIS_LABEL_FONT_SIZE,
            color=C_AXIS,
            tex_template=BOLD_TEX_TEMPLATE,
        )
        axis_x, axis_y = (float(value) for value in axes.c2p(0.0, 0.0)[:2])
        x1.move_to(
            np.array(
                [
                    FRAME_WIDTH / 2.0 - AXIS_NAME_EDGE_MARGIN - x1.width / 2.0,
                    axis_y - AXIS_NAME_AXIS_GAP - x1.height / 2.0,
                    0.0,
                ]
            )
        )
        x2.move_to(
            np.array(
                [
                    axis_x - AXIS_NAME_AXIS_GAP - x2.width / 2.0,
                    FRAME_HEIGHT / 2.0 - AXIS_NAME_EDGE_MARGIN - x2.height / 2.0,
                    0.0,
                ]
            )
        )
        names = VGroup(x1, x2)
        names.set_z_index(2)
        return names

    def _build_grid(self, axes: Axes, panel: Mobject) -> VGroup:
        """半单位格线铺满画幅；范围由画幅边界反推，与轴长解耦，面板附近线段裁除。"""
        left = float(axes.p2c(np.array([panel.get_left()[0], 0.0, 0.0]))[0])
        right = float(axes.p2c(np.array([panel.get_right()[0], 0.0, 0.0]))[0])
        bottom = float(axes.p2c(np.array([0.0, panel.get_bottom()[1], 0.0]))[1])
        top = float(axes.p2c(np.array([0.0, panel.get_top()[1], 0.0]))[1])
        cut = (
            left - GRID_CLEARANCE,
            right + GRID_CLEARANCE,
            bottom - GRID_CLEARANCE,
            top + GRID_CLEARANCE,
        )
        x_min = float(axes.p2c(np.array([-FRAME_WIDTH / 2, 0.0, 0.0]))[0])
        x_max = float(axes.p2c(np.array([FRAME_WIDTH / 2, 0.0, 0.0]))[0])
        y_min = float(axes.p2c(np.array([0.0, -FRAME_HEIGHT / 2, 0.0]))[1])
        y_max = float(axes.p2c(np.array([0.0, FRAME_HEIGHT / 2, 0.0]))[1])
        grid = VGroup()
        for k in GRID_STEP * np.arange(
            np.ceil(x_min / GRID_STEP),
            np.floor(x_max / GRID_STEP) + 1,
        ):
            spans = [(y_min, y_max)]
            if cut[0] <= k <= cut[1]:
                spans = _subtract_span(y_min, y_max, (cut[2], cut[3]))
            for lo, hi in spans:
                grid.add(
                    Line(
                        axes.c2p(k, lo),
                        axes.c2p(k, hi),
                        color=C_GRID,
                        stroke_width=GRID_STROKE,
                    )
                )
        for k in GRID_STEP * np.arange(
            np.ceil(y_min / GRID_STEP),
            np.floor(y_max / GRID_STEP) + 1,
        ):
            spans = [(x_min, x_max)]
            if cut[2] <= k <= cut[3]:
                spans = _subtract_span(x_min, x_max, (cut[0], cut[1]))
            for lo, hi in spans:
                grid.add(
                    Line(
                        axes.c2p(lo, k),
                        axes.c2p(hi, k),
                        color=C_GRID,
                        stroke_width=GRID_STROKE,
                    )
                )
        grid.set_z_index(-1)
        return grid
    def _build_panel(self) -> tuple[VGroup, _Readout, _Readout]:
        """左上公式 / 实时读数面板：方程与数值读数保持清楚层级。"""
        equations = VGroup(
            *[
                MathTex(
                    tex,
                    font_size=EQUATION_FONT_SIZE,
                    color=C_AXIS,
                    tex_template=BOLD_TEX_TEMPLATE,
                )
                for tex in SYSTEM_EQUATIONS_TEX
            ]
        ).arrange(DOWN, aligned_edge=LEFT, buff=PANEL_LINE_GAP)
        y_line, y_readout = build_readout(r"y(\tau)")
        z_line, z_readout = build_readout(r"z(\tau)")
        readouts = VGroup(y_line, z_line).arrange(DOWN, aligned_edge=LEFT, buff=PANEL_LINE_GAP)
        readouts.next_to(equations, DOWN, aligned_edge=LEFT, buff=PANEL_BLOCK_GAP)
        panel = VGroup(equations, readouts)
        panel.set_z_index(2.5)
        panel.move_to(
            np.array(
                [
                    -FRAME_WIDTH / 2 + PANEL_BUFF + panel.width / 2,
                    FRAME_HEIGHT / 2 - PANEL_BUFF - panel.height / 2,
                    0.0,
                ]
            )
        )
        return panel, y_readout, z_readout

    # ── 一遍对照 ────────────────────────────────────────────────────────────
    def _build_pass(
        self, axes: Axes, z0: np.ndarray, reference_history: bool
    ) -> _Pass:
        """构建一遍对照的全部构件（τ = 0 姿态，未加入场景）。"""
        taus = np.linspace(0.0, T, TRAJ_SAMPLES)
        origin_ref = axes.c2p(*reference(0.0))

        eps_circle = dashed_circle(
            origin_ref,
            EPSILON * MODEL_SCALE,
            ((EPS_DASH_ON, True), (EPS_DASH_OFF, False)),
            C_EPSILON,
            EPS_STROKE,
        )
        eps_circle.set_z_index(1)
        # 虚线首尾不一定落在正圆极值点上，bbox 中心与构造圆心有一个固定偏移；
        # 建一次缓存，逐帧只用它做绝对定位。
        eps_offset = np.array(eps_circle.get_center()) - origin_ref

        ref_dot = Dot(radius=STATE_R, color=C_REFERENCE).move_to(origin_ref)
        pert_dot = Dot(radius=STATE_R, color=C_PERTURBED).move_to(
            axes.c2p(*flow(0.0, z0))
        )
        ref_dot.set_z_index(5)
        pert_dot.set_z_index(5)
        connector = Line(
            origin_ref,
            axes.c2p(*flow(0.0, z0)),
            color=C_CONNECTOR,
            stroke_width=CONNECTOR_STROKE,
        )
        # 连接线压在两状态点上层（z=6），确保极短的 C 初始误差线仍能看到。
        connector.set_z_index(6)
        ref_label, pert_label = (label.copy() for label in state_label_templates())
        ref_leader = Line(origin_ref, origin_ref + LEFT * 0.1, color=C_REFERENCE, stroke_width=STATE_LABEL_LEADER_STROKE)
        pert_leader = Line(origin_ref, origin_ref + RIGHT * 0.1, color=C_PERTURBED, stroke_width=STATE_LABEL_LEADER_STROKE)
        for mob in (ref_label, pert_label, ref_leader, pert_leader):
            mob.set_z_index(7)

        pert_points = np.array(
            [axes.c2p(*flow(tau, z0)) for tau in taus], dtype=float
        )
        pert_cum = cumulative_length(pert_points)
        pert_starts, pert_ends = uniform_segments(
            float(pert_cum[-1]), PERT_SEGMENT
        )
        pert_reveal = self._build_path(
            pert_points, pert_cum, pert_starts, pert_ends, C_PERTURBED, PERT_STROKE
        )

        ref_reveal = None
        if reference_history:
            ref_points = np.array(
                [axes.c2p(*reference(tau)) for tau in taus], dtype=float
            )
            ref_cum = cumulative_length(ref_points)
            ref_starts, ref_ends = dash_segments(
                float(ref_cum[-1]), REF_DASH_ON, REF_DASH_OFF
            )
            ref_reveal = self._build_path(
                ref_points, ref_cum, ref_starts, ref_ends, C_REFERENCE, REF_STROKE
            )

        panel, readout_y, readout_z = self._build_panel()
        group = VGroup()
        if ref_reveal is not None:
            group.add(ref_reveal.segments, ref_reveal.tip)
        group.add(
            pert_reveal.segments,
            pert_reveal.tip,
            eps_circle,
            connector,
            ref_dot,
            pert_dot,
            ref_label,
            pert_label,
            ref_leader,
            pert_leader,
            panel,
        )

        return _Pass(
            axes=axes,
            z0=z0,
            taus=taus,
            ref_dot=ref_dot,
            pert_dot=pert_dot,
            connector=connector,
            eps_circle=eps_circle,
            ref_label=ref_label,
            pert_label=pert_label,
            ref_leader=ref_leader,
            pert_leader=pert_leader,
            eps_offset=eps_offset,
            pert_reveal=pert_reveal,
            panel=panel,
            readout_y=readout_y,
            readout_z=readout_z,
            group=group,
            ref_reveal=ref_reveal,
        )

    def _build_path(
        self,
        points: np.ndarray,
        cum: np.ndarray,
        starts: np.ndarray,
        ends: np.ndarray,
        color: str,
        stroke_width: float,
    ) -> _PathReveal:
        """按预计算弧长切段建轨迹：段几何只算一次，逐帧只改显隐/前沿。"""
        segments = VGroup(
            *[
                Line(
                    point_at(points, cum, start),
                    point_at(points, cum, end),
                    color=color,
                    stroke_width=stroke_width,
                ).set_stroke(opacity=0.0)
                for start, end in zip(starts, ends)
            ]
        )
        segments.set_z_index(3)
        tip = Line(
            point_at(points, cum, 0.0),
            point_at(points, cum, 0.0),
            color=color,
            stroke_width=stroke_width,
        ).set_stroke(opacity=0.0)
        tip.set_z_index(3)
        seg_start_pts = np.array([point_at(points, cum, start) for start in starts])
        seg_end_pts = np.array([point_at(points, cum, end) for end in ends])
        return _PathReveal(
            segments=segments,
            tip=tip,
            starts=starts,
            ends=ends,
            points=points,
            cum=cum,
            seg_start_pts=seg_start_pts,
            seg_end_pts=seg_end_pts,
        )

    def _activate(self, p: _Pass) -> None:
        """先摆到 τ=0 完整姿态，再挂 updater 并入场。"""
        self._update_pass(p)
        p.group.add_updater(lambda _mob: self._update_pass(p))
        self.add(p.group)

    def _freeze_pass(self, p: _Pass) -> VGroup:
        """把一遍已完成的轨迹冻结为极淡背景（不含状态点/连接线/ε 圆）。"""
        p.group.clear_updaters()
        ghosts = VGroup()
        if p.ref_reveal is not None:
            ghosts.add(p.ref_reveal.segments)
        ghosts.add(p.pert_reveal.segments)
        ghosts.set_stroke(opacity=GHOST_OPACITY)
        ghosts.set_z_index(0.5)
        return ghosts

    def _visible_path_segments(
        self, reveal: _PathReveal, path_length: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """当前 τ 下已经显影的轨迹段端点（末段按前沿裁剪）。"""
        count = int(np.searchsorted(reveal.starts, path_length, side="left"))
        if count == 0:
            empty = np.zeros((0, 3))
            return empty, empty
        starts = reveal.seg_start_pts[:count]
        ends = reveal.seg_end_pts[:count].copy()
        if reveal.ends[count - 1] > path_length:
            ends[-1] = point_at(reveal.points, reveal.cum, path_length)
        return starts, ends

    def _choose_label_center(
        self,
        p: _Pass,
        label: MathTex,
        point: np.ndarray,
        ideal: np.ndarray,
        circle_center: np.ndarray,
        circle_radius: float,
        obstacles: list[tuple[np.ndarray, np.ndarray, float]],
        placed: list[tuple[float, float, float, float]],
    ) -> np.ndarray:
        """在确定性候选中挑一个清晰可读的标签位置。

        约束：画幅内、有限坐标轴净空、面板净空、已放标签净空、
        固定容差圆外侧，以及已显影轨迹段（按净空外扩）之外。
        优先用理想位置的四个切向挪动；都不行时沿容差圆周按引线长度择优。
        """
        half_width = label.width / 2
        half_height = label.height / 2
        frame_x, frame_y = FRAME_WIDTH / 2, FRAME_HEIGHT / 2
        panel = p.panel
        panel_box = (
            panel.get_left()[0],
            panel.get_right()[0],
            panel.get_bottom()[1],
            panel.get_top()[1],
        )

        def box_of(center: np.ndarray) -> tuple[float, float, float, float]:
            return (
                float(center[0] - half_width),
                float(center[0] + half_width),
                float(center[1] - half_height),
                float(center[1] + half_height),
            )

        def circle_distance(box: tuple[float, float, float, float]) -> float:
            dx = max(circle_center[0] - box[1], 0.0, box[0] - circle_center[0])
            dy = max(circle_center[1] - box[3], 0.0, box[2] - circle_center[1])
            return float(np.hypot(dx, dy))

        def acceptable(center: np.ndarray) -> bool:
            box = box_of(center)
            if not (
                box[0] > -frame_x and box[1] < frame_x
                and box[2] > -frame_y and box[3] < frame_y
            ):
                return False
            axis_clear = (
                box[1] <= min(p.axes.x_axis.get_start()[0], p.axes.x_axis.get_end()[0])
                or box[0] >= max(p.axes.x_axis.get_start()[0], p.axes.x_axis.get_end()[0])
                or box[2] >= STATE_LABEL_AXIS_CLEARANCE
                or box[3] <= -STATE_LABEL_AXIS_CLEARANCE
            ) and (
                box[3] <= min(p.axes.y_axis.get_start()[1], p.axes.y_axis.get_end()[1])
                or box[2] >= max(p.axes.y_axis.get_start()[1], p.axes.y_axis.get_end()[1])
                or box[1] <= -STATE_LABEL_AXIS_CLEARANCE
                or box[0] >= STATE_LABEL_AXIS_CLEARANCE
            )
            if not axis_clear:
                return False
            if not (
                box[1] + 0.05 <= panel_box[0] or box[0] - 0.05 >= panel_box[1]
                or box[3] + 0.05 <= panel_box[2] or box[2] - 0.05 >= panel_box[3]
            ):
                return False
            for other in placed:
                if not (
                    box[1] + 0.05 <= other[0] or box[0] - 0.05 >= other[1]
                    or box[3] + 0.05 <= other[2] or box[2] - 0.05 >= other[3]
                ):
                    return False
            if circle_distance(box) < circle_radius:
                return False
            for starts, ends, margin in obstacles:
                grown = (
                    box[0] - margin,
                    box[1] + margin,
                    box[2] - margin,
                    box[3] + margin,
                )
                if _segments_hit_box(starts, ends, grown):
                    return False
            return True

        # 理想位置在容差圆内侧（标签总是贴着状态点），因此直接从圆外候选开始。

        # 其次：把字框整体挪到容差圆外侧的四个切向位置。
        ideal_box = box_of(ideal)
        for shift_x, shift_y in (
            (circle_center[0] - circle_radius - ideal_box[1], 0.0),
            (circle_center[0] + circle_radius - ideal_box[0], 0.0),
            (0.0, circle_center[1] - circle_radius - ideal_box[3]),
            (0.0, circle_center[1] + circle_radius - ideal_box[2]),
        ):
            center = np.array([ideal[0] + shift_x, ideal[1] + shift_y, 0.0])
            if acceptable(center):
                return center
        # 圆周方向的候选：沿 32 个方向二分出刚好落在圆外的字框，
        # 再按引线长度择优（确定性）。
        best = None
        for order, angle in enumerate(STATE_LABEL_ANGLES):
            direction = np.array([np.cos(angle), np.sin(angle), 0.0])
            low, high = 0.0, circle_radius + half_width + half_height + 2.0
            for _ in range(40):
                middle = 0.5 * (low + high)
                candidate = circle_center + middle * direction
                if circle_distance(box_of(candidate)) >= circle_radius:
                    high = middle
                else:
                    low = middle
            center = circle_center + high * direction
            if not acceptable(center):
                continue
            leader_length = float(np.linalg.norm(center - point))
            if leader_length > STATE_LABEL_MAX_LEADER:
                continue
            cost = (leader_length, float(np.linalg.norm(center - ideal)), order)
            if best is None or cost < best[0]:
                best = (cost, center)
        if best is not None:
            return best[1]
        return ideal

    def _axis_adjusted_center(
        self,
        p: _Pass,
        label: MathTex,
        point: np.ndarray,
        direction: np.ndarray,
    ) -> np.ndarray:
        """理想位置若压到有限坐标轴，按解析方向做确定性短侧移。"""
        center = point + direction
        half_width = label.width / 2
        half_height = label.height / 2
        if (
            center[0] + half_width >= min(p.axes.x_axis.get_start()[0], p.axes.x_axis.get_end()[0])
            and center[0] - half_width <= max(p.axes.x_axis.get_start()[0], p.axes.x_axis.get_end()[0])
            and abs(center[1]) < half_height + STATE_LABEL_AXIS_CLEARANCE
        ):
            center[1] = (1 if direction[1] >= 0 else -1) * (half_height + STATE_LABEL_AXIS_CLEARANCE)
        if (
            center[1] + half_height >= min(p.axes.y_axis.get_start()[1], p.axes.y_axis.get_end()[1])
            and center[1] - half_height <= max(p.axes.y_axis.get_start()[1], p.axes.y_axis.get_end()[1])
            and abs(center[0]) < half_width + STATE_LABEL_AXIS_CLEARANCE
        ):
            center[0] = (1 if direction[0] >= 0 else -1) * (half_width + STATE_LABEL_AXIS_CLEARANCE)
        return center


    # ── 逐帧更新（唯一时钟 self.tau）────────────────────────────────────────
    def _update_pass(self, p: _Pass) -> None:
        tau = float(self.tau.get_value())
        ref = reference(tau)
        pert = flow(tau, p.z0)
        ref_pos = p.axes.c2p(*ref)
        pert_pos = p.axes.c2p(*pert)

        p.ref_dot.move_to(ref_pos)
        p.pert_dot.move_to(pert_pos)
        p.connector.put_start_and_end_on(ref_pos, pert_pos)
        radial = np.array([np.cos(tau), np.sin(tau), 0.0])
        tangent = np.array([-radial[1], radial[0], 0.0])
        base = STATE_LABEL_OFFSET * radial + 0.16 * tangent
        p.eps_circle.move_to(ref_pos + p.eps_offset)
        circle_center = np.array(p.eps_circle.get_center())
        circle_radius = EPSILON * MODEL_SCALE + STATE_LABEL_CIRCLE_CLEARANCE

        # 只考虑已经显影的轨迹段：当前遍的前沿裁到当前 τ，
        # 冻结的历史背景（幽灵轨迹）按前景优先处理，不作为遮挡来源。
        ref_length = (
            float(np.interp(tau, p.taus, p.ref_reveal.cum))
            if p.ref_reveal is not None
            else 0.0
        )
        pert_length = float(np.interp(tau, p.taus, p.pert_reveal.cum))
        obstacles = []
        if p.ref_reveal is not None:
            starts, ends = self._visible_path_segments(p.ref_reveal, ref_length)
            obstacles.append((starts, ends, STATE_LABEL_PATH_CLEARANCE))
        starts, ends = self._visible_path_segments(p.pert_reveal, pert_length)
        obstacles.append((starts, ends, STATE_LABEL_PATH_CLEARANCE))

        placed = []
        for label, leader, point, direction in (
            (p.ref_label, p.ref_leader, ref_pos, base),
            (p.pert_label, p.pert_leader, pert_pos, -base),
        ):
            half_width = label.width / 2
            half_height = label.height / 2
            ideal = self._axis_adjusted_center(p, label, point, direction)
            center = self._choose_label_center(
                p,
                label,
                point,
                ideal,
                circle_center,
                circle_radius,
                obstacles,
                placed,
            )
            left, right = center[0] - half_width, center[0] + half_width
            bottom, top = center[1] - half_height, center[1] + half_height
            placed.append((float(left), float(right), float(bottom), float(top)))
            label.move_to(center)
            vector = center - point
            edge_distance = min(
                label.width / (2 * abs(vector[0])) if abs(vector[0]) > 1e-12 else float("inf"),
                label.height / (2 * abs(vector[1])) if abs(vector[1]) > 1e-12 else float("inf"),
            )
            leader.put_start_and_end_on(point, center - vector * edge_distance)
        # 左上读数与两个状态点同源：同一 τ、同一闭式流映射，不另设时钟
        set_readout(p.readout_y, float(ref[0]), float(ref[1]))
        set_readout(p.readout_z, float(pert[0]), float(pert[1]))

        if p.ref_reveal is not None:
            self._reveal(p.ref_reveal, float(np.interp(tau, p.taus, p.ref_reveal.cum)))
        self._reveal(p.pert_reveal, float(np.interp(tau, p.taus, p.pert_reveal.cum)))


    def _reveal(self, reveal: _PathReveal, path_length: float) -> None:
        """只显示已走过的段；前沿由 tip 裁到当前弧长，未来段保持不可见。"""
        n_full = int(np.searchsorted(reveal.ends, path_length, side="right"))
        while reveal.shown < n_full:
            reveal.segments[reveal.shown].set_stroke(opacity=1.0)
            reveal.shown += 1
        if n_full < len(reveal.segments) and reveal.starts[n_full] < path_length:
            reveal.tip.put_start_and_end_on(
                point_at(reveal.points, reveal.cum, reveal.starts[n_full]),
                point_at(reveal.points, reveal.cum, path_length),
            )
            reveal.tip.set_stroke(opacity=1.0)
        else:
            reveal.tip.set_stroke(opacity=0.0)
