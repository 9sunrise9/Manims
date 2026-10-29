"""M03 · 有限时域连续依赖 —— 白底相平面，单知识点（有限窗连续依赖 ≠ 稳定）。

数学契约
    ẋ = (a·I + ω·J)·x，a = 0.2，ω = 1，J = [[0,−1],[1,0]]
    闭式流映射 φ(τ; x0) = e^{aτ}·R(ωτ)·x0，R 为逆时针旋转
    参考解 y0 = (1, 0)，y(τ) = e^{0.2τ}(cos τ, sin τ)
    窗长 T = 4，容差 ε = 0.4，δ = (ε/2)·e^{−aT} = 0.2·e^{−0.8} ≈ 0.08986579
    精确误差 ‖z(τ) − y(τ)‖ = e^{aτ}·‖z0 − y0‖

时钟契约（影片秒 s ↔ 模型时间 τ）
    s ∈ [0.0, 1.2]   静构图，τ = 0（时钟不推进）
    s ∈ [1.2, 9.2]   τ = 0.5·(s − 1.2)  ⇒  τ: 0 → 4
    s ∈ [9.2, 10.2]  hold 于 τ = 4
    s ∈ [10.2, 11.0] 纯白硬复位（瞬时清场，非物理淡出）

画面只画“当前同步截面”：ε 圆（半径恒定）与真实流像截面（随 τ 胀），
绝不缓存整条历史 ε 管。画幅 14.4 × 10.8 场景单位（1440 × 1080 px ⇒ 100 px/单位）。
"""
from __future__ import annotations

import numpy as np
from manim import *

# ── 数学契约常量 ────────────────────────────────────────────────────────────
A = 0.2
OMEGA = 1.0
T = 4.0
EPSILON = 0.4
DELTA = 0.5 * EPSILON * float(np.exp(-A * T))
Y0 = np.array([1.0, 0.0])
REP_ANGLES_DEG = (90.0, 210.0, 330.0)

# ── 时钟契约常量 ────────────────────────────────────────────────────────────
OPEN_HOLD = 1.2
MOTION_START = OPEN_HOLD
MOTION_END = 9.2
WHITE_START = 10.2
FILM_END = 11.0
TAU_PER_SECOND = 0.5
MOTION_RUN = MOTION_END - MOTION_START
HOLD_RUN = WHITE_START - MOTION_END
WHITE_RUN = FILM_END - WHITE_START

# ── 构图常量（场景单位）────────────────────────────────────────────────────
MODEL_SCALE = 2.141
X_RANGE = (-2.55, 1.65, 1)
Y_RANGE = (-2.30, 1.95, 1)
ORIGIN_SCENE = np.array([0.94, 0.475, 0.0])
TRACK_Y = -4.95
TRACK_X0 = -4.52
TRACK_X1 = 4.47
TRACK_TICK = 0.22

# ── 身份色（全局表；集合一律不填色）────────────────────────────────────────
C_REFERENCE = "#70877B"
C_EPSILON = "#D39A24"
C_FLOW_IMAGE = "#4E8C83"
C_DELTA = "#718C8A"
C_STATE = "#C026A7"
C_AXIS = "#333333"

# ── 线型（场景单位）────────────────────────────────────────────────────────
REF_DASH_ON = 0.24
REF_DASH_OFF = 0.16
REF_STROKE = 3
AGE_FULL = 0.2
AGE_FADE_END = 1.0
AGE_MIN_OPACITY = 0.32
EPS_DASH_ON = 0.12
EPS_DASH_OFF = 0.10
EPS_STROKE = 2
DELTA_PATTERN = ((0.09, True), (0.05, False), (0.03, True), (0.05, False))
DELTA_STROKE = 4
FLOW_STROKE = 2
AXIS_TIP_WIDTH = 0.16
AXIS_TIP_HEIGHT = 0.16
REF_POINT_R = 0.09
REP_POINT_R = 0.075
PROGRESS_R = 0.07
TRAJ_SAMPLES = 4001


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


def flow_image_radius(tau: float) -> float:
    """真实流像截面半径（模型单位）δ·e^{aτ}."""
    return DELTA * float(np.exp(A * tau))


def tau_from_time(s: float) -> float:
    """影片秒 → 模型时间 τ：运动段 τ = 0.5·(s − 1.2)，静段钳 0、hold 钳 T."""
    if s <= MOTION_START:
        return 0.0
    if s >= MOTION_END:
        return T
    return TAU_PER_SECOND * (s - MOTION_START)


def representative_initials() -> np.ndarray:
    """3 个代表扰动初值 z0_i = y0 + δ·(cos φ_i, sin φ_i)."""
    return np.array(
        [
            Y0
            + DELTA
            * np.array([np.cos(np.deg2rad(deg)), np.sin(np.deg2rad(deg))])
            for deg in REP_ANGLES_DEG
        ]
    )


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


