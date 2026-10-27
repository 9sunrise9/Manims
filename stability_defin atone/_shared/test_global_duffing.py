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
from duffing_global import energy, energy_contour, integrate, rhs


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
    delta, epsilon = conservative_scene.DELTA, conservative_scene.EPSILON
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
    samples = conservative_scene.SAMPLES
    dt = duration / (samples - 1)
    assert dt <= 0.01  # dense uniform sampling for smooth trail reveal

    energy_limit = conservative_scene.ENERGY_BOUND
    for initial in initials:
        _, states = integrate(initial, 0.0, duration, samples=samples)
        radii = np.linalg.norm(states, axis=1)
        # K={H<=h(delta)} is invariant; dense orbit samples check these
        # selected trajectories, not the theorem itself.
        assert energy(initial) <= energy_limit
        assert np.max([energy(state) for state in states]) <= energy_limit + 2e-7
        assert np.max(radii) <= np.sqrt(2 * energy_limit) + 2e-7
        assert np.max(radii) < epsilon

        # Duration covers at least one full revolution.  The four orbits differ
        # in size by a factor of five, so the return is judged against each
        # orbit's own diameter rather than one absolute tolerance.
        late = states[len(states) // 2 :]
        diameter = 2.0 * np.sqrt(2.0 * energy(np.asarray(initial)))
        assert np.min(np.linalg.norm(late - np.asarray(initial), axis=1)) < (
            2.0e-3 * diameter
        )

def test_conservative_field_is_pushed_forward_through_anisotropic_axes():
    """The drawn field is the exact image of the real one under the screen map.

    x_1 and x_2 carry different scales while the axes are centred on the frame
    origin, so the pushforward is the two basis vectors applied independently --
    a single isotropic scale, or a normalised direction, would draw a different
    vector field.  Checking the map's own derivative at a nontrivial state, plus
    its inverse, pins down the real pushforward.
    """
    axes = conservative_scene.build_axes()
    origin = axes.c2p(0.0, 0.0)
    basis_q = axes.c2p(1.0, 0.0) - origin
    basis_p = axes.c2p(0.0, 1.0) - origin
    scale_x, scale_y = basis_q[0], basis_p[1]
    assert scale_x > 0.0 and scale_y > 0.0
    assert abs(scale_x - scale_y) > 1.0e-3  # genuinely anisotropic
    # The two axes are carried independently: no cross terms in the screen map.
    assert abs(basis_q[1]) < 1.0e-12 and abs(basis_p[0]) < 1.0e-12

    state = np.array([2.3, -7.4])
    flow_field = conservative_scene.frame_rhs(axes, lambda z: rhs(0.0, z, 0.0))
    point = axes.c2p(float(state[0]), float(state[1]))
    drawn = flow_field(point)
    dq, dp = rhs(0.0, state, 0.0)
    assert np.allclose(drawn[:2], [scale_x * dq, scale_y * dp], rtol=1e-12, atol=1e-12)

    # The same value recovered as the derivative of the drawn position map, so
    # the vector is the image of the real flow and not merely scaled by hand.
    step = 1.0e-6
    ahead = axes.c2p(*(state + step * np.array([dq, dp])))
    finite_difference = (ahead - point) / step
    assert np.allclose(drawn[:2], finite_difference[:2], rtol=2e-6, atol=2e-6)

    # The screen map is invertible on the drawn plane: reading the state back
    # out through p2c returns the state the vector was evaluated at.
    assert np.allclose(axes.p2c(point), state, rtol=1e-12, atol=1e-12)
    # A shared scale would land somewhere else: the image is genuinely anisotropic.
    shared = scale_x * np.array([dq, dp])
    assert np.linalg.norm(drawn[:2] - shared) > 1.0e-3 * np.linalg.norm(shared)


def test_conservative_trajectories_stay_inside_the_drawn_view():
    """Every drawn trail stays inside the plotted q/p window, uncropped."""
    view_x, view_y = conservative_scene.VIEW_X, conservative_scene.VIEW_Y
    for initial in conservative_scene.INITIALS:
        _, states = integrate(initial, 0.0, conservative_scene.MODEL_DURATION,
                              samples=conservative_scene.SAMPLES)
        assert states[:, 0].min() > view_x[0] and states[:, 0].max() < view_x[1]
        assert states[:, 1].min() > view_y[0] and states[:, 1].max() < view_y[1]

def test_damped_far_orbits_lose_energy_and_end_visibly_nonzero():
    initials = damped_scene.INITIALS
    assert len(initials) >= 6

    old_starts = ((0.0, 8.0), (0.0, -9.0))
    added_starts = ((2.0, 8.0), (-2.0, 8.0), (2.0, -8.0), (-2.0, -8.0))
    for start in old_starts + added_starts:
        assert start in initials
    duration = damped_scene.MODEL_DURATION
    assert duration == 20
    # Equal x/y scale: one unit of the picture is one unit in both directions,
    # measured from the configured ranges rather than pinned display sizes.
    assert np.isclose(
        damped_scene.AXES_LENGTH[0]
        / (damped_scene.VIEW_X[1] - damped_scene.VIEW_X[0]),
        damped_scene.AXES_LENGTH[1]
        / (damped_scene.VIEW_Y[1] - damped_scene.VIEW_Y[0]),
    )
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
