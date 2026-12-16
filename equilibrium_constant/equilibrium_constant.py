"""M06 · 常值平衡点 —— 非自治场里，同一个状态在所有时刻都不动。

唯一命题
    ``x*`` 是与时间无关的同一个状态，且 ``f(t, x*) = 0`` 对所有 ``t`` 成立；
    单个时刻的瞬时零点不足以构成常值平衡点。

数学契约
    ẋ = [-a·I + ω(t)·J] (x − x*),  a = 0.3,  x* = (2, 1)
    J = [[0, −1], [1, 0]]（标准逆时针),  ω(t) = 1 + 0.3 sin t
    显式分量：f(t, x) = (−a·y₁ − ω·y₂,  ω·y₁ − a·y₂),  y = x − x*
    y = 0 ⇒ f ≡ 0：x* 对所有 t 静止（不是某个时刻的瞬时零点）。
    固定平移 z = x − x* 仍是  ż = f(t, z + x*)，本片不积分任何运动状态。
    闭式参考（仅用于测试，不上屏）：Θ(t, 0) = t + 0.3(1 − cos t)，
    x(t) = x* + e^{−a t}·R(Θ(t,0))·(x₀ − x*)。

画面契约（2026-11-01 统一画面）
    · 白底；只有轴名 ``x_1``、``x_2`` 两个短符号。
      无标题 / 无公式 / 无字幕 / 无图例 / 无读数。
    · 低对比等距背景网格：GRID_STEP = 0.5 模型单位、x/y 同一 MODEL_SCALE，
      网线铺满整幅画幅；轴名实际包围盒外扩净空后才裁网格，不用白色面板遮挡。
    · 轴带原生正向箭头（``Axes(tips=True)``），轴端落在画幅边缘内侧
      AXIS_EDGE_MARGIN = 0.34 场景单位；可见模型中心 = x* = (2, 1)，
      即画幅中心（公共帧映射锚点），比例 MODEL_SCALE = 2.2（等比例，不拉伸）。
    · x* = (2, 1) 深灰实心点；**x* 处永远没有箭头**。
    · 4 个固定采样十字（采样位置，不是初值、不是被积分的运动状态，因此没有尾迹）；
      每个采样点画一支该时刻的**真实** f(t, x)：方向 = f 方向，
      长度 = 同一个公共比例 FIELD_ARROW_SCALE 乘 ‖f‖（不做归一化）；箭尖不裁切。
    · 无底部时间进度条（内部时钟与 t₀ 不受影响）；无结尾白帧，末帧保持 hold 末态。

时钟契约（影片秒 s，模型时间 t）
    0.0 – 1.2  静：t = 0，真实初始场箭已就位，x* 不动
    1.2 – 7.2  动：单一时钟线性推进 t(s) = 2π(s − 1.2) / 6，t: 0 → 2π
                （不用缓动改动力学快慢；2.7 s ⇒ t = π/2, ω = 1.3；
                  5.7 s ⇒ t = 3π/2, ω = 0.7）
    7.2 – 8.8  hold：t = 2π 冻结，场回到周期相位，x* 仍原位且仍无箭头；
               片子在 hold 处收尾，不接白帧
    合计 8.8 s = 264 帧 @ 30 fps，1440 × 1080，4:3。

色 / 层（r1.2 身份色）
    轴 / 平衡点  #333333
    场箭（及采样十字）    #8C99A6
    z（后 → 前）：网格 −1 → 场 0 → 采样十字 1 → 轴/轴名 2 → 平衡点 3

渲染
    每次渲染（预览 / 成片）都把**全部**生成物写进本场景目录下的独立运行目录
    ``equilibrium_constant/media/<run-id>/``：视频、图片、Tex 与 text 缓存都在其中，
    绝不写到本场景目录之外，也不与其它运行共享缓存。具体命令见 ``README.md``。
"""

