"""Duffing models and exact energy-contour geometry shared by scenes/tests."""
from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp


def rhs(t: float, state: np.ndarray, gamma: float) -> np.ndarray:
    q, p = state
    return np.array((p, -q - 3.0 * q**3 - gamma * p), dtype=float)


def energy(state: np.ndarray) -> float:
    q, p = state
    return 0.5 * p*p + 0.5 * q*q + 0.75 * q**4


def energy_contour(level: float, *, samples: int = 601) -> np.ndarray:
    """Return one ordered, closed polyline approximating H=level, without chords.

    Turning points solve .5*q² + .75*q⁴ = level; sampling includes both
    turning points, and the lower branch is traversed in reverse order.
    """
    if level <= 0 or samples < 3:
        raise ValueError("level must be positive and samples must be >= 3")
    qmax = np.sqrt((-1.0 + np.sqrt(1.0 + 12.0 * level)) / 3.0)
    q = np.linspace(-qmax, qmax, samples)
    p2 = 2.0 * (level - 0.5*q*q - 0.75*q**4)
    if np.any(p2 < -1e-12):
        raise ArithmeticError("turning-point calculation produced invalid energy geometry")
    p = np.sqrt(np.maximum(p2, 0.0))
    p[[0, -1]] = 0.0
    upper = np.column_stack((q, p))
    lower = np.column_stack((q[::-1], -p[::-1]))
    return np.vstack((upper, lower, upper[:1]))


def integrate(initial: tuple[float, float], gamma: float, duration: float, *, samples: int = 1201):
    """Integrate a real orbit densely and deterministically over [0,duration]."""
    times = np.linspace(0.0, duration, samples)
    result = solve_ivp(lambda t, z: rhs(t, z, gamma), (0.0, duration), initial,
                       method="DOP853", t_eval=times, rtol=2e-11, atol=2e-13)
    if not result.success:
        raise RuntimeError(result.message)
    return result.t, result.y.T
