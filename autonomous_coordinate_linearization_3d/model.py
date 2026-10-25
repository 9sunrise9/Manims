"""Exact model and sampled geometry for the autonomous coordinate animation."""
from __future__ import annotations

import numpy as np

A = -np.eye(3)
A.setflags(write=False)


CHART_BETA = 0.4
PATH_END_TIME = 6.0
PATH_SAMPLE_COUNT = 1201
#: Grid lines are long source segments that ``H_s`` bends strongly, so
#: they are sampled finely enough that the drawn chords stay sub-pixel
#: accurate where they cross the frame (measured worst in-frame chord
#: error 0.6 px at 1201 samples, 3.3 px at 481).
GRID_LINE_SAMPLE_COUNT = 1201
AXIS_SAMPLE_COUNT = 801
#: Background coordinate grid: three mutually perpendicular planes that
#: meet at the corner ``(C, C, C)`` with ``C = GRID_PLANE_OFFSET``.  The
#: corner carries a floor (``x3 = C``) and two rear walls (``x1 = C`` and
#: ``x2 = C``); no plane at positive coordinate values is drawn, so the
#: three drawn planes are exactly the three faces of a cube corner that
#: face the camera.  This replaces the earlier full volumetric net, whose
#: crossing lines overlapped into a grey haze and hid the depth cue the
#: scene needs.
#:
#: The plane offset is decoupled from the lattice spacing and from the
#: line extents.  Every plane carries the same one-dimensional source
#: lattice of ``GRID_LEVELS`` values spaced ``GRID_STEP`` apart, and every
#: grid line runs the full ``[GRID_LOW, GRID_HIGH]`` span along its own
#: axis.  Both the lattice and the span were measured against the actual
#: ``H_s`` and camera, so the projected grid fills the delivered frame at
#: every chart value: the negative direction is stretched much further
#: than the positive one because ``H_s`` throws the far negative source
#: half deep behind the camera and the positive half far off to the side
#: as the chart bends.  Source points outside the viewport are simply
#: clipped by the raster border; the grid is never shrunk to keep them in.
#: The corner value ``C`` is a lattice value, so the corner lines shared
#: by two faces are emitted once each and the corner reads as the meeting
#: of a floor and two walls inside the larger net.
#:
#: The grid is left as a set of source polylines only; the chart homotopy
#: ``H_s`` transports every one of them, exactly like the axes and the
#: orbits.
GRID_PLANE_OFFSET = -1.2
GRID_STEP = 1.2
GRID_LOW = -42.0
GRID_HIGH = 19.2
GRID_LEVELS = int(round((GRID_HIGH - GRID_LOW) / GRID_STEP)) + 1
#: The source values that carry the grid lines on each axis.  The lattice
#: starts at ``GRID_LOW``, so it contains the origin, the plane offset
#: ``GRID_PLANE_OFFSET`` and ``GRID_HIGH`` exactly.
GRID_INDEX_VALUES = tuple(
    tuple(GRID_LOW + GRID_STEP * np.arange(GRID_LEVELS))
    for _ in range(3)
)

#: Physical coordinate-axis segments whose chart images are the drawn axes.
#: Every span is symmetric about the origin, so each axis is drawn with an
#: equal positive and negative arm.  The spans reach beyond the viewport,
#: so the visible shaft is clipped at the frame edge and the arrowhead
#: sits at the positive end of the *visible* run, always on the
#: increasing-coordinate side.
AXIS_SPANS = ((-6.0, 6.0), (-6.0, 6.0), (-6.0, 6.0))


def phi(x):
    """Return ``Phi(x)`` for one state or any batch with final dimension 3."""
    x = np.asarray(x, dtype=float)
    x1, x2, x3 = x[..., 0], x[..., 1], x[..., 2]
    z2 = x2 + x1 * x1
    return np.stack((x1, z2, x3 + 2.0 * x1 * z2), axis=-1)


def phi_inv(z):
    """Return the inverse image of one design state or a batch of states."""
    z = np.asarray(z, dtype=float)
    z1, z2, z3 = z[..., 0], z[..., 1], z[..., 2]
    return np.stack((z1, z2 - z1 * z1, z3 - 2.0 * z1 * z2), axis=-1)


def D_phi(x):
    """Jacobian of ``Phi`` with output shape ``(..., 3, 3)``."""
    x = np.asarray(x, dtype=float)
    x1, x2 = x[..., 0], x[..., 1]
    jacobian = np.zeros(x.shape[:-1] + (3, 3), dtype=float)
    jacobian[..., 0, 0] = 1.0
    jacobian[..., 1, 0] = 2.0 * x1
    jacobian[..., 1, 1] = 1.0
    jacobian[..., 2, 0] = 2.0 * x2 + 6.0 * x1 * x1
    jacobian[..., 2, 1] = 2.0 * x1
    jacobian[..., 2, 2] = 1.0
    return jacobian