from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from manim import (
    Arrow,
    Axes,
    Dot,
    Line,
    MathTex,
    RIGHT,
    Scene,
    UP,
    VGroup,
    ValueTracker,
    WHITE,
    config,
    linear,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ---------------------------------------------------------------- 成片规格
FRAME_WIDTH = 10.8
FRAME_HEIGHT = 8.1  # 4:3，与 1440 × 1080 一致
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT
config.background_color = WHITE
# 预览只在显式设置环境变量时缩放像素/帧率；不在模块层覆写分辨率，
# 否则 `manim -ql / -qh / -r` 等 CLI 选项（模块导入前解析）会被静默吞掉。
# 运行目录：取 CLI ``--media_dir``（或 manim.cfg / 默认值）选中的目录并解析为绝对路径。
# 选中的目录必须是本场景目录 ``equilibrium_constant/`` 内的**子目录**，否则（以及选中
# 本场景 media 根本身时）退回到一个按时间戳+进程号命名的独立目录 ``media/run-<...>``。
# 视频、图片、Tex 与 text 缓存全部由这一个运行目录派生，因此每次渲染互不共享、
# 也不会写到场景目录之外。这里只做“解析 + 收拢”，不改分辨率：
# ``-ql`` / ``-r`` / ``--fps`` 仍然照常生效。
_SCENE_DIR = Path(__file__).resolve().parent
_MEDIA_ROOT = _SCENE_DIR / "media"


def _resolve_run_media_dir(selected: str | Path) -> Path:
    path = Path(selected).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.resolve()
    if path == _MEDIA_ROOT or _SCENE_DIR not in path.parents:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        return _MEDIA_ROOT / f"run-{stamp}-{os.getpid()}"
    return path


RUN_MEDIA_DIR = _resolve_run_media_dir(config.media_dir)
config.media_dir = str(RUN_MEDIA_DIR)
config.tex_dir = str(RUN_MEDIA_DIR / "Tex")
config.text_dir = str(RUN_MEDIA_DIR / "texts")

if os.environ.get("EQUILIBRIUM_CONSTANT_PREVIEW") == "1":
    config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P960_720_15

# ---------------------------------------------------------------- 身份色
AXIS_COLOR = film_utils.AXIS_INK  # 轴 / 轴名 / 平衡点
FIELD_COLOR = film_utils.SLATE  # 采样十字 + 真实场箭

# ---------------------------------------------------------------- 模型
DECAY_A = 0.3  # 各向同性收缩率 −a·I
OMEGA_MEAN = 1.0  # ω(t) = 1 + 0.3 sin t
OMEGA_SWING = 0.3
EQUILIBRIUM = np.array([2.0, 1.0])
MODEL_PERIOD = 2.0 * np.pi  # ω 的周期；运动段 t: 0 → 2π

# 4 个固定采样位置（相对 x* 的偏移；均匀十字，四个方向各不相同）。
# 它们是“场采样位置”，不是初值，也不随场移动。
SAMPLE_OFFSETS = (
    (1.5, 0.0),
    (0.0, 1.5),
    (-1.5, 0.0),
    (0.0, -1.5),
)
SAMPLE_POINTS = tuple(EQUILIBRIUM + np.array(off, dtype=float) for off in SAMPLE_OFFSETS)

# ---------------------------------------------------------------- 平面几何
# 2026-11-01 统一画面：主体放大 + 轴箭头延伸至画幅边缘 + 背景网格。
# 公共帧映射：把 x* = (2, 1) 放在画幅中心；x/y 共用 MODEL_SCALE（场景单位/模型单位），
# 各向同性、不拉伸。轴长比画幅各内缩 AXIS_EDGE_MARGIN，箭尖完整可见。
MODEL_SCALE = 2.2  # 场景单位 / 模型单位（此前为 6.4/4.4 ≈ 1.4545）
AXIS_EDGE_MARGIN = 0.34  # 轴端（含箭尖）到画幅边缘的最小间隙（场景单位）
AXIS_LENGTH_X = FRAME_WIDTH - 2 * AXIS_EDGE_MARGIN
AXIS_LENGTH_Y = FRAME_HEIGHT - 2 * AXIS_EDGE_MARGIN
# 可见模型范围以 x* 为中心，右/上端即正向箭尖；画幅边缘只比轴端多出
# AXIS_EDGE_MARGIN / MODEL_SCALE 个模型单位。
X_RANGE = (
    EQUILIBRIUM[0] - AXIS_LENGTH_X / (2.0 * MODEL_SCALE),
    EQUILIBRIUM[0] + AXIS_LENGTH_X / (2.0 * MODEL_SCALE),
)
Y_RANGE = (
    EQUILIBRIUM[1] - AXIS_LENGTH_Y / (2.0 * MODEL_SCALE),
    EQUILIBRIUM[1] + AXIS_LENGTH_Y / (2.0 * MODEL_SCALE),
)
AXIS_STROKE_WIDTH = 3.4
AXIS_TIP_SIZE = (0.24, 0.19)  # (宽, 长)
AXIS_LABEL_FONT_SIZE = 44
AXIS_LABEL_BUFF = 0.16
AXIS_LABEL_FRAME_MARGIN = 0.12  # 轴名包围盒到画幅边缘的最小间隙（场景单位）

# ---------------------------------------------------------------- 背景网格
GRID_STEP = 0.5  # 模型单位；x/y 同一比例 ⇒ 屏幕等距
GRID_COLOR = "#D9D9D9"  # 低对比浅灰
GRID_STROKE_WIDTH = 1.0
GRID_LABEL_CLEARANCE = 0.14  # 轴名包围盒外扩净空（场景单位）
GRID_OVERDRAW = 0.3  # 网格两端越过画幅边界的余量（场景单位），保证铺满
GRID_MIN_SEGMENT = 0.02  # 裁切后保留的最短片段（场景单位）

# ---------------------------------------------------------------- 采样十字 / 场箭
CROSS_ARM = 0.10  # 十字半臂（场景单位）
CROSS_STROKE_WIDTH = 2.2
FIELD_ARROW_SCALE = 0.5  # 公共比例：箭长(模型单位) = FIELD_ARROW_SCALE · ‖f‖
FIELD_ARROW_STROKE_WIDTH = 3.4
FIELD_ARROW_TIP_LENGTH = 0.17

# ---------------------------------------------------------------- 平衡点
EQUILIBRIUM_RADIUS = 0.085

Z_GRID = -1
Z_FIELD = 0
Z_CROSS = 1
Z_AXES = 2
Z_EQUILIBRIUM = 3

# ---------------------------------------------------------------- 时钟合同
STATIC_DURATION = 1.2  # 静
MOTION_DURATION = 6.0  # 动：t: 0 → 2π
HOLD_DURATION = 1.6  # hold：t = 2π 冻结，片子在此收尾
MOTION_START_S = STATIC_DURATION  # 1.2 s
MOTION_END_S = MOTION_START_S + MOTION_DURATION  # 7.2 s
TOTAL_DURATION = MOTION_END_S + HOLD_DURATION  # 8.8 s（264 帧 @ 30 fps）




def omega_at(t: float) -> float:
    """ω(t) = 1 + 0.3 sin t ∈ [0.7, 1.3]."""
    return OMEGA_MEAN + OMEGA_SWING * float(np.sin(t))


def field(t: float, x) -> np.ndarray:
    """真实场 f(t, x) = [−a·I + ω(t)·J](x − x*)，J 为逆时针旋转。"""
    y = np.asarray(x, dtype=float) - EQUILIBRIUM
    w = omega_at(t)
    return np.array([-DECAY_A * y[0] - w * y[1], w * y[0] - DECAY_A * y[1]])


def flow_angle(t: float) -> float:
    """Θ(t, 0) = t + 0.3(1 − cos t)：流速角与旋转角的合成（测试参考用）。"""
    return float(t) + OMEGA_SWING * (1.0 - float(np.cos(t)))


def analytic_state(t: float, x0) -> np.ndarray:
    """闭式解 x(t) = x* + e^{−a t}·R(Θ(t,0))·(x₀ − x*)（测试参考用，不上屏）。"""
    y = np.asarray(x0, dtype=float) - EQUILIBRIUM
    theta = flow_angle(t)
    c, s = float(np.cos(theta)), float(np.sin(theta))
    return EQUILIBRIUM + float(np.exp(-DECAY_A * t)) * np.array(
        [c * y[0] - s * y[1], s * y[0] + c * y[1]]
    )


def t_of_s(s: float) -> float:
    """影片秒 s → 模型时间 t（运动段 s ∈ [1.2, 7.2]，t: 0 → 2π，线性）。"""
    return MODEL_PERIOD * (float(s) - MOTION_START_S) / MOTION_DURATION


class EquilibriumConstant(Scene):
    """M06 常值平衡点：场在变，x* 始终不动。"""

    def construct(self) -> None:
        axes = self._build_axes()
        labels = self._build_axis_labels(axes)
        grid = self._build_grid(axes, labels)
        crosses = self._build_sample_crosses(axes)
        arrows = self._build_field_arrows(axes)
        equilibrium = self._build_equilibrium(axes)

        clock = ValueTracker(0.0)
        # 开场即完整：网格、t = 0 的真实场箭、十字、x* 一起出现，不做渐入。
        self._sync_field(clock, axes, arrows)

        # clock 本身不上屏（ValueTracker 无几何）；加入场景只为让时间线可观测/可测。
        # 网格最先加入且 z = −1，始终是最底层静帧，不影响场箭的逐帧重绘。
        self.add(grid, arrows, crosses, axes, labels, equilibrium, clock)

        # 唯一模型时钟驱动场箭；updater 挂在**场箭组**上（不是被
        # clock.animate 当作动画目标的 tracker，也不是更靠前的静态层）：
        # Cairo 的静态帧缓存只把「z 序中第一个带 updater 的 mobject 及其之后」当作
        # moving，场箭层是第一个 updater 层（z = 0；网格 z = −1 更低），挂在这里
        # 可保证场箭本身也在逐帧重绘；
        # 若把 updater 挂到更靠后的 axes（z = 2），场箭会被烤进静帧而在整片里不动。
        arrows.add_updater(lambda _mob: self._sync_field(clock, axes, arrows))

        self.wait(STATIC_DURATION)  # 静：t = 0
        self.play(
            clock.animate.set_value(MODEL_PERIOD),
            run_time=MOTION_DURATION,
            rate_func=linear,
        )
        # hold：t = 2π 冻结，构图完整保留；片子停在这里收尾，不接白帧。
        self.wait(HOLD_DURATION)

    # ---------------------------------------------------------------- 构件

    @staticmethod
    def _build_axes() -> Axes:
        axes = Axes(
            x_range=[X_RANGE[0], X_RANGE[1], 1],
            y_range=[Y_RANGE[0], Y_RANGE[1], 1],
            x_length=AXIS_LENGTH_X,
            y_length=AXIS_LENGTH_Y,
            tips=True,
            axis_config={
                "color": AXIS_COLOR,
                "stroke_width": AXIS_STROKE_WIDTH,
                "include_numbers": False,
                "include_ticks": False,
                "tip_width": AXIS_TIP_SIZE[0],
                "tip_height": AXIS_TIP_SIZE[1],
            },
        )
        # x_range / y_range 都以 x* 为中心，且 x/y 共用 MODEL_SCALE ⇒ Axes 自带
        # 把 x* 放到画幅中心 (0, 0)，无需再平移；两轴只比画幅各内缩边缘留白。
        scale_x = float(np.linalg.norm(axes.c2p(1, 0) - axes.c2p(0, 0)))
        scale_y = float(np.linalg.norm(axes.c2p(0, 1) - axes.c2p(0, 0)))
        assert abs(scale_x - scale_y) < 1e-9, (scale_x, scale_y)
        assert abs(scale_x - MODEL_SCALE) < 1e-9, scale_x
        axes.set_z_index(Z_AXES)
        return axes

    @staticmethod
    def _build_axis_labels(axes: Axes) -> VGroup:
        x_label = MathTex("x_1", font_size=AXIS_LABEL_FONT_SIZE, color=AXIS_COLOR)
        x_label.next_to(axes.x_axis.tip.tip_point, UP, buff=AXIS_LABEL_BUFF)
        y_label = MathTex("x_2", font_size=AXIS_LABEL_FONT_SIZE, color=AXIS_COLOR)
        y_label.next_to(axes.y_axis.tip.tip_point, RIGHT, buff=AXIS_LABEL_BUFF)
        labels = VGroup(x_label, y_label)
        for label in labels:
            label.set_z_index(Z_AXES)
        EquilibriumConstant._keep_label_inside_frame(labels)
        return labels

    @staticmethod
    def _keep_label_inside_frame(labels: VGroup) -> None:
        """按实际字形包围盒把轴名移回画幅内（只平移，不缩放）。"""
        limit_x = FRAME_WIDTH / 2 - AXIS_LABEL_FRAME_MARGIN
        limit_y = FRAME_HEIGHT / 2 - AXIS_LABEL_FRAME_MARGIN
        for label in labels:
            shift = np.zeros(3)
            if label.get_right()[0] > limit_x:
                shift[0] = limit_x - label.get_right()[0]
            elif label.get_left()[0] < -limit_x:
                shift[0] = -limit_x - label.get_left()[0]
            if label.get_top()[1] > limit_y:
                shift[1] = limit_y - label.get_top()[1]
            elif label.get_bottom()[1] < -limit_y:
                shift[1] = -limit_y - label.get_bottom()[1]
            label.shift(shift)

    @staticmethod
    def _label_clip_rects(
        labels: VGroup,
    ) -> tuple[tuple[float, float, float, float], ...]:
        """轴名实际包围盒外扩 GRID_LABEL_CLEARANCE 后的网格裁切矩形。"""
        clearance = GRID_LABEL_CLEARANCE
        return tuple(
            (
                label.get_left()[0] - clearance,
                label.get_right()[0] + clearance,
                label.get_bottom()[1] - clearance,
                label.get_top()[1] + clearance,
            )
            for label in labels
        )

    @staticmethod
    def _clip_line_segments(
        lo: float,
        hi: float,
        cuts: tuple[tuple[float, float], ...],
    ) -> list[tuple[float, float]]:
        """在 [lo, hi] 上减去 cuts 区间，返回剩余直线段（升序、去掉退化段）。"""
        pieces: list[tuple[float, float]] = []
        cursor = lo
        for cut_lo, cut_hi in sorted(cuts):
            cut_lo, cut_hi = max(cut_lo, lo), min(cut_hi, hi)
            if cut_hi <= cursor:
                continue
            if cut_lo > cursor:
                pieces.append((cursor, cut_lo))
            cursor = cut_hi
            if cursor >= hi:
                break
        if cursor < hi:
            pieces.append((cursor, hi))
        return [(a, b) for a, b in pieces if (b - a) > GRID_MIN_SEGMENT]

    @staticmethod
    def _build_grid(axes: Axes, labels: VGroup) -> VGroup:
        """低对比、模型等距的满幅网格；标签包围盒净空处裁线，不铺白色底板。"""
        blockers = EquilibriumConstant._label_clip_rects(labels)
        lines = VGroup()

        # 画幅（含 OVERDRAW）对应的模型半宽/半高；网格取模型 GRID_STEP 的整数倍。
        half_x_model = (FRAME_WIDTH / 2 + GRID_OVERDRAW) / MODEL_SCALE
        half_y_model = (FRAME_HEIGHT / 2 + GRID_OVERDRAW) / MODEL_SCALE
        half_scene_x = FRAME_WIDTH / 2 + GRID_OVERDRAW
        half_scene_y = FRAME_HEIGHT / 2 + GRID_OVERDRAW
        kx_min = int(np.ceil((EQUILIBRIUM[0] - half_x_model - 1e-12) / GRID_STEP))
        kx_max = int(np.floor((EQUILIBRIUM[0] + half_x_model + 1e-12) / GRID_STEP))
        ky_min = int(np.ceil((EQUILIBRIUM[1] - half_y_model - 1e-12) / GRID_STEP))
        ky_max = int(np.floor((EQUILIBRIUM[1] + half_y_model + 1e-12) / GRID_STEP))

        for k in range(kx_min, kx_max + 1):
            x = float(axes.c2p(k * GRID_STEP, EQUILIBRIUM[1])[0])
            cuts = tuple((r[2], r[3]) for r in blockers if r[0] <= x <= r[1])
            for y0, y1 in EquilibriumConstant._clip_line_segments(
                -half_scene_y, half_scene_y, cuts
            ):
                lines.add(
                    Line(
                        np.array([x, y0, 0.0]),
                        np.array([x, y1, 0.0]),
                        color=GRID_COLOR,
                        stroke_width=GRID_STROKE_WIDTH,
                    )
                )
        for k in range(ky_min, ky_max + 1):
            y = float(axes.c2p(EQUILIBRIUM[0], k * GRID_STEP)[1])
            cuts = tuple((r[0], r[1]) for r in blockers if r[2] <= y <= r[3])
            for x0, x1 in EquilibriumConstant._clip_line_segments(
                -half_scene_x, half_scene_x, cuts
            ):
                lines.add(
                    Line(
                        np.array([x0, y, 0.0]),
                        np.array([x1, y, 0.0]),
                        color=GRID_COLOR,
                        stroke_width=GRID_STROKE_WIDTH,
                    )
                )

        lines.set_z_index(Z_GRID)
        return lines

    @staticmethod
    def _build_sample_crosses(axes: Axes) -> VGroup:
        """4 个固定采样十字：位置固定，只标“这里取了一次真实场”，不是状态。"""
        crosses = VGroup()
        for sample in SAMPLE_POINTS:
            center = axes.c2p(float(sample[0]), float(sample[1]))
            horizontal = Line(
                center + np.array([-CROSS_ARM, 0.0, 0.0]),
                center + np.array([CROSS_ARM, 0.0, 0.0]),
                color=FIELD_COLOR,
                stroke_width=CROSS_STROKE_WIDTH,
            )
            vertical = Line(
                center + np.array([0.0, -CROSS_ARM, 0.0]),
                center + np.array([0.0, CROSS_ARM, 0.0]),
                color=FIELD_COLOR,
                stroke_width=CROSS_STROKE_WIDTH,
            )
            crosses.add(VGroup(horizontal, vertical))
        crosses.set_z_index(Z_CROSS)
        return crosses

    @staticmethod
    def _build_field_arrows(axes: Axes) -> VGroup:
        """每支箭的初始几何取 t = 0 的真实 f；随后由 _sync_field 逐帧重算。

        箭尖长度用固定 tip_length，因此箭头缩放（公共比例随 ‖f‖ 变化）时
        箭尖尺寸不变；每次更新都用 Arrow.put_start_and_end_on，箭尖顶点始终
        落在真实端点 c2p(x + FIELD_ARROW_SCALE·f) 上。
        """
        arrows = VGroup()
        for sample in SAMPLE_POINTS:
            start = axes.c2p(float(sample[0]), float(sample[1]))
            tip_model = sample + FIELD_ARROW_SCALE * field(0.0, sample)
            end = axes.c2p(float(tip_model[0]), float(tip_model[1]))
            arrow = Arrow(
                start,
                end,
                buff=0,
                color=FIELD_COLOR,
                stroke_width=FIELD_ARROW_STROKE_WIDTH,
                tip_length=FIELD_ARROW_TIP_LENGTH,
                max_stroke_width_to_length_ratio=10,
            )
            arrow.set_z_index(Z_FIELD)
            arrows.add(arrow)
        return arrows

    @staticmethod
    def _build_equilibrium(axes: Axes) -> Dot:
        dot = Dot(
            axes.c2p(float(EQUILIBRIUM[0]), float(EQUILIBRIUM[1])),
            radius=EQUILIBRIUM_RADIUS,
            color=AXIS_COLOR,
            fill_opacity=1.0,
        )
        dot.set_z_index(Z_EQUILIBRIUM)
        return dot

    # ---------------------------------------------------------------- 同步

    @staticmethod
    def _sync_field(clock: ValueTracker, axes: Axes, arrows: VGroup) -> None:
        """单一模型时钟 t 驱动 4 支真实场箭（严格线性、不归一化）。"""
        t = float(clock.get_value())
        for sample, arrow in zip(SAMPLE_POINTS, arrows):
            start = axes.c2p(float(sample[0]), float(sample[1]))
            tip_model = sample + FIELD_ARROW_SCALE * field(t, sample)
            end = axes.c2p(float(tip_model[0]), float(tip_model[1]))
            arrow.put_start_and_end_on(start, end)
