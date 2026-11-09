#!/usr/bin/env python3
"""Recompute the revised stable-manifold pendulum design and write JSON metrics."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

M, L, G, K = 1.0, 1.5, 9.81, 1.2
THETA0 = math.radians(40.0)
CAPTURE_ANGLE = 0.2
BALANCE_KP, BALANCE_KD = 16.0, 8.0
BALANCE_DURATION = 4.5
PULSE_AMPLITUDE, PULSE_DURATION = 0.5, 0.2
PASSIVE_DURATION = 26.0
RTOL, ATOL, MAX_STEP = 2e-12, 2e-14, 0.002


def rhs(_t: float, state: np.ndarray, u: float = 0.0, d: float = 0.0) -> list[float]:
    theta, omega = state
    return [omega, (-M * G * math.sin(theta) - K * omega + u + d) / (M * L)]


def energy(state: np.ndarray) -> float:
    theta, omega = state
    return 0.5 * M * L * omega * omega + M * G * (1.0 - math.cos(theta))


def balance_input(state: np.ndarray) -> float:
    theta, omega = state
    return M * G * math.sin(theta) + K * omega - M * L * (BALANCE_KP * (theta - math.pi) + BALANCE_KD * omega)


def pulse_input(t: float, start: float) -> float:
    elapsed = t - start
    if 0.0 <= elapsed < PULSE_DURATION:
        return PULSE_AMPLITUDE * math.sin(math.pi * elapsed / PULSE_DURATION) ** 2
    return 0.0


def main() -> None:
    damping = K / (M * L)
    gravity = G / L
    stable_lambda = (-damping - math.sqrt(damping * damping + 4.0 * gravity)) / 2.0
    eps = 1e-6
    top_state = np.array([math.pi - eps, stable_lambda * (-eps)])

    def hit_initial(_t: float, state: np.ndarray) -> float:
        return state[0] - THETA0

    hit_initial.terminal = True
    backward = solve_ivp(lambda t, y: rhs(t, y), (0.0, -8.0), top_state, method="DOP853", rtol=RTOL, atol=ATOL, max_step=MAX_STEP, events=hit_initial)
    assert len(backward.t_events[0]) == 1
    launch_time = float(backward.t_events[0][0])
    launch_state = np.asarray(backward.y_events[0][0], dtype=float)

    def capture(_t: float, state: np.ndarray) -> float:
        return state[0] - (math.pi - CAPTURE_ANGLE)

    capture.terminal = True
    capture.direction = 1
    swing = solve_ivp(lambda t, y: rhs(t, y), (0.0, 10.0), launch_state, method="DOP853", rtol=RTOL, atol=ATOL, max_step=MAX_STEP, events=capture)
    assert len(swing.t_events[0]) == 1
    capture_time = float(swing.t_events[0][0])
    capture_state = np.asarray(swing.y_events[0][0], dtype=float)

    balance = solve_ivp(lambda t, y: rhs(t, y, balance_input(y)), (capture_time, capture_time + BALANCE_DURATION), capture_state, method="DOP853", rtol=RTOL, atol=ATOL, max_step=MAX_STEP)
    release_time = capture_time + BALANCE_DURATION
    release_state = np.asarray(balance.y[:, -1], dtype=float)

    pulse = solve_ivp(lambda t, y: rhs(t, y, d=pulse_input(t, release_time)), (release_time, release_time + PULSE_DURATION), release_state, method="DOP853", rtol=RTOL, atol=ATOL, max_step=MAX_STEP / 2)
    pulse_end_time = release_time + PULSE_DURATION
    pulse_end_state = np.asarray(pulse.y[:, -1], dtype=float)

    passive_end_time = pulse_end_time + PASSIVE_DURATION
    passive = solve_ivp(lambda t, y: rhs(t, y), (pulse_end_time, passive_end_time), pulse_end_state, method="DOP853", rtol=RTOL, atol=ATOL, max_step=MAX_STEP * 2.5)
    final_state = np.asarray(passive.y[:, -1], dtype=float)
    bottom_error = math.atan2(math.sin(final_state[0]), math.cos(final_state[0]))

    assert abs(capture_state[0] - (math.pi - CAPTURE_ANGLE)) < 1e-10
    assert abs(release_state[0] - math.pi) < 1e-5 and abs(release_state[1]) < 1e-5
    assert abs(bottom_error) < 5e-4 and abs(final_state[1]) < 2e-5

    result = {
        "parameters": {"m": M, "l": L, "g": G, "k": K, "theta0_rad": THETA0, "theta0_deg": math.degrees(THETA0), "capture_angle": CAPTURE_ANGLE, "balance_duration": BALANCE_DURATION, "pulse_amplitude": PULSE_AMPLITUDE, "pulse_duration": PULSE_DURATION, "passive_duration": PASSIVE_DURATION},
        "stable_lambda": stable_lambda,
        "launch_back_time": launch_time,
        "launch_state": launch_state.tolist(),
        "capture_time": capture_time,
        "capture_state": capture_state.tolist(),
        "release_time": release_time,
        "release_state": release_state.tolist(),
        "pulse_end_time": pulse_end_time,
        "pulse_end_state": pulse_end_state.tolist(),
        "passive_end_time": passive_end_time,
        "final_state": final_state.tolist(),
        "bottom_error_rad": bottom_error,
        "initial_energy": energy(launch_state),
        "final_energy": energy(final_state),
        "rtol": RTOL,
        "atol": ATOL,
        "max_step": MAX_STEP,
    }
    output = Path(__file__).with_name("revised_design_result.json")
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