def autonomous_rhs(x):
    """Nonlinear autonomous vector field conjugate to ``zdot = -z``.

    The design system is the fully stable linear system ``z_dot = A z``
    with ``A = -I``.  Pushing it back through the chart ``z = Phi(x)``
    gives the exact physical field

        f(x) = [D Phi(x)]^{-1} (-Phi(x)),

    which expands to

        x1_dot = -x1
        x2_dot = -x2 + x1^2
        x3_dot = -x3 + 2 x1 (x2 + x1^2)

    Note that the pushforward is by the **Jacobian** ``D Phi``, not by
    ``Phi`` itself: the coordinate change is nonlinear, so the inverse
    Jacobian enters.  The field obeys ``D Phi(x) f(x) = A Phi(x)``
    exactly.
    """
    x = np.asarray(x, dtype=float)
    x1, x2, x3 = x[..., 0], x[..., 1], x[..., 2]
    x2_plus_square = x2 + x1 * x1
    return np.stack((
        -x1,
        -x2 + x1 * x1,
        -x3 + 2.0 * x1 * x2_plus_square,
    ), axis=-1)


def chart_lambda(s):
    """Interior x2-axis bend, zero at both endpoints of the homotopy."""
    s = float(s)
    return 16.0 * CHART_BETA * s * s * (1.0 - s) ** 2


def H_s(x, s):
    """The approved global chart homotopy, supporting scalar or batched states."""
    x = np.asarray(x, dtype=float)
    s = float(s)
    x1, x2, x3 = x[..., 0], x[..., 1], x[..., 2]
    q2 = x2 + s * x1 * x1
    q3 = (x3 + 2.0 * s * x1 * (x2 + x1 * x1)
          + chart_lambda(s) * x2 * x2)
    return np.stack((x1, q2, q3), axis=-1)


def H_s_inv(q, s):
    """Exact triangular inverse of :func:`H_s`."""
    q = np.asarray(q, dtype=float)
    s = float(s)
    q1, q2, q3 = q[..., 0], q[..., 1], q[..., 2]
    x1 = q1
    x2 = q2 - s * x1 * x1
    x2_plus_square = q2 + (1.0 - s) * x1 * x1
    x3 = (q3 - 2.0 * s * x1 * x2_plus_square
          - chart_lambda(s) * x2 * x2)
    return np.stack((x1, x2, x3), axis=-1)


def D_H_s(x, s):
    """Jacobian of ``H_s`` with output shape ``(..., 3, 3)``."""
    x = np.asarray(x, dtype=float)
    s = float(s)
    x1, x2 = x[..., 0], x[..., 1]
    lam = chart_lambda(s)
    jacobian = np.zeros(x.shape[:-1] + (3, 3), dtype=float)
    jacobian[..., 0, 0] = 1.0
    jacobian[..., 1, 0] = 2.0 * s * x1
    jacobian[..., 1, 1] = 1.0
    jacobian[..., 2, 0] = 2.0 * s * x2 + 6.0 * s * x1 * x1
    jacobian[..., 2, 1] = 2.0 * s * x1 + 2.0 * lam * x2
    jacobian[..., 2, 2] = 1.0
    return jacobian
#: Initial design directions of the four exact trajectories of the same
#: linear system ``z_dot = -z``.  Every direction is an exact straight ray
#: of the design system, because ``A = -I`` makes *every* direction an
#: eigendirection; the physical chart ``x`` makes all four orbits curved,
#: since ``Phi`` is nonlinear and every direction has a non-zero ``z1``.
#:
#: The first two and the last direction are three vertices of the regular
#: tetrahedron.  The third direction is deliberately **not** the fourth
#: tetrahedral vertex ``(-1, -1, -1)``: that vertex lies close to the
#: camera viewing direction of the delivered three-quarter shot, so its
#: ray projected to a very short on-screen stub (the "gold ray end-on"
#: defect).  The replacement ``(2, 0, -2)`` has a larger ``z1`` magnitude
#: than the tetrahedral vertices and therefore an even more strongly
#: curved physical orbit, while projecting at full length and staying
#: clearly separated from the other three rays.
TRAJECTORY_DIRECTIONS = np.array([
    (1.0, -1.0, 1.0),
    (-1.0, 1.0, 1.0),
    (2.0, 0.0, -2.0),
    (1.0, 1.0, -1.0),
])
TRAJECTORY_DIRECTIONS.setflags(write=False)

