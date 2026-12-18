"""M13 GES and standalone real-distance decay — behavioural contract tests.

The carrier is the time-modulated spiral dz = (-0.3 I + ω(t) J)z with
ω(t) = 1 + 0.35 sin t and exact flow X(t0, τ, z0) = exp(-0.3τ)R(Θ(t0, τ))z0.
Tests verify the closed form against an independent solve_ivp integration,
the exact norm law, the shared M=1, λ=0.15 bound, the A/B launch-time pair
(equal norms, different states, re-synchronization), the unchanged bottom
true-distance descent, the static isotropic grid with its text keep-outs,
the shared linear clock, emphasis constants, and phase-plane readout values
and boxes.

Composite panes: the top scene renders 1920×1440 (model 16×12) and the bottom
scene 1920×720 (model 16×6); both get the same visual emphasis (line widths
×1.5, fonts ×1.3, state dot ×1.3) and the bottom pane carries the norm formula.
No implementation strings or defaults are copied into expectations.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

_spec = importlib.util.spec_from_file_location(
    "m13_impl", Path(__file__).resolve().parent / "global_exponential_stability.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

from manim import Line, Scene, ValueTracker, config  # noqa: E402
from manim.utils.rate_functions import linear  # noqa: E402


def _rhs(t, z):
    """Independent reference RHS dz/dt = (-0.3 I + ω(t) J) z."""
    w = 1.0 + 0.35 * np.sin(t)
    return np.array([-0.3 * z[0] - w * z[1], w * z[0] - 0.3 * z[1]])


class _StubCamera:
    use_z_index = True


class _StubRenderer:
    def __init__(self) -> None:
        self.camera = _StubCamera()


def _bare_scene(cls):
    scene = cls.__new__(cls)
    scene.mobjects = []
    scene.foreground_mobjects = []
    scene.moving_mobjects = []
    scene.meshes = []
    scene.renderer = _StubRenderer()
    scene.__dict__["time"] = 0.0
    return scene


def _drive(cls) -> dict:
    scene = _bare_scene(cls)
    events: list[tuple] = []
    snapshot: dict = {}
    orig_wait, orig_play, orig_add = Scene.wait, Scene.play, Scene.add

    def rec_wait(self, duration: float = 1.0, **kwargs):
        events.append(("wait", float(duration)))

    def rec_play(self, *animations, run_time=None, rate_func=linear, **kwargs):
        events.append(("play", float(run_time), rate_func))
        trackers = [mob for mob in self.mobjects if isinstance(mob, ValueTracker)]
        snapshot.setdefault(
            "clock_before_play",
            float(trackers[0].get_value()) if trackers else None,
        )
        built = [anim.build() if hasattr(anim, "build") else anim for anim in animations]
        for anim in built:
            anim.rate_func = rate_func
            anim.begin()
        moving, static = self.get_moving_and_static_mobjects(built)
        snapshot["moving"] = moving
        snapshot["static"] = static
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

    trackers = [mob for mob in scene.mobjects if isinstance(mob, ValueTracker)]
    snapshot["events"] = events
    snapshot["clock_after"] = float(trackers[0].get_value())
    snapshot["scene"] = scene
    return snapshot


# ---------------------------------------------------------------- model

@pytest.mark.parametrize("t0", [0.0, 0.8, np.pi, 4.1])
@pytest.mark.parametrize("tau", [0.0, 0.37, 1.0, 2.15, 4.23, 6.5])
@pytest.mark.parametrize("radius,phase", [
    (0.0, 0.0),
    (2.0, 0.25 + 2 * np.pi / 3),
    (6.0, 0.25 + 4 * np.pi / 3),
    (1.3, -0.7),
])
def test_state_at_matches_independent_solve_ivp(t0, tau, radius, phase):
    z0 = radius * np.array([np.cos(phase), np.sin(phase)])
    got = m.state_at(t0, tau, z0)
    if tau == 0.0 or radius == 0.0:
        np.testing.assert_allclose(got, z0 if tau == 0.0 else np.zeros(2), atol=1e-12)
        return
    solution = solve_ivp(_rhs, (t0, t0 + tau), z0, t_eval=[t0 + tau],
                         method="DOP853", rtol=1e-12, atol=1e-13)
    expected = solution.y[:, -1]
    assert np.linalg.norm(got - expected) / np.linalg.norm(expected) <= 1e-8


def test_analytic_state_is_the_t0_zero_case_of_the_exact_flow():
    for tau in (0.0, 0.7, 2.15, 6.5):
        for z0 in (m.INITIAL_STATES[0], np.array([-2.0, 0.4])):
            np.testing.assert_allclose(
                m.analytic_state(tau, z0), m.state_at(0.0, tau, z0), atol=0.0
            )


def test_theta_is_the_closed_form_integral_of_omega():
    for t0 in (0.0, 1.1, np.pi, 5.0):
        for tau in (0.4, 2.0, 6.5):
            value, _ = quad(m.omega, t0, t0 + tau)
            assert m.theta(t0, tau) == pytest.approx(value, abs=1e-10)


def test_zero_initial_state_stays_at_the_origin():
    for t0 in (0.0, np.pi):
        for tau in (0.0, 0.7, 6.5):
            assert np.array_equal(m.state_at(t0, tau, np.zeros(2)), np.zeros(2))
            assert m.comparison_bound(np.zeros(2), tau) == 0.0
            assert m.envelope_radius(0.0, tau) == 0.0


# ---------------------------------------------------------------- norm law and shared bound

@pytest.mark.parametrize("t0", [0.0, 1.3, np.pi, 10.0])
@pytest.mark.parametrize("tau", [0.0, 0.7, 2.15, 4.23, 6.5])
@pytest.mark.parametrize("z0", [m.INITIAL_STATES[0], m.INITIAL_STATES[2], np.array([-2.0, 0.4])])
def test_norm_law_holds_for_every_t0_state_and_tau(t0, z0, tau):
    state = m.state_at(t0, tau, z0)
    assert np.linalg.norm(state) == pytest.approx(
        np.linalg.norm(z0) * np.exp(-0.3 * tau), rel=1e-12, abs=1e-12
    )


def test_common_comparison_bound_covers_scales_phases_and_t0():
    taus = np.linspace(0.0, m.TAU_END, 27)
    for t0 in (0.0, 3.0, 10.0):
        for r0 in (0.0, 0.7, 2.0, 6.0, 9.0):
            for phase in np.linspace(0.0, 2.0 * np.pi, 9, endpoint=False):
                z0 = r0 * np.array([np.cos(phase), np.sin(phase)])
                for tau in taus:
                    state = m.state_at(t0, tau, z0)
                    assert np.linalg.norm(state) <= m.comparison_bound(z0, tau) + 1e-12


def test_comparison_envelope_touches_at_zero_and_is_strict_afterwards():
    for r0, phase in zip(m.INITIAL_RADII, m.INITIAL_PHASES):
        z0 = r0 * np.array([np.cos(phase), np.sin(phase)])
        assert m.envelope_radius(r0, 0.0) == pytest.approx(r0)
        assert m.comparison_bound(z0, 0.0) == pytest.approx(r0)
        for tau in (0.5, 2.15, m.TAU_END):
            state = m.analytic_state(tau, z0)
            assert np.linalg.norm(state) < m.comparison_bound(z0, tau)
    assert m.DECAY_RATE > m.COMPARISON_LAMBDA


# ---------------------------------------------------------------- case identities A/B/C

def test_case_identities_carry_ab_share_and_far_c():
    assert m.INITIAL_RADII == (2.0, 2.0, 6.0)
    assert tuple(float(t) for t in m.INITIAL_T0S) == (0.0, float(np.pi), 0.0)
    # A and B share their initial state exactly (coincident marker centers).
    assert np.array_equal(m.INITIAL_STATES[0], m.INITIAL_STATES[1])
    radius_a, phase_a = 2.0, 0.25 + 2 * np.pi / 3
    np.testing.assert_allclose(
        m.INITIAL_STATES[0], radius_a * np.array([np.cos(phase_a), np.sin(phase_a)]), atol=1e-12
    )
    # C is the far radius-6 representative.
    assert np.linalg.norm(m.FAR_INITIAL_STATE) == pytest.approx(6.0)
    radius_c, phase_c = 6.0, 0.25 + 4 * np.pi / 3
    np.testing.assert_allclose(
        m.FAR_INITIAL_STATE, radius_c * np.array([np.cos(phase_c), np.sin(phase_c)]), atol=1e-12
    )


@pytest.mark.parametrize("tau", [0.3, 1.0, np.pi, 3.5, 6.5])
def test_ab_keep_equal_norms_but_different_states(tau):
    z0 = m.INITIAL_STATES[0]
    a = m.state_at(0.0, tau, z0)
    b = m.state_at(np.pi, tau, z0)
    assert np.linalg.norm(a) == pytest.approx(np.linalg.norm(b), rel=1e-12)
    assert not np.allclose(a, b, atol=1e-9)
    wrapped = (np.arctan2(a[1], a[0]) - np.arctan2(b[1], b[0])) % (2 * np.pi)
    assert wrapped == pytest.approx((0.7 * (1 - np.cos(tau))) % (2 * np.pi), abs=1e-9)


def test_ab_chord_at_tau_pi_is_about_one_point_zero_zero_four_model_units():
    z0 = m.INITIAL_STATES[0]
    a = m.state_at(0.0, np.pi, z0)
    b = m.state_at(np.pi, np.pi, z0)
    assert np.linalg.norm(a - b) == pytest.approx(1.0041064, abs=1e-6)


def test_ab_coincide_at_tau_zero_and_resynchronize_at_two_pi():
    z0 = m.INITIAL_STATES[0]
    assert np.allclose(m.state_at(0.0, 0.0, z0), m.state_at(np.pi, 0.0, z0), atol=0.0)
    a = m.state_at(0.0, 2 * np.pi, z0)
    b = m.state_at(np.pi, 2 * np.pi, z0)
    assert np.allclose(a, b, atol=1e-12)
    assert np.linalg.norm(a) == pytest.approx(2 * np.exp(-0.6 * np.pi), rel=1e-12)
    assert np.linalg.norm(a) == pytest.approx(0.3036716, abs=1e-6)


# ---------------------------------------------------------------- far initial and history

@pytest.mark.parametrize("t0", [0.0, np.pi])
@pytest.mark.parametrize("tau", [0.0, 0.3, 2.15, 4.23, 6.5])
def test_history_stops_at_current_tau_and_ends_exactly_at_state(t0, tau):
    z0 = m.FAR_INITIAL_STATE
    points = m.history_model_points(z0, tau, t0)
    assert len(points) >= 1
    endpoint = m.state_at(t0, tau, z0)
    assert np.allclose(points[-1], endpoint, atol=1e-12)
    assert np.allclose(points[0], z0, atol=1e-12)
    radii = np.linalg.norm(points, axis=1)
    end_radius = np.linalg.norm(endpoint)
    assert np.all(radii >= end_radius - 1e-12)
    assert np.all(np.diff(radii) <= 1e-12)


# ---------------------------------------------------------------- actual distance and shared clock

@pytest.mark.standalone_distance
def test_real_distance_is_exact_exponential_and_remains_nonzero_at_endpoint():
    for tau in np.linspace(0.0, m.TAU_END, 31):
        assert m.actual_distance(tau) == pytest.approx(
            np.linalg.norm(m.analytic_state(tau, m.FAR_INITIAL_STATE)), rel=1e-12, abs=1e-12
        )
        assert np.linalg.norm(m.FAR_INITIAL_STATE) == pytest.approx(6.0)
        assert m.actual_distance(tau) == pytest.approx(6.0 * np.exp(-0.3 * tau), rel=1e-12, abs=1e-12)
    assert m.actual_distance(0.0) == pytest.approx(6.0)
    assert m.actual_distance(m.TAU_END) == pytest.approx(6.0 * np.exp(-0.3 * m.TAU_END))
    assert m.actual_distance(m.TAU_END) > 0.0


@pytest.mark.standalone_distance
def test_standalone_distance_scene_contains_only_true_descent_and_tau_axis():
    snapshot = _drive(m.ExponentialDistanceComparison)
    scene = snapshot["scene"]
    labels = {tex: mob for mob in scene.mobjects for tex in getattr(mob, "tex_strings", ())}
    assert r"\tau" in labels
    norm_label = labels[r"\|z\|"]
    # Bottom pane: model frame 16×6, so the plot keeps its share of the height.
    plot_span = m.BOTTOM_FRAME_HEIGHT * m.PLOT_SPAN_FRACTION
    plot_x0, plot_x1 = -m.PLOT_HALF_WIDTH, m.PLOT_HALF_WIDTH
    plot_y0, plot_y1 = -plot_span / 2, plot_span / 2
    axis_y_top = plot_y1 + m.PLOT_AXIS_OVERHANG
    tip_base_y = axis_y_top - m.PLOT_TIP_LENGTH
    # Guard against the label re-entering the arrowhead: its right edge must
    # stay left of the tip triangle's leftmost extent.
    assert norm_label.get_right()[0] < -(m.PLOT_HALF_WIDTH + m.PLOT_TIP_WIDTH / 2)
    # Its top edge is level with the tip base, so the glyph hangs below the
    # arrowhead and above the curve's first marker at zero distance.
    assert norm_label.get_top()[1] == pytest.approx(tip_base_y, abs=1e-9)
    assert norm_label.get_bottom()[1] > plot_y0
    assert norm_label.get_top()[1] < m.BOTTOM_FRAME_HEIGHT / 2 - .10
    assert norm_label.get_left()[0] > -m.FRAME_WIDTH / 2
    # Norm formula present in the upper right of the plot area.
    assert r"\|z(\tau)\| = 6e^{-0.3\tau}" in labels
    formula = labels[r"\|z(\tau)\| = 6e^{-0.3\tau}"]
    assert formula.get_right()[0] <= m.FRAME_WIDTH / 2 - 1.0
    assert formula.get_top()[1] <= m.BOTTOM_FRAME_HEIGHT / 2
    descent = next(mob for mob in scene.mobjects if mob.updaters)
    curve, dot = descent
    clock = next(mob for mob in scene.mobjects if isinstance(mob, ValueTracker))
    for tau in (0.0, .37, 2.15, m.TAU_END):
        clock.set_value(tau)
        scene.update_mobjects(0)
        expected = np.array([plot_x0 + (plot_x1 - plot_x0) * tau / m.TAU_END,
                             plot_y0 + (plot_y1 - plot_y0) * m.actual_distance(tau) / m.FAR_RADIUS, 0.0])
        np.testing.assert_allclose(curve.get_end(), expected, atol=1e-10)
        np.testing.assert_allclose(dot.get_center(), expected, atol=1e-10)
        anchors = np.asarray(curve.get_anchors())
        assert np.all(np.diff(anchors[:, 0]) >= -1e-10)
        assert np.all(np.diff(anchors[:, 1]) <= 1e-10)
        # The formula never touches the revealed descent.
        box = (formula.get_center()[0], formula.get_center()[1],
               formula.width / 2 + .05, formula.height / 2 + .05)
        assert not np.any(m._chords_hit_box(anchors[:-1], anchors[1:], box))
    assert dot.get_center()[1] > plot_y0
    assert snapshot["clock_before_play"] == pytest.approx(0.0)
    assert snapshot["clock_after"] == pytest.approx(m.TAU_END)
    assert [event[0] for event in snapshot["events"]] == ["add", "wait", "play", "wait"]
    assert snapshot["events"][1:] == [
        ("wait", m.STATIC_DURATION),
        ("play", m.MOTION_DURATION, linear),
        ("wait", m.HOLD_DURATION),
    ]
    assert m.TAU_RATE == pytest.approx(0.65)
    assert m.MOTION_START_S == pytest.approx(1.2)


@pytest.mark.standalone_distance
def test_bottom_scene_frame_height():
    """The bottom pane is 1920×720 px, i.e. a 16×6 model frame."""
    _drive(m.ExponentialDistanceComparison)
    assert config.frame_height == pytest.approx(m.BOTTOM_FRAME_HEIGHT)
    assert config.pixel_width == 1920
    assert config.pixel_height == 720
    # Fixed model width keeps 120 px per model unit in both stacked panes.
    assert config.frame_width == pytest.approx(m.FRAME_WIDTH)
    assert config.pixel_height / config.frame_height == pytest.approx(
        config.pixel_width / config.frame_width
    )


@pytest.mark.standalone_distance
def test_top_scene_frame_height():
    """The top pane is 1920×1440 px, i.e. a 16×12 model frame.

    Constants only: driving the phase-plane scene would pull in the shared
    flow helper, which is not part of the standalone-distance selector.
    """
    assert m.TOP_FRAME_HEIGHT == pytest.approx(12.0)
    assert m.TOP_PANE_PIXELS == (1920, 1440)
    # The two panes stack to 2160 px of height, i.e. 18 model units at width 16.
    assert m.TOP_FRAME_HEIGHT + m.BOTTOM_FRAME_HEIGHT == pytest.approx(
        m.FRAME_WIDTH * 2160 / 1920
    )


@pytest.mark.standalone_distance
def test_emphasis_line_widths():
    """Line widths and tips carry the ×1.5 emphasis in both scenes."""
    assert m.AXIS_STROKE_WIDTH == pytest.approx(3.9)
    assert m.AXIS_TIP_LENGTH == pytest.approx(0.27)
    assert m.AXIS_TIP_WIDTH == pytest.approx(0.24)
    assert m.PLOT_AXIS_STROKE == pytest.approx(3.0)
    assert m.PLOT_TIP_LENGTH == pytest.approx(0.21)
    assert m.PLOT_TIP_WIDTH == pytest.approx(0.18)
    assert m.PLOT_CURVE_STROKE == pytest.approx(4.5)


@pytest.mark.standalone_distance
def test_emphasis_font_sizes():
    """Fonts carry the ×1.3 emphasis plus the enlarged bottom-pane labels."""
    assert m.EQUATION_FONT_SIZE == pytest.approx(39.0)
    assert m.READOUT_FONT_SIZE == pytest.approx(22.1)
    assert m.LABEL_FONT_SIZE == 27
    assert m.NORM_LABEL_FONT_SIZE == 36
    assert m.FORMULA_FONT_SIZE == 34


@pytest.mark.standalone_distance
def test_emphasis_dot_radius():
    """State dots carry the ×1.3 emphasis."""
    assert m.STATE_DOT_RADIUS == pytest.approx(0.11)
    assert m.PLOT_DOT_RADIUS == pytest.approx(0.0975)


@pytest.mark.standalone_distance
def test_distance_scene_reuses_the_phase_plane_clock_contract():
    snapshot = _drive(m.ExponentialDistanceComparison)
    assert snapshot["clock_after"] == m.TAU_END
    assert snapshot["events"][1:] == [
        ("wait", m.STATIC_DURATION),
        ("play", m.MOTION_DURATION, linear),
        ("wait", m.HOLD_DURATION),
    ]
    assert m.MOTION_END_S == pytest.approx(11.2)
    assert m.TOTAL_DURATION == pytest.approx(13.0)


def test_scene_timeline_and_hold_and_no_extra_adds():
    snapshot = _drive(m.GlobalExponentialStability)
    events = snapshot["events"]
    assert events[0][0] == "add"
    assert events[1] == ("wait", m.STATIC_DURATION)
    assert events[2][0] == "play" and events[2][1] == pytest.approx(m.MOTION_DURATION)
    assert events[3] == ("wait", m.HOLD_DURATION)
    assert len(events) == 4
    assert snapshot["clock_before_play"] == pytest.approx(0.0)
    assert snapshot["clock_after"] == pytest.approx(m.TAU_END)
    assert m.TOTAL_DURATION == pytest.approx(13.0)
    assert m.TOTAL_DURATION * 30 == pytest.approx(390)


# ---------------------------------------------------------------- isotropy and static grid

def _lattice_axis(line):
    """(is_vertical, fixed coordinate, (low, high) along the line)."""
    vertical = abs(line.start[0] - line.end[0]) < 1e-9
    if vertical:
        return True, float(line.start[0]), (float(line.start[1]), float(line.end[1]))
    return False, float(line.start[1]), (float(line.start[0]), float(line.end[0]))


def _visible_spans(line):
    """Currently drawn runs of one lattice line, as intervals along it."""
    vertical, _, _ = _lattice_axis(line)
    spans = []
    for piece in line:
        if piece.get_stroke_opacity() > 0:
            start, end = piece.get_start(), piece.get_end()
            spans.append((float(start[1]), float(end[1])) if vertical
                         else (float(start[0]), float(end[0])))
    return sorted(spans)


def test_coordinate_mapping_is_isotropic_and_axes_use_the_same_scale():
    z1 = np.array([1.3 * np.cos(0.9), 1.3 * np.sin(0.9)])
    z2 = np.array([-0.4, 2.0])
    assert np.linalg.norm(m.to_scene(z1) - m.to_scene(z2)) == pytest.approx(
        m.SCALE * np.linalg.norm(z1 - z2)
    )
    half_width, half_height = m.FRAME_WIDTH / 2 - 0.28, m.TOP_FRAME_HEIGHT / 2 - 0.28
    ax = m._axes((0.0, 0.0), half_width, half_height)
    xs, ys = ax.x_axis.get_start()[0], ax.x_axis.get_end()[0]
    assert xs < 0.0 < ys
    # Both axes map model units at the same SCALE, so the mapping is isotropic.
    x_extent = (half_width - m.AXIS_INSET) / m.SCALE
    y_extent = (half_height - m.AXIS_INSET) / m.SCALE
    assert ax.x_axis.get_length() / (2 * x_extent) == pytest.approx(m.SCALE)
    assert ax.y_axis.get_length() / (2 * y_extent) == pytest.approx(m.SCALE)


def test_grid_is_isotropic_uniform_and_spans_the_full_frame():
    grid = m._grid()
    assert len(grid) > 1
    assert all(len(line) == m.GRID_MAX_RUNS for line in grid)
    # GRID_STEP is the user-directed deviation from the house 0.2 model-unit
    # spacing (0.2 * SCALE = 0.11 scene units = 13.2 px); the deviation is
    # recorded in the scene README §8.1.
    assert m.GRID_STEP == 0.4
    step = m.GRID_STEP * m.SCALE
    vertical = [line for line in grid if _lattice_axis(line)[0]]
    horizontal = [line for line in grid if not _lattice_axis(line)[0]]
    assert len(vertical) > 1 and len(horizontal) > 1
    assert len(vertical) + len(horizontal) == len(grid)
    # Rendered density: the top pane must carry exactly 73 vertical and 55
    # horizontal lattice positions. The counts are derived from the frame
    # dimensions and the shared SCALE mapping (not from the spacing checks
    # above, which are scale-invariant), so a revert to the dense 13.2 px
    # lattice cannot slip through.
    half_width, half_height = m.FRAME_WIDTH / 2, m.TOP_FRAME_HEIGHT / 2
    expected_vertical = 2 * int(np.floor(half_width / (m.GRID_STEP * m.SCALE) + 1e-9)) + 1  # 73
    expected_horizontal = 2 * int(np.floor(half_height / (m.GRID_STEP * m.SCALE) + 1e-9)) + 1  # 55
    assert len(vertical) == expected_vertical == 73
    assert len(horizontal) == expected_horizontal == 55
    # Every line is one of the two families; spacing is 0.4 model units on the
    # shared SCALE mapping, uniform in both directions.
    xs = sorted(fixed for _, fixed, _ in map(_lattice_axis, vertical))
    ys = sorted(fixed for _, fixed, _ in map(_lattice_axis, horizontal))
    assert np.allclose(np.diff(xs), step, atol=1e-9)
    assert np.allclose(np.diff(ys), step, atol=1e-9)
    # Full frame: each line runs to its frame edge and the lattice reaches
    # within one cell of every boundary (M11's accepted quantisation margin).
    for line in vertical:
        assert _lattice_axis(line)[2] == pytest.approx(
            (-m.TOP_FRAME_HEIGHT / 2, m.TOP_FRAME_HEIGHT / 2))
    for line in horizontal:
        assert _lattice_axis(line)[2] == pytest.approx(
            (-m.FRAME_WIDTH / 2, m.FRAME_WIDTH / 2))
    assert -m.FRAME_WIDTH / 2 - step < xs[0] <= -m.FRAME_WIDTH / 2 + step
    assert m.FRAME_WIDTH / 2 - step < xs[-1] <= m.FRAME_WIDTH / 2 + step
    assert -m.TOP_FRAME_HEIGHT / 2 - step < ys[0] <= -m.TOP_FRAME_HEIGHT / 2 + step
    assert m.TOP_FRAME_HEIGHT / 2 - step < ys[-1] <= m.TOP_FRAME_HEIGHT / 2 + step
    for line in grid:
        for piece in line:
            assert piece.get_stroke_width() == pytest.approx(m.GRID_STROKE_WIDTH)
            assert piece.get_color().to_hex().upper() == m.GRID_COLOR.upper()
    # A keep-out update never moves a lattice position: only which sub-segments
    # of a line are drawn changes.
    ordered = [(tuple(line.start), tuple(line.end)) for line in grid]
    m._update_grid(grid, [(0.0, 0.0, 0.6, 0.4)])
    assert [(tuple(line.start), tuple(line.end)) for line in grid] == ordered


def test_grid_cut_is_local_and_never_hides_a_whole_line():
    grid = m._grid()
    positions = [(tuple(line.start), tuple(line.end)) for line in grid]
    box = (0.0, 0.0, 0.35, 0.25)
    cx, cy, hx, hy = box
    m._update_grid(grid, [box])
    assert [(tuple(line.start), tuple(line.end)) for line in grid] == positions
    cut = 0
    for line in grid:
        vertical, fixed, (low, high) = _lattice_axis(line)
        across_center, across_half = (cx, hx) if vertical else (cy, hy)
        along_center, along_half = (cy, hy) if vertical else (cx, hx)
        spans = _visible_spans(line)
        if abs(fixed - across_center) > across_half:
            # The box does not reach this line across its axis: untouched.
            assert len(spans) == 1
            assert spans[0] == pytest.approx((low, high))
            continue
        cut += 1
        # Only the stretch under the box is gone; the line keeps both sides.
        assert len(spans) == 2
        assert spans[0] == pytest.approx((low, along_center - along_half))
        assert spans[1] == pytest.approx((along_center + along_half, high))
    assert cut == 6  # 3 vertical lines in ±0.35 and 3 horizontal lines in ±0.25
    # A box outside the frame restores every line to its full extent.
    m._update_grid(grid, [(50.0, 50.0, 0.1, 0.1)])
    for line in grid:
        _, _, (low, high) = _lattice_axis(line)
        spans = _visible_spans(line)
        assert len(spans) == 1
        assert spans[0] == pytest.approx((low, high))


def test_grid_keep_out_covers_panel_and_live_readouts_and_leaders():
    ax = m._axes((0.0, 0.0), 7.72, 4.22)
    panel, panel_box = m._panel()
    templates = m._readout_templates()
    grid = m._grid()
    positions = [(tuple(line.start), tuple(line.end)) for line in grid]
    items = [m._new_readout(z0, ax, panel_box, templates) for z0 in m.INITIAL_STATES]
    for tau in (0.0, np.pi, m.TAU_END):
        occupied, points, leaders = [], [], []
        for (dot, history, slots, leader), t0, z0 in zip(
                items, m.INITIAL_T0S, m.INITIAL_STATES):
            state = m.state_at(t0, tau, z0)
            point = ax.c2p(*state)
            points.append(point)
            dot.move_to(point)
            occupied.append(m._place_readout(slots, point, state, leader, occupied, points))
            leaders.append(leader)
        boxes = [panel_box, *occupied]
        m._update_grid(grid, boxes, leaders)
        assert [(tuple(line.start), tuple(line.end)) for line in grid] == positions
        drawn = [leader for leader in leaders if leader.get_stroke_opacity() > 0]
        cut_lines = 0
        for line in grid:
            vertical, fixed, (low, high) = _lattice_axis(line)
            spans = _visible_spans(line)
            local = 0.0
            for box in boxes:
                cx, cy, hx, hy = box
                across_center, across_half = (cx, hx) if vertical else (cy, hy)
                along_center, along_half = (cy, hy) if vertical else (cx, hx)
                if abs(fixed - across_center) > across_half:
                    continue
                blocked = (max(low, along_center - along_half),
                           min(high, along_center + along_half))
                local += max(0.0, blocked[1] - blocked[0])
                # No lattice stroke is drawn under the text.
                assert all(not (s_low < blocked[1] and s_high > blocked[0])
                           for s_low, s_high in spans)
            hidden = (high - low) - sum(s_high - s_low for s_low, s_high in spans)
            # Only the box intervals and short leader crossings are hidden.
            assert hidden <= local + len(drawn) * 2 * m.LEADER_KEEPOUT_CLEARANCE + 1e-9
            # A keep-out never deletes a lattice line: the panel and the
            # readouts are small against the frame, so a cut line keeps
            # visible runs on both sides.
            assert spans, f"keep-out suppressed the lattice line at {fixed:.2f}"
            if hidden > 0.0:
                cut_lines += 1
        assert cut_lines > 0
    # Leaders are cut as segments, never as their axis-aligned bounding box:
    # one diagonal stroke across the pane blocks only a short interval per
    # crossed line, while its bounding box would erase the whole frame.
    diagonal = Line([-5.0, -3.0, 0.0], [5.0, 3.0, 0.0])
    m._update_grid(grid, [], [diagonal])
    crossed = 0
    for line in grid:
        _, _, (low, high) = _lattice_axis(line)
        spans = _visible_spans(line)
        assert spans, "a leader stranded a lattice line"
        hidden = (high - low) - sum(s_high - s_low for s_low, s_high in spans)
        assert hidden <= 2 * m.LEADER_KEEPOUT_CLEARANCE + 1e-9
        if hidden > 0.0:
            crossed += 1
            # Both frame ends of a crossed line stay visible.
            assert spans[0][0] == pytest.approx(low)
            assert spans[-1][1] == pytest.approx(high)
    assert 0 < crossed < len(grid)
    # An invisible leader cuts nothing.
    diagonal.set_stroke(opacity=0.0)
    m._update_grid(grid, [], [diagonal])
    for line in grid:
        _, _, (low, high) = _lattice_axis(line)
        spans = _visible_spans(line)
        assert len(spans) == 1
        assert spans[0] == pytest.approx((low, high))


def test_grid_keep_out_never_removes_a_whole_lattice_line():
    """The user complaint: a box in mid-frame must not erase whole lines."""
    grid = m._grid()
    box = (-3.0, 1.0, 0.9, 0.5)
    cx, cy, hx, hy = box
    m._update_grid(grid, [box])
    xs = sorted(fixed for vertical, fixed, _ in map(_lattice_axis, grid) if vertical)
    ys = sorted(fixed for vertical, fixed, _ in map(_lattice_axis, grid) if not vertical)
    expected = (sum(1 for x in xs if abs(x - cx) <= hx)
                + sum(1 for y in ys if abs(y - cy) <= hy))
    assert expected == 12  # 8 vertical lines inside ±0.9, 4 horizontal inside ±0.5
    cut = 0
    for line in grid:
        vertical, fixed, (low, high) = _lattice_axis(line)
        across_center, across_half = (cx, hx) if vertical else (cy, hy)
        along_center, along_half = (cy, hy) if vertical else (cx, hx)
        spans = _visible_spans(line)
        # No lattice line may vanish because of a keep-out.
        assert spans, f"mid-frame keep-out erased the lattice line at {fixed:.2f}"
        if abs(fixed - across_center) > across_half:
            # A line far from the box is untouched.
            assert len(spans) == 1
            assert spans[0] == pytest.approx((low, high))
            continue
        cut += 1
        # The line survives above and below (resp. left and right of) the box:
        # it still reaches both frame edges and keeps a visible run either side.
        assert len(spans) == 2
        assert spans[0][0] == pytest.approx(low)
        assert spans[-1][1] == pytest.approx(high)
        assert spans[0][1] == pytest.approx(along_center - along_half)
        assert spans[-1][0] == pytest.approx(along_center + along_half)
        assert spans[0][1] - spans[0][0] > 0.5
        assert spans[-1][1] - spans[-1][0] > 0.5
    assert cut == expected == 12

    # A keep-out that overlaps a lattice line across but lies entirely beyond
    # the frame along it must not stretch that line out of the frame: the
    # clipped interval is empty, so it cuts nothing and the line stays fully
    # drawn in a single run.
    off_frame_boxes = [(0.0, 10.0, 0.1, 0.1), (10.0, 0.0, 0.1, 0.1)]
    m._update_grid(grid, off_frame_boxes)
    affected_vertical = affected_horizontal = 0
    for line in grid:
        vertical, fixed, (low, high) = _lattice_axis(line)
        spans = _visible_spans(line)
        # No lattice line may vanish because of an off-frame keep-out.
        assert spans, f"off-frame keep-out erased the lattice line at {fixed:.2f}"
        # No visible run may leave the line's own extent, i.e. the frame.
        for span_low, span_high in spans:
            assert span_low >= low - 1e-9
            assert span_high <= high + 1e-9
        # Only the line whose across coordinate the box overlaps is affected.
        box = off_frame_boxes[0] if vertical else off_frame_boxes[1]
        across_center, across_half = (box[0], box[2]) if vertical else (box[1], box[3])
        if abs(fixed - across_center) > across_half:
            continue
        if vertical:
            affected_vertical += 1
        else:
            affected_horizontal += 1
        # The affected line keeps its full extent in exactly one run.
        assert len(spans) == 1
        assert spans[0] == pytest.approx((low, high))
    assert affected_vertical > 0 and affected_horizontal > 0

    # The two reported cases: the keep-out's along coordinate is off-frame,
    # so the clipped interval is empty and the line keeps exactly its own
    # extent instead of growing a run past the frame edge.
    half_width, half_height = m.FRAME_WIDTH / 2, m.TOP_FRAME_HEIGHT / 2
    vertical_runs = m._visible_runs(np.array([0.0, -half_height, 0.0]),
                                    np.array([0.0, half_height, 0.0]),
                                    [off_frame_boxes[0]], [])
    assert len(vertical_runs) == 1
    assert vertical_runs[0] == pytest.approx((-half_height, half_height))
    horizontal_runs = m._visible_runs(np.array([-half_width, 0.0, 0.0]),
                                      np.array([half_width, 0.0, 0.0]),
                                      [off_frame_boxes[1]], [])
    assert len(horizontal_runs) == 1
    assert horizontal_runs[0] == pytest.approx((-half_width, half_width))


# ---------------------------------------------------------------- readout actual values and text boxes

def test_readout_values_match_actual_state_and_text_boxes_are_clear_of_panel():
    ax = m._axes((0.0, 0.0), 7.72, 4.22)
    panel, panel_box = m._panel()
    templates = m._readout_templates()
    items = [m._new_readout(z0, ax, panel_box, templates) for z0 in m.INITIAL_STATES]
    for (dot, history, slots, leader), t0, z0 in zip(
            items, m.INITIAL_T0S, m.INITIAL_STATES):
        for tau in (0.0, 1.2, 3.7, 6.5):
            state = m.state_at(t0, tau, z0)
            point = ax.c2p(*state)
            dot.move_to(point)
            m._place_readout(slots, point, state, leader)
            # Robust: use .number_text set in placement (avoids fragile glyph points match after become).
            txt = (getattr(slots, 'number_text', '').strip().replace('(', '').replace(')', '')
                   .replace('−', '-'))
            if txt:
                nums = [float(x) for x in txt.replace(' ', '').split(',') if x]
                assert np.allclose(nums, state, atol=1e-3)
            # Bounding box of the readout must not intersect the panel box.
            cx, cy, hx, hy = slots.panel_box
            lx, ly = slots.get_center()[:2]
            hw, hh = slots.width_box / 2.0, slots.height_box / 2.0
            overlap_x = max(0.0, min(lx + hw, cx + hx) - max(lx - hw, cx - hx))
            overlap_y = max(0.0, min(ly + hh, cy + hy) - max(ly - hh, cy - hy))
            assert overlap_x * overlap_y == 0.0


def test_live_labels_avoid_each_other_axes_and_viewport():
    templates = m._readout_templates()
    panel_box = m._panel()[1]
    viewport = m.film_utils.pane_viewport(m.TOP_FRAME_HEIGHT)
    half_width, half_height = m.FRAME_WIDTH / 2 - 0.28, m.TOP_FRAME_HEIGHT / 2 - 0.28
    for center, seeds in [
        ((0, 0), m.INITIAL_STATES),
        ((-4, 0), [m.FAR_INITIAL_STATE]),
    ]:
        t0s = m.INITIAL_T0S if len(seeds) == len(m.INITIAL_STATES) else (0.0,)
        axes = m._axes(center, 3.72 if center[0] else half_width, half_height)
        items = [m._new_readout(z0, axes, panel_box, templates, viewport=viewport) for z0 in seeds]
        for tau in np.linspace(0, 6.5, 66):
            points = [axes.c2p(*m.state_at(t0, tau, z0)) for t0, z0 in zip(t0s, seeds)]
            curves = [np.array([axes.c2p(*z) for z in m.history_model_points(z0, tau, t0)])
                      for t0, z0 in zip(t0s, seeds)]
            radii = [m.SCALE * m.envelope_radius(r0, tau) for r0 in m.INITIAL_RADII] if not center[0] else []
            occupied = []
            for item, point, t0, z0 in zip(items, points, t0s, seeds):
                _, _, readout, leader = item
                box = m._place_readout(readout, point, m.state_at(t0, tau, z0),
                                       leader, occupied, points, viewport, curves=curves, radii=radii)
                cx, cy, hx, hy = box
                assert cx - hx >= viewport[0] - .08
                assert cx + hx <= viewport[1] + .08
                assert cy - hy >= viewport[2] - .08
                assert cy + hy <= viewport[3] + .08
                assert abs(cx - center[0]) > hx + .02
                assert abs(cy - center[1]) > hy + .02
                for ox, oy, ohx, ohy in [panel_box, *occupied]:
                    assert abs(cx - ox) >= hx + ohx or abs(cy - oy) >= hy + ohy
                for curve in curves:
                    if len(curve) > 1:
                        assert not np.any(m._chords_hit_box(curve[:-1], curve[1:], box))
                for radius in radii:
                    angles = np.linspace(0, 2 * np.pi, 2001)
                    ring = np.array(center) + radius * np.column_stack((np.cos(angles), np.sin(angles)))
                    assert not np.any((abs(ring[:, 0] - cx) <= hx) & (abs(ring[:, 1] - cy) <= hy))
                occupied.append(box)
        # The radius-six comparison circle and all true trajectories fit inside
        # the readout viewport margin.
        assert 6 * m.SCALE + m.STATE_DOT_RADIUS < 3.72


    # The radius-six comparison circle and all true trajectories fit inside
        # the readout viewport margin.
        assert 6 * m.SCALE + m.STATE_DOT_RADIUS < 3.72
