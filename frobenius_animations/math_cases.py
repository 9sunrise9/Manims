"""Exact rank-two distributions used by both Frobenius animation films.

All functions operate in model coordinates ``(x, y, z)`` and return NumPy
arrays.  The scene modules import this file without depending on Manim.
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np

ArrayLike = Sequence[float] | np.ndarray


def _point(point: ArrayLike) -> np.ndarray:
    return np.asarray(point, dtype=float)


def case_a_X(point: ArrayLike) -> np.ndarray:
    """X=(1,0,y)."""
    _, y, _ = _point(point)
    return np.array([1.0, 0.0, y])


def case_a_Y(point: ArrayLike) -> np.ndarray:
    """Y=(0,exp(x),x exp(x))."""
    x, _, _ = _point(point)
    ex = np.exp(x)
    return np.array([0.0, ex, x * ex])


def case_a_bracket(point: ArrayLike) -> np.ndarray:
    """[X,Y]=Y under the convention DY X-DX Y."""
    return case_a_Y(point)


def case_a_omega(point: ArrayLike) -> np.ndarray:
    """Annihilator omega=(-y,-x,1) for the saddle z=xy."""
    x, y, _ = _point(point)
    return np.array([-y, -x, 1.0])


def case_b_X(point: ArrayLike) -> np.ndarray:
    """X=(1,0,0)."""
    return np.array([1.0, 0.0, 0.0])


def case_b_Y(point: ArrayLike) -> np.ndarray:
    """Y=(0,1,x)."""
    x, _, _ = _point(point)
    return np.array([0.0, 1.0, x])


def case_b_bracket(point: ArrayLike) -> np.ndarray:
    """[X,Y]=(0,0,1), transverse to the rank-two distribution."""
    return np.array([0.0, 0.0, 1.0])


def case_b_omega(point: ArrayLike) -> np.ndarray:
    """Annihilator omega=(0,-x,1) for the non-involutive distribution."""
    x, _, _ = _point(point)
    return np.array([0.0, -x, 1.0])


def numerical_jacobian(vector_field: Callable[[ArrayLike], np.ndarray], point: ArrayLike, step: float = 1e-6) -> np.ndarray:
    """Central-difference Jacobian with columns ordered x,y,z."""
    p = _point(point)
    jac = np.empty((3, 3), dtype=float)
    for axis in range(3):
        delta = np.zeros(3)
        delta[axis] = step
        jac[:, axis] = (vector_field(p + delta) - vector_field(p - delta)) / (2.0 * step)
    return jac


def vector_rank(first: ArrayLike, second: ArrayLike, tol: float = 1e-10) -> int:
    return int(np.linalg.matrix_rank(np.column_stack((_point(first), _point(second))), tol=tol))


def annihilates(covector: ArrayLike, vector: ArrayLike, tol: float = 1e-10) -> bool:
    return bool(abs(float(np.dot(_point(covector), _point(vector)))) <= tol)


def flow_segment(case: str, step: int, start: ArrayLike, tau: float) -> np.ndarray:
    """Exact endpoint for one of X,Y,-X,-Y flow segments.

    ``step`` is 0,1,2,3 for X,Y,-X,-Y.  The negative legs use the
    corresponding exact vector-field flow for time ``-tau``.
    """
    p = _point(start).copy()
    sign = 1.0 if step in (0, 1) else -1.0
    direction = step % 2
    if case == "A":
        x, y, z = p
        if direction == 0:
            return np.array([x + sign * tau, y, z + sign * tau * y])
        ex = np.exp(x)
        return np.array([x, y + sign * tau * ex, z + sign * tau * x * ex])
    if case == "B":
        x, y, z = p
        if direction == 0:
            return np.array([x + sign * tau, y, z])
        return np.array([x, y + sign * tau, z + sign * tau * x])
    raise ValueError(f"unknown case {case!r}")


def four_step_endpoints(case: str, epsilon: float, start: ArrayLike = (0.0, 0.0, 0.0)) -> list[np.ndarray]:
    points = [_point(start).copy()]
    for step in range(4):
        points.append(flow_segment(case, step, points[-1], epsilon))
    return points


def surface_a(u: float, v: float) -> np.ndarray:
    return np.array([float(u), float(v), float(u) * float(v)])


def surface_a_tangents(u: float, v: float) -> tuple[np.ndarray, np.ndarray]:
    return np.array([1.0, 0.0, float(v)]), np.array([0.0, 1.0, float(u)])


def candidate_surface_I(u: float, v: float) -> np.ndarray:
    return surface_a(u, v)


def candidate_surface_II(u: float, v: float) -> np.ndarray:
    return np.array([float(u), float(v), 0.0])


def candidate_tangent_vectors(candidate: str, u: float, v: float) -> tuple[np.ndarray, np.ndarray]:
    if candidate == "I":
        return surface_a_tangents(u, v)
    if candidate == "II":
        return np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
    raise ValueError(f"unknown candidate {candidate!r}")


def path_a_x_first(a: float, v: float) -> np.ndarray:
    """X-first path endpoint, with actual Y time v exp(-a)."""
    return flow_segment('A', 1, (a, 0, 0), v * np.exp(-a))


def path_a_y_first(u: float, b: float) -> np.ndarray:
    """Y-first path endpoint, followed by X time u."""
    return flow_segment('A', 0, (0, b, 0), u)


def path_b_x_first(a: float, v: float) -> np.ndarray:
    return flow_segment('B', 1, (a, 0, 0), v)


def path_b_y_first(u: float, b: float) -> np.ndarray:
    return flow_segment('B', 0, (0, b, 0), u)


def velocity_in_distribution(vector: ArrayLike, case: str, point: ArrayLike, tol: float = 1e-9) -> bool:
    p = _point(point)
    v = _point(vector)
    if case == "A":
        return annihilates(case_a_omega(p), v, tol)
    if case == "B":
        return annihilates(case_b_omega(p), v, tol)
    raise ValueError(f"unknown case {case!r}")
