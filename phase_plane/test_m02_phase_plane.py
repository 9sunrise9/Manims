"""M02 相平面方法示意 —— 契约测试。

行为级测试：不检查源码文本，只检查模型、几何、时钟与时间线的实际行为。
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize_scalar

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import importlib.util
_spec = importlib.util.spec_from_file_location(
    "m02_impl", REPO_ROOT / "phase_plane" / "m02_phase_plane.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

from manim import Scene, ValueTracker, config  # noqa: E402
from manim.utils.rate_functions import linear  # noqa: E402

ENERGIES = m.ENERGY_LEVELS


# ---------------------------------------------------------------- 夹具

@pytest.fixture(scope="module")
def orbits() -> dict[float, m.EnergyOrbit]:
    return {E: m.EnergyOrbit(E) for E in ENERGIES}


@dataclass
class _Call:
    kind: str
    duration: float
    rate_func: object = None
    animations: tuple = field(default_factory=tuple)


class _StubCamera:
    use_z_index = True


class _StubRenderer:
    def __init__(self) -> None:
        self.camera = _StubCamera()


def _make_scene() -> m.M02PhasePlane:
    scene = m.M02PhasePlane.__new__(m.M02PhasePlane)
    scene.mobjects = []
    scene.foreground_mobjects = []
    scene.renderer = _StubRenderer()
    scene.moving_mobjects = []
    scene.meshes = []
    return scene


# ---------------------------------------------------------------- 模型测试（原 7 项核心）

def test_energy_is_conserved_on_every_integrated_orbit(orbits):
    for E, orbit in orbits.items():
        states = orbit.sample(0.0, orbit.period, 2001)
        values = np.array([m.potential(u, v) for u, v in states])
        assert np.max(np.abs(values - E)) < 1e-9


def _distance_to_level_set(u0: float, v0: float, E: float) -> float:
    a = m.amplitude_for_energy(E)
    sign = 1.0 if v0 >= 0.0 else -1.0

    def branch(u: float) -> float:
        rad = 2.0 * (E - 0.5 * u * u - 0.25 * u**4)
        return sign * math.sqrt(max(rad, 0.0))

    def gap(u: float) -> float:
        return math.hypot(u - u0, branch(u) - v0)

    lo = max(-a, u0 - 1e-5)
    hi = min(a, u0 + 1e-5)
    if hi <= lo:
        return gap(u0)
    res = minimize_scalar(gap, bounds=(lo, hi), method="bounded", options={"xatol": 1e-14})
    return float(min(res.fun, gap(u0)))


def test_integrated_orbit_is_the_analytic_level_set_and_is_closed(orbits):
    for E, orbit in orbits.items():
        states = orbit.sample(0.0, orbit.period, 2001)
        dists = [_distance_to_level_set(u, v, E) for u, v in states]
        assert max(dists) < 1e-6
        assert float(np.linalg.norm(states[0] - states[-1])) < 1e-9


def test_orbits_are_not_circles_and_not_harmonic_oscillators(orbits):
    for E, orbit in orbits.items():
        states = orbit.sample(0.0, orbit.period, 2001)
        radii = np.linalg.norm(states, axis=1)
        assert (radii.max() - radii.min()) / radii.max() > 0.01
        u_max = float(np.abs(states[:, 0]).max())
        v_max = float(np.abs(states[:, 1]).max())
        assert abs(u_max - v_max) / max(u_max, v_max) > 0.01


def test_orbit_velocity_is_parallel_to_the_real_field(orbits):
    h = 1e-4
    for E, orbit in orbits.items():
        probe = np.linspace(h, orbit.period - h, 41)
        for t in probe:
            p = orbit.solution.sol(t)
            pm = orbit.solution.sol(t - h)
            pp = orbit.solution.sol(t + h)
            vel = (pp - pm) / (2 * h)
            f = np.array(m.duffing_field(p[0], p[1]))
            sp = float(np.linalg.norm(f))
            assert sp > 0
            cross = abs(vel[0] * f[1] - vel[1] * f[0])
            assert cross / (float(np.linalg.norm(vel)) * sp) < 1e-6


def test_orbits_run_clockwise_from_the_positive_u_axis(orbits):
    for E, orbit in orbits.items():
        fu, fv = m.duffing_field(orbit.amplitude, 0.0)
        assert fu == 0.0 and fv < 0.0
        u, v = orbit.state_at(0.05)
        assert v < 0.0


def _quadrature_period(E: float) -> float:
    a = math.sqrt(-1.0 + math.sqrt(1.0 + 4.0 * E))
    val, _ = quad(lambda u: 1.0 / math.sqrt(2.0 * (E - 0.5 * u * u - 0.25 * u**4)), 0.0, a, limit=400)
    return 4.0 * val


def test_periods_are_pairwise_distinct_and_match_the_quadrature(orbits):
    ps = [orbit.period for orbit in orbits.values()]
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            assert abs(ps[i] - ps[j]) / max(ps[i], ps[j]) > 0.05
    for E, orbit in orbits.items():
        bench = _quadrature_period(E)
        assert abs(orbit.period - bench) / bench < 1e-6


def test_model_has_no_damping(orbits):
    for E, orbit in orbits.items():
        states = orbit.sample(0.0, orbit.period, 501)
        res = []
        dres = []
        for u, v in states:
            fu, fv = m.duffing_field(u, v)
            g = np.array([u + u**3, v])
            res.append(float(g @ np.array([fu, fv])))
            dres.append(float(g @ np.array([fu, fv - 0.1 * v])))
        assert max(abs(x) for x in res) < 1e-9
        assert max(abs(x) for x in dres) > 1e-3


# ---------------------------------------------------------------- 时钟 + 尾迹行为测试

def test_clock_is_linear_and_motion_segment_uses_linear_rate_func():
    assert m.tau_of_s(1.5) == pytest.approx(0.0)
    assert m.tau_of_s(13.5) == pytest.approx(10.0)
    samples = np.linspace(1.5, 13.5, 25)
    vals = np.array([m.tau_of_s(s) for s in samples])
    slopes = np.diff(vals) / np.diff(samples)
    assert np.allclose(slopes, 5.0 / 6.0, rtol=0.0, atol=1e-12)
    assert np.all(np.diff(vals) > 0.0)


# 聚焦尾迹行为测试（reviewer 明确要求）—— 真正调用生产 _place_tail
def test_tail_is_periodic_and_newest_point_equals_state_at(orbits):
    o = list(orbits.values())[0]
    scene = _make_scene()
    axes = m.M02PhasePlane._build_axes(scene)
    for tau in (o.period + 0.3, 2 * o.period + 1.7):
        tail = m.VGroup(*[
            m.Line(m.ORIGIN, m.ORIGIN, color=m.ORBIT_COLOR, stroke_width=m.TAIL_WIDTH[0])
            for _ in range(m.TAIL_SEGMENTS)
        ])
        for seg in tail:
            seg.set_stroke(opacity=0.0)

        scene._place_tail(tail, o, tau, axes, axes.c2p(*o.state_at(tau)))

        newest_end = tail[-1].get_end()[:2]
        expected = axes.c2p(*o.state_at(tau))[:2]
        assert np.allclose(newest_end, expected, atol=1e-6)

        for seg in tail:
            for p in (seg.get_start(), seg.get_end()):
                u, v = axes.p2c(p)[:2]
                assert abs(m.potential(u, v) - o.energy) < 1e-6


def test_tail_segments_have_age_gradient():
    # 年龄渐变行为：宽度与透明度随年龄严格递增（不复制生产常量）
    E = 0.5
    o = m.EnergyOrbit(E)
    scene = _make_scene()
    axes = m.M02PhasePlane._build_axes(scene)
    tail = m.VGroup(*[
        m.Line(m.ORIGIN, m.ORIGIN, color=m.ORBIT_COLOR, stroke_width=m.TAIL_WIDTH[0])
        for _ in range(m.TAIL_SEGMENTS)
    ])
    for seg in tail:
        seg.set_stroke(opacity=0.0)

    scene._place_tail(tail, o, 3.7, axes, axes.c2p(*o.state_at(3.7)))

    widths = [float(seg.get_stroke_width()) for seg in tail]
    opacs = [float(seg.get_stroke_opacity()) for seg in tail]
    # Strict increase
    for i in range(len(widths) - 1):
        assert widths[i] < widths[i + 1]
    for i in range(len(opacs) - 1):
        assert opacs[i] < opacs[i + 1]

# 行为级运动更新测试（真正走生产 construct + play 路径）
def test_phase_objects_update_via_production_sync(orbits):
    """使用真实的 construct + 被 monkeypatch 的 Scene.play 来驱动动画。
    在 MOTION_DURATION 那次 play 时捕获 mid-animation 状态。
    如果 construct 把 updater 挂回被动画的 tau，这个测试在动画中段将看不到正确运动。

    扩展（M02-HOLD-END）：观察最终 timeline：
    - 只有静 1.5s + hold 1.0s 两段 wait（总 14.5s = STATIC1.5 + MOTION12 + HOLD1），无白帧段
    - hold 结束后不清场（不调用 self.remove(*self.mobjects)），末帧仍是 τ=10 的完整构图
    - 无 tau.set_value(0) reset 到开场
    - 无 FadeOut / white rect / fade 动画
    全部走生产 construct 路径；非源码文本测试。
    """
    class _StubCamera:
        use_z_index = True

    class _StubRenderer:
        def __init__(self):
            self.camera = _StubCamera()

    scene = m.M02PhasePlane.__new__(m.M02PhasePlane)
    scene.mobjects = []
    scene.foreground_mobjects = []
    scene.renderer = _StubRenderer()
    scene.moving_mobjects = []
    scene.meshes = []
    # Bypass the read-only 'time' property by writing into __dict__
    scene.__dict__['time'] = 0.0
    scene.renderer.__dict__['time'] = 0.0

    for name in ("_build_axes", "_build_axis_labels", "_build_direction_field",
                 "_build_orbit_curve", "_build_tail", "_build_tangent_arrow",
                 "_build_phase_dot", "_build_equilibrium_dot"):
        setattr(scene, name, getattr(m.M02PhasePlane, name).__get__(scene, m.M02PhasePlane))

    orig_wait = m.Scene.wait
    orig_play = m.Scene.play
    orig_remove = m.Scene.remove

    wait_durations = []
    play_run_times = []
    remove_counts = []
    tracker_at_waits = []  # (dur, tracker_val_or_None)

    def _recording_wait(self, duration=1.0, **kwargs):
        wait_durations.append(duration)
        self.__dict__['time'] = self.__dict__.get('time', 0.0) + duration
        self.renderer.__dict__['time'] = self.renderer.__dict__.get('time', 0.0) + duration
        # capture any visible ValueTracker at moment of this wait
        tracker_val = None
        for mob in list(self.mobjects):
            if isinstance(mob, m.ValueTracker):
                tracker_val = mob.get_value()
                break
        tracker_at_waits.append((duration, tracker_val))

    m.Scene.wait = _recording_wait

    captured = {}

    def _capturing_play(self, *animations, run_time=None, rate_func=linear, **kwargs):
        play_run_times.append(run_time)
        self.__dict__['time'] = self.__dict__.get('time', 0.0) + (run_time or 0.0)
        self.renderer.__dict__['time'] = self.renderer.__dict__.get('time', 0.0) + (run_time or 0.0)
        if run_time == m.MOTION_DURATION:
            for anim in animations:
                a = anim.build() if hasattr(anim, "build") else anim
                a.begin()
                a.interpolate(0.5)
            self.update_mobjects(0)

            captured["tracker"] = None
            captured["dots"] = []
            for mob in list(self.mobjects):
                if isinstance(mob, m.ValueTracker):
                    captured["tracker"] = mob.get_value()
                    captured["tracker_obj"] = mob
                if isinstance(mob, m.Dot):
                    c = getattr(mob, "color", None)
                    if c is not None and str(c) == m.ORBIT_COLOR:
                        captured["dots"].append(mob.get_center()[:2])

            for anim in animations:
                a = anim.build() if hasattr(anim, "build") else anim
                a.begin()
                a.interpolate(1.0)
            self.update_mobjects(0)
            return

        for anim in animations:
            a = anim.build() if hasattr(anim, "build") else anim
            a.begin()
            a.interpolate(1.0)
        self.update_mobjects(0)

    m.Scene.play = _capturing_play

    def _recording_remove(self, *mobs):
        remove_counts.append(len(mobs))
        # simulate removal on the stub list (real Scene.remove would do more but this suffices
        # for end-state observation; allows production remove(*mobjects) to take effect)
        for mob in list(mobs):
            if mob in self.mobjects:
                self.mobjects.remove(mob)
            if hasattr(self, "foreground_mobjects") and mob in self.foreground_mobjects:
                self.foreground_mobjects.remove(mob)

    m.Scene.remove = _recording_remove

    try:
        scene.construct()
    finally:
        m.Scene.wait = orig_wait
        m.Scene.play = orig_play
        m.Scene.remove = orig_remove

    assert "tracker" in captured and captured["tracker"] is not None
    assert abs(captured["tracker"] - 5.0) < 0.1

    states_at_5 = [m.EnergyOrbit(E).state_at(5.0) for E in m.ENERGY_LEVELS]
    dots = captured.get("dots", [])
    assert len(dots) == 3, f"expected exactly 3 phase dots, got {len(dots)}"

    # Dots added in ENERGY_LEVELS order in construct; equilibrium dot has different color
    axes_for_map = scene._build_axes()
    for i, (E, (eu, ev)) in enumerate(zip(m.ENERGY_LEVELS, states_at_5)):
        expected = axes_for_map.c2p(eu, ev)[:2]
        got = dots[i]
        assert np.linalg.norm(np.array(got) - np.array(expected)) < 1e-3

    # --- focused timeline assertions (M02-HOLD-END contract) ---
    # 影片在 hold 段结束：末帧即 τ=10 的完整构图，不清场、不切白帧
    assert wait_durations == pytest.approx([m.STATIC_DURATION, m.HOLD_DURATION]), (
        f"expected exactly static+hold waits, got {wait_durations}"
    )
    # total video time from waits (motion via play)
    total_wait = sum(wait_durations)
    assert total_wait == pytest.approx(2.5)
    final_time = scene.__dict__.get("time", 0.0)
    assert final_time == pytest.approx(14.5)
    assert m.TOTAL_DURATION == pytest.approx(14.5)

    # no fade animation at all in final segment
    fade_plays = [rt for rt in play_run_times if rt is not None and 0 < rt < 1.0]
    assert len(fade_plays) == 0, f"no fade plays allowed, got run_times near end: {play_run_times[-3:]}"

    # 末帧仍是完整构图：没有 remove(*mobjects) 清场，场景物件都还在
    assert remove_counts == [], f"final segment must not clear the scene, got removes {remove_counts}"
    assert len(scene.mobjects) > 5, f"final frame must keep the full composition, got {len(scene.mobjects)} mobjects"

    # no reset exposure: hold keeps tau=10 with the composition still on screen
    hold_tracker = None
    for dur, val in tracker_at_waits:
        if abs(dur - m.HOLD_DURATION) < 0.01:
            hold_tracker = val
    assert hold_tracker == pytest.approx(10.0), "final hold must stay at tau=10"
    assert captured["tracker_obj"].get_value() == pytest.approx(10.0), "tau must remain 10 at the end; never reset to opening state"


# ---------------------------------------------------------------- 统一画面几何（2026-11-01）

def test_axes_share_one_isotropic_scale_with_complete_tips_and_visible_labels():
    scene = _make_scene()
    axes = m.M02PhasePlane._build_axes(scene)
    labels = m.M02PhasePlane._build_axis_labels(scene, axes)
    half_w = m.config.frame_width / 2.0
    half_h = m.config.frame_height / 2.0

    scale_u = float(np.linalg.norm(axes.c2p(1, 0) - axes.c2p(0, 0)))
    scale_v = float(np.linalg.norm(axes.c2p(0, 1) - axes.c2p(0, 0)))
    assert scale_u == pytest.approx(m.SCENE_UNITS_PER_MODEL_UNIT, abs=1e-9)
    assert scale_v == pytest.approx(scale_u, abs=1e-9)
    assert axes.c2p(0, 0)[:2] == pytest.approx(
        [0.0, -m.DIAGRAM_DOWN_SHIFT], abs=1e-9
    )

    # 原生箭尖完整，顶点落在唯一映射的轴端；轴端近画幅安全线但不出界
    for axis, model_end in (
        (axes.x_axis, axes.c2p(m.U_RANGE[1], 0)),
        (axes.y_axis, axes.c2p(0, m.V_RANGE[1])),
    ):
        assert getattr(axis, "tip", None) is not None
        assert np.allclose(axis.get_end()[:2], axis.tip.tip_point[:2], atol=1e-9)
        assert axis.get_end()[:2] == pytest.approx(model_end[:2], abs=1e-9)
    assert 0.0 < half_w - axes.x_axis.get_end()[0] < 1.0
    assert 0.0 < half_h - axes.y_axis.get_end()[1] < 1.0
    assert 0.0 < axes.y_axis.get_start()[1] + half_h < 1.0

    # 轴名字号不变、整块留在画幅内
    for label in labels:
        assert label.get_left()[0] > -half_w and label.get_right()[0] < half_w
        assert label.get_bottom()[1] > -half_h and label.get_top()[1] < half_h
    assert axes.get_z_index() > m.Z_GRID


def test_grid_spans_frame_edges_and_is_cut_around_text_boxes():
    scene = _make_scene()
    axes = m.M02PhasePlane._build_axes(scene)
    labels = m.M02PhasePlane._build_axis_labels(scene, axes)
    equations = m.M02PhasePlane._build_system_equations(scene)
    grid = m.M02PhasePlane._build_grid(scene, axes, labels, equations)
    half_w = m.config.frame_width / 2.0
    half_h = m.config.frame_height / 2.0

    assert len(grid) > 0 and all(isinstance(seg, m.Line) for seg in grid)
    points = [p for seg in grid for p in (seg.get_start(), seg.get_end())]
    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    assert min(xs) == pytest.approx(-half_w, abs=1e-9)
    assert max(xs) == pytest.approx(half_w, abs=1e-9)
    assert min(ys) == pytest.approx(-half_h, abs=1e-9)
    assert max(ys) == pytest.approx(half_h, abs=1e-9)

    # 与轴共用同一映射：每条线都落在 GRID_STEP 的整数倍模型坐标上
    for seg in grid:
        start, end = seg.get_start(), seg.get_end()
        if abs(start[0] - end[0]) < 1e-9:
            u = float(axes.p2c(np.array([start[0], 0.0, 0.0]))[0])
            assert abs(u - round(u / m.GRID_STEP) * m.GRID_STEP) < 1e-6
            assert abs(u) > 1e-9
        else:
            v = float(axes.p2c(np.array([0.0, start[1], 0.0]))[1])
            assert abs(v - round(v / m.GRID_STEP) * m.GRID_STEP) < 1e-6
            assert abs(v) > 1e-9

    # 文字 bbox 外扩净空内没有网格线段；网格是线，不是白色遮罩
    blockers = [
        (
            mob.get_left()[0] - m.TEXT_CLEARANCE,
            mob.get_bottom()[1] - m.TEXT_CLEARANCE,
            mob.get_right()[0] + m.TEXT_CLEARANCE,
            mob.get_top()[1] + m.TEXT_CLEARANCE,
        )
        for mob in (equations, *labels)
    ]
    for left, bottom, right, top in blockers:
        for seg in grid:
            start, end = seg.get_start(), seg.get_end()
            if abs(start[0] - end[0]) < 1e-9:
                if left < start[0] < right:
                    lo, hi = sorted((start[1], end[1]))
                    assert hi <= bottom + 1e-9 or lo >= top - 1e-9
            elif bottom < start[1] < top:
                lo, hi = sorted((start[0], end[0]))
                assert hi <= left + 1e-9 or lo >= right - 1e-9

    assert grid.get_z_index() < m.Z_FIELD < m.Z_AXES


def test_direction_field_keeps_locked_23_anchor_set_clear_of_equations():
    scene = _make_scene()
    axes = m.M02PhasePlane._build_axes(scene)
    equations = m.M02PhasePlane._build_system_equations(scene)
    field = m.M02PhasePlane._build_direction_field(scene, axes)

    # 方程仍在左上角 0.30 边距，内容与字号不变
    half_w = m.config.frame_width / 2.0
    half_h = m.config.frame_height / 2.0
    assert equations.get_left()[0] + half_w == pytest.approx(
        m.EQUATION_CORNER_BUFF, abs=1e-6
    )
    assert half_h - equations.get_top()[1] == pytest.approx(
        m.EQUATION_CORNER_BUFF, abs=1e-6
    )
    assert equations.get_right()[0] < 0.0 and equations.get_bottom()[1] > 0.0

    expected = {
        (u, v)
        for u in m.FIELD_U_GRID
        for v in m.FIELD_V_GRID
        if not (u == 0.0 and v == 0.0) and (u, v) not in m.FIELD_ANCHOR_OMISSIONS
    }
    assert len(expected) == 23
    kept = {
        tuple(round(float(x), 9) for x in axes.p2c(arrow.get_start())[:2])
        for arrow in field
    }
    assert len(kept) == len(field) == 23
    assert kept == {tuple(round(float(x), 9) for x in anchor) for anchor in expected}

    # 保留的箭头不进入方程文字净空，也不靠不透明底板遮挡
    left = equations.get_left()[0] - m.TEXT_CLEARANCE
    right = equations.get_right()[0] + m.TEXT_CLEARANCE
    bottom = equations.get_bottom()[1] - m.TEXT_CLEARANCE
    top = equations.get_top()[1] + m.TEXT_CLEARANCE
    for arrow in field:
        assert not (
            arrow.get_left()[0] <= right
            and arrow.get_right()[0] >= left
            and arrow.get_bottom()[1] <= top
            and arrow.get_top()[1] >= bottom
        )

    # 保留的箭头仍是真实 f 方向、固定长度
    for arrow in field:
        start = arrow.get_start()
        direction = (arrow.get_end() - start)[:2]
        length = float(np.linalg.norm(direction))
        assert length == pytest.approx(m.FIELD_ARROW_LENGTH, abs=1e-9)
        u, v = axes.p2c(start)[:2]
        f = np.array(m.duffing_field(float(u), float(v)))
        f /= np.linalg.norm(f)
        assert abs(direction[0] * f[1] - direction[1] * f[0]) / length < 1e-6


def test_motion_and_tangent_envelope_stays_inside_frame(orbits):
    scene = _make_scene()
    axes = m.M02PhasePlane._build_axes(scene)
    half_w = m.config.frame_width / 2.0
    half_h = m.config.frame_height / 2.0

    def inside(point) -> bool:
        return -half_w < point[0] < half_w and -half_h < point[1] < half_h

    for orbit in orbits.values():
        for tau in np.linspace(0.0, 10.0, 101):
            u, v = orbit.state_at(float(tau))
            point = axes.c2p(u, v)
            assert inside(point)
            f_u, f_v = m.duffing_field(u, v)
            norm = math.hypot(f_u, f_v)
            tip = point + m.TANGENT_ARROW_LENGTH * np.array(
                [f_u / norm, f_v / norm, 0.0]
            )
            assert inside(tip)

    field = m.M02PhasePlane._build_direction_field(scene, axes)
    for arrow in field:
        assert inside(arrow.get_start()) and inside(arrow.get_end())
