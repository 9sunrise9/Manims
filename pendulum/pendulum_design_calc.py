#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reproducible pendulum design calculator.

Reproduces the current scene design independently of pendulum.py: a passive
downward launch is captured at the top, balanced, disturbed and decayed.
Every segment is integrated with DOP853 and the design result is written.

Author: OMP Poteto Mode
Modified: 2026-11-08
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

# Physical constants (must stay consistent with pendulum.py).
M = 1.0
L = 1.5
G = 9.81
K = 1.2

# Design values from the current downward-launch design brief.
THETA0 = math.radians(40.0)
OMEGA0 = -7.2
CAPTURE_ANGLE = 0.2
CAPTURE_THETA = -math.pi + CAPTURE_ANGLE
BALANCE_KP = 16.0
BALANCE_KD = 8.0
BALANCE_DURATION = 2.0
PULSE_AMPLITUDE = 0.5
PULSE_DURATION = 0.2
PASSIVE_DURATION = 26.0

RTOL = 1e-13
ATOL = 1e-15
MAX_STEP = 0.001


def rhs(t: float, state: np.ndarray, u: float = 0.0, d: float = 0.0) -> list[float]:
    """ml theta_ddot = -m g sin(theta) - k omega + u + d."""
    theta, omega = state
    theta_ddot = (-M * G * math.sin(theta) - K * omega + u + d) / (M * L)
    return [omega, theta_ddot]


def energy(theta: float, omega: float) -> float:
    """Generalized energy E = 0.5 m l omega^2 + m g (1 - cos(theta))."""
    return 0.5 * M * L * omega * omega + M * G * (1.0 - math.cos(theta))


def balance_input(theta: float, omega: float) -> float:
    """u = m g sin(theta) + k omega - m l (kp e + kd omega), wrapped e."""
    e = math.atan2(math.sin(theta - math.pi), math.cos(theta - math.pi))
    return M * G * math.sin(theta) + K * omega - M * L * (
        BALANCE_KP * e + BALANCE_KD * omega
    )



def main() -> None:
    launch_theta, launch_omega = THETA0, OMEGA0
    assert abs(launch_theta - THETA0) < 1e-12
    assert abs(launch_omega + 7.2) < 1e-12
    print(f"launch: theta0 = {launch_theta:.15f}, omega0 = {launch_omega:.15f}")

    def launch_rhs(t, state):
        return rhs(t, state, 0.0, 0.0)

    def capture_event(t, state):
        return math.cos(state[0]) + math.cos(CAPTURE_ANGLE)

    capture_event.terminal = True
    capture_event.direction = -1
    launch = solve_ivp(
        launch_rhs,
        (0.0, 30.0),
        [launch_theta, launch_omega],
        method="DOP853",
        dense_output=True,
        rtol=RTOL,
        atol=ATOL,
        max_step=MAX_STEP,
        events=capture_event,
    )
    assert len(launch.t_events[0]) > 0, "launch never captured"
    capture_time = float(launch.t_events[0][0])
    capture_state = np.asarray(launch.y_events[0][0], dtype=float)
    assert abs(capture_state[0] - CAPTURE_THETA) < 1e-9

    def balance_rhs(t, state):
        return rhs(t, state, balance_input(float(state[0]), float(state[1])), 0.0)

    balance_end_time = capture_time + BALANCE_DURATION
    balance = solve_ivp(
        balance_rhs,
        (capture_time, balance_end_time),
        capture_state,
        method="DOP853",
        dense_output=True,
        rtol=RTOL,
        atol=ATOL,
        max_step=MAX_STEP,
    )
    release_state = np.asarray(balance.y[:, -1], dtype=float)
    assert abs(release_state[0] + math.pi) < 1e-3
    assert abs(release_state[1]) < 1e-3

    def pulse_rhs(t, state):
        elapsed = t - balance_end_time
        d = 0.0
        if 0.0 <= elapsed < PULSE_DURATION:
            d = PULSE_AMPLITUDE * math.sin(math.pi * elapsed / PULSE_DURATION) ** 2
        return rhs(t, state, 0.0, d)

    pulse_end_time = balance_end_time + PULSE_DURATION
    pulse = solve_ivp(
        pulse_rhs,
        (balance_end_time, pulse_end_time),
        release_state,
        method="DOP853",
        dense_output=True,
        rtol=RTOL,
        atol=ATOL,
        max_step=MAX_STEP,
    )
    end_state = np.asarray(pulse.y[:, -1], dtype=float)
    end_time = pulse_end_time + PASSIVE_DURATION

    passive = solve_ivp(
        lambda t, state: rhs(t, state, 0.0, 0.0),
        (pulse_end_time, end_time),
        end_state,
        method="DOP853",
        dense_output=True,
        rtol=RTOL,
        atol=ATOL,
        max_step=MAX_STEP,
    )
    final_state = np.asarray(passive.y[:, -1], dtype=float)
    assert abs(final_state[0]) < 1e-3
    assert abs(final_state[1]) < 1e-3

    print(f"capture: time = {capture_time}, theta = {capture_state[0]}, omega = {capture_state[1]}")
    print(f"release: time = {balance_end_time}, theta = {release_state[0]}, omega = {release_state[1]}")
    print(f"end: time = {end_time}, theta = {final_state[0]}, omega = {final_state[1]}")

    result = {
        "theta0": launch_theta,
        "omega0": launch_omega,
        "m": M,
        "l": L,
        "g": G,
        "k": K,
        "capture_angle": CAPTURE_ANGLE,
        "capture_time": capture_time,
        "capture_theta": float(capture_state[0]),
        "capture_omega": float(capture_state[1]),
        "balance_duration": BALANCE_DURATION,
        "balance_kp": BALANCE_KP,
        "balance_kd": BALANCE_KD,
        "release_time": balance_end_time,
        "release_theta": float(release_state[0]),
        "release_omega": float(release_state[1]),
        "pulse_end_time": pulse_end_time,
        "end_time": end_time,
        "end_theta": float(final_state[0]),
        "end_omega": float(final_state[1]),
    }
    out_path = Path(__file__).resolve().parent / "revised_design_result.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\nResults written to {out_path}")


if __name__ == "__main__":
    main()