class M03ContinuousDependence(Scene):
    """有限时域连续依赖：固定窗内，小初值误差 ⇒ 统一小的解误差（≠ 稳定）。"""

    def construct(self) -> None:
        self.tau = ValueTracker(0.0)
        self.camera.background_color = WHITE

        axes = self._build_axes()
        axis_names = self._build_axis_names(axes)
        track = self._build_time_track()
        progress = Dot(radius=PROGRESS_R, color=C_STATE).move_to(
            [TRACK_X0, TRACK_Y, 0.0]
        )
        eps_circle = self._build_eps_circle(axes)
        delta_disk = self._build_delta_disk(axes)
        flow_circle = self._build_flow_circle(axes)
        dashes = self._build_reference_dashes(axes)
        ref_point = Dot(radius=REF_POINT_R, color=C_REFERENCE).move_to(
            axes.c2p(*reference(0.0))
        )
        rep_points = VGroup(
            *[
                Dot(radius=REP_POINT_R, color=C_STATE).move_to(axes.c2p(*z0))
                for z0 in representative_initials()
            ]
        )

        # z 序：时间轨 → ε 圆 → δ 盘/流像 → 轴 → 参考轨 → 参考点/代表点
        track.set_z_index(0)
        progress.set_z_index(0)
        eps_circle.set_z_index(1)
        delta_disk.set_z_index(2)
        flow_circle.set_z_index(2)
        axes.set_z_index(3)
        axis_names.set_z_index(3)
        dashes.set_z_index(4)
        ref_point.set_z_index(5)
        rep_points.set_z_index(5)

        self.add(
            track,
            progress,
            eps_circle,
            delta_disk,
            flow_circle,
            axes,
            axis_names,
            dashes,
            ref_point,
            rep_points,
        )

        eps_circle.add_updater(self._update_eps_circle)
        flow_circle.add_updater(self._update_flow_circle)
        ref_point.add_updater(self._update_reference_point)
        rep_points.add_updater(self._update_representative_points)
        progress.add_updater(self._update_progress_dot)
        dashes.add_updater(self._update_dashes)

        # 相位 1：静态开场，τ 不推进
        self.wait(OPEN_HOLD)
        # 相位 2：运动段，τ: 0 → 4（单 ValueTracker，线性）
        self.play(
            self.tau.animate.set_value(T), run_time=MOTION_RUN, rate_func=linear
        )
        # 相位 3：hold 于 τ = 4
        self.wait(HOLD_RUN)
        # 相位 4：纯白硬复位（瞬时清场）
        self.remove(*self.mobjects)
        self.wait(WHITE_RUN)

    # ── 构件 ────────────────────────────────────────────────────────────────
    def _build_axes(self) -> Axes:
        axes = Axes(
            x_range=list(X_RANGE),
            y_range=list(Y_RANGE),
            x_length=4.2 * MODEL_SCALE,
            y_length=4.25 * MODEL_SCALE,
            tips=True,
            axis_config={
                "color": C_AXIS,
                "stroke_width": 2,
                "include_numbers": False,
                "include_ticks": False,
                # 轴尖按轴配置收小：manim 会自动把轴线末端收到箭尖根部（无缝隙、无重叠）
                "tip_width": AXIS_TIP_WIDTH,
                "tip_height": AXIS_TIP_HEIGHT,
            },
        )
        # 把模型原点 (0,0) 放到指定的场景点，而不是硬编码 move_to
        axes.shift(ORIGIN_SCENE - axes.c2p(0, 0))
        self.axes = axes
        return axes

    def _build_axis_names(self, axes: Axes) -> VGroup:
        x1 = Text("x1", font_size=30, color=C_AXIS)
        x1.next_to(axes.x_axis.get_end(), RIGHT, buff=0.12)
        x2 = Text("x2", font_size=30, color=C_AXIS)
        x2.next_to(axes.y_axis.get_end(), UP, buff=0.12)
        return VGroup(x1, x2)

    def _build_time_track(self) -> VGroup:
        line = Line(
            [TRACK_X0, TRACK_Y, 0.0], [TRACK_X1, TRACK_Y, 0.0], color=C_AXIS, stroke_width=2
        )
        start_tick = Line(
            [TRACK_X0, TRACK_Y - TRACK_TICK / 2, 0.0],
            [TRACK_X0, TRACK_Y + TRACK_TICK / 2, 0.0],
            color=C_AXIS,
            stroke_width=2,
        )
        end_cap = Line(
            [TRACK_X1, TRACK_Y - TRACK_TICK / 2, 0.0],
            [TRACK_X1, TRACK_Y + TRACK_TICK / 2, 0.0],
            color=C_AXIS,
            stroke_width=2,
        )
        return VGroup(line, start_tick, end_cap)

    def _build_eps_circle(self, axes: Axes) -> VGroup:
        """ε 圆：半径恒为 ε，线型一次建好，之后只平移。"""
        circle = dashed_circle(
            axes.c2p(*reference(0.0)),
            EPSILON * MODEL_SCALE,
            ((EPS_DASH_ON, True), (EPS_DASH_OFF, False)),
            C_EPSILON,
            EPS_STROKE,
        )
        self._eps_center = axes.c2p(*reference(0.0))
        return circle

    def _build_delta_disk(self, axes: Axes) -> VGroup:
        """δ 初值盘：点划线，静态不填。"""
        return dashed_circle(
            axes.c2p(*reference(0.0)),
            DELTA * MODEL_SCALE,
            DELTA_PATTERN,
            C_DELTA,
            DELTA_STROKE,
        )

    def _build_flow_circle(self, axes: Axes) -> Circle:
        """真实流像截面：实线、不填、半径 δ·e^{aτ}。"""
        circle = Circle(
            radius=DELTA * MODEL_SCALE, color=C_FLOW_IMAGE, stroke_width=FLOW_STROKE
        )
        circle.move_to(axes.c2p(*reference(0.0)))
        return circle

    def _build_reference_dashes(self, axes: Axes) -> VGroup:
        """参考轨长虚线：按弧长锚定的固定 dash 集，逐帧原地更新。"""
        taus = np.linspace(0.0, T, TRAJ_SAMPLES)
        points = np.array([reference(t) for t in taus])
        model_length = np.concatenate(
            [[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        )
        scene_length = model_length * MODEL_SCALE
        period = REF_DASH_ON + REF_DASH_OFF
        n_dash = int(np.floor(scene_length[-1] / period)) + 1
        starts = np.arange(n_dash) * period
        mids = np.array(
            [np.interp(s + REF_DASH_ON / 2, scene_length, taus) for s in starts]
        )
        self._traj_taus = taus
        self._traj_scene_length = scene_length
        self._dash_starts = starts
        self._dash_mids = mids
        lines = VGroup(
            *[
                Line([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], color=C_REFERENCE, stroke_width=REF_STROKE)
                for _ in range(n_dash)
            ]
        )
        return lines

    # ── 逐帧更新（唯一时钟 self.tau）────────────────────────────────────────
    def _update_eps_circle(self, mob: VGroup) -> None:
        target = self.axes.c2p(*reference(self.tau.get_value()))
        mob.shift(target - self._eps_center)
        self._eps_center = target

    def _update_flow_circle(self, mob: Circle) -> None:
        tau = self.tau.get_value()
        mob.scale_to_fit_width(2 * flow_image_radius(tau) * MODEL_SCALE)
        mob.move_to(self.axes.c2p(*reference(tau)))

    def _update_reference_point(self, mob: Dot) -> None:
        mob.move_to(self.axes.c2p(*reference(self.tau.get_value())))

    def _update_representative_points(self, mob: VGroup) -> None:
        tau = self.tau.get_value()
        for dot, z0 in zip(mob, representative_initials()):
            dot.move_to(self.axes.c2p(*flow(tau, z0)))

    def _update_progress_dot(self, mob: Dot) -> None:
        tau = self.tau.get_value()
        mob.move_to([TRACK_X0 + (tau / T) * (TRACK_X1 - TRACK_X0), TRACK_Y, 0.0])

    def _update_dashes(self, mob: VGroup) -> None:
        tau = self.tau.get_value()
        path_length = float(np.interp(tau, self._traj_taus, self._traj_scene_length))
        for line, start, mid in zip(mob, self._dash_starts, self._dash_mids):
            if start >= path_length - 1e-9:
                line.set_stroke(opacity=0.0)
                continue
            end = min(start + REF_DASH_ON, path_length)
            line.put_start_and_end_on(
                self._point_at_scene_length(start), self._point_at_scene_length(end)
            )
            line.set_stroke(opacity=self._age_opacity(tau - mid))

    # ── 辅助 ────────────────────────────────────────────────────────────────
    def _point_at_scene_length(self, scene_length: float) -> np.ndarray:
        """弧长 → 场景点（沿参考轨）。"""
        tau = float(np.interp(scene_length, self._traj_scene_length, self._traj_taus))
        return self.axes.c2p(*reference(tau))

    @staticmethod
    def _age_opacity(age: float) -> float:
        """淡尾：age ≤ 0.2 全不透明，线性淡到 age = 1.0 的 0.32，之后保持。"""
        if age <= AGE_FULL:
            return 1.0
        if age >= AGE_FADE_END:
            return AGE_MIN_OPACITY
        return 1.0 + (AGE_MIN_OPACITY - 1.0) * (age - AGE_FULL) / (
            AGE_FADE_END - AGE_FULL
        )
