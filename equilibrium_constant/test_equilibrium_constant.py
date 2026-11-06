"""M06 常值平衡点 —— 契约测试。

只锁数学与时钟契约：
  · 模型：x* 对所有 t 都是同一固定状态（f(t, x*) ≡ 0），别处的真实场随时间变；
  · 闭式参考解满足真实的非自治场（数值积分独立对照）；
  · 场箭端点 = 公共比例 × 真实 f（不做归一化），采样点固定、映射等比例；
  · x* 处无箭；x* 与原点在画面上明显分离；
  · 单一时钟线性推进 t: 0 → 2π，hold 冻结并就此收尾（无时间轨、无进度点、无白帧复位）。
  · 统一画面几何：等比例映射放大、x* 在画幅中心、轴端/轴名留在画幅内、
    满幅模型等距网格在轴名包围盒外扩净空处裁切。

不锁颜色/半径/线宽等只属于画风的常量。
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import importlib.util

_spec = importlib.util.spec_from_file_location(
    "m06_impl", Path(__file__).resolve().parent / "equilibrium_constant.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

from manim import Arrow, Axes, Dot, Line, Scene, ValueTracker  # noqa: E402
from manim.utils.rate_functions import linear  # noqa: E402


# ---------------------------------------------------------------- 夹具

class _StubCamera:
    use_z_index = True


class _StubRenderer:
    def __init__(self) -> None:
        self.camera = _StubCamera()


def _bare_scene() -> m.EquilibriumConstant:
    scene = m.EquilibriumConstant.__new__(m.EquilibriumConstant)
    scene.mobjects = []
    scene.foreground_mobjects = []
    scene.moving_mobjects = []
    scene.meshes = []
    scene.renderer = _StubRenderer()
    scene.__dict__["time"] = 0.0
    return scene


def _geometry(scene: m.EquilibriumConstant) -> dict:
    """从生产场景的 mobjects 里读出可验证的几何（不依赖任何内部变量）。"""
    mobjects = [mob for root in scene.mobjects for mob in root.get_family()]
    tracker = next(mob for mob in mobjects if isinstance(mob, ValueTracker))
    axes = next(mob for mob in mobjects if isinstance(mob, Axes))
    arrows = [mob for mob in mobjects if isinstance(mob, Arrow)]
    dots = [mob for mob in mobjects if isinstance(mob, Dot)]
    equilibrium = min(
        dots, key=lambda d: np.linalg.norm(d.get_center()[:2] - axes.c2p(*m.EQUILIBRIUM)[:2])
    )

    return {
        "t": float(tracker.get_value()),
        "axes": axes,
        "arrows": [(a.get_start(), a.get_end()) for a in arrows],
        "equilibrium": equilibrium.get_center(),
    }


def _grid_lines(axes, labels) -> tuple[list, list, list]:
    """生产网格按方向拆成 Line 列表（裁切后同一网格线可能有多段）。"""
    grid = m.EquilibriumConstant._build_grid(axes, labels)
    lines = [mob for mob in grid.get_family() if isinstance(mob, Line)]
    vertical = [
        line for line in lines if abs(line.get_start()[0] - line.get_end()[0]) < 1e-9
    ]
    horizontal = [
        line for line in lines if abs(line.get_start()[1] - line.get_end()[1]) < 1e-9
    ]
    return lines, vertical, horizontal


def _drive_construct(alphas: tuple[float, ...] = (0.5,)) -> dict:
    """用生产 construct + 被拦截的 play/wait/add 记录时间线、逐帧几何与图层分类。

    ``get_moving_and_static_mobjects`` 是 Cairo 渲染器决定「谁逐帧重绘、谁被烤进
    静帧」的真实入口，所以这里用它（而不是几何检查）来判断场箭是否真的会被重绘。
    """
    scene = _bare_scene()
    events: list[tuple] = []
    snapshot: dict = {}
    orig_wait, orig_play, orig_add = Scene.wait, Scene.play, Scene.add

    def rec_wait(self, duration: float = 1.0, **kwargs):
        events.append(("wait", float(duration)))

    def rec_play(self, *animations, run_time=None, rate_func=linear, **kwargs):
        events.append(("play", float(run_time), rate_func))
        built = [anim.build() if hasattr(anim, "build") else anim for anim in animations]
        for anim in built:
            # 生产路径里 Scene.compile_animations 会把 play 的 rate_func 写到每个
            # animation 上；`interpolate(alpha)` 随后用它自己的 rate_func。这里同样
            # 赋值，才能让快照的 alpha 与成片里的墙钟进度一一对应。
            anim.rate_func = rate_func
            anim.begin()

        moving, static = self.get_moving_and_static_mobjects(built)
        snapshot["moving"] = moving
        snapshot["static"] = static

        for alpha in alphas:
            for anim in built:
                anim.interpolate(alpha)
            self.update_mobjects(0)
            snapshot[f"alpha_{alpha}"] = _geometry(scene)

        for anim in built:
            anim.interpolate(1.0)
        self.update_mobjects(0)

    def rec_add(self, *mobjects):
        events.append(("add", tuple(mobjects)))
        orig_add(self, *mobjects)

    Scene.wait, Scene.play, Scene.add = rec_wait, rec_play, rec_add
    try:
        scene.construct()
    finally:
        Scene.wait, Scene.play, Scene.add = orig_wait, orig_play, orig_add

    snapshot["events"] = events
    snapshot["final"] = _geometry(scene)
    return snapshot


# ---------------------------------------------------------------- 模型 / 平衡点

def test_equilibrium_is_the_same_fixed_state_for_all_times():
    for t in np.linspace(0.0, 2.0 * np.pi, 25):
        assert np.array_equal(m.field(t, m.EQUILIBRIUM), np.zeros(2)), t


def test_field_outside_the_equilibrium_is_time_dependent_and_two_pi_periodic():
    for sample in m.SAMPLE_POINTS:
        f0 = m.field(0.0, sample)
        assert np.linalg.norm(f0) > 0.5  # 非平衡点确实不在场零点上

        # ω 在 t = 0, π, 2π 都取 1 ⇒ 场回到同一相位；周期端点与半周期相等。
        assert np.allclose(m.field(np.pi, sample), f0, atol=1e-12)
        assert np.allclose(m.field(2 * np.pi, sample), f0, atol=1e-12)

        # sin 的极值处 ω = 1.3 / 0.7 ⇒ 场确实是时间依赖的（不同方向与大小）。
        high = m.field(np.pi / 2, sample)
        low = m.field(3 * np.pi / 2, sample)
        assert not np.allclose(high, f0)
        assert not np.allclose(low, f0)
        assert not np.allclose(high, low)


def test_analytic_reference_satisfies_the_true_nonautonomous_field():
    x0 = np.array([3.5, 1.0])
    times = np.linspace(0.0, 2.0 * np.pi, 41)

    solution = solve_ivp(
        lambda t, x: m.field(t, x),
        (0.0, 2.0 * np.pi),
        x0,
        method="DOP853",
        rtol=1e-12,
        atol=1e-14,
        t_eval=times,
    )
    for t, numeric in zip(times, solution.y.T):
        assert np.allclose(m.analytic_state(t, x0), numeric, atol=1e-9), t


# ---------------------------------------------------------------- 映射 / 采样式箭

def test_axes_are_isometric_map_x_star_to_the_frame_center_and_fill_the_frame():
    axes = m.EquilibriumConstant._build_axes()
    scale_x = np.linalg.norm(axes.c2p(1, 0) - axes.c2p(0, 0))
    scale_y = np.linalg.norm(axes.c2p(0, 1) - axes.c2p(0, 0))
    assert scale_x == pytest.approx(scale_y, rel=0, abs=1e-9)
    assert scale_x == pytest.approx(m.MODEL_SCALE, rel=0, abs=1e-9)

    # 公共帧映射锚点：x* = (2, 1) 恰在画幅中心。
    assert np.allclose(axes.c2p(*m.EQUILIBRIUM)[:2], [0.0, 0.0], atol=1e-9)

    # 负向端与正向箭尖都比画幅边缘内缩 AXIS_EDGE_MARGIN（箭尖完整可见）。
    half_w = m.FRAME_WIDTH / 2 - m.AXIS_EDGE_MARGIN
    half_h = m.FRAME_HEIGHT / 2 - m.AXIS_EDGE_MARGIN
    assert axes.x_axis.get_start()[0] == pytest.approx(-half_w, rel=0, abs=1e-9)
    assert axes.x_axis.tip.tip_point[0] == pytest.approx(half_w, rel=0, abs=1e-9)
    assert axes.y_axis.get_start()[1] == pytest.approx(-half_h, rel=0, abs=1e-9)
    assert axes.y_axis.tip.tip_point[1] == pytest.approx(half_h, rel=0, abs=1e-9)

    # 放大后的可见模型仍完整包含四个采样点与所有真实场箭尖（主体不裁切）。
    half_model_w = m.FRAME_WIDTH / (2 * m.MODEL_SCALE)
    half_model_h = m.FRAME_HEIGHT / (2 * m.MODEL_SCALE)
    for sample in m.SAMPLE_POINTS:
        for t in (0.0, np.pi / 2, np.pi, 3 * np.pi / 2):
            tip = sample + m.FIELD_ARROW_SCALE * m.field(t, sample)
            assert abs(tip[0] - m.EQUILIBRIUM[0]) <= half_model_w
            assert abs(tip[1] - m.EQUILIBRIUM[1]) <= half_model_h

    separation = np.linalg.norm(
        axes.c2p(*m.EQUILIBRIUM)[:2] - axes.c2p(0.0, 0.0)[:2]
    )
    assert separation == pytest.approx(float(np.hypot(*m.EQUILIBRIUM)) * scale_x, rel=1e-12)
    assert separation > 2.0  # 原点与 (2, 1) 仍是两个明显不同的点


def test_grid_is_model_equidistant_and_covers_the_full_frame():
    axes = m.EquilibriumConstant._build_axes()
    labels = m.EquilibriumConstant._build_axis_labels(axes)
    lines, vertical, horizontal = _grid_lines(axes, labels)
    assert lines and vertical and horizontal
    assert len(vertical) + len(horizontal) == len(lines)

    # 等距来自模型 GRID_STEP：屏幕间距 = GRID_STEP × MODEL_SCALE（x/y 同一比例）。
    spacing = m.GRID_STEP * m.MODEL_SCALE
    xs = sorted({round(line.get_start()[0], 9) for line in vertical})
    ys = sorted({round(line.get_start()[1], 9) for line in horizontal})
    assert np.allclose(np.diff(xs), spacing, atol=1e-8)
    assert np.allclose(np.diff(ys), spacing, atol=1e-8)
    # 网格锚在模型整数倍上：x* 所在的整列/整行必有网格线。
    frame_center = axes.c2p(*m.EQUILIBRIUM)
    assert any(abs(x - frame_center[0]) < 1e-9 for x in xs)
    assert any(abs(y - frame_center[1]) < 1e-9 for y in ys)

    # 铺满画幅：每条竖线/横线都越过画幅的上/下、左/右边界。
    for x in xs:
        spans = [
            (line.get_start()[1], line.get_end()[1])
            for line in vertical
            if abs(line.get_start()[0] - x) < 1e-9
        ]
        assert min(start for start, _ in spans) <= -m.FRAME_HEIGHT / 2
        assert max(end for _, end in spans) >= m.FRAME_HEIGHT / 2
    for y in ys:
        spans = [
            (line.get_start()[0], line.get_end()[0])
            for line in horizontal
            if abs(line.get_start()[1] - y) < 1e-9
        ]
        assert min(start for start, _ in spans) <= -m.FRAME_WIDTH / 2
        assert max(end for _, end in spans) >= m.FRAME_WIDTH / 2


def test_grid_is_clipped_around_the_axis_labels_with_clearance():
    axes = m.EquilibriumConstant._build_axes()
    labels = m.EquilibriumConstant._build_axis_labels(axes)
    _, vertical, horizontal = _grid_lines(axes, labels)
    rects = m.EquilibriumConstant._label_clip_rects(labels)
    assert len(rects) == 2

    def overlap(seg_lo: float, seg_hi: float, cut_lo: float, cut_hi: float) -> float:
        return min(seg_hi, cut_hi) - max(seg_lo, cut_lo)

    # 没有网格段穿透任何“轴名包围盒 + 净空”；段端可以恰好贴在净空边界上。
    for line in vertical:
        x = line.get_start()[0]
        for x0, x1, y0, y1 in rects:
            if x0 <= x <= x1:
                assert overlap(line.get_start()[1], line.get_end()[1], y0, y1) <= 1e-9
    for line in horizontal:
        y = line.get_start()[1]
        for x0, x1, y0, y1 in rects:
            if y0 <= y <= y1:
                assert overlap(line.get_start()[0], line.get_end()[0], x0, x1) <= 1e-9


def test_positive_axis_tips_and_labels_stay_inside_the_frame():
    axes = m.EquilibriumConstant._build_axes()
    labels = m.EquilibriumConstant._build_axis_labels(axes)

    # 只有正向端有原生箭头；两轴箭尖都完整落在画幅内缩安全线以内。
    for axis in (axes.x_axis, axes.y_axis):
        assert hasattr(axis, "tip")
        assert not hasattr(axis, "start_tip")
        tip_point = axis.tip.tip_point
        assert abs(tip_point[0]) <= m.FRAME_WIDTH / 2 - m.AXIS_EDGE_MARGIN + 1e-6
        assert abs(tip_point[1]) <= m.FRAME_HEIGHT / 2 - m.AXIS_EDGE_MARGIN + 1e-6

    # 轴名的实际字形包围盒整体留在画幅内。
    for label in labels:
        assert label.get_right()[0] <= m.FRAME_WIDTH / 2 - m.AXIS_LABEL_FRAME_MARGIN + 1e-9
        assert label.get_left()[0] >= -m.FRAME_WIDTH / 2 + m.AXIS_LABEL_FRAME_MARGIN - 1e-9
        assert label.get_top()[1] <= m.FRAME_HEIGHT / 2 - m.AXIS_LABEL_FRAME_MARGIN + 1e-9
        assert label.get_bottom()[1] >= -m.FRAME_HEIGHT / 2 + m.AXIS_LABEL_FRAME_MARGIN - 1e-9


def test_field_arrows_are_the_true_field_at_a_common_scale():
    snapshot = _drive_construct()
    mid = snapshot["alpha_0.5"]
    axes = mid["axes"]
    t_mid = mid["t"]
    assert t_mid == pytest.approx(np.pi, rel=0, abs=1e-9)  # 半程 = 半个周期

    scale = float(np.linalg.norm(axes.c2p(1, 0) - axes.c2p(0, 0)))
    assert len(mid["arrows"]) == len(m.SAMPLE_POINTS)

    lengths = []
    for sample, (start, end) in zip(m.SAMPLE_POINTS, mid["arrows"]):
        assert np.allclose(start, axes.c2p(*sample), atol=1e-9)
        model_end = axes.p2c(end)
        assert np.allclose(
            model_end - sample,
            m.FIELD_ARROW_SCALE * m.field(t_mid, sample),
            atol=1e-6,
        )
        lengths.append(float(np.linalg.norm(end - start)))

    # 真实长度 = 公共比例 × ‖f‖ × 坐标比例，而不是固定长度的方向指示。
    true_length = m.FIELD_ARROW_SCALE * float(np.linalg.norm(m.field(t_mid, m.SAMPLE_POINTS[0])))
    assert lengths[0] == pytest.approx(true_length * scale, rel=1e-6)


def test_field_arrows_are_classified_as_moving_by_cairo():
    """回归：updater 必须让场箭进入 moving 集合，否则箭头会被烤进静帧、整片冻结。

    走生产 `Scene.get_moving_and_static_mobjects`（Cairo 静帧缓存的真实入口），
    而不是只看几何：几何即使被更新，若图层被判为 static，成片里仍是开场那一帧。
    """
    snapshot = _drive_construct()
    moving_arrows = [mob for mob in snapshot["moving"] if isinstance(mob, Arrow)]
    static_arrows = [mob for mob in snapshot["static"] if isinstance(mob, Arrow)]
    assert len(moving_arrows) == len(m.SAMPLE_POINTS)
    assert static_arrows == []


def test_field_arrows_move_at_quarter_and_three_quarter_phases():
    """四分之一/四分之三相位：真实场与开场不同，冻结的箭头会被抓出来。

    故意不取 t = π（半程）：那里 ω(π) = ω(0) = 1，场与开场**完全相同**，
    冻结箭头与运动箭头在该时刻的几何一致，无法区分。
    """
    snapshot = _drive_construct(alphas=(0.25, 0.75))
    quarter = snapshot["alpha_0.25"]
    three_quarter = snapshot["alpha_0.75"]
    assert quarter["t"] == pytest.approx(np.pi / 2, rel=0, abs=1e-9)
    assert three_quarter["t"] == pytest.approx(3 * np.pi / 2, rel=0, abs=1e-9)

    axes = quarter["axes"]
    initial_arrows = [(a.get_start(), a.get_end()) for a in m.EquilibriumConstant._build_field_arrows(axes)]
    for index, sample in enumerate(m.SAMPLE_POINTS):
        start_q, end_q = quarter["arrows"][index]
        start_t, end_t = three_quarter["arrows"][index]
        _, end_0 = initial_arrows[index]

        for t, end in ((quarter["t"], end_q), (three_quarter["t"], end_t)):
            assert np.allclose(start_q, axes.c2p(*sample), atol=1e-9)
            assert np.allclose(
                axes.p2c(end) - sample,
                m.FIELD_ARROW_SCALE * m.field(t, sample),
                atol=1e-6,
            )

        # 箭头真的动了：与开场那一帧的箭尖不同，且两个相位之间也不同。
        assert np.linalg.norm(end_q - end_0) > 0.2
        assert np.linalg.norm(end_t - end_0) > 0.2
        assert np.linalg.norm(end_q - end_t) > 0.2


def test_arrow_length_follows_omega_instead_of_being_normalized():
    axes = m.EquilibriumConstant._build_axes()
    arrows = m.EquilibriumConstant._build_field_arrows(axes)
    clock = ValueTracker(0.0)

    sampled: dict[float, float] = {}
    for t in (np.pi / 2, 3 * np.pi / 2):
        clock.set_value(t)
        m.EquilibriumConstant._sync_field(clock, axes, arrows)
        length = float(np.linalg.norm(arrows[0].get_end() - arrows[0].get_start()))
        sampled[t] = length

    omega_high = m.omega_at(np.pi / 2)
    omega_low = m.omega_at(3 * np.pi / 2)
    expected_ratio = np.hypot(m.DECAY_A, omega_high) / np.hypot(m.DECAY_A, omega_low)
    assert expected_ratio == pytest.approx(1.7517, rel=1e-3)
    assert sampled[np.pi / 2] / sampled[3 * np.pi / 2] == pytest.approx(
        expected_ratio, rel=1e-9
    )
    assert abs(sampled[np.pi / 2] - sampled[3 * np.pi / 2]) > 0.2  # 明显可见的长度差


def test_samples_and_equilibrium_stay_fixed_and_the_equilibrium_has_no_arrow():
    axes = m.EquilibriumConstant._build_axes()
    arrows = m.EquilibriumConstant._build_field_arrows(axes)
    crosses = m.EquilibriumConstant._build_sample_crosses(axes)
    equilibrium = m.EquilibriumConstant._build_equilibrium(axes)
    clock = ValueTracker(0.0)

    assert np.allclose(equilibrium.get_center(), axes.c2p(*m.EQUILIBRIUM), atol=1e-12)

    for t in (0.0, np.pi / 2, 2 * np.pi):
        clock.set_value(t)
        m.EquilibriumConstant._sync_field(clock, axes, arrows)
        for sample, cross, arrow in zip(m.SAMPLE_POINTS, crosses, arrows):
            expected = axes.c2p(*sample)
            for line in cross:
                assert np.allclose(line.get_center(), expected, atol=1e-12)
            assert np.allclose(arrow.get_start(), expected, atol=1e-9)
            # x* 处没有箭头：没有任何一支箭从平衡点出发
            assert np.linalg.norm(arrow.get_start() - axes.c2p(*m.EQUILIBRIUM)) > 0.5


# ---------------------------------------------------------------- 时钟 / 收束

def test_single_clock_is_linear_onto_one_period():
    assert m.t_of_s(m.MOTION_START_S) == pytest.approx(0.0)
    assert m.t_of_s(m.MOTION_END_S) == pytest.approx(2 * np.pi)
    assert m.t_of_s(2.7) == pytest.approx(np.pi / 2)
    assert m.t_of_s(5.7) == pytest.approx(3 * np.pi / 2)
    middle = 0.5 * (m.MOTION_START_S + m.MOTION_END_S)
    assert m.t_of_s(middle) == pytest.approx(np.pi)

    samples = np.linspace(m.MOTION_START_S, m.MOTION_END_S, 20)
    values = np.array([m.t_of_s(s) for s in samples])
    assert np.all(np.diff(values) > 0.0)
    assert np.allclose(np.diff(values), np.diff(values)[0], rtol=0, atol=1e-12)


def test_hold_freezes_the_clock_and_the_video_ends_on_the_hold():
    snapshot = _drive_construct()
    events = snapshot["events"]

    waits = [e[1] for e in events if e[0] == "wait"]
    plays = [e for e in events if e[0] == "play"]
    adds = [e for e in events if e[0] == "add"]
    assert waits == [m.STATIC_DURATION, m.HOLD_DURATION]
    assert len(plays) == 1
    assert plays[0][1] == m.MOTION_DURATION
    assert plays[0][2] is linear  # 线性推进，不用缓动改动力学快慢

    # 片子停在 hold 上：没有白帧硬复位——唯一的 add 是开场的构件的一次性 add，
    # 之后不再向场景里加入任何东西（不淡出、不清场、不盖白矩形）。
    assert len(adds) == 1
    added = adds[0][1]
    assert any(isinstance(mob, ValueTracker) for mob in added)
    assert any(isinstance(mob, Axes) for mob in added)
    assert events[-1] == ("wait", m.HOLD_DURATION)

    assert snapshot["final"]["t"] == pytest.approx(2 * np.pi, rel=0, abs=1e-9)
    assert m.TOTAL_DURATION == pytest.approx(
        m.STATIC_DURATION + m.MOTION_DURATION + m.HOLD_DURATION
    )
    assert m.TOTAL_DURATION * 30 == pytest.approx(264)
