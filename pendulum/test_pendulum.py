"""Behavioural contract tests for the controlled pendulum scene.

The primary model and the precomputed dense trajectory are imported from
``pendulum.py``.  The only separate integration here is the deliberately
independent physical-torque reference required by the contract.  Run from this
directory::

    /opt/miniconda3/bin/python -m pytest test_pendulum.py -v
"""

from __future__ import annotations

import math
from unittest import mock

import numpy as np
import pytest
from manim import MathTex, config
from scipy.integrate import solve_ivp

import pendulum as scene_module
from pendulum import (
    BOB_RADIUS,
    CAPTURE_TIME,
    C_CONTROL,
    C_CUE_OFF,
    CLOSING_HOLD_S,
    CROSSFADE_S,
    DISPLAY_LENGTH,
    END_TIME,
    FORCE_SCALE,
    INTRODUCTION_S,
    MODEL,
    MOTION_START_VIDEO_S,
    MOTION_VIDEO_S,
    OPENING_HOLD_S,
    PULSE_END_TIME,
    ROD_LENGTH,
    ROD_STROKE_WIDTH,
    SLOWMO_FACTOR,
    TOTAL_S,
    TRAJECTORY,
    VELOCITY_ARROW_SCALE,
    WITHDRAWAL_TIME,
    PendulumScene,
    balance_input,
    build_variable_labels,
    disturbance_input,
    energy,
    model_time_rate_func,
    state_to_scene,
    tangential_resultant,
    tangent_direction,
    theta_ddot,
    video_time,
)


def test_zero_input_page_rhs_uses_corrected_damping_at_nonunit_length() -> None:
    assert MODEL.l == 1.5
    assert theta_ddot(MODEL, 0.0, 1.0, 0.0, 0.0) == pytest.approx(-0.8, abs=1e-12)
    theta = math.pi / 6.0
    expected = -(MODEL.g / MODEL.l) * math.sin(theta) - 0.8 * 2.0
    assert theta_ddot(MODEL, theta, 2.0, 0.0, 0.0) == pytest.approx(expected, abs=1e-12)


def test_stable_launch_from_downward_velocity_reaches_capture() -> None:
    theta0, omega0 = TRAJECTORY.state_at(0.0)
    assert theta0 == pytest.approx(math.radians(40.0), abs=1e-9)
    assert omega0 == pytest.approx(-7.2, abs=1e-7)

    theta_capture, omega_capture = TRAJECTORY.state_at(CAPTURE_TIME)
    # Captured at theta = -pi + 0.2 (approaching top from below, downward initial velocity)
    assert theta_capture == pytest.approx(-math.pi + MODEL.capture_angle, abs=1e-9)
    assert omega_capture == pytest.approx(-0.8237290521541282, abs=1e-9)
    assert CAPTURE_TIME > 0.0


def test_controlled_balance_converges_and_matches_closed_form() -> None:
    theta_capture, omega_capture = TRAJECTORY.state_at(CAPTURE_TIME)
    e0 = theta_capture - (-math.pi)  # e measured from upright (theta = -pi, equivalent to pi)
    b = omega_capture + 4.0 * e0

    def closed_form(tau: float) -> tuple[float, float]:
        decay = math.exp(-4.0 * tau)
        e = (e0 + b * tau) * decay
        return -math.pi + e, (b - 4.0 * (e0 + b * tau)) * decay

    for tau in (0.0, 1.0, 2.0, MODEL.balance_duration):
        theta, omega = TRAJECTORY.state_at(CAPTURE_TIME + tau)
        expected_theta, expected_omega = closed_form(tau)
        assert theta == pytest.approx(expected_theta, abs=1e-9)
        assert omega == pytest.approx(expected_omega, abs=1e-9)

    theta_end, omega_end = TRAJECTORY.state_at(WITHDRAWAL_TIME)
    assert abs(theta_end + math.pi) < 1e-3
    assert abs(omega_end) < 1e-3
    assert WITHDRAWAL_TIME == pytest.approx(
        CAPTURE_TIME + MODEL.balance_duration, abs=1e-9
    )