#: Positive amplitudes of the four initial directions, one per orbit.  Each
#: amplitude is fitted individually against the actual inverse chart
#: ``Phi_inv`` and the delivered camera: it carries the physical start as
#: far out into the outer frame band as possible while the complete
#: marker dot stays inside the frame at every sampled chart value.
#: Because the four directions project differently, a single common
#: amplitude either clumps the starts near the centre or pushes one of
#: them out of the frame; the per-orbit values avoid both.  The quadratic
#: term of ``Phi_inv`` stays clearly visible, so the physical orbits are
#: genuinely curved rather than almost straight.  The physical start of
#: each trajectory is always ``Phi_inv(k_j * v_j)``; the amplitudes scale
#: the design state, never the physical one.
TRAJECTORY_AMPLITUDES = np.array([1.05, 1.12, 0.99, 1.14])

#: Initial design states of the four exact trajectories.
TRAJECTORY_INITIAL_Z = TRAJECTORY_AMPLITUDES[:, None] * TRAJECTORY_DIRECTIONS
TRAJECTORY_INITIAL_Z.setflags(write=False)


def _trajectory_design_states(t):
    """Closed-form design states of the four trajectories.

    ``t`` is any array of model times.  The result carries the trajectory
    index first and the coordinate index last, so a scalar time gives a
    ``(4, 3)`` block and an array of times gives ``(4, *t.shape, 3)``.
    With ``r = exp(-t)`` every orbit is the exact solution
    ``z(t) = r * k_j * v_j`` of ``z_dot = -z``; nothing here is
    integrated numerically.
    """
    t = np.asarray(t, dtype=float)
    radius = np.exp(-t)
    states = (TRAJECTORY_AMPLITUDES[:, None, None]
              * TRAJECTORY_DIRECTIONS[:, None, :]
              * radius.reshape((1,) + radius.shape + (1,)))
    if t.ndim == 0:
        return states[:, 0, :]
    return states


def trajectory_z_states(t):
    """Design states of the four exact trajectories at model time(s) ``t``."""
    return _trajectory_design_states(t)


def trajectory_x_states(t):
    """Physical states of the four exact trajectories at model time(s) ``t``."""
    return phi_inv(trajectory_z_states(t))


def special_mode_state(t):
    """Exact physical orbit of the first tetrahedral direction.

    With ``r = exp(-t)`` this is ``Phi_inv(k_0 (1, -1, 1) r)``, i.e.
    ``(k_0 r, -k_0 r - k_0^2 r^2, k_0 r + 2 k_0^2 r^2)``.  It is curved
    in ``x`` because ``Phi`` is nonlinear, and its design image is the
    exact straight ray ``k_0 (1, -1, 1) r``.
    """
    t = np.asarray(t, dtype=float)
    rho = np.exp(-t)
    k0 = float(TRAJECTORY_AMPLITUDES[0])
    return np.stack((k0 * rho,
                     -k0 * rho - k0 * k0 * rho * rho,
                     k0 * rho + 2.0 * k0 * k0 * rho * rho), axis=-1)

def _sampled_lines(specifications, sample_count):
    """Build a read-only ``(line, sample, xyz)`` array from line endpoints."""
    fractions = np.linspace(0.0, 1.0, sample_count)
    lines = np.asarray([
        start[None, :] + fractions[:, None] * (end - start)[None, :]
        for start, end in specifications
    ], dtype=float)
    lines.setflags(write=False)
    return lines


def panel_state_rhs(s, x):
    """Frozen-chart right-hand side of the intermediate equation panel.

    For chart parameter ``s`` and physical state ``x``, the displayed system
    is the pushforward ``q_dot = D H_s(x) f(x)`` of the exact physical field,
    written with ``z = Phi(x)`` and ``x = H_s^{-1}(q)`` substituted into it.
    The chart is held fixed: no ``d_s H_s * s_dot`` term appears, so ``s``
    enters only through the coordinate conversion.  At ``s = 1`` the field
    reduces exactly to ``z_dot = -z`` and at ``s = 0`` to the physical
    system ``x_dot = f(x)``.
    """
    x = np.asarray(x, dtype=float)
    s = float(s)
    z = phi(x)
    z1, z2, z3 = z[..., 0], z[..., 1], z[..., 2]
    x1, x2, x3 = x[..., 0], x[..., 1], x[..., 2]
    lam = chart_lambda(s)
    return np.stack((
        -z1,
        -z2 + 2.0 * (1.0 - s) * z1 * z1,
        -(z3 - 2.0 * x1 * z2) + 2.0 * x1 * z2 * (1.0 - 2.0 * s)
        + 2.0 * lam * x2 * (2.0 * z1 * z1 - z2),
    ), axis=-1)


