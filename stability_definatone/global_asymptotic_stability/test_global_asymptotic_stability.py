"""Focused flow, chart, and lifecycle checks for the M12 scalar carrier."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from manim import ValueTracker, linear

_MODULE_PATH = Path(__file__).with_name("global_asymptotic_stability.py")
_SPEC = importlib.util.spec_from_file_location("m12_scene", _MODULE_PATH)
m = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = m
_SPEC.loader.exec_module(m)


def _polyline_vertices(path) -> np.ndarray:
    starts = path.get_start_anchors()
    ends = path.get_end_anchors()
    return np.vstack((starts, ends[-1]))


def test_exact_flow_matches_rhs_semigroup_and_known_values():
    expected_at_twelve = (1.0 / 13.0, 5.0 / 11.0, 25.0 / 28.0, 2.0 / 13.0, 4.0 / 13.0)
    for case, expected in zip(m.CASES, expected_at_twelve):
        assert math.isclose(m.x_of_tau(case.x0, case.t0, 0.0), case.x0, abs_tol=0.0)
        assert math.isclose(m.x_of_tau(case.x0, case.t0, 12.0), expected, rel_tol=0.0, abs_tol=2e-14)
        for tau in (0.0, 0.4, 3.7, 12.0):
            denominator = 1.0 + case.t0 + tau
            analytic_derivative = -case.x0 * (1.0 + case.t0) / (denominator * denominator)
            state = m.x_of_tau(case.x0, case.t0, tau)
            assert math.isclose(analytic_derivative, m.rhs(state, case.t0 + tau), rel_tol=0.0, abs_tol=2e-14)
        left = m.x_of_tau(case.x0, case.t0, 7.5)
        after_first = m.x_of_tau(case.x0, case.t0, 2.25)
        right = m.x_of_tau(after_first, case.t0 + 2.25, 5.25)
        assert math.isclose(left, right, rel_tol=0.0, abs_tol=2e-14)


def test_matched_cases_share_initial_state_but_separate_at_common_elapsed_time():
    matched = m.CASES[:3]
    assert [m.x_of_tau(case.x0, case.t0, 0.0) for case in matched] == [1.0, 1.0, 1.0]
    values_at_one = [m.x_of_tau(case.x0, case.t0, 1.0) for case in matched]
    np.testing.assert_allclose(values_at_one, [0.5, 10.0 / 11.0, 100.0 / 101.0], atol=1e-14)
    for case in m.CASES:
        values = [m.x_of_tau(case.x0, case.t0, tau) for tau in np.linspace(0.0, 12.0, 49)]
        assert all(first > second > 0.0 for first, second in zip(values, values[1:]))
        assert all(value <= case.x0 for value in values)


def test_full_frame_grid_uses_chart_inverse_bounds_and_point_two_units():
    axes = m.build_axes()
    grid = m.build_grid(axes)
    origin = axes.c2p(0.0, 0.0)
    tau_unit = axes.c2p(1.0, 0.0)[0] - origin[0]
    x_unit = axes.c2p(0.0, 1.0)[1] - origin[1]
    vertical_positions, horizontal_positions = [], []

    for line in grid:
        start, end = line.get_start(), line.get_end()
        if abs(start[0] - end[0]) < 1e-10:
            vertical_positions.append((start[0] - origin[0]) / tau_unit)
            assert math.isclose(min(start[1], end[1]), -m.FRAME_HEIGHT / 2.0, abs_tol=1e-12)
            assert math.isclose(max(start[1], end[1]), m.FRAME_HEIGHT / 2.0, abs_tol=1e-12)
        else:
            horizontal_positions.append((start[1] - origin[1]) / x_unit)
            assert math.isclose(min(start[0], end[0]), -m.FRAME_WIDTH / 2.0, abs_tol=1e-12)
            assert math.isclose(max(start[0], end[0]), m.FRAME_WIDTH / 2.0, abs_tol=1e-12)

    for positions in (vertical_positions, horizontal_positions):
        scaled = np.array(sorted(positions)) / m.GRID_STEP
        np.testing.assert_allclose(scaled, np.round(scaled), atol=1e-11)
        np.testing.assert_allclose(np.diff(sorted(positions)), m.GRID_STEP, atol=1e-11)


def test_actual_manim_layer_uses_one_tracker_and_causal_exact_geometry():
    axes = m.build_axes()
    tau = ValueTracker(0.0)
    layer = m.build_trajectory_layer(axes, tau)
    assert len(tau.get_updaters()) == 0
    assert len(layer.get_updaters()) == 1

    for now in (0.0, 0.03, 4.61, m.TAU_END):
        tau.set_value(now)
        layer.update(0.0)
        for case, history, dot in zip(m.CASES, layer.histories, layer.current_dots):
            times, values = m.causal_history(case, now)
            expected = np.array([axes.c2p(float(t), float(x)) for t, x in zip(times, values)])
            vertices = _polyline_vertices(history)
            np.testing.assert_allclose(vertices, expected, atol=1e-12)
            np.testing.assert_allclose(dot.get_center(), expected[-1], atol=1e-12)
            assert np.all(times <= now + 1e-12)
            assert math.isclose(times[-1], now, abs_tol=1e-12)
            if now == 0.0:
                assert len(vertices) == 2
                np.testing.assert_allclose(vertices[0], vertices[1], atol=0.0)
                assert not np.allclose(vertices[0], axes.c2p(0.0, 0.0))

    tau.set_value(0.0)
    layer.update(0.0)
    centers = [dot.get_center() for dot in layer.current_dots[:3]]
    np.testing.assert_allclose(centers, [centers[0], centers[0], centers[0]], atol=0.0)
    assert len({round(dot.radius, 6) for dot in layer.current_dots[:3]}) == 3


def test_construct_drives_all_five_cases_with_one_local_linear_clock():
    from manim.animation.animation import prepare_animation

    scene = m.GlobalAsymptoticStability()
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
        ("wait", 1.0),
        ("play", 12.0),
        ("wait", 2.0),
    ]
    assert events[1][2] is linear
    trackers = [mob for mob in scene.mobjects if isinstance(mob, ValueTracker)]
    assert len(trackers) == 1
    assert math.isclose(trackers[0].get_value(), m.TAU_END)
    layer = next(mob for mob in scene.mobjects if hasattr(mob, "histories"))
    for case, dot in zip(m.CASES, layer.current_dots):
        expected = scene.axes.c2p(m.TAU_END, m.x_of_tau(case.x0, case.t0, m.TAU_END))
        np.testing.assert_allclose(dot.get_center(), expected, atol=1e-12)