def test_pulse_then_passive_reaches_bottom_and_dissipates_energy() -> None:
    assert TRAJECTORY.u_at(WITHDRAWAL_TIME) == 0.0
    assert TRAJECTORY.d_at(WITHDRAWAL_TIME) == 0.0
    midpoint = 0.5 * (WITHDRAWAL_TIME + PULSE_END_TIME)
    assert TRAJECTORY.d_at(midpoint) == pytest.approx(
        MODEL.pulse_amplitude, abs=1e-9
    )
    assert TRAJECTORY.u_at(midpoint) == 0.0
    assert TRAJECTORY.d_at(PULSE_END_TIME) == 0.0
    assert TRAJECTORY.d_at(PULSE_END_TIME + 1.0) == 0.0
    assert TRAJECTORY.u_at(END_TIME) == 0.0
    assert not TRAJECTORY.controller_enabled_at(WITHDRAWAL_TIME)

    times = np.linspace(PULSE_END_TIME, END_TIME, 401)
    energies = np.array(
        [energy(MODEL, *TRAJECTORY.state_at(float(t))) for t in times]
    )
    assert np.all(np.diff(energies) <= 1e-9)
    assert energies[-1] < energies[0]

    theta_end, omega_end = TRAJECTORY.state_at(END_TIME)
    bottom_error = abs(
        (theta_end - 2.0 * math.pi + math.pi) % (2.0 * math.pi) - math.pi
    )
    assert bottom_error < 1e-3
    # The computed terminal state is near the bottom equilibrium, not the top.
    assert abs(math.sin(theta_end)) < 1e-3


def test_speed_arrow_length_is_proportional_to_angular_speed() -> None:
    scene = _scene()
    for t in (0.0, 0.4, CAPTURE_TIME + 1e-3, PULSE_END_TIME + 1.0, END_TIME):
        scene.clock.set_value(float(t))
        scene.update_geometry(0.0)
        theta, omega = TRAJECTORY.state_at(float(t))
        bob = state_to_scene(theta)
        direction = tangent_direction(theta)
        signed_length = VELOCITY_ARROW_SCALE * omega
        if signed_length == 0.0:
            assert scene.velocity_arrow.get_stroke_opacity() == 0.0
            continue
        expected = bob + signed_length * direction
        arrow_points = scene.velocity_arrow.get_all_points()
        signed_axis = direction * math.copysign(1.0, signed_length)
        projection = (arrow_points - bob) @ signed_axis
        # The fixed 0.07 head extends behind the start for arrows shorter than it.
        assert np.min(projection) >= -0.07 - 1e-10
        assert np.max(projection) == pytest.approx(abs(signed_length), abs=1e-9)


def _net_force_vector(theta: float, omega: float, u: float, d: float) -> np.ndarray:
    """Net force m*a on the bob, in scene units: m*l*(theta_ddot*tangent - w^2*radial)."""
    radial = np.array([math.sin(theta), -math.cos(theta), 0.0])
    direction = tangent_direction(theta)
    theta_ddot = (
        -MODEL.m * MODEL.g * math.sin(theta) - MODEL.k * omega + u + d
    ) / (MODEL.m * MODEL.l)
    return MODEL.m * (
        MODEL.l * theta_ddot * direction - MODEL.l * omega**2 * radial
    ) * FORCE_SCALE