def _build_grid_sources():
    """The three grid faces of the background coordinate grid.

    Each face is a plane at ``x1``, ``x2`` or ``x3`` equal to
    ``GRID_PLANE_OFFSET`` carrying a square lattice of
    :data:`GRID_INDEX_VALUES`, and every face line runs the full
    ``[GRID_LOW, GRID_HIGH]`` span along its own axis instead of ending at
    the corner.  A corner line shared by two faces is emitted once.
    """
    levels = np.asarray(GRID_INDEX_VALUES[0], dtype=float)
    corner = float(GRID_PLANE_OFFSET)
    low = float(GRID_LOW)
    high = float(GRID_HIGH)
    specifications = []
    seen = set()

    def add(start, end):
        key = (tuple(np.round(start, 12)), tuple(np.round(end, 12)))
        if key in seen or (key[1], key[0]) in seen:
            return
        seen.add(key)
        specifications.append((np.asarray(start, dtype=float),
                               np.asarray(end, dtype=float)))

    # Floor (x3 = C): one family along x1, one along x2.
    for value in levels:
        add((low, value, corner), (high, value, corner))
        add((value, low, corner), (value, high, corner))
    # Rear wall x1 = C: one family along x2, one along x3.
    for value in levels:
        add((corner, low, value), (corner, high, value))
        add((corner, value, low), (corner, value, high))
    # Rear wall x2 = C: one family along x1, one along x3.
    for value in levels:
        add((low, corner, value), (high, corner, value))
        add((value, corner, low), (value, corner, high))
    return _sampled_lines(specifications, GRID_LINE_SAMPLE_COUNT)


_GRID_SOURCES = _build_grid_sources()


def grid_sources():
    """Return source polylines for the background coordinate grid.

    The result is the floor plane plus the two rear wall planes, each
    spanning the full ``[GRID_LOW, GRID_HIGH]`` interval, with every corner line shared
    by two faces emitted once.
    """
    return tuple(_GRID_SOURCES)


def mapped_grid(s):
    """Map every grid source point through the same chart ``H_s``."""
    return tuple(H_s(_GRID_SOURCES, s))


def _build_axis_sources():
    parameters = tuple(np.linspace(low, high, AXIS_SAMPLE_COUNT)
                       for low, high in AXIS_SPANS)
    sources = np.zeros((3, AXIS_SAMPLE_COUNT, 3), dtype=float)
    sources[0, :, 0] = parameters[0]
    sources[1, :, 1] = parameters[1]
    sources[2, :, 2] = parameters[2]
    sources.setflags(write=False)
    return sources


_AXIS_SOURCES = _build_axis_sources()


def axis_sources():
    """Return the three sampled physical coordinate axes."""
    return tuple(_AXIS_SOURCES)


def mapped_axes(s):
    """Map all three physical axes through the same chart ``H_s``."""
    return tuple(H_s(_AXIS_SOURCES, s))


_SPECIAL_MODE_PATH = special_mode_state(
    np.linspace(0.0, PATH_END_TIME, PATH_SAMPLE_COUNT))
_SPECIAL_MODE_PATH.setflags(write=False)


def special_mode_path_samples():
    """Return 1,201 exact samples of the full physical orbit on ``[0, 6]``."""
    return _SPECIAL_MODE_PATH


def mapped_path(s):
    """Return the complete sampled orbit mapped by ``H_s``."""
    return H_s(_SPECIAL_MODE_PATH, s)


def mapped_marker(s, t):
    """Return the orbit's state marker in chart ``H_s`` at model time ``t``."""
    return H_s(special_mode_state(t), s)


_PATH_TIMES = np.linspace(0.0, PATH_END_TIME, PATH_SAMPLE_COUNT)
_TRAJECTORY_PATHS = trajectory_x_states(_PATH_TIMES)
_TRAJECTORY_PATHS.setflags(write=False)


def trajectory_path_samples():
    """Return the four complete physical orbits sampled on ``[0, 6]``.

    The result has shape ``(4, 1201, 3)``: trajectory index first, then the
    1,201 equally spaced model times, then the physical coordinates.
    """
    return _TRAJECTORY_PATHS


def mapped_trajectories(s):
    """Return all four sampled orbits mapped through the chart ``H_s``."""
    return H_s(_TRAJECTORY_PATHS, s)


def mapped_markers(s, t):
    """Return the four state markers in chart ``H_s`` at model time ``t``."""
    return H_s(trajectory_x_states(t), s)
