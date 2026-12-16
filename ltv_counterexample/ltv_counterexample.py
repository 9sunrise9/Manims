"""M05: Four exact trajectories and the instantaneous frozen field of an LTV system."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manim import (
    UL,
    Arrow,
    DecimalNumber,
    Dot,
    Line,
    MathTex,
    MobjectMatrix,
    RIGHT,
    Scene,
    UP,
    ValueTracker,
    VGroup,
    VMobject,
    WHITE,
    config,
    linear,
)
from manim.mobject.text.numbers import string_to_mob_map

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P1440_1080_30
config.frame_width, config.frame_height = film_utils.FRAME_STANDARD
config.background_color = WHITE

T0 = 0.0
TAU_END = 2.0
STATIC_RUN = 1.2
MOTION_RUN = 4.5
HOLD_RUN = 1.7
FILM_END_S = STATIC_RUN + MOTION_RUN + HOLD_RUN
FPS = 30

INITIAL_STATES = (
    np.array([0.0, 0.1]),
    np.array([0.0, -0.1]),
    np.array([0.1, 0.0]),
    np.array([-0.1, 0.0]),
)
STATE_COLORS = ("#B55C77", "#658A91", "#9A8254", "#7773A1")
MODEL_SCALE_X = 15.0
AXIS_X_HALF = 6.55
AXIS_Y_HALF = 4.91
MODEL_Y_HALF = 0.14
MODEL_SCALE_Y = AXIS_Y_HALF / MODEL_Y_HALF
ORIGIN_SCENE = np.array([0.0, 0.0])
AXIS_COLOR = "#34383A"
AXIS_STROKE = 2.6
AXIS_LABEL_SIZE = 42
TEXT_COLOR = "#2E3133"
STATE_RADIUS = 0.08
HISTORY_STROKE = 4.8
HISTORY_SEGMENTS = 90
HISTORY_FADE_FLOOR = 0.50
HISTORY_FADE_SCALE = 0.85
FIELD_COLOR = "#A9B7B9"
FIELD_OPACITY = 0.62
FIELD_STROKE = 1.6
FIELD_BAND_SEGMENTS = 48
FIELD_BAND_PERIOD = 0.30
FIELD_BAND_OPACITY = 0.85
FIELD_BAND_FADE = 0.20
FIELD_SEEDS = tuple((x, y) for x in (-0.32, -0.11, 0.11, 0.32)
                    for y in (-0.125, -0.095, -0.065, -0.035,
                              0.035, 0.065, 0.095, 0.125))
FIELD_Q_MAX = 0.60
FIELD_Q_SAMPLES = 121
FIELD_ARC_LENGTH = 0.38  # 模型单位：每条瞬时流线的弧长上限
FIELD_Z = 0.5
AXIS_Z = 1.0
HISTORY_Z = 2.0
STATE_Z = 3.0
PANEL_Z = 5.0
GRID_COLOR = "#D6DBDD"  # 低对比浅灰，网格不与流线/轨迹抢对比
GRID_STROKE = 1.0
GRID_OPACITY = 0.9
GRID_SPACING_MODEL = 0.02  # x/y 同一模型单位间距；屏幕非方格是本片已批准的各向异性
GRID_Z = 0.15  # 最低层：低于 FIELD_Z / 轴 / 轨迹
GRID_MAX_RUNS = 8  # 遮蔽区固定 7 个（面板 + 4 标签 + 2 轴名）→ 最多 8 段可见切分


POINT_LABEL_FONT_SIZE = 25
LABEL_BUFF = 0.025
LABEL_DOT_GAP_X = 0.12  # 水平：状态点边缘到坐标标签边缘的间隙
LABEL_DOT_GAP_Y = 0.14  # 垂直：状态点中心到标签底/顶边缘的间隙
LABEL_FRAME_MARGIN = 0.15  # 标签边缘到画幅边缘的最小留白
LABEL_PANEL_GAP = 0.08  # 标签与公式面板之间的最小间隙
LABEL_KEEPOUT_MARGIN = 0.06  # 背景流场避让标签时的外扩量（只作用于背景）


MATRIX_FONT_SIZE = 32

BOLD_GLYPH_MAP: dict[str, MathTex] = {}


class BoldMathTex(MathTex):
    r"""MathTex whose glyphs are typeset with real LaTeX bold (``\boldsymbol``).

    ``font_size`` alone only enlarges a glyph; every stroke stays as thin as
    the roman face.  Wrapping the expression in ``\boldsymbol`` asks LaTeX for
    the bold math font, so the rendered outlines are genuinely heavier.
    """

    def __init__(self, *tex_strings: str, **kwargs) -> None:
        super().__init__(*(rf"\boldsymbol{{{s}}}" for s in tex_strings), **kwargs)


class BoldDecimalNumber(DecimalNumber):
    """DecimalNumber whose digits, sign and decimal point are real bold glyphs.

    The inherited implementation caches one glyph per character in Manim's
    global ``string_to_mob_map``; that map also feeds the plain formula panel,
    so bold glyphs get their own cache instead of overwriting the plain ones.
    """

    def _string_to_mob(self, string: str, mob_class=None, **kwargs):
        if string not in BOLD_GLYPH_MAP:
            BOLD_GLYPH_MAP[string] = BoldMathTex(string)
        mob = BOLD_GLYPH_MAP[string].copy()
        mob.font_size = self._font_size
        return mob


def prewarm_numeric_glyphs() -> None:
    """预编译固定数值槽位用到的所有字符，避免动画中途调用 LaTeX。"""
    for character in "0123456789+-. ,":
        if character == " ":
            continue
        if character not in string_to_mob_map:
            string_to_mob_map[character] = MathTex(character)
        if character not in BOLD_GLYPH_MAP:
            BOLD_GLYPH_MAP[character] = BoldMathTex(character)

def system_matrix(t: float) -> np.ndarray:
    return np.array([[-1.0, math.exp(2.0 * t)], [0.0, -1.0]])


def flow(tau: float, x0: np.ndarray, t0: float = T0) -> np.ndarray:
    decay = math.exp(-tau)
    x0 = np.asarray(x0, dtype=float)
    return np.array([
        decay * x0[0] + math.exp(2.0 * t0) * math.sinh(tau) * x0[1],
        decay * x0[1],
    ])


def frozen_flow(q: float, seed: np.ndarray, t: float) -> np.ndarray:
    """Integral curve exp(q A(t)) seed of the matrix frozen at the current t."""
    decay = math.exp(-q)
    seed = np.asarray(seed, dtype=float)
    return np.array([decay * (seed[0] + q * math.exp(2.0 * t) * seed[1]), decay * seed[1]])



def frozen_arc_length(seed: np.ndarray, t: float, q_max: float) -> float:
    """冻结场流线 exp(qA(t))seed 在 q∈[−q_max,q_max] 上的弧长。"""
    qs = np.linspace(-q_max, q_max, 201)
    points = np.array([frozen_flow(float(q), seed, t) for q in qs])
    speeds = np.linalg.norm(system_matrix(t) @ points.T, axis=0)
    return float(np.trapezoid(speeds, qs))


def streamline_span(seed: np.ndarray, t: float) -> float:
    """求使冻结流线弧长恰为 FIELD_ARC_LENGTH 的几何参数半宽 q。"""
    low, high = 0.0, FIELD_Q_MAX
    for _ in range(50):
        middle = 0.5 * (low + high)
        if frozen_arc_length(seed, t, middle) < FIELD_ARC_LENGTH:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def field_band_crest(q: float, tau: float, phase: float) -> float:
    """Direction cue advancing in frozen-flow time, not an LTV particle path."""
    return 0.5 * (1.0 + math.cos(2.0 * math.pi * (q - tau - phase) / FIELD_BAND_PERIOD))


def field_endpoint_fade(fraction: float) -> float:
    ramp = min(1.0, max(0.0, min(fraction, 1.0 - fraction) / FIELD_BAND_FADE))
    return ramp * ramp * (3.0 - 2.0 * ramp)

def history_opacity(age: float) -> float:
    return HISTORY_FADE_FLOOR + (1.0 - HISTORY_FADE_FLOOR) * math.exp(
        -max(age, 0.0) / HISTORY_FADE_SCALE
    )


def to_scene(point: np.ndarray) -> np.ndarray:
    point = np.asarray(point, dtype=float)
    if point.ndim == 1:
        return np.array([ORIGIN_SCENE[0] + MODEL_SCALE_X * point[0],
                         ORIGIN_SCENE[1] + MODEL_SCALE_Y * point[1], 0.0])
    return np.column_stack((
        ORIGIN_SCENE[0] + MODEL_SCALE_X * point[:, 0],
        ORIGIN_SCENE[1] + MODEL_SCALE_Y * point[:, 1],
        np.zeros(len(point)),
    ))


def in_field_view(point: np.ndarray) -> bool:
    x_half = AXIS_X_HALF / MODEL_SCALE_X
    y_half = MODEL_Y_HALF
    return -x_half <= point[0] <= x_half and -y_half <= point[1] <= y_half


def rect_clip_interval(start: np.ndarray, end: np.ndarray, rect) -> tuple[float, float] | None:
    """Liang-Barsky param interval of the start→end segment inside ``rect``.

    A degenerate segment (start == end) yields the trivial [0, 1] interval when
    the point is contained, or ``None`` — the per-sample keep-out test and the
    chord test both route through this one computation.
    """
    left, right, bottom, top = rect
    lower, upper = 0.0, 1.0
    for axis, (minimum, maximum) in enumerate(((left, right), (bottom, top))):
        delta = float(end[axis]) - float(start[axis])
        if abs(delta) < 1e-12:
            if not minimum <= float(start[axis]) <= maximum:
                return None
        else:
            a, b = sorted(((minimum - float(start[axis])) / delta,
                           (maximum - float(start[axis])) / delta))
            lower = max(lower, a)
            upper = min(upper, b)
            if lower > upper:
                return None
    return lower, upper


def segment_hits_rect(start: np.ndarray, end: np.ndarray, rect) -> bool:
    """Liang-Barsky: does the segment start→end touch the axis-aligned rect?

    A degenerate segment (start == end) tests point containment, so the same
    helper serves both the per-sample keep-out test and the chord test that
    stops a drawn connection from crossing a keep-out.
    """
    return rect_clip_interval(start, end, rect) is not None


def grid_visible_runs(start: np.ndarray, end: np.ndarray, keepouts,
                      margin: float) -> list[tuple[float, float]]:
    """Ordered param runs of the straight start→end line left visible.

    Straight maskable lines (the coordinate grid) are cut exactly: each
    keep-out is first expanded by ``margin`` in *both* x and y, so a line
    running parallel to a text edge keeps the same perpendicular clearance as
    one crossing it — padding only along the line would leave a parallel
    neighbour with zero clearance.  The expanded boxes are clipped against the
    line via :func:`rect_clip_interval`, the resulting intervals are merged,
    and the complement is returned so the caller draws *every* visible
    segment, not just the longest run (which would leave holes in text-free
    areas).
    """
    start = np.asarray(start, dtype=float)
    end = np.asarray(end, dtype=float)
    intervals = []
    for left, right, bottom, top in keepouts:
        hit = rect_clip_interval(start, end, (left - margin, right + margin,
                                              bottom - margin, top + margin))
        if hit is not None:
            intervals.append(hit)
    intervals.sort()
    merged: list[list[float]] = []
    for lo, hi in intervals:
        if merged and lo <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    runs: list[tuple[float, float]] = []
    cursor = 0.0
    for lo, hi in merged:
        lo, hi = max(0.0, lo), min(1.0, hi)
        if hi <= 0.0 or hi <= lo:
            continue
        if lo > cursor:
            runs.append((cursor, lo))
        cursor = hi
    if cursor < 1.0:
        runs.append((cursor, 1.0))
    return runs


@dataclass(eq=False)
class Track:
    segments: tuple[Line, ...]
    starts: np.ndarray
    ends: np.ndarray
    tip: Line


@dataclass(eq=False)
class GridLine:
    """One full-frame grid line plus one stroke mobject per visible run."""

    start: np.ndarray
    end: np.ndarray
    parts: tuple[VMobject, ...]


@dataclass(eq=False)
class StateDatum:
    index: int
    x0: np.ndarray
    color: str
    dot: Dot
    label: VGroup
    history: Track
    values: tuple[DecimalNumber, DecimalNumber]


@dataclass(eq=False)
class Rig:
    group: VGroup
    axes: VGroup
    field: tuple[VMobject, ...]
    field_bands: tuple[tuple[VMobject, ...], ...]
    grid: tuple[GridLine, ...]
    family: tuple[StateDatum, ...]
    matrix_value: DecimalNumber
    panel: VGroup


class LTVCounterexample(Scene):
    """Exact LTV solutions overlaid with sparse instantaneous frozen-time streamlines."""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        prewarm_numeric_glyphs()  # 必须在第一次 wait 之前：数字字形预编译，杜绝动画中途 LaTeX 编译
        self.tau = ValueTracker(0.0)
        self.rig = self._build_rig()
        self.add(self.rig.group)
        self.wait(STATIC_RUN)
        self.play(self.tau.animate.set_value(TAU_END), run_time=MOTION_RUN, rate_func=linear)
        self.wait(HOLD_RUN)

    def _build_rig(self) -> Rig:
        axes = self._build_axes()
        field = tuple(VMobject(stroke_color=FIELD_COLOR, stroke_width=FIELD_STROKE,
                               stroke_opacity=0.0).set_z_index(FIELD_Z)
                      for _ in FIELD_SEEDS)
        field_bands = tuple(
            tuple(VMobject(stroke_color=WHITE, stroke_width=2.8,
                           stroke_opacity=0.0).set_z_index(FIELD_Z + 0.1)
                  for _ in range(FIELD_BAND_SEGMENTS))
            for _ in FIELD_SEEDS
        )
        # Start at the maximum displayed width before arranging the matrix and
        # right-align subsequent updates so brackets and neighbours never move.
        matrix_value = DecimalNumber(math.exp(2 * (T0 + TAU_END)), num_decimal_places=2,
                                     color=TEXT_COLOR, font_size=MATRIX_FONT_SIZE, edge_to_fix=RIGHT)
        numeric_matrix = MobjectMatrix([
            [MathTex(r"-1.00", font_size=MATRIX_FONT_SIZE, color=TEXT_COLOR), matrix_value],
            [MathTex(r"0.00", font_size=MATRIX_FONT_SIZE, color=TEXT_COLOR),
             MathTex(r"-1.00", font_size=MATRIX_FONT_SIZE, color=TEXT_COLOR)],
        ], h_buff=1.15, v_buff=0.38, bracket_h_buff=0.07, bracket_v_buff=0.05,
            bracket_config={"color": TEXT_COLOR})
        panel = VGroup(
            MathTex(r"\dot{x}=\begin{bmatrix}-1&e^{2t}\\0&-1\end{bmatrix}x=",
                    font_size=MATRIX_FONT_SIZE, color=TEXT_COLOR),
            numeric_matrix,
            MathTex(r"x", font_size=MATRIX_FONT_SIZE, color=TEXT_COLOR),
        ).arrange(RIGHT, buff=0.08).to_corner(UL, buff=0.28)
        panel.set_z_index(PANEL_Z)

        family = tuple(self._build_state(i, x0, color)
                       for i, (x0, color) in enumerate(zip(INITIAL_STATES, STATE_COLORS), 1))
        grid = self._build_grid()
        group = VGroup(*(part for line in grid for part in line.parts),
                       *field, *(piece for line in field_bands for piece in line), *axes, panel)
        for datum in family:
            group.add(*datum.history.segments, datum.history.tip, datum.dot, datum.label)
        rig = Rig(group, axes, field, field_bands, grid, family, matrix_value, panel)
        self._sync(rig)
        rig.group.add_updater(lambda mob, dt: self._sync(rig))
        return rig

    def _build_axes(self) -> VGroup:
        x_half = AXIS_X_HALF / MODEL_SCALE_X
        y_half = MODEL_Y_HALF
        axes = VGroup(
            Arrow(to_scene(np.array([-x_half, 0])), to_scene(np.array([x_half, 0])),
                  buff=0, color=AXIS_COLOR, stroke_width=AXIS_STROKE,
                  max_tip_length_to_length_ratio=0.035, max_stroke_width_to_length_ratio=10),
            Arrow(to_scene(np.array([0, -y_half])), to_scene(np.array([0, y_half])),
                  buff=0, color=AXIS_COLOR, stroke_width=AXIS_STROKE,
                  max_tip_length_to_length_ratio=0.035, max_stroke_width_to_length_ratio=10),
        )
        x_label = MathTex(r"x_1", color=AXIS_COLOR, font_size=AXIS_LABEL_SIZE)
        x_label.next_to(axes[0].get_end(), RIGHT, buff=0.10)
        y_label = MathTex(r"x_2", color=AXIS_COLOR, font_size=AXIS_LABEL_SIZE)
        y_label.next_to(axes[1].get_end(), UP, buff=0.08)
        axes.add(x_label, y_label)
        axes.set_z_index(AXIS_Z)
        return axes

    def _build_grid(self) -> tuple[GridLine, ...]:
        """模型单位等距、铺满画幅的低对比网格；遮蔽在 :meth:`_update_grid` 完成。"""
        x_half_model = 0.5 * config.frame_width / MODEL_SCALE_X
        y_half_model = 0.5 * config.frame_height / MODEL_SCALE_Y
        x_count = int(x_half_model / GRID_SPACING_MODEL)
        y_count = int(y_half_model / GRID_SPACING_MODEL)
        style = dict(stroke_color=GRID_COLOR, stroke_width=GRID_STROKE,
                     stroke_opacity=GRID_OPACITY)
        lines = []
        # 端点一律走 to_scene：网格与轴、轨迹共用同一（各向异性）映射。
        for k in range(-x_count, x_count + 1):
            start = to_scene(np.array([k * GRID_SPACING_MODEL, -y_half_model]))
            end = to_scene(np.array([k * GRID_SPACING_MODEL, y_half_model]))
            if abs(start[0]) >= 0.5 * config.frame_width - 1e-9:
                continue  # 恰在画幅边框上的线会被半裁，不画
            parts = tuple(VMobject(**style).set_z_index(GRID_Z)
                          for _ in range(GRID_MAX_RUNS))
            lines.append(GridLine(start, end, parts))
        for k in range(-y_count, y_count + 1):
            start = to_scene(np.array([-x_half_model, k * GRID_SPACING_MODEL]))
            end = to_scene(np.array([x_half_model, k * GRID_SPACING_MODEL]))
            if abs(start[1]) >= 0.5 * config.frame_height - 1e-9:
                continue
            parts = tuple(VMobject(**style).set_z_index(GRID_Z)
                          for _ in range(GRID_MAX_RUNS))
            lines.append(GridLine(start, end, parts))
        return tuple(lines)

    def _update_grid(self, grid: tuple[GridLine, ...], keepouts) -> None:
        """按遮蔽区把每条网格线切成全部可见段逐段绘制，只在文字处留缺口。"""
        for line in grid:
            direction = line.end - line.start
            runs = grid_visible_runs(line.start, line.end, keepouts, LABEL_KEEPOUT_MARGIN)
            for position, part in enumerate(line.parts):
                if position >= len(runs):
                    part.set_stroke(opacity=0.0)
                    continue
                low, high = runs[position]
                part.set_points_as_corners([line.start + direction * low,
                                            line.start + direction * high])
                part.set_stroke(opacity=GRID_OPACITY)

    def _build_state(self, index: int, x0: np.ndarray, color: str) -> StateDatum:
        dot = Dot(to_scene(flow(0.0, x0)), radius=STATE_RADIUS, color=color).set_z_index(STATE_Z)
        taus = np.linspace(0.0, TAU_END, HISTORY_SEGMENTS + 1)
        points = [to_scene(flow(tau, x0)) for tau in taus]
        segments = tuple(Line(points[i], points[i + 1], color=color,
                              stroke_width=HISTORY_STROKE, stroke_opacity=0.0).set_z_index(HISTORY_Z)
                         for i in range(HISTORY_SEGMENTS))
        tip = Line(points[0], points[1], color=color, stroke_width=HISTORY_STROKE,
                   stroke_opacity=0.0).set_z_index(HISTORY_Z)
        history = Track(segments, taus[:-1], taus[1:], tip)
        x1_value = BoldDecimalNumber(x0[0], num_decimal_places=4, color=color,
                                     font_size=POINT_LABEL_FONT_SIZE, include_sign=True)
        x2_value = BoldDecimalNumber(x0[1], num_decimal_places=4, color=color,
                                     font_size=POINT_LABEL_FONT_SIZE, include_sign=True)
        # 括号与逗号必须与数字同为真实粗体，否则标签两侧会明显偏细。
        label = VGroup(BoldMathTex("(", font_size=POINT_LABEL_FONT_SIZE, color=color),
                       x1_value,
                       BoldMathTex(",", font_size=POINT_LABEL_FONT_SIZE, color=color),
                       x2_value,
                       BoldMathTex(")", font_size=POINT_LABEL_FONT_SIZE, color=color)
                       ).arrange(RIGHT, buff=LABEL_BUFF)
        label.set_z_index(PANEL_Z)
        return StateDatum(index, np.array(x0, dtype=float), color, dot, label, history,
                          (x1_value, x2_value))

    def _sync(self, rig: Rig) -> None:
        tau = float(self.tau.get_value())
        t = T0 + tau
        rig.matrix_value.set_value(math.exp(2.0 * t))
        panel = rig.panel
        panel_left = float(panel.get_left()[0])
        panel_right = float(panel.get_right()[0])
        panel_bottom = float(panel.get_bottom()[1])
        panel_top = float(panel.get_top()[1])
        # 状态与标签先落位：背景流场要用本帧真实的标签包围盒做遮蔽，
        # 不能沿用上一帧的几何。
        for datum in rig.family:
            state = flow(tau, datum.x0, T0)
            position = to_scene(state)
            datum.dot.move_to(position)
            datum.values[0].set_value(state[0])
            datum.values[1].set_value(state[1])
            datum.label.arrange(RIGHT, buff=LABEL_BUFF)
            # The vertical histories grow outwards from the axis while their
            # past lies behind and toward it. Opposite quadrant channels keep
            # labels away from both axes and the already drawn histories.
            side = 1.0 if datum.index in (1, 3) else -1.0
            half_width = datum.label.width / 2.0
            half_height = datum.label.height / 2.0
            # 粗体大字号后标签更宽：夹紧量按当前实际宽度计算，两端仍留在画幅内。
            x_limit = config.frame_width / 2.0 - LABEL_FRAME_MARGIN - half_width
            y_limit = config.frame_height / 2.0 - LABEL_FRAME_MARGIN - half_height
            x = side * min(abs(position[0]) + STATE_RADIUS + LABEL_DOT_GAP_X + half_width,
                           x_limit)
            # 垂直方向贴住状态点外侧，标签整条留在所属半轴之外。
            y = side * min(abs(position[1]) + STATE_RADIUS + LABEL_DOT_GAP_Y + half_height,
                           y_limit)
            panel_overlap = (x + half_width >= panel_left
                             and x - half_width <= panel_right
                             and y + half_height >= panel_bottom
                             and y - half_height <= panel_top)
            if panel_overlap:
                y = (panel_bottom - half_height - LABEL_PANEL_GAP
                     if side > 0 else panel_top + half_height + LABEL_PANEL_GAP)
                y = max(-y_limit, min(y, y_limit))
            datum.label.move_to(np.array([x, y, 0.0]))
            self._reveal(datum.history, tau, datum.x0)
        # 背景遮蔽区＝公式面板 + 四个坐标标签（各自外扩一个小量）。只作用于背景
        # 流场与其亮带，绝不在真实轨迹上盖任何不透明底板。
        keepouts = [(panel_left - LABEL_KEEPOUT_MARGIN,
                     panel_right + LABEL_KEEPOUT_MARGIN,
                     panel_bottom - LABEL_KEEPOUT_MARGIN,
                     panel_top + LABEL_KEEPOUT_MARGIN)]
        for datum in rig.family:
            keepouts.append((datum.label.get_left()[0] - LABEL_KEEPOUT_MARGIN,
                             datum.label.get_right()[0] + LABEL_KEEPOUT_MARGIN,
                             datum.label.get_bottom()[1] - LABEL_KEEPOUT_MARGIN,
                             datum.label.get_top()[1] + LABEL_KEEPOUT_MARGIN))
        # 网格按文字自身的实际包围盒裁切（净空由 grid_visible_runs 统一外扩一次），
        # 覆盖面板、四个点旁读数与两个轴名；不使用不透明底板遮盖。
        grid_keepouts = [(panel_left, panel_right, panel_bottom, panel_top)]
        grid_keepouts += [
            (float(mob.get_left()[0]), float(mob.get_right()[0]),
             float(mob.get_bottom()[1]), float(mob.get_top()[1]))
            for mob in (*[datum.label for datum in rig.family], *rig.axes[2:])
        ]
        self._update_grid(rig.grid, grid_keepouts)
        for line_index, (curve, bands, seed) in enumerate(zip(rig.field, rig.field_bands, FIELD_SEEDS)):
            runs = []
            current = []
            span = streamline_span(np.array(seed), t)
            for q in np.linspace(-span, span, FIELD_Q_SAMPLES):
                point = frozen_flow(q, np.array(seed), t)
                scene_point = to_scene(point)
                blocked = any(segment_hits_rect(scene_point, scene_point, rect)
                              for rect in keepouts)
                if in_field_view(point) and not blocked:
                    # 相邻采样点之间的弦也必须避让，否则连线会直接穿过标签。
                    if current and any(segment_hits_rect(current[-1][1], scene_point, rect)
                                       for rect in keepouts):
                        runs.append(current)
                        current = []
                    current.append((q, scene_point))
                elif current:
                    runs.append(current)
                    current = []
            if current:
                runs.append(current)
            # 被遮挡的采样点把流线切成若干段：只画最长的一段，决不在遮蔽区两侧
            # 补一条穿过标签或面板的连线。
            visible = max(runs, key=len) if runs else []
            if len(visible) > 1:
                curve.streamline_q = np.array([pair[0] for pair in visible])
                curve.streamline_seed = np.array(seed, dtype=float)
                curve.streamline_model = np.array(
                    [frozen_flow(float(pair[0]), np.array(seed), t) for pair in visible]
                )
                curve.set_points_as_corners([pair[1] for pair in visible])
                curve.set_stroke(color=FIELD_COLOR, width=FIELD_STROKE, opacity=FIELD_OPACITY)
                # Sample the currently visible frozen-flow interval in q; the
                # crest phase q - tau advances downstream without pretending
                # that successive frozen curves are material LTV trajectories.
                q0, q1 = visible[0][0], visible[-1][0]
                qs = np.linspace(q0, q1, FIELD_BAND_SEGMENTS + 1)
                points = to_scene(np.array([frozen_flow(float(q), np.array(seed), t) for q in qs]))
                phase = (line_index * 0.6180339887498949 % 1.0) * FIELD_BAND_PERIOD
                for j, piece in enumerate(bands):
                    qmid = 0.5 * (qs[j] + qs[j + 1])
                    fraction = (j + 0.5) / FIELD_BAND_SEGMENTS
                    opacity = FIELD_BAND_OPACITY * field_endpoint_fade(fraction) * field_band_crest(qmid, tau, phase)
                    # 亮带片段的实际绘制弦同样必须避让遮蔽区。
                    if any(segment_hits_rect(points[j], points[j + 1], rect)
                           for rect in keepouts):
                        opacity = 0.0
                    piece.set_points_as_corners([points[j], points[j + 1]])
                    piece.set_stroke(opacity=opacity)
            else:
                curve.streamline_q = np.array([])
                curve.streamline_model = np.zeros((0, 2))
                curve.set_stroke(opacity=0.0)
                for piece in bands:
                    piece.set_stroke(opacity=0.0)

    def _reveal(self, track: Track, tau: float, x0: np.ndarray) -> None:
        straddle = None
        for start, end, segment in zip(track.starts, track.ends, track.segments):
            if tau >= end:
                segment.set_stroke(opacity=history_opacity(tau - 0.5 * (start + end)))
            else:
                segment.set_stroke(opacity=0.0)
                if tau > start and straddle is None:
                    straddle = (start, end)
        if straddle is None:
            track.tip.set_stroke(opacity=0.0)
            return
        start, _end = straddle
        track.tip.put_start_and_end_on(to_scene(flow(start, x0)), to_scene(flow(tau, x0)))
        track.tip.set_stroke(opacity=history_opacity(0.5 * (tau - start)))