def test_net_force_arrow_equals_ma_from_the_lecture_equation() -> None:
    scene = _scene()
    for t in (0.0, 0.5, CAPTURE_TIME + 0.5, PULSE_END_TIME + 2.0):
        scene.clock.set_value(float(t))
        scene.update_geometry(0.0)
        theta, omega = TRAJECTORY.state_at(float(t))
        bob = state_to_scene(theta)
        net_force_vec = _net_force_vector(
            theta, omega, TRAJECTORY.u_at(float(t)), TRAJECTORY.d_at(float(t))
        )
        signed_length = np.linalg.norm(net_force_vec)
        if signed_length == 0.0:
            assert scene.net_force_arrow.get_stroke_opacity() == 0.0
            continue
        arrow_points = scene.net_force_arrow.get_all_points()
        signed_axis = net_force_vec / np.linalg.norm(net_force_vec)
        projection = (arrow_points - bob) @ signed_axis
        # The fixed 0.09 head extends behind the start for arrows shorter than it.
        assert np.min(projection) >= -0.09 - 1e-10
        assert np.max(projection) == pytest.approx(abs(signed_length), abs=1e-9)
        assert scene.net_force_arrow.get_stroke_opacity() == 1.0


def test_net_force_vanishes_at_the_bottom_rest() -> None:
    """At the bottom with no motion the bob is in equilibrium: net force is zero."""
    net_force_vec = _net_force_vector(0.0, 0.0, 0.0, 0.0)
    assert np.linalg.norm(net_force_vec) == pytest.approx(0.0, abs=1e-12)


def test_damping_arrow_follows_the_damping_force_and_hides_when_zero() -> None:
    scene = _scene()
    seen_nonzero = False
    for t in (0.0, 0.5, CAPTURE_TIME + 0.25, WITHDRAWAL_TIME - 0.25, END_TIME):
        scene.clock.set_value(float(t))
        scene.update_geometry(0.0)
        theta, omega = TRAJECTORY.state_at(float(t))
        bob = state_to_scene(theta)
        signed_length = FORCE_SCALE * (-MODEL.k * omega)
        if signed_length == 0.0:
            assert scene.friction_arrow.get_stroke_opacity() == 0.0
            continue
        seen_nonzero = True
        assert scene.friction_arrow.get_stroke_opacity() == 1.0
        np.testing.assert_allclose(scene.friction_arrow.get_start(), bob, atol=1e-9)
        np.testing.assert_allclose(
            scene.friction_arrow.get_end(),
            bob + signed_length * tangent_direction(theta),
            atol=1e-9,
        )
    assert seen_nonzero


def test_arrows_keep_signed_linear_lengths_and_bounded_heads() -> None:
    scene = _scene()
    origin = np.array([0.0, 0.0, 0.0])
    direction = np.array([1.0, 0.0, 0.0])
    for length in (-0.9, -0.15, -0.03, -0.001, -1e-6, 1e-6, 0.001, 0.03, 0.15, 0.9):
        scene._set_arrow(scene.friction_arrow, origin, direction, length)
        end = origin + length * direction
        tip = scene.friction_arrow.get_tip()
        points = tip.get_all_points()
        signed_axis = direction * math.copysign(1.0, length)
        tip_extent = np.ptp(points @ signed_axis)
        assert tip_extent == pytest.approx(0.07, abs=1e-10)
        assert np.max(np.ptp(points[:, :2], axis=0)) <= 0.1
        arrow_points = scene.friction_arrow.get_all_points()
        projection = arrow_points @ signed_axis
        assert np.min(projection) >= -0.07 - 1e-10
        assert np.max(projection) == pytest.approx(abs(length), abs=1e-10)


def test_net_force_arrow_preserves_the_small_release_force() -> None:
    scene = _scene()
    scene.clock.set_value(WITHDRAWAL_TIME)
    scene.update_geometry(0.0)
    theta, omega = TRAJECTORY.state_at(WITHDRAWAL_TIME)
    net_force_vec = _net_force_vector(theta, omega, 0.0, 0.0)
    tip_points = scene.net_force_arrow.get_tip().get_all_points()
    axis = net_force_vec / np.linalg.norm(net_force_vec)
    assert np.max((tip_points - state_to_scene(theta)) @ axis) == pytest.approx(
        np.linalg.norm(net_force_vec), abs=1e-9
    )

