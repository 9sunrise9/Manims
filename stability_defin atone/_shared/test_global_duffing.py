"""Numerical behavior contracts for the real global Duffing models."""
from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

SHARED = Path(__file__).resolve().parent
sys.path.insert(0, str(SHARED.parent / "global_stability"))
sys.path.insert(0, str(SHARED.parent / "global_asymptotic_stability"))
import global_stability as conservative_scene
import global_asymptotic_stability as damped_scene
from duffing_global import energy, energy_contour, integrate


def test_energy_contour_is_ordered_closed_and_on_requested_level():
    for level in (0.25, 0.75, 1.5, 2.4):
        points = energy_contour(level, samples=1201)
        values = np.array([energy(point) for point in points])
        assert np.all(np.isfinite(points))
        assert np.allclose(points[0], points[-1], atol=0, rtol=0)
        assert np.max(np.abs(values - level)) < 2e-5
        upper, lower = points[:1201], points[1201:-1]
        assert np.all(np.diff(upper[:, 0]) > 0)
        assert np.all(np.diff(lower[:, 0]) < 0)
        assert upper[0, 1] == upper[-1, 1] == 0
        assert lower[0, 1] == lower[-1, 1] == 0
        # Branch joins are only at turning points, never across a horizontal chord.
        assert np.allclose(upper[-1], lower[0])
        assert np.allclose(lower[-1], upper[0])


def test_conservative_far_initial_orbits_respect_global_stability_bounds():
    initials = conservative_scene.INITIALS
    assert initials == ((3.0, 9.0), (0.0, -6.0))
    delta, epsilon = conservative_scene.DELTA, conservative_scene.EPSILON
    assert conservative_scene.ENERGY_BOUND == 7550.0
    assert conservative_scene.FIELD_CELL == (2.60, 1.55)
    assert conservative_scene.FIELD_JITTER == 0.26
    assert all(np.linalg.norm(initial) < delta for initial in initials)

    # Compare against the previous local display limits, not the new detail view.
    old_view = ((-3.12, 3.12), (-2.4, 2.4))
    for q, p in initials:
        assert (
            abs(q) > max(abs(value) for value in old_view[0])
            or abs(p) > max(abs(value) for value in old_view[1])
        )

    alpha_delta = np.sqrt(delta**2 + 1.5 * delta**4)
    assert alpha_delta < epsilon

    duration = conservative_scene.MODEL_DURATION
    assert duration == 2.2
    for initial in initials:
        _, states = integrate(initial, 0.0, duration, samples=1201)
        radii = np.linalg.norm(states, axis=1)
        # K={H<=h(delta)} is invariant; dense orbit samples check these
        # selected trajectories, not the theorem itself.
        energy_limit = conservative_scene.ENERGY_BOUND
        assert energy(initial) <= energy_limit
        assert np.max([energy(state) for state in states]) <= energy_limit + 2e-7
        assert np.max(radii) <= np.sqrt(2 * energy_limit) + 2e-7
        assert np.max(radii) < epsilon


def test_damped_far_orbits_lose_energy_and_end_visibly_nonzero():
    initials = damped_scene.INITIALS
    assert len(initials) >= 6
    old_starts = ((0.0, 8.0), (0.0, -9.0))
    added_starts = ((2.0, 8.0), (-2.0, 8.0), (2.0, -8.0), (-2.0, -8.0))
    for start in old_starts + added_starts:
        assert start in initials
    duration = damped_scene.MODEL_DURATION
    assert duration == 20
    assert damped_scene.VIEW_X == (-13.0, 13.0)
    assert damped_scene.VIEW_Y == (-10.0, 10.0)
    assert damped_scene.AXES_LENGTH == (11.7, 9.0)
    assert np.isclose(
        damped_scene.AXES_LENGTH[0] / 26.0,
        damped_scene.AXES_LENGTH[1] / 20.0,
    )
    assert damped_scene.FIELD_CELL == (2.60, 1.55)
    assert damped_scene.FIELD_JITTER == 0.26
    # Compare against the previous local display limits, not the new detail view.
    old_view = ((-3.12, 3.12), (-2.4, 2.4))
    for q, p in initials:
        assert (
            abs(q) > max(abs(value) for value in old_view[0])
            or abs(p) > max(abs(value) for value in old_view[1])
        )
        # yet inside configured current axes
        assert damped_scene.VIEW_X[0] <= q <= damped_scene.VIEW_X[1]
        assert damped_scene.VIEW_Y[0] <= p <= damped_scene.VIEW_Y[1]

    for q, p in initials:
        times, states = integrate((q, p), 1.0, duration, samples=1201)
        energies = np.array([energy(state) for state in states])
        assert np.all(np.diff(energies) < 1e-8)
        assert energies[-1] < energies[0]
        assert np.linalg.norm(states[-1]) > 0
        assert times[-1] == duration

        # endpoint center strictly within the rendered origin-dot
        # state-space radius so it visually enters marker while math nonzero
        dot_state_radius = (
            damped_scene.R_ORIGIN / (damped_scene.AXES_LENGTH[0] / 26.0)
        )
        assert np.linalg.norm(states[-1]) < dot_state_radius


def test_damped_orbit_converges_and_remains_energy_bounded():
    initial = (0.0, -2.0)
    _, states = integrate(initial, 1.0, 60.0, samples=6001)
    energies = np.array([energy(z) for z in states])
    assert np.all(np.diff(energies) <= 2e-9)
    assert np.max(np.linalg.norm(states, axis=1)) <= np.sqrt(2 * energies[0]) + 1e-9
    assert 0 < np.linalg.norm(states[-1]) < 1e-5
    assert energies[-1] < energies[0] * 1e-8
