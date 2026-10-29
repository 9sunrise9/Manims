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
    "m02_impl", REPO_ROOT / "m02_phase_plane" / "m02_phase_plane.py"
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
    axes = m.Axes(
        x_range=[-2.8, 2.8, 1], y_range=[-2.0, 2.0, 1],
        x_length=9.8, y_length=7.0, tips=False
    )
    for tau in (o.period + 0.3, 2 * o.period + 1.7):
        tail = m.VGroup(*[
            m.Line(m.ORIGIN, m.ORIGIN, color=m.ORBIT_COLOR, stroke_width=m.TAIL_WIDTH[0])
            for _ in range(m.TAIL_SEGMENTS)
        ])
        for seg in tail:
            seg.set_stroke(opacity=0.0)

        scene = _make_scene()
        scene._place_tail(tail, o, tau, axes, axes.c2p(*o.state_at(tau)))

        newest_end = tail[-1].get_end()[:2]
        expected = axes.c2p(*o.state_at(tau))[:2]
        assert np.allclose(newest_end, expected, atol=1e-6)

        for seg in tail:
            for p in (seg.get_start(), seg.get_end()):
                u, v = axes.p2c(p)[:2]
                assert abs(m.potential(u, v) - o.energy) < 1e-6


def test_tail_segments_have_age_gradient():
    # 完全自包含
    E = 0.5
    o = m.EnergyOrbit(E)
    axes = m.Axes(
        x_range=[-2.8, 2.8, 1], y_range=[-2.0, 2.0, 1],
        x_length=9.8, y_length=7.0, tips=False
    )
    tail = m.VGroup(*[
        m.Line(m.ORIGIN, m.ORIGIN, color=m.ORBIT_COLOR, stroke_width=m.TAIL_WIDTH[0])
        for _ in range(m.TAIL_SEGMENTS)
    ])
    for seg in tail:
        seg.set_stroke(opacity=0.0)

    scene = _make_scene()
    scene._place_tail(tail, o, 3.7, axes, axes.c2p(*o.state_at(3.7)))

    widths = [float(seg.get_stroke_width()) for seg in tail]
    opacs = [float(seg.get_stroke_opacity()) for seg in tail]
    # Strict increase
    for i in range(len(widths) - 1):
        assert widths[i] < widths[i + 1]
    for i in range(len(opacs) - 1):
        assert opacs[i] < opacs[i + 1]

    # Last segment matches intended head constants
    tol = 1e-6
    assert abs(widths[-1] - m.TAIL_WIDTH[1]) < tol
    assert abs(opacs[-1] - m.TAIL_OPACITY[1]) < tol

    # First segment gets production's oldest age (1/N)
    n = m.TAIL_SEGMENTS
    expected_first_w = m.TAIL_WIDTH[0] + (m.TAIL_WIDTH[1] - m.TAIL_WIDTH[0]) * (1.0 / n)
    expected_first_o = m.TAIL_OPACITY[0] + (m.TAIL_OPACITY[1] - m.TAIL_OPACITY[0]) * (1.0 / n)
    assert abs(widths[0] - expected_first_w) < tol
    assert abs(opacs[0] - expected_first_o) < tol
# 行为级运动更新测试（真正走生产 construct + play 路径）
def test_phase_objects_update_via_production_sync(orbits):
    """使用真实的 construct + 被 monkeypatch 的 Scene.play 来驱动动画。
    在 MOTION_DURATION 那次 play 时捕获 mid-animation 状态。
    如果 construct 把 updater 挂回被动画的 tau，这个测试在动画中段将看不到正确运动。

    扩展（M02-WHITE-SEAM）：观察最终白段 timeline：
    - white hold 恰好 0.5s（总 15s = STATIC1.5 + MOTION12 + HOLD1 + WHITE0.5）
    - hold 后 self.remove(*self.mobjects) 清空场景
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
        # capture any visible ValueTracker at moment of this wait (None if removed for white)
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

    # --- focused white-seam timeline assertions (M02-WHITE-SEAM contract) ---
    # pure-white hard end: hold ends, remove all, wait exactly 0.5s, NO rect/fade/reset
    assert len(wait_durations) >= 3, f"expected >=3 waits (static+hold+white), got {wait_durations}"
    assert wait_durations[-1] == pytest.approx(0.5), f"final white hold must be 0.5s, got {wait_durations[-1]}"
    # total video time from waits (motion via play)
    total_wait = sum(wait_durations)
    assert total_wait == pytest.approx(3.0)
    final_time = scene.__dict__.get("time", 0.0)
    assert final_time == pytest.approx(15.0)
    assert m.TOTAL_DURATION == pytest.approx(15.0)

    # no fade animation at all in final segment
    fade_plays = [rt for rt in play_run_times if rt is not None and 0 < rt < 1.0]
    assert len(fade_plays) == 0, f"no fade plays allowed (no WHITE_FADE), got run_times near end: {play_run_times[-3:]}"

    # remove(*mobjects) executed and cleared the scene
    assert len(remove_counts) >= 1, "remove must be called for white seam"
    assert remove_counts[-1] > 5, f"remove should clear many mobjects (orbits+dots+etc), got {remove_counts[-1]}"
    assert len(scene.mobjects) == 0, f"after remove(*self.mobjects) scene must have no mobjects for pure white, got {len(scene.mobjects)}"

    # no reset exposure: hold keeps tau~10; during final white wait (post-remove) no tracker visible
    hold_tracker = None
    white_tracker = None
    for dur, val in tracker_at_waits:
        if abs(dur - 1.0) < 0.01:
            hold_tracker = val
        if abs(dur - 0.5) < 0.01:
            white_tracker = val
    assert hold_tracker == pytest.approx(10.0), "last visible before white cut must stay at tau=10"
    assert white_tracker is None, "during white hold after remove(*), no mobjects/tracker (pure white, never resets or reveals initial)"
    assert captured["tracker_obj"].get_value() == pytest.approx(10.0), "tau must remain 10 after the final hold; never reset to opening state"