def test_disturbance_marker_marks_only_the_pulse_window() -> None:
    scene = _scene()
    scene.clock.set_value(WITHDRAWAL_TIME - 0.5)
    scene.update_geometry(0.0)
    assert scene.disturbance_mark.get_stroke_opacity() == 0.0

    scene.clock.set_value(WITHDRAWAL_TIME + 0.5 * MODEL.pulse_duration)
    scene.update_geometry(0.0)
    assert scene.disturbance_mark.get_stroke_opacity() > 0.0

    scene.clock.set_value(PULSE_END_TIME + 1.0)
    scene.update_geometry(0.0)
    assert scene.disturbance_mark.get_stroke_opacity() == 0.0


def test_introduction_card_is_absent() -> None:
    """No intro card: variable labels are placed directly on the scene."""
    scene = _scene()
    assert not hasattr(scene, "intro_card")
    # Variable labels are l, theta, and mg; m and k appear only in formulas.
    labels = scene.labels
    assert len(labels) == 3
    assert all(isinstance(m, MathTex) for m in labels)
    assert not hasattr(scene, "m_label")
    assert not hasattr(scene, "k_label")


def test_display_radius_rod_width_and_frame_containment() -> None:
    assert MODEL.l == 1.5
    assert DISPLAY_LENGTH == 2.5
    assert ROD_LENGTH == DISPLAY_LENGTH
    assert ROD_STROKE_WIDTH == 5.0
    assert BOB_RADIUS == pytest.approx(0.105, abs=1e-9)
    assert not TRAJECTORY.controller_enabled_at(0.0)
    assert TRAJECTORY.controller_enabled_at(CAPTURE_TIME + 1e-6)
    assert not TRAJECTORY.controller_enabled_at(END_TIME)

    center = scene_module.FRAME_CENTER
    half_width = config.frame_width / 2.0
    half_height = config.frame_height / 2.0
    margin = 0.30
    for t in np.linspace(0.0, END_TIME, 2001):
        theta, omega = TRAJECTORY.state_at(float(t))
        bob = state_to_scene(theta)
        direction = tangent_direction(theta)
        radial = np.array([math.sin(theta), -math.cos(theta), 0.0])
        u = TRAJECTORY.u_at(float(t))
        d = TRAJECTORY.d_at(float(t))
        force = tangential_resultant(MODEL, theta, omega, u, d)
        vectors = (
            (bob, direction, VELOCITY_ARROW_SCALE * omega),
            (bob, direction, scene_module.FORCE_SCALE * force),
            (bob, direction, scene_module.FORCE_SCALE * (-MODEL.k * omega)),
            (bob, -radial, scene_module.FORCE_SCALE * MODEL.m * MODEL.l * omega**2),
            (bob, scene_module.DOWN, scene_module.FORCE_SCALE * MODEL.m * MODEL.g),
        )
        for origin, vector_direction, signed_length in vectors:
            end = origin + signed_length * vector_direction
            for point in (origin, end):
                assert abs(point[0] - center[0]) + margin <= half_width
                assert abs(point[1] - center[1]) + margin <= half_height


