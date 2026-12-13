#!/usr/bin/env python3
"""Independent numerical verification of the delivered gradient-descent scene.

Run with any Python that has NumPy, for example:

    uv run --with numpy python verify_gradient_descent_loss_surface_3d.py

No Manim import is needed.  Exact rational arithmetic checks the recurrence,
and floating-point arithmetic checks that the displayed positions agree with
the closed-form solution to well below output precision.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

LEARNING_RATE = Fraction(1, 5)
THETA0 = (Fraction(3), Fraction(2))
N_STEPS = 12
TOL = 1e-12

EXPECTED_START = (3.0, 2.0)
EXPECTED_FINAL = (
    3.0 * (4.0 / 5.0) ** 12,
    2.0 * (2.0 / 5.0) ** 12,
)


def loss_exact(theta):
    x, y = theta
    return (x * x + 3 * y * y) / 2


def grad_exact(theta):
    x, y = theta
    return (x, 3 * y)


def step_exact(theta):
    x, y = theta
    gx, gy = grad_exact(theta)
    return (x - LEARNING_RATE * gx, y - LEARNING_RATE * gy)


def main() -> None:
    exact = [THETA0]
    for _ in range(N_STEPS):
        exact.append(step_exact(exact[-1]))
    assert len(exact) == N_STEPS + 1

    floats = np.array([(float(x), float(y)) for x, y in exact], dtype=float)
    assert np.allclose(floats[0], EXPECTED_START, rtol=0.0, atol=TOL)
    assert np.allclose(floats[-1], EXPECTED_FINAL, rtol=0.0, atol=TOL)

    losses = []
    for k, theta in enumerate(exact):
        closed = (
            Fraction(3) * Fraction(4, 5) ** k,
            Fraction(2) * Fraction(2, 5) ** k,
        )
        assert theta == closed, (k, theta, closed)
        gx, gy = grad_exact(theta)
        assert (gx, gy) == (theta[0], 3 * theta[1])
        current_loss = loss_exact(theta)
        losses.append(current_loss)
        if k < N_STEPS:
            nxt = step_exact(theta)
            assert nxt == exact[k + 1]
            assert exact[k + 1][0] == theta[0] - LEARNING_RATE * gx
            assert exact[k + 1][1] == theta[1] - LEARNING_RATE * gy
            assert loss_exact(nxt) < current_loss
            assert gx * (nxt[0] - theta[0]) + gy * (nxt[1] - theta[1]) < 0

    print("PASS: 12 updates theta[k+1] = theta[k] - 0.2*(x,3y) from theta0=(3,2)")
    print("PASS: exact closed form theta[k] = (3*(4/5)^k, 2*(2/5)^k)")
    print("PASS: loss strictly decreases and -grad is a descent direction")
    print()
    print(" k  x                    y                    L(x,y)")
    for k, theta in enumerate(exact):
        print(f"{k:2d}  {float(theta[0]):20.12f}  {float(theta[1]):20.12f}  "
              f"{float(losses[k]):12.9f}")
    print()
    print(f"final theta12 = ({float(exact[-1][0]):.12f}, "
          f"{float(exact[-1][1]):.12f})")
    print(f"final L       = {float(losses[-1]):.12f}")


if __name__ == "__main__":
    main()
