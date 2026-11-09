"""Focused mathematical and scene-lifecycle checks for the M10 E-model film."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from manim import ValueTracker, linear

_MODULE_PATH = Path(__file__).with_name("lyapunov_asymptotic_local.py")
_SPEC = importlib.util.spec_from_file_location("m10_scene", _MODULE_PATH)
m = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = m
_SPEC.loader.exec_module(m)


def _polyline_vertices(path) -> np.ndarray:
    starts = path.get_start_anchors()
    ends = path.get_end_anchors()
    return np.vstack((starts, ends[-1]))


def _analytic_time_derivative(r0: float, theta0: float, tau: float) -> np.ndarray:
    initial = np.array([r0 * math.cos(theta0), r0 * math.sin(theta0)])
    cosine, sine = math.cos(tau), math.sin(tau)
    rotated = np.array([
        cosine * initial[0] - sine * initial[1],
        sine * initial[0] + cosine * initial[1],
    ])
    scale = (1.0 + 2.0 * r0 * r0 * tau) ** -0.5
    scale_rate = -r0 * r0 * (1.0 + 2.0 * r0 * r0 * tau) ** -1.5
    return scale_rate * rotated + scale * np.array([-rotated[1], rotated[0]])


def _line_enters_label_box(line, label) -> bool:
    left = label.get_left()[0] - m.GRID_CLEARANCE
    right = label.get_right()[0] + m.GRID_CLEARANCE
    bottom = label.get_bottom()[1] - m.GRID_CLEARANCE
    top = label.get_top()[1] + m.GRID_CLEARANCE
    start, end = line.get_start(), line.get_end()
    if abs(start[0] - end[0]) < 1e-10:
        overlap = min(max(start[1], end[1]), top) - max(min(start[1], end[1]), bottom)
        return left < start[0] < right and overlap > 1e-9
    overlap = min(max(start[0], end[0]), right) - max(min(start[0], end[0]), left)
    return bottom < start[1] < top and overlap > 1e-9


def test_exact_flow_analytic_derivative_matches_direct_rhs():
    for trial in m.TRIALS:
        for tau in (0.0, 0.37, 4.2, 13.0, m.TAU_END):
            state = m.state_at(trial.r0, trial.theta0, tau)
            np.testing.assert_allclose(
                _analytic_time_derivative(trial.r0, trial.theta0, tau),
                m.rhs(state),
                rtol=2e-13,
                atol=2e-13,
            )


def test_contract_radii_decrease_without_finite_time_arrival():
    trial_a, trial_b = m.TRIALS
    assert trial_a.r0 < m.DELTA < trial_b.r0 < m.NEIGHBORHOOD_RADIUS < m.EPSILON
    for trial, expected in (
        (trial_a, 0.5 / math.sqrt(13.0)),
        (trial_b, 0.7 / math.sqrt(24.52)),
    ):
        radii = [np.linalg.norm(m.state_at(trial.r0, trial.theta0, tau)) for tau in np.linspace(0, 24, 97)]
        assert all(first > second for first, second in zip(radii, radii[1:]))
        assert math.isclose(radii[-1], expected, rel_tol=0.0, abs_tol=2e-14)
        assert 0.0 < radii[-1] < trial.r0


def test_one_affine_map_owns_axes_rings_states_and_grid_keepouts():
    axes = m.build_axes()
    rings = m.build_rings()
    common_labels = m.build_common_labels(axes, rings)
    tau = ValueTracker(0.0)
    trial = m.build_trial_layer(m.TRIALS[0], tau)
    labels = tuple(common_labels) + (trial.initial_label,)
    grid = m.build_grid(labels)

    for state in ((0.0, 0.0), (0.5, -0.25), (-1.3, 1.1)):
        np.testing.assert_allclose(axes.c2p(*state), m.to_scene(state), atol=1e-12)
    assert math.isclose(rings.epsilon.width, 2.0 * m.EPSILON * m.SCALE, rel_tol=0.0, abs_tol=1e-9)
    assert math.isclose(rings.delta.width, 2.0 * m.DELTA * m.SCALE, rel_tol=0.01)
    for line in grid:
        for label in labels:
            assert not _line_enters_label_box(line, label)


def test_render_layer_has_one_updater_exact_current_dot_and_causal_history():
    tau = ValueTracker(0.0)
    layer = m.build_trial_layer(m.TRIALS[0], tau)
    assert len(tau.get_updaters()) == 0
    assert len(layer.get_updaters()) == 1

    for now in (0.0, 0.05, 7.37, m.TAU_END):
        tau.set_value(now)
        layer.update(0.0)
        times, states = m.causal_history(m.TRIALS[0], now)
        anchors = _polyline_vertices(layer.history)
        expected = np.array([m.to_scene(state) for state in states])
        np.testing.assert_allclose(anchors, expected, atol=1e-12)
        np.testing.assert_allclose(layer.current_dot.get_center(), expected[-1], atol=1e-12)
        assert np.all(times <= now + 1e-12)
        assert math.isclose(times[-1], now, abs_tol=1e-12)
        if now == 0.0:
            assert len(anchors) == 2
            np.testing.assert_allclose(anchors[0], anchors[1], atol=0.0)
            assert np.linalg.norm(anchors[0]) > 0.0


def test_construct_reuses_one_local_tracker_across_both_trials():
    from manim.animation.animation import prepare_animation

    scene = m.LyapunovAsymptoticLocal()
    events = []

    def fake_play(*animations, **kwargs):
        events.append(("play", kwargs["run_time"], kwargs["rate_func"]))
        for animation in animations:
            prepared = prepare_animation(animation)
            prepared.begin()
            prepared.interpolate(1.0)
            prepared.finish()
        scene.update_mobjects(0.0)

    def fake_wait(duration=1.0, **_kwargs):
        events.append(("wait", duration))
        scene.update_mobjects(0.0)

    scene.play = fake_play
    scene.wait = fake_wait
    scene.construct()

    assert [(event[0], event[1]) for event in events] == [
        ("wait", 6.0),
        ("play", 12.0),
        ("wait", 1.0),
        ("wait", 0.3),
        ("wait", 2.0),
        ("play", 12.0),
        ("wait", 2.0),
    ]
    assert events[1][2] is linear and events[5][2] is linear
    trackers = [mob for mob in scene.mobjects if isinstance(mob, ValueTracker)]
    assert len(trackers) == 1
    assert math.isclose(trackers[0].get_value(), m.TAU_END)
    layer = next(mob for mob in scene.mobjects if hasattr(mob, "current_dot"))
    expected = m.to_scene(m.state_at(m.TRIALS[1].r0, m.TRIALS[1].theta0, m.TAU_END))
    np.testing.assert_allclose(layer.current_dot.get_center(), expected, atol=1e-12)
    assert np.linalg.norm(layer.current_dot.get_center()) > layer.current_dot.radius