def test_single_clock_synchronizes_geometry_without_frame_integration() -> None:
    scene = _scene()
    times = np.array(
        [
            0.0,
            0.5,
            CAPTURE_TIME - 1e-3,
            CAPTURE_TIME + 1e-3,
            WITHDRAWAL_TIME - 1e-3,
            WITHDRAWAL_TIME + 0.5 * MODEL.pulse_duration,
            PULSE_END_TIME + 1.0,
            END_TIME,
        ]
    )
    with mock.patch.object(
        scene_module,
        "solve_ivp",
        side_effect=AssertionError("frame update must not integrate"),
    ):
        for t in times:
            scene.clock.set_value(float(t))
            scene.update_geometry(0.0)
            theta, _omega = TRAJECTORY.state_at(float(t))
            bob = state_to_scene(theta)
            np.testing.assert_allclose(scene.bob.get_center(), bob, atol=1e-9)
            np.testing.assert_allclose(scene.rod.get_start(), np.zeros(3), atol=1e-9)
            np.testing.assert_allclose(scene.rod.get_end(), bob, atol=1e-9)
            expected_cue = (
                C_CONTROL
                if TRAJECTORY.controller_enabled_at(float(t))
                else C_CUE_OFF
            ).lower()
            assert scene.pivot_cue.get_stroke_color().to_hex().lower() == expected_cue

        reads: list[float] = []
        original_get_value = scene.clock.get_value

        def counting_get_value() -> float:
            reads.append(1.0)
            return original_get_value()

        scene.clock.get_value = counting_get_value
        scene.clock.set_value(0.75)
        scene.update_geometry(0.0)
        assert len(reads) == 1
        first = (
            scene.bob.get_center().copy(),
            scene.rod.get_end().copy(),
            scene.velocity_arrow.get_end().copy(),
        )
        scene.update_geometry(0.0)
        np.testing.assert_allclose(scene.bob.get_center(), first[0], atol=1e-12)
        np.testing.assert_allclose(scene.rod.get_end(), first[1], atol=1e-12)
        np.testing.assert_allclose(
            scene.velocity_arrow.get_end(), first[2], atol=1e-12
        )
        scene.clock.get_value = original_get_value


def test_output_configuration_and_timeline() -> None:
    entry = scene_module.film_utils.scene_export(scene_module.__file__, "PendulumScene")
    params = entry.active()
    expected = (*params.pixels, params.fps)
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == expected
    assert config.background_color.to_hex().lower() == "#ffffff"
    assert config.frame_height == pytest.approx(6.3)
    assert config.frame_width == pytest.approx(7.0)

    assert INTRODUCTION_S == 0.0
    assert CROSSFADE_S == pytest.approx(0.0)
    assert OPENING_HOLD_S == pytest.approx(3.0)
    assert CLOSING_HOLD_S == 2.0
    assert END_TIME == pytest.approx(CAPTURE_TIME + MODEL.balance_duration + MODEL.pulse_duration + MODEL.passive_duration)
    assert MOTION_START_VIDEO_S == pytest.approx(
        INTRODUCTION_S + CROSSFADE_S + OPENING_HOLD_S
    )
    assert TOTAL_S == pytest.approx(
        INTRODUCTION_S + CROSSFADE_S + OPENING_HOLD_S
        + (WITHDRAWAL_TIME + 4.0 * (PULSE_END_TIME - WITHDRAWAL_TIME)
           + (END_TIME - PULSE_END_TIME))
        + CLOSING_HOLD_S
    )


def test_video_time_slows_only_the_disturbance_window() -> None:
    assert video_time(0.0) == pytest.approx(MOTION_START_VIDEO_S)
    assert video_time(CAPTURE_TIME) == pytest.approx(
        MOTION_START_VIDEO_S + CAPTURE_TIME
    )
    assert video_time(WITHDRAWAL_TIME) == pytest.approx(
        MOTION_START_VIDEO_S + WITHDRAWAL_TIME
    )
    mid = 0.5 * (WITHDRAWAL_TIME + PULSE_END_TIME)
    assert video_time(mid) == pytest.approx(
        MOTION_START_VIDEO_S + WITHDRAWAL_TIME
        + (mid - WITHDRAWAL_TIME) / 0.25
    )
    assert video_time(END_TIME) == pytest.approx(
        MOTION_START_VIDEO_S + WITHDRAWAL_TIME
        + 4.0 * (PULSE_END_TIME - WITHDRAWAL_TIME)
        + (END_TIME - PULSE_END_TIME)
    )


