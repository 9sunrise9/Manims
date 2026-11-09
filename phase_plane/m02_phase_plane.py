"""M02 · 相平面方法示意 —— 无阻尼硬弹簧 Duffing（**拟定教学示例**）。

唯一命题：二维状态平面中的时间演化，是与真实场 $f$ 相切的有向轨道。

画面约束：零标题 / 零字幕 / 零图例；只保留短符号轴名 ``u``、``v``，以及左上空白区联立的两行系统方程
（本场景经用户明确授权，是"默认无字"的逐场景例外，不推广到其它场景）。
模型为无阻尼硬弹簧 Duffing（讲义原页未指定动力学，示例为拟定）：
背景为低对比等距坐标网格，轴带完整原生箭尖并延伸到画幅安全线附近；全片无底部进度条、无白尾。

    u̇ = v,   v̇ = -u - u³,   V(u,v) = ½v² + ½u² + ¼u⁴,   V̇ = 0

唯一平衡点为原点；每个 E>0 的 V=E 是闭合不变曲线；正 u 轴上速度向下 ⇒ 顺时针。
三个能量层的初值都在正 u 轴 (a_E, 0)，共用同一个模型时钟 τ，绝不按各自周期对齐。
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from manim import (
    DOWN,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    Arrow,
    Axes,
    Dot,
    Line,
    MathTex,
    Scene,
    VGroup,
    VMobject,
    ValueTracker,
    WHITE,
    config,
    linear,
)

# ---------------------------------------------------------------- 成片规格
config.pixel_width = 1440
config.pixel_height = 1080
config.frame_rate = 30
config.frame_width = 11.8
config.frame_height = 8.85
config.background_color = WHITE

# ---------------------------------------------------------------- 身份色
AXIS_COLOR = "#333333"  # 轴 / 平衡点 / 轴名 / 系统方程
FIELD_COLOR = "#AAB7BD"  # 背景真实方向场（低饱和灰蓝，比轴/轨更淡但仍可见）
ORBIT_COLOR = "#C026A7"  # 能量闭轨 / 相点 / 切向量 / 尾迹

# ---------------------------------------------------------------- 相平面几何
U_RANGE = (-2.5, 2.5)
V_RANGE = (-1.9, 1.9)
SCENE_UNITS_PER_MODEL_UNIT = 2.10  # 唯一等比例映射；轴长由模型范围乘该比例推导
U_AXIS_LENGTH = (U_RANGE[1] - U_RANGE[0]) * SCENE_UNITS_PER_MODEL_UNIT  # 10.5
V_AXIS_LENGTH = (V_RANGE[1] - V_RANGE[0]) * SCENE_UNITS_PER_MODEL_UNIT  # 7.98
DIAGRAM_DOWN_SHIFT = 0.30  # 整幅相平面图形（轴/场/轨/点）下移量：只减底部留白，左上方程不动
AXIS_STROKE_WIDTH = 3.6
AXIS_TIP_SIZE = (0.26, 0.21)  # (宽, 长)
AXIS_LABEL_FONT_SIZE = 56

# ---------------------------------------------------------------- 背景坐标网格
GRID_STEP = 0.5  # 模型单位；网格与轴共用 axes.c2p 的同一等比例映射
GRID_COLOR = "#D9E0E2"  # 低对比灰蓝，明显淡于方向场与闭轨
GRID_STROKE_WIDTH = 1.1
TEXT_CLEARANCE = 0.10  # 文字 bbox 外扩净空：网格按此裁切；场箭头不得进入同一区域（回归测试核验）

# ---------------------------------------------------------------- 系统方程（左上空白区；本场景经用户授权）
SYSTEM_EQUATIONS_TEX = r"\begin{cases}\dot u = v \\ \dot v = -u - u^{3}\end{cases}"
EQUATION_FONT_SIZE = 40
EQUATION_CORNER_BUFF = 0.30

# ---------------------------------------------------------------- 方向场
FIELD_U_GRID = (-2.2, -1.1, 0.0, 1.1, 2.2)
FIELD_V_GRID = (-1.4, -0.7, 0.0, 0.7, 1.4)
FIELD_ARROW_LENGTH = 0.45  # 场景单位，只表方向不表速率
FIELD_STROKE_WIDTH = 1.8
FIELD_ANCHOR_OMISSIONS = ((-2.2, 1.4),)  # 既有 23 支集合中固定省略的锚点；原点另按零向量省略

# ---------------------------------------------------------------- 能量层
ENERGY_LEVELS = (1 / 8, 1 / 2, 3 / 2)
ORBIT_OPACITIES = (1.0, 0.86, 0.72)  # 随能量递减，仍保留同一品红的分层身份
ORBIT_STROKE_WIDTH = 4.6
ORBIT_SAMPLES = 1200

# ---------------------------------------------------------------- 相点 / 切向量
DOT_RADIUS = 0.125
TANGENT_ARROW_LENGTH = 0.58  # 场景单位
TANGENT_STROKE_WIDTH = 4.0  # 箭杆只在起点附近与弯曲闭轨局部近乎重合；方向主要靠加长的箭尖读出
EQUILIBRIUM_RADIUS = 0.05

# ---------------------------------------------------------------- 尾迹（模型时间窗口）
TAIL_WINDOW = 1.0  # Δτ = 1 模型时间
TAIL_SEGMENTS = 24
TAIL_WIDTH = (2.8, 6.6)  # 远端 → 相点端
TAIL_OPACITY = (0.18, 1.0)  # 远端 → 相点端

# ---------------------------------------------------------------- z 顺序（后 → 前）
Z_GRID = -1
Z_FIELD = 0
Z_AXES = 1
Z_ORBIT = 2
Z_TAIL = 3
Z_TANGENT = 4
Z_DOT = 5
Z_EQUILIBRIUM = 6
Z_EQUATION = 7

# ---------------------------------------------------------------- 时钟合同
STATIC_DURATION = 1.5  # 静
MOTION_DURATION = 12.0  # 动
HOLD_DURATION = 1.0  # hold（末帧即此构图，无白帧）
MOTION_START_S = STATIC_DURATION  # 1.5 s
MOTION_END_S = MOTION_START_S + MOTION_DURATION  # 13.5 s
TOTAL_DURATION = MOTION_END_S + HOLD_DURATION  # 14.5 s


def tau_of_s(s: float) -> float:
    """影片秒 ``s`` → 模型时间 ``τ``（运动段 s ∈ [1.5, 13.5]，τ: 0 → 10）。

    线性映射，不用缓动改动力学快慢：τ(s) = (5/6)(s - 1.5)。
    """
    return (5.0 / 6.0) * (s - MOTION_START_S)


def duffing_field(u: float, v: float) -> tuple[float, float]:
    """真实相速度 f = (v, -u - u³)。"""
    return v, -u - u**3


def potential(u: float, v: float) -> float:
    """Lyapunov 能量 V = ½v² + ½u² + ¼u⁴（无阻尼 ⇒ V̇ = 0）。"""
    return 0.5 * v**2 + 0.5 * u**2 + 0.25 * u**4


def amplitude_for_energy(energy: float) -> float:
    """正 u 轴上 V = E 的交点 a_E = √(-1 + √(1 + 4E))。"""
    return float(np.sqrt(-1.0 + np.sqrt(1.0 + 4.0 * energy)))


def period_by_quadrature(energy: float) -> float:
    """四分位积分 T = 4 ∫₀^a du / √(2(E - u²/2 - u⁴/4))（独立参考）。"""
    a = amplitude_for_energy(energy)

    def integrand(u: float) -> float:
        return 1.0 / np.sqrt(2.0 * (energy - 0.5 * u**2 - 0.25 * u**4))

    value, _ = quad(integrand, 0.0, a, limit=400)
    return 4.0 * float(value)


class EnergyOrbit:
    """一个能量层的真实积分闭轨。

    周期由 ODE 稠密解上 ``v = 0`` 的向下过零点确定；闭轨由 ``solve_ivp``
    从 ``(a_E, 0)`` 积**整周期**得到（首尾重合），不是手绘椭圆。
    """

    def __init__(self, energy: float) -> None:
        self.energy = float(energy)
        self.amplitude = amplitude_for_energy(self.energy)
        self.period = self._integrate_period()
        self.solution = self._integrate_orbit()

    @staticmethod
    def _rhs(_t: float, y: np.ndarray) -> list[float]:
        u, v = y
        return [v, -u - u**3]

    def _integrate_period(self) -> float:
        guess = period_by_quadrature(self.energy)
        probe = solve_ivp(
            self._rhs,
            (0.0, 1.3 * guess),
            [self.amplitude, 0.0],
            method="DOP853",
            rtol=1e-12,
            atol=1e-14,
            dense_output=True,
        )

        def v_of(t: float) -> float:
            return float(probe.sol(t)[1])

        # v 在 (T/2, T) 上为正、在 T 之后为负 ⇒ 该区间内存在向下过零点
        return float(
            brentq(v_of, 0.6 * guess, 1.15 * guess, xtol=1e-13, rtol=8.9e-16)
        )

    def _integrate_orbit(self):
        return solve_ivp(
            self._rhs,
            (0.0, self.period),
            [self.amplitude, 0.0],
            method="DOP853",
            rtol=1e-13,
            atol=1e-15,
            dense_output=True,
        )

    def state_at(self, tau: float) -> tuple[float, float]:
        """模型时间 ``τ`` 处的相点状态（闭轨按真实周期延拓）。"""
        u, v = self.solution.sol(float(tau % self.period))
        return float(u), float(v)

    def sample(self, t0: float, t1: float, count: int) -> np.ndarray:
        """模型时间窗 [t0, t1] 上的状态采样，返回 (count, 2) 的 (u, v)。"""
        states = self.solution.sol(np.linspace(t0, t1, count))
        return np.column_stack([states[0], states[1]])


class M02PhasePlane(Scene):
    """M02 相平面方法示意：三条真实能量闭轨 + 三枚沿真实场运动的相点。"""

    def construct(self) -> None:
        axes = self._build_axes()
        labels = self._build_axis_labels(axes)
        equations = self._build_system_equations()
        grid = self._build_grid(axes, labels, equations)
        field = self._build_direction_field(axes)
        orbits = [EnergyOrbit(energy) for energy in ENERGY_LEVELS]
        curves = [
            self._build_orbit_curve(axes, orbit, opacity)
            for orbit, opacity in zip(orbits, ORBIT_OPACITIES)
        ]
        tails = [self._build_tail() for _ in orbits]
        tangents = [self._build_tangent_arrow() for _ in orbits]
        dots = [self._build_phase_dot() for _ in orbits]
        equilibrium = self._build_equilibrium_dot(axes)

        tau = ValueTracker(0.0)

        self.add(
            grid,
            field,
            axes,
            labels,
            equations,
            *curves,
            *tails,
            *tangents,
            *dots,
            equilibrium,
            tau,
        )

        # IMPORTANT: attach the phase updater to a mobject that is NOT the
        # target of tau.animate (Manim suspends updaters on animated targets).
        # We use the first (static) orbit curve as host; it is always present
        # and never the animation target.
        phase_host = curves[0]
        phase_host.add_updater(
            lambda mob, dt: self._sync_phase_objects(
                tau, orbits, axes, dots, tangents, tails
            )
        )

        # 静：开场即完整，无渐入
        self.wait(STATIC_DURATION)
        # 动：单一 ValueTracker 线性推进 τ: 0 → 10
        self.play(
            tau.animate.set_value(tau_of_s(MOTION_END_S)),
            run_time=MOTION_DURATION,
            rate_func=linear,
        )
        # hold：冻结在 τ = 10，不锁相（保留真实相位差）；末帧即此完整构图，
        # 不清场、不切白帧，影片在 τ=10 的真实构图上结束。
        self.wait(HOLD_DURATION)

    # ---------------------------------------------------------------- 构件

    def _build_axes(self) -> Axes:
        axes = Axes(
            x_range=[U_RANGE[0], U_RANGE[1], 1],
            y_range=[V_RANGE[0], V_RANGE[1], 1],
            x_length=U_AXIS_LENGTH,
            y_length=V_AXIS_LENGTH,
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
        scale_u = float(np.linalg.norm(axes.c2p(1, 0) - axes.c2p(0, 0)))
        scale_v = float(np.linalg.norm(axes.c2p(0, 1) - axes.c2p(0, 0)))
        assert abs(scale_u - scale_v) < 1e-9, (scale_u, scale_v)
        assert abs(scale_u - SCENE_UNITS_PER_MODEL_UNIT) < 1e-9, scale_u
        axes.shift(DOWN * DIAGRAM_DOWN_SHIFT)  # 只此一处平移；其后所有 axes.c2p 自带该位移
        axes.set_z_index(Z_AXES)
        return axes

    def _build_axis_labels(self, axes: Axes) -> VGroup:
        u_label = MathTex("u", font_size=AXIS_LABEL_FONT_SIZE, color=AXIS_COLOR)
        u_label.next_to(axes.x_axis.get_end(), RIGHT, buff=0.15)
        v_label = MathTex("v", font_size=AXIS_LABEL_FONT_SIZE, color=AXIS_COLOR)
        v_label.next_to(axes.y_axis.get_end(), UP, buff=0.15)
        labels = VGroup(u_label, v_label)
        labels.set_z_index(Z_AXES)
        return labels

    def _build_system_equations(self) -> MathTex:
        # 左上空白区：两行系统方程以大括号联立，等宽深灰、静态、不压任何轨道。
        equations = MathTex(
            SYSTEM_EQUATIONS_TEX,
            font_size=EQUATION_FONT_SIZE,
            color=AXIS_COLOR,
        )
        equations.to_corner(UL, buff=EQUATION_CORNER_BUFF)
        equations.set_z_index(Z_EQUATION)
        return equations


    def _build_grid(
        self, axes: Axes, labels: VGroup, equations: MathTex
    ) -> VGroup:
        """低对比等距网格：铺满画幅，按文字包围盒外扩净空裁切（不加底板）。"""
        half_w = config.frame_width / 2.0
        half_h = config.frame_height / 2.0
        blockers = [
            (
                mob.get_left()[0] - TEXT_CLEARANCE,
                mob.get_bottom()[1] - TEXT_CLEARANCE,
                mob.get_right()[0] + TEXT_CLEARANCE,
                mob.get_top()[1] + TEXT_CLEARANCE,
            )
            for mob in (equations, *labels)
        ]
        u_left, v_bottom = axes.p2c(np.array([-half_w, -half_h, 0.0]))[:2]
        u_right, v_top = axes.p2c(np.array([half_w, half_h, 0.0]))[:2]

        def free_spans(fixed: float, lo: float, hi: float, vertical: bool):
            blocked = []
            for left, bottom, right, top in blockers:
                if vertical:
                    if left <= fixed <= right:
                        blocked.append((max(bottom, lo), min(top, hi)))
                elif bottom <= fixed <= top:
                    blocked.append((max(left, lo), min(right, hi)))
            blocked.sort()
            spans = []
            cursor = lo
            for start, stop in blocked:
                if stop <= cursor:
                    continue
                if start > cursor:
                    spans.append((cursor, start))
                cursor = max(cursor, stop)
            if cursor < hi:
                spans.append((cursor, hi))
            return spans

        segments = VGroup()
        for k in range(
            int(np.ceil(u_left / GRID_STEP)),
            int(np.floor(u_right / GRID_STEP)) + 1,
        ):
            if k == 0:
                continue  # u=0 与纵轴重合，由轴本身承担
            x = float(axes.c2p(k * GRID_STEP, 0.0)[0])
            for y0, y1 in free_spans(x, -half_h, half_h, vertical=True):
                if y1 - y0 > 1e-6:
                    segments.add(Line((x, y0, 0.0), (x, y1, 0.0)))
        for k in range(
            int(np.ceil(v_bottom / GRID_STEP)),
            int(np.floor(v_top / GRID_STEP)) + 1,
        ):
            if k == 0:
                continue  # v=0 与横轴重合，由轴本身承担
            y = float(axes.c2p(0.0, k * GRID_STEP)[1])
            for x0, x1 in free_spans(y, -half_w, half_w, vertical=False):
                if x1 - x0 > 1e-6:
                    segments.add(Line((x0, y, 0.0), (x1, y, 0.0)))
        segments.set_stroke(color=GRID_COLOR, width=GRID_STROKE_WIDTH)
        segments.set_z_index(Z_GRID)
        return segments

    def _build_direction_field(self, axes: Axes) -> VGroup:
        # 锚点集合锁定为既有 23 支：原点零向量省略，(-2.2, 1.4) 按历史集合固定省略；
        # 缩放后不自动增删锚点。其余箭头仍为真实 f、固定 0.45 长度。
        arrows = VGroup()
        for u in FIELD_U_GRID:
            for v in FIELD_V_GRID:
                if (u, v) in FIELD_ANCHOR_OMISSIONS:
                    continue
                f_u, f_v = duffing_field(u, v)
                if f_u == 0.0 and f_v == 0.0:
                    continue  # 零向量策略：原点处省略
                norm = float(np.hypot(f_u, f_v))
                start = axes.c2p(u, v)
                end = start + FIELD_ARROW_LENGTH * np.array(
                    [f_u / norm, f_v / norm, 0.0]
                )
                arrows.add(
                    Arrow(
                        start,
                        end,
                        buff=0,
                        color=FIELD_COLOR,
                        stroke_width=FIELD_STROKE_WIDTH,
                        max_stroke_width_to_length_ratio=10,
                    )
                )
        arrows.set_z_index(Z_FIELD)
        return arrows

    def _build_orbit_curve(
        self, axes: Axes, orbit: EnergyOrbit, opacity: float
    ) -> VMobject:
        states = orbit.sample(0.0, orbit.period, ORBIT_SAMPLES)
        # c2p on arrays returns a transposed result on this Manim version;
        # map point-wise to guarantee (N, 3) scene coordinates.
        points = np.array([axes.c2p(float(u), float(v)) for u, v in states])
        curve = VMobject()
        curve.set_points_as_corners(points)  # 首尾同点 ⇒ 闭曲线
        curve.set_stroke(color=ORBIT_COLOR, width=ORBIT_STROKE_WIDTH, opacity=opacity)
        curve.set_fill(opacity=0)
        curve.set_z_index(Z_ORBIT)
        return curve

    def _build_tail(self) -> VGroup:
        # Small VGroup of Lines (24) so we can apply per-segment width/opacity
        # for a visible age gradient over Δτ=1 model time.
        tiny = 1e-9
        segments = VGroup(
            *[
                Line(
                    ORIGIN,
                    ORIGIN + RIGHT * tiny,
                    color=ORBIT_COLOR,
                    stroke_width=TAIL_WIDTH[0],
                )
                for _ in range(TAIL_SEGMENTS)
            ]
        )
        for seg in segments:
            seg.set_stroke(opacity=0.0)
        segments.set_z_index(Z_TAIL)
        return segments

    def _build_tangent_arrow(self) -> Arrow:
        arrow = Arrow(
            ORIGIN,
            ORIGIN + RIGHT * TANGENT_ARROW_LENGTH,
            buff=0,
            color=ORBIT_COLOR,
            stroke_width=TANGENT_STROKE_WIDTH,
            max_stroke_width_to_length_ratio=10,
            max_tip_length_to_length_ratio=0.32,
        )
        arrow.tip_template = arrow.tip.copy()
        arrow.set_z_index(Z_TANGENT)
        return arrow

    def _build_phase_dot(self) -> Dot:
        # 相点必须完全实心：相点若半透明（此前高能量层随能量递减到 0.72），
        # 深灰坐标轴会透过相点显出来，读成"轴压住点"。闭轨仍按能量分层，相点统一不透明。
        dot = Dot(radius=DOT_RADIUS, color=ORBIT_COLOR, fill_opacity=1.0)
        dot.set_stroke(color=ORBIT_COLOR, width=1.0, opacity=1.0)
        dot.set_z_index(Z_DOT)
        return dot

    def _build_equilibrium_dot(self, axes: Axes) -> Dot:
        dot = Dot(
            axes.c2p(0, 0),
            radius=EQUILIBRIUM_RADIUS,
            color=AXIS_COLOR,
            fill_opacity=1.0,
        )
        dot.set_z_index(Z_EQUILIBRIUM)
        return dot

    # ---------------------------------------------------------------- 同步

    def _sync_phase_objects(
        self,
        tau: ValueTracker,
        orbits: list[EnergyOrbit],
        axes: Axes,
        dots: list[Dot],
        tangents: list[Arrow],
        tails: list[VGroup],
    ) -> None:
        """单一模型时钟 τ 驱动相点、真实切向量与尾迹。"""
        model_time = tau.get_value()
        for orbit, dot, tangent, tail in zip(orbits, dots, tangents, tails):
            u, v = orbit.state_at(model_time)
            point = axes.c2p(u, v)
            dot.move_to(point)
            self._place_tangent(tangent, point, u, v)
            self._place_tail(tail, orbit, model_time, axes, point)

    def _place_tangent(
        self, tangent: Arrow, point: np.ndarray, u: float, v: float
    ) -> None:
        """相点处沿真实 f 的箭头：起点＝相点（点覆盖箭杆根部），固定长度。"""
        f_u, f_v = duffing_field(u, v)
        norm = float(np.hypot(f_u, f_v))
        if norm == 0.0:
            return
        unit = np.array([f_u / norm, f_v / norm, 0.0])
        end = point + TANGENT_ARROW_LENGTH * unit
        template = tangent.tip_template
        tip_length = float(np.linalg.norm(template.tip_point - template.base))
        theta = float(np.arctan2(unit[1], unit[0]))
        tangent.put_start_and_end_on(point, end - tip_length * unit)
        rotated = template.copy().rotate(theta)
        rotated.shift(end - rotated.tip_point)
        tangent.tip.set_points(rotated.get_points())

    def _place_tail(
        self,
        tail: VGroup,
        orbit: EnergyOrbit,
        model_time: float,
        axes: Axes,
        point: np.ndarray,
    ) -> None:
        """尾迹：相点后方 Δτ = 1 模型时间的历史，按年龄渐变宽度与透明度（每段独立）。"""
        t_new = float(model_time)
        t_old = max(0.0, t_new - TAIL_WINDOW)
        n = TAIL_SEGMENTS + 1
        if t_new - t_old <= 1e-12:
            for seg in tail:
                seg.put_start_and_end_on(point, point)
                seg.set_stroke(opacity=0.0, width=TAIL_WIDTH[0])
            return

        # Periodic sampling via state_at (never extrapolate beyond the period)
        times = np.linspace(t_old, t_new, n)
        pts = np.array([axes.c2p(*orbit.state_at(t)) for t in times])

        for i, seg in enumerate(tail):
            seg.put_start_and_end_on(pts[i], pts[i + 1])
            age = (i + 1) / TAIL_SEGMENTS
            seg.set_stroke(
                width=TAIL_WIDTH[0] + (TAIL_WIDTH[1] - TAIL_WIDTH[0]) * age,
                opacity=TAIL_OPACITY[0] + (TAIL_OPACITY[1] - TAIL_OPACITY[0]) * age,
            )

        # Guarantee newest endpoint equals current phase point
        tail[-1].put_start_and_end_on(pts[-2], point)
