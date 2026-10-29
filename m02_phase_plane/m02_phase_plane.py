"""M02 · 相平面方法示意 —— 无阻尼硬弹簧 Duffing（**拟定教学示例**）。

唯一命题：二维状态平面中的时间演化，是与真实场 $f$ 相切的有向轨道。

画面约束：零标题 / 零公式 / 零字幕 / 零图例，只保留短符号轴名 ``u``、``v``。
模型为无阻尼硬弹簧 Duffing（讲义原页未指定动力学，示例为拟定）：

    u̇ = v,   v̇ = -u - u³,   V(u,v) = ½v² + ½u² + ¼u⁴,   V̇ = 0

唯一平衡点为原点；每个 E>0 的 V=E 是闭合不变曲线；正 u 轴上速度向下 ⇒ 顺时针。
三个能量层的初值都在正 u 轴 (a_E, 0)，共用同一个模型时钟 τ，绝不按各自周期对齐。
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from manim import (
    ORIGIN,
    RIGHT,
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
AXIS_COLOR = "#333333"  # 轴 / 平衡点 / 轴名
FIELD_COLOR = "#C4CDD0"  # 背景真实方向场（极淡）
ORBIT_COLOR = "#C026A7"  # 能量闭轨 / 相点 / 切向量 / 尾迹

# ---------------------------------------------------------------- 相平面几何
U_RANGE = (-2.8, 2.8)
V_RANGE = (-2.0, 2.0)
U_AXIS_LENGTH = 9.8
V_AXIS_LENGTH = 7.0
SCENE_UNITS_PER_MODEL_UNIT = 1.75  # 9.8/5.6 = 7.0/4.0
AXIS_TIP_SIZE = (0.20, 0.16)  # (宽, 长)

# ---------------------------------------------------------------- 方向场
FIELD_U_GRID = (-2.2, -1.1, 0.0, 1.1, 2.2)
FIELD_V_GRID = (-1.4, -0.7, 0.0, 0.7, 1.4)
FIELD_ARROW_LENGTH = 0.30  # 场景单位，只表方向不表速率
FIELD_STROKE_WIDTH = 1.6

# ---------------------------------------------------------------- 能量层
ENERGY_LEVELS = (1 / 8, 1 / 2, 3 / 2)
ORBIT_OPACITIES = (1.0, 0.78, 0.56)  # 随能量递减，区分三圈
ORBIT_STROKE_WIDTH = 3.2
ORBIT_SAMPLES = 1200

# ---------------------------------------------------------------- 相点 / 切向量
DOT_RADIUS = 0.10
TANGENT_ARROW_LENGTH = 0.50  # 场景单位
TANGENT_STROKE_WIDTH = 3.0
EQUILIBRIUM_RADIUS = 0.05

# ---------------------------------------------------------------- 尾迹（模型时间窗口）
TAIL_WINDOW = 1.0  # Δτ = 1 模型时间
TAIL_SEGMENTS = 24
TAIL_WIDTH = (2.4, 5.5)  # 远端 → 相点端
TAIL_OPACITY = (0.15, 0.95)  # 远端 → 相点端

# ---------------------------------------------------------------- z 顺序（后 → 前）
Z_FIELD = 0
Z_AXES = 1
Z_ORBIT = 2
Z_TAIL = 3
Z_TANGENT = 4
Z_DOT = 5
Z_EQUILIBRIUM = 6

# ---------------------------------------------------------------- 时钟合同
STATIC_DURATION = 1.5  # 静
MOTION_DURATION = 12.0  # 动
HOLD_DURATION = 1.0  # hold
WHITE_HOLD_DURATION = 0.5  # 白帧（纯白硬切）
MOTION_START_S = STATIC_DURATION  # 1.5 s
MOTION_END_S = MOTION_START_S + MOTION_DURATION  # 13.5 s
TOTAL_DURATION = MOTION_END_S + HOLD_DURATION + WHITE_HOLD_DURATION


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
            field,
            axes,
            labels,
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
        # hold：冻结在 τ = 10，不锁相（保留真实相位差）
        self.wait(HOLD_DURATION)
        # 白帧硬切：保持 τ=10 的最后可见构图；移除全部场景物件后纯白等待 0.5s。
        self.remove(*self.mobjects)
        self.wait(WHITE_HOLD_DURATION)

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
                "stroke_width": 2.5,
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
        axes.set_z_index(Z_AXES)
        return axes

    def _build_axis_labels(self, axes: Axes) -> VGroup:
        u_label = MathTex("u", font_size=48, color=AXIS_COLOR)
        u_label.next_to(axes.x_axis.get_end(), RIGHT, buff=0.15)
        v_label = MathTex("v", font_size=48, color=AXIS_COLOR)
        v_label.next_to(axes.y_axis.get_end(), UP, buff=0.15)
        labels = VGroup(u_label, v_label)
        labels.set_z_index(Z_AXES)
        return labels

    def _build_direction_field(self, axes: Axes) -> VGroup:
        arrows = VGroup()
        for u in FIELD_U_GRID:
            for v in FIELD_V_GRID:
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
            max_tip_length_to_length_ratio=0.25,
        )
        arrow.tip_template = arrow.tip.copy()
        arrow.set_z_index(Z_TANGENT)
        return arrow

    def _build_phase_dot(self) -> Dot:
        dot = Dot(radius=DOT_RADIUS, color=ORBIT_COLOR, fill_opacity=1.0)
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