def test_scene_rate_function_inverts_video_time_and_slows_the_pulse() -> None:
    assert model_time_rate_func(0.0) == pytest.approx(0.0, abs=1e-12)
    assert model_time_rate_func(1.0) == pytest.approx(1.0, abs=1e-9)
    for progress in (0.05, 0.2, 0.5, 0.9):
        video = MOTION_START_VIDEO_S + progress * MOTION_VIDEO_S
        model = model_time_rate_func(progress) * END_TIME
        assert video_time(model) == pytest.approx(video, abs=1e-9)

    pulse_video = MOTION_START_VIDEO_S + WITHDRAWAL_TIME + (
        0.5 * MODEL.pulse_duration
    ) / SLOWMO_FACTOR
    progress = (pulse_video - MOTION_START_VIDEO_S) / MOTION_VIDEO_S
    assert model_time_rate_func(progress) * END_TIME == pytest.approx(
        WITHDRAWAL_TIME + 0.5 * MODEL.pulse_duration, abs=1e-9
    )
    step = 1e-5
    model_rate = (
        model_time_rate_func(progress + step)
        - model_time_rate_func(progress - step)
    ) * END_TIME / (2.0 * step * MOTION_VIDEO_S)
    assert model_rate == pytest.approx(SLOWMO_FACTOR, rel=1e-6)


def test_independent_physical_torque_reference_matches_dense_trajectory() -> None:
    def rhs(u: float, d: float):
        def law(t: float, state: np.ndarray) -> list[float]:
            theta, omega = state
            torque = (
                -MODEL.m * MODEL.g * MODEL.l * math.sin(theta)
                - MODEL.l * MODEL.k * omega
                + MODEL.l * (u + d)
            )
            return [omega, torque / (MODEL.m * MODEL.l**2)]

        return law

    def capture_event(t: float, state: np.ndarray) -> float:
        return math.cos(state[0]) + math.cos(MODEL.capture_angle)

    capture_event.terminal = True
    capture_event.direction = -1
    launch = solve_ivp(
        rhs(0.0, 0.0),
        (0.0, 30.0),
        [MODEL.theta0, MODEL.omega0],
        method="DOP853",
        rtol=5e-13,
        atol=5e-15,
        max_step=0.0025,
        events=capture_event,
    )
    reference_capture = float(launch.t_events[0][0])
    capture_state = np.asarray(launch.y_events[0][0], dtype=float)

    withdrawal_time = reference_capture + MODEL.balance_duration
    balance = solve_ivp(
        lambda t, state: rhs(balance_input(MODEL, state[0], state[1]), 0.0)(
            t, state
        ),
        (reference_capture, withdrawal_time),
        capture_state,
        method="DOP853",
        rtol=5e-13,
        atol=5e-15,
        max_step=0.0025,
    )
    pulse_end = withdrawal_time + MODEL.pulse_duration
    pulse = solve_ivp(
        lambda t, state: rhs(0.0, disturbance_input(MODEL, t, withdrawal_time))(
            t, state
        ),
        (withdrawal_time, pulse_end),
        np.asarray(balance.y[:, -1], dtype=float),
        method="DOP853",
        rtol=5e-13,
        atol=5e-15,
        max_step=0.0025,
    )
    end_time = pulse_end + MODEL.passive_duration
    passive = solve_ivp(
        rhs(0.0, 0.0),
        (pulse_end, end_time),
        np.asarray(pulse.y[:, -1], dtype=float),
        method="DOP853",
        rtol=5e-13,
        atol=5e-15,
        max_step=0.0025,
    )

    assert reference_capture == pytest.approx(CAPTURE_TIME, abs=1e-8)
    np.testing.assert_allclose(
        np.asarray(passive.y[:, -1], dtype=float),
        np.array(TRAJECTORY.state_at(END_TIME)),
        atol=1e-8,
    )


def _scene() -> PendulumScene:
    scene = PendulumScene()
    scene.play = lambda *args, **kwargs: None
    scene.wait = lambda *args, **kwargs: None
    scene.construct()
    return scene
