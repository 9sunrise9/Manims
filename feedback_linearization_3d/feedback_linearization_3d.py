#!/usr/bin/env python3
"""3-D closed-loop feedback linearization, seen through a coordinate chart.

The plant (relative degree three, output ``y = x1``) is

    xdot1 = x1**2 + x2, xdot2 = x3, xdot3 = u,   y = x1,

and the design coordinates ``z = Phi(x) = (x1, x2 + x1**2, x3 + 2 x1 (x2 + x1**2))``
turn the closed loop into the linear system ``zdot = A z`` with
``A = [[0, 1, 0], [0, 0, 1], [-2, -4, -3]]``.

The video is a single continuous deformation from the physical chart to the
design chart, ``q = H_s(x)`` with the plain linear blend

    H_s(x) = (1-s) x + s Phi(x),    s in [0,1],

so the endpoints are exact: ``H_0 = id`` and ``H_1 = Phi``.  There is no
extra, purely visual term.  Everything drawn -- the two coordinate grids,
the physical axis images, the highlighted trajectories and the state
markers -- is the ``H_s`` image of a fixed source, so the deformation is one
object at a time rather than a crossfade of unrelated pictures.

Timeline
--------
1. **Physical playback.** The chart sits at ``s = 0``; the four highlighted
   states start at their seeds and the model clock runs ``0 -> 8`` with a
   *linear* video-to-model map.  Only the state markers move; the
   trajectories are complete static curves.
2. **Chart warp.** The model clock is frozen at ``t = 8`` and ``s`` runs
   ``0 -> 1``.  The grids, the gray dashed images of the physical axes, the
   trajectories and the frozen state markers all deform together.
3. **Reveal.** At ``s = 1`` the warped mesh is replaced by the orthogonal
   design-coordinate grid, the straight deep-blue ``z`` axes appear, the
   gray ``x`` axis images drop back to a ghost, and the physical system
   card becomes the linear closed-loop card.
4. **Reset and design playback.** The markers fade, the clock rewinds to
   ``0``, the markers return at ``z(0) = Phi(x(0))``, and the same linear
   time map replays the linear closed loop for exactly as long as the
   physical run.

Display
-------
* Camera ``phi = 60``, ``theta = 45``: the screen image of ``e_3`` points
  straight up, while ``e_1`` and ``e_2`` diverge downwards to the left and
  right respectively.  One uniform scene scale keeps the projection
  undistorted.
* Background: two sparse coordinate planes, ``x_2 = 0`` and ``x_3 = 0``,
  drawn as thin low-opacity blue-gray lines.  At ``s = 1`` the same lines
  have been carried onto the parabolic surfaces ``z_2 = z_1^2`` and
  ``z_3 = 2 z_1 z_2``; the orthogonal ``z_2 = 0`` / ``z_3 = 0`` grid is
  then revealed.
* The original ``x`` axes are drawn as gray dashed images that follow
  ``H_s``; the design axes are solid deep blue.  ``x_2``/``z_2`` and
  ``x_3``/``z_3`` are exactly coincident -- no axis is offset -- and their
  labels ride the same ray on opposite sides.
* Four distinct colors identify the four highlighted trajectories, whose
  markers share those colors.
* One opaque top-left card carries the three phases: the physical system
  with the control law (compensation and stabilization underbraced),
  then the chart substitution ``q = H_s(x)`` with the live ``s`` and the
  frozen model time, then the linear closed loop in ``z``.

16:9 output, 1920x1080.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import (
    DashedVMobject,
    DEGREES,
    Dot3D,
    MathTex,
    Rectangle,
    TexTemplate,
    ThreeDCamera,
    ThreeDScene,
    VGroup,
    ValueTracker,
    VMobject,
    WHITE,
    config,
    linear,
)
# Model.
# --------------------------------------------------------------------------- #

#: closed-loop matrix in the design coordinates z
A = np.array([[0.0, 1.0, 0.0],
              [0.0, 0.0, 1.0],
              [-2.0, -4.0, -3.0]])

#: modal coordinates w = S z; they turn A into a real Jordan block at -1 +- i
MODAL_MATRIX = np.array([[-1.0, 0.0, 0.0],
                         [0.0, -1.0, 1.0],
                         [0.0, -1.0, -1.0]])

S = np.array([[2.0, 2.0, 1.0],
              [-1.0, -2.0, -1.0],
              [1.0, 1.0, 0.0]])

#: eigenvalues of A; the last row of A is (-k1, -k2, -k3)
MODAL_EIGENVALUES = (-1.0 + 1.0j, -1.0 - 1.0j, -1.0)

#: outer-loop gains of v(z) = -k1 z1 - k2 z2 - k3 z3
FEEDBACK_GAINS = (2.0, 4.0, 3.0)
#: the same three numbers as coefficients of s^3 [...]+k3 s^2+k2 s+k1
MODAL_GAINS = (2.0, 4.0, 3.0)

#: the seed the derivation recommends, expressed in z
RECOMMENDED_SEED_Z = (0.75, -0.5, -0.25)


def phi(x):
    """Design coordinates z = Phi(x) of one point or an array of points."""
    x = np.asarray(x, dtype=float)
    x1, x2, x3 = x[..., 0], x[..., 1], x[..., 2]
    z2 = x2 + x1 * x1
    return np.stack([x1, z2, x3 + 2.0 * x1 * z2], axis=-1)


def phi_inv(z):
    """Inverse image of :func:`phi`, supporting arrays along the last axis."""
    z = np.asarray(z, dtype=float)
    z1, z2, z3 = z[..., 0], z[..., 1], z[..., 2]
    return np.stack([z1, z2 - z1 * z1, z3 - 2.0 * z1 * z2], axis=-1)


def D_phi(x):
    """Jacobian of :func:`phi`; lower triangular with unit diagonal."""
    x = np.asarray(x, dtype=float)
    x1, x2 = x[0], x[1]
    return np.array([
        [1.0, 0.0, 0.0],
        [2.0 * x1, 1.0, 0.0],
        [2.0 * x2 + 6.0 * x1 * x1, 2.0 * x1, 1.0],
    ])


def D_phi_inv(z):
    """Differential of :func:`phi_inv`, i.e. the inverse of ``D_phi``."""
    z = np.asarray(z, dtype=float)
    z1, z2 = z[0], z[1]
    return np.array([
        [1.0, 0.0, 0.0],
        [-2.0 * z1, 1.0, 0.0],
        [-2.0 * z2, -2.0 * z1, 1.0],
    ])


def open_rhs(x, u):
    """Plant vector field for an arbitrary input value."""
    x = np.asarray(x, dtype=float)
    return np.array([x[0] ** 2 + x[1], x[2], float(u)])


def feedback_v(z):
    """Outer loop ``v(z)``; nonzero state feedback with these gains."""
    z = np.asarray(z, dtype=float)
    k1, k2, k3 = FEEDBACK_GAINS
    return -k1 * z[0] - k2 * z[1] - k3 * z[2]


def control_law(x):
    """Feedback linearizing control ``u = -2 z2^2 - 2 z1 z3 + v(Phi(x))``."""
    z1, z2, z3 = phi(x)
    return -2.0 * z2 ** 2 - 2.0 * z1 * z3 + feedback_v(np.array([z1, z2, z3]))


def closed_rhs(x):
    """Stabilized closed-loop vector field in the physical coordinates."""
    return open_rhs(x, control_law(x))


def modal_coefficients(z0):
    """``(a, b, c) = S z0``: the modal coordinates of one initial condition."""
    z0 = np.asarray(z0, dtype=float)
    return (2.0 * z0[0] + 2.0 * z0[1] + z0[2],
            -z0[0] - 2.0 * z0[1] - z0[2],
            z0[0] + z0[1])


def analytic_z(t, z0):
    """Exact solution of ``zdot = A z`` with ``z(0) = z0``.

    With ``a = 2p + 2q + r``, ``b = -p - 2q - r``, ``c = p + q`` for
    ``z0 = (p, q, r)``::

        z1 = e^-t (a + b cos t + c sin t)
        z2 = e^-t (-a + (c - b) cos t - (b + c) sin t)
        z3 = e^-t (a - 2 c cos t + 2 b sin t)
    """
    t = float(t)
    a, b, c = modal_coefficients(z0)
    envelope = np.exp(-t)
    cosine, sine = np.cos(t), np.sin(t)
    return envelope * np.array([
        a + b * cosine + c * sine,
        -a + (c - b) * cosine - (b + c) * sine,
        a - 2.0 * c * cosine + 2.0 * b * sine,
    ])


def analytic_zdot(t, z0):
    """Exact ``zdot`` along :func:`analytic_z`."""
    return A @ analytic_z(t, z0)


def analytic_state(t, x0):
    """Closed-loop trajectory in physical coordinates."""
    return phi_inv(analytic_z(t, phi(x0)))


def analytic_xdot(t, x0):
    """Exact physical velocity ``D Phi^-1 (z) zdot`` along :func:`analytic_state`.

    The differential is evaluated at the *current* ``z``: ``Phi`` is nonlinear,
    so its inverse differential is not constant along one trajectory.
    """
    z = analytic_z(t, phi(x0))
    return D_phi_inv(z) @ analytic_zdot(t, phi(x0))


def lyapunov_W(x):
    """``W = 1/2 |S Phi(x)|^2``: proper, positive definite away from the origin."""
    w = S @ phi(x)
    return 0.5 * float(w @ w)


def lyapunov_Wdot(x):
    """``Wdot`` under the stabilized closed loop; equal to ``-2 W``."""
    return -2.0 * lyapunov_W(x)


# --------------------------------------------------------------------------- #
# The chart homotopy.
# --------------------------------------------------------------------------- #

def H_s(x, s):
    """Unified chart homotopy ``(1-s) x + s Phi(x)``."""
    x = np.asarray(x, dtype=float)
    s = float(s)
    x1, x2, x3 = x[..., 0], x[..., 1], x[..., 2]
    q1 = x1
    q2 = x2 + s * x1 * x1
    q3 = x3 + 2.0 * s * x1 * (x2 + x1 * x1)
    return np.stack([q1, q2, q3], axis=-1)


def H_s_inv(q, s):
    """Global triangular inverse of :func:`H_s`."""
    q = np.asarray(q, dtype=float)
    s = float(s)
    q1, q2, q3 = q[..., 0], q[..., 1], q[..., 2]
    a = q1
    b = q2 - s * a * a
    p = q2 + (1.0 - s) * a * a
    c = q3 - 2.0 * s * a * p
    return np.stack([a, b, c], axis=-1)


def D_H_s(x, s):
    """Jacobian of H_s, lower triangular with unit determinant."""
    x = np.asarray(x, dtype=float)
    s = float(s)
    x1, x2 = x[..., 0], x[..., 1]
    jac = np.zeros(x.shape[:-1] + (3, 3), dtype=float)
    jac[..., 0, 0] = 1.0
    jac[..., 1, 0] = 2.0 * s * x1
    jac[..., 1, 1] = 1.0
    jac[..., 2, 0] = 2.0 * s * x2 + 6.0 * s * x1 * x1
    jac[..., 2, 1] = 2.0 * s * x1
    jac[..., 2, 2] = 1.0
    return jac




# --------------------------------------------------------------------------- #
# Displayed data: seeds, ranges and timing.
# --------------------------------------------------------------------------- #


#: four corner seeds of the physical states, highlighted as trajectories
HIGHLIGHT_SEEDS = (
    phi_inv(np.array([0.9, 0.85, 0.75])),
    phi_inv(np.array([-0.9, -0.85, -0.75])),
    phi_inv(np.array([0.9, -0.85, -0.75])),
    phi_inv(np.array([-0.9, 0.85, 0.75])),
)

#: shorthand for the highlighted physical states
SEEDS = HIGHLIGHT_SEEDS

# The drawing box the *background net* is allowed to cover in chart space.
# It is only used to centre the display transform; the grid sources carry
# their own spans and are clipped in screen space.
CHART_X_MIN, CHART_X_MAX = -14.0, 14.0
CHART_Y_MIN, CHART_Y_MAX = -14.0, 14.0
CHART_Z_MIN, CHART_Z_MAX = -20.0, 20.0
CHART_LO = np.array([CHART_X_MIN, CHART_Y_MIN, CHART_Z_MIN])
CHART_HI = np.array([CHART_X_MAX, CHART_Y_MAX, CHART_Z_MAX])
CHART_CENTER = 0.5 * (CHART_LO + CHART_HI)

# The subject -- axes, highlighted trajectories and state markers -- is
# clipped to its own box so it stays on the raster.  The trajectories need
# very little room (their chart coordinates stay inside about +/-1.5,
# +/-2.4, +/-3.1); the box is a safety envelope around them.
SUBJECT_X_MIN, SUBJECT_X_MAX = -1.80, 1.80
SUBJECT_Y_MIN, SUBJECT_Y_MAX = -2.60, 1.00
SUBJECT_Z_MIN, SUBJECT_Z_MAX = -3.10, 2.50
SUBJECT_LO = np.array([SUBJECT_X_MIN, SUBJECT_Y_MIN, SUBJECT_Z_MIN])
SUBJECT_HI = np.array([SUBJECT_X_MAX, SUBJECT_Y_MAX, SUBJECT_Z_MAX])

# The axes get their own, wider box: the clip boundary is what sets the tip
# of each drawn axis.  Measured with the camera below at the uniform display
# scale, ``|x_1| = |x_2| = 7.8`` lands the tip 66 px inside the left/right
# border and 94 px above the bottom border, while ``|x_3| = 3.4`` lands the
# tip 63 px below the top border.  That leaves room for the arrowhead and
# the label without letting a tip leave the raster.
AXIS_X_LIMIT, AXIS_Y_LIMIT, AXIS_Z_LIMIT = 7.80, 7.80, 3.40
AXIS_LO = np.array([-AXIS_X_LIMIT, -AXIS_Y_LIMIT, -AXIS_Z_LIMIT])
AXIS_HI = np.array([AXIS_X_LIMIT, AXIS_Y_LIMIT, AXIS_Z_LIMIT])

# Uniform affine display scale from chart coordinates to scene coordinates.
# One and the same factor in all three directions: no axis is stretched, so
# the projection stays a genuine orthographic view of a rotated cube.
SCENE_SCALE = np.array([1.2, 1.2, 1.2])

#: delivered frame: 16:9, matching the planar reference
PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE = 1920, 1080, 30
FRAME_HEIGHT = 8.0
FRAME_WIDTH = FRAME_HEIGHT * PIXEL_WIDTH / PIXEL_HEIGHT

# Camera.  ``phi = 60``, ``theta = 45`` gives the screen images
#
#     e_1 -> (-0.707, -0.354),  e_2 -> (+0.707, -0.354),
#     e_3 -> (0, +0.866)
#
# (in camera coordinates, y up).  So the design axis ``z_3`` points straight
# up the screen while ``z_1`` and ``z_2`` diverge *downwards* to the left and
# to the right: the two planar coordinates open towards the viewer and the
# vertical coordinate rises, which is the intended reading of the chart.
# ``theta = -45`` would put ``e_2`` upwards instead and is rejected.
#
# The focal distance is enormous on purpose: the perspective factor
# ``f / (f - depth)`` differs from one by less than 0.02 % across the whole
# scene, so equal chart spacing projects to equal screen spacing and the
# clipping arithmetic can treat the projection as orthographic.
CAMERA_PHI = 60 * DEGREES
CAMERA_THETA = 45 * DEGREES
CAMERA_ZOOM = 1.0
CAMERA_FOCAL_DISTANCE = 1.0e6
CAMERA_FRAME_CENTER = np.array([0.0, 0.0, 0.0])


# --------------------------------------------------------------------------- #
# Style tokens (ANIMATION_STYLE_GUIDE.md sections 2 and 4.2).
# --------------------------------------------------------------------------- #

#: text and the equilibrium marker
TEXT_COLOR = "#1F2937"
#: the gray dashed images of the *original* physical x axes
X_AXIS_COLOR = "#94A3B8"
#: the straight design-coordinate z axes, one deep blue for all three
Z_AXIS_COLOR = "#174C80"
#: thin low-opacity blue-gray coordinate grid
NET_COLOR = "#718A9B"
NET_WIDTH, NET_OPACITY = 1.0, 0.28
#: four distinct colors for the four highlighted trajectories
TRAIL_COLORS = ("#C02683", "#078477", "#D08716", "#6D4AC4")
TRAIL_WIDTH, TRAIL_OPACITY = 4.6, 0.90

#: dash pattern of the gray physical-axis images.  The stroke is only
#: broken into sub-curves; its geometry is never shifted or shortened.
X_DASH_COUNT, X_DASH_RATIO = 15, 0.62

#: axis stroke widths: the original axes are ghosts, the design axes are the
#: real frame of the design chart and are drawn heavier
X_AXIS_WIDTH, Z_AXIS_WIDTH = 2.2, 3.2
#: opacity the gray x images fall back to once the z axes are revealed
X_AXIS_GHOST_OPACITY = 0.55

#: draw order: the gray dashed physical images sit *above* the coincident
#: solid design shafts, so both families stay readable without moving either
#: axis; the gray arrowheads stay at the design level, so a coincident tip
#: still reads as the solid deep-blue head
Z_AXIS_Z_INDEX = 4
X_AXIS_Z_INDEX = 5

#: The design ``z`` axes and the gray physical images of ``x_2``/``x_3`` are
#: *exactly* coincident at ``s = 1``.  Neither axis is offset; only the
#: labels move: the x label sits just inside the tip, the z label a further
#: ``AXIS_LABEL_SEPARATION`` along the same ray and on the opposite screen
#: side.
AXIS_LABEL_GAP = 0.72           # scene units inside the tip
AXIS_LABEL_SEPARATION = 0.66    # extra scene units for the z label
AXIS_LABEL_SIDE_OFFSET = 0.20   # scene units across the shaft

#: axis label font size.  Labels are drawn fixed-orientation, so they are
#: upright and full size whatever the projection does.
AXIS_LABEL_FONT_SIZE = 52
BOLD_TEX_TEMPLATE = TexTemplate()
BOLD_TEX_TEMPLATE.add_to_document(r"\boldmath")

DOT_RADIUS, ORIGIN_RADIUS = 0.105, 0.07

#: two sparse coordinate planes: ``x_2 = 0`` and ``x_3 = 0``.  Both families
#: use the same coordinate step, so the lattice reads as one square mesh in
#: the physical chart.  The offsets are local: the grid is a reference near
#: the origin, not a full-frame field.
NET_STEP = 1.0
NET_X1_OFFSETS = tuple(float(v) for v in np.arange(-6.0, 6.0 + 1e-9,
                                                   NET_STEP))
NET_X2_OFFSETS = tuple(float(v) for v in np.arange(-4.0, 4.0 + 1e-9,
                                                   NET_STEP))
NET_X3_OFFSETS = tuple(float(v) for v in np.arange(-4.0, 4.0 + 1e-9,
                                                   NET_STEP))
NET_X1_SPAN = (-6.5, 6.5)
NET_X2_SPAN = (-4.5, 4.5)
NET_X3_SPAN = (-4.5, 4.5)
#: Dense enough that the transported polyline follows the bent curve to well
#: under a pixel; the lattice is sparse, so this is cheap.
NET_SAMPLES = 401

#: The straight source segments the axes are drawn from.  The clip box, not
#: the span, decides where a tip lands.
AXIS_SPANS = (
    (-8.2, 8.2),
    (-8.2, 8.2),
    (-4.2, 4.2),
)
PHYSICAL_AXIS_SPANS = AXIS_SPANS
#: samples across the *visible* part of an axis
AXIS_SAMPLES = 121
#: arrowhead size in raster pixels: apex-to-base centre and half base width
AXIS_TIP_LENGTH_PX = 36.0
AXIS_TIP_BASE_PX = 13.0
#: scene-unit equivalent of those sizes
AXIS_TIP_LENGTH = AXIS_TIP_LENGTH_PX * FRAME_WIDTH / PIXEL_WIDTH
AXIS_TIP_BASE = AXIS_TIP_BASE_PX * FRAME_HEIGHT / PIXEL_HEIGHT
#: bracket samples before bisection refines an axis clip boundary
AXIS_CLIP_SCAN = 1025

# sampling
FINE_SAMPLES = 1201
PATH_SAMPLES = 150

# Timeline: physical playback -> warp with frozen clock -> reveal ->
# reset -> identical linear replay.
T_ESTABLISH = 1.0
T_RUN = 10.0                # wall time of the physical playback
T_WARP = 8.0                # wall time of the chart warp, clock frozen
T_REVEAL = 1.2              # crossfade to the design chart
T_RESET = 0.8               # fade markers, rewind clock, fade markers back
T_REPLAY = 10.0             # wall time of the linear replay (== T_RUN)
T_FREEZE = 1.5
T_MODEL_START = 0.0
T_MODEL_END = 8.0
T_TOTAL = (T_ESTABLISH + T_RUN + T_WARP + T_REVEAL + T_RESET
           + T_REPLAY + T_FREEZE)


def run_rate(alpha):
    """Video-to-model-time map: ``t = T_MODEL_END * alpha``, linear.

    The physical playback and the linear replay share this map and their
    wall-clock run times, so equal fractions of the two runs correspond to
    equal model times.  Nothing is slowed down or accelerated.
    """
    return float(alpha)


def model_time_at(video_fraction):
    """Model time at a fraction of a run, under :func:`run_rate`."""
    return T_MODEL_START + (T_MODEL_END - T_MODEL_START) \
        * run_rate(video_fraction)


# --------------------------------------------------------------------------- #
# Chart geometry helpers.
# --------------------------------------------------------------------------- #

def chart_to_scene(points):
    """Map chart coordinates to scene coordinates."""
    points = np.asarray(points, dtype=float)
    return (points - CHART_CENTER) * SCENE_SCALE


def scene_to_chart(points):
    """Inverse of :func:`chart_to_scene`."""
    points = np.asarray(points, dtype=float)
    return points / SCENE_SCALE + CHART_CENTER


def inside_chart(points):
    """Boolean mask of the samples that lie inside the background-net box.

    The net itself is clipped in screen space; this mask documents the
    chart-space extent its sources are allowed to cover.
    """
    points = np.asarray(points, dtype=float)
    return np.all((points >= CHART_LO) & (points <= CHART_HI), axis=-1)

def inside_subject(points):
    """Boolean mask of the samples that lie inside the subject box."""
    points = np.asarray(points, dtype=float)
    return np.all((points >= SUBJECT_LO) & (points <= SUBJECT_HI), axis=-1)

def clip_to_axis(points):
    """Longest contiguous run of samples inside the axis box.

    Axes are clipped more generously than the trajectories so the receding
    axis can run out towards the frame edge.  The axis box is still bounded,
    so the shaft, the arrowhead and the label always stay on the raster.
    """
    return _clip_run(points, lambda pts: np.all(
        (pts >= AXIS_LO) & (pts <= AXIS_HI), axis=-1))


def clip_to_subject(points):
    """Longest contiguous run of samples inside the subject box.

    The subject -- the axes, the highlighted trajectories and the markers --
    is clipped to a box that keeps it inside the raster.  The background
    net is not clipped in chart space at all; it is clipped in screen space
    so that it can bleed past the raster border.
    """
    return _clip_run(points, inside_subject)


def _clip_run(points, mask):
    points = np.asarray(points, dtype=float)
    inside = mask(points)
    if not inside.any():
        return None
    index = np.nonzero(inside)[0]
    start, stop = int(index[0]), int(index[-1])
    return points[start:stop + 1]


def axis_visible_interval(index, s, source_of=None,
                          map_axis=None, bounds=None):
    """Source-parameter interval of the *visible* part of an axis.

    An axis is the image of a straight source line under a map, so the
    visible part is the set of source parameters whose image lies inside the
    clip box.  That set is bounded by roots of the box constraints, and the
    roots are found here by bisection on a fine bracket, so the interval is
    a *continuous* function of ``s``.

    Sampling the clipped points instead -- which is what the old code did --
    makes the visible end jump a whole sample whenever the clip boundary
    crosses one.  On the receding ``x_2`` axis the sample spacing is 0.7
    chart units, about 94 raster pixels, and the measured jump is over 100
    pixels: that is the jitter the morph must not have.  The same snapping
    moves the arrowhead and the label, because both rode the sampled end.

    ``bounds`` is the clip box in chart coordinates; it defaults to the axis
    box.  The returned interval is ``(t_lo, t_hi)`` in the source
    parameter, with ``t_lo <= t_hi``.
    """
    if map_axis is None:
        map_axis = lambda i, source, _s: H_s(source, _s)
    if source_of is None:
        source_of = physical_axis_source
    lo, hi = AXIS_LO, AXIS_HI
    if bounds is not None:
        lo = np.asarray(bounds[0], dtype=float)
        hi = np.asarray(bounds[1], dtype=float)
    axis = int(index)

    def source_of_t(t):
        """The source point at the scalar parameter ``t``."""
        x = np.zeros(3)
        x[axis] = t
        return x

    def image(t):
        """The mapped image of the source point at the parameter ``t``."""
        return np.asarray(map_axis(axis, source_of_t(t)[None, :], s))[0]

    def inside(t):
        p = image(t)
        return bool(np.all((p >= lo) & (p <= hi)))

    # A fine scan brackets the exit of the clip box from each side.  The
    # transported curve of an axis is monotone in the box constraints over
    # the span in use, so one sign change brackets each boundary.
    span = source_of(index)
    t_min = float(span[:, axis].min())
    t_max = float(span[:, axis].max())
    scan = np.linspace(t_min, t_max, AXIS_CLIP_SCAN)
    mapped = np.asarray(map_axis(axis, _axis_sources(axis, scan), s))
    flags = np.all((mapped >= lo) & (mapped <= hi), axis=-1)
    if not flags.any():
        return None
    hits = np.nonzero(flags)[0]
    first = int(hits[0])
    last = int(hits[-1])

    def refine(a, b, inside_a):
        """Bisect for the boundary between ``a`` and ``b``."""
        for _ in range(50):
            mid = 0.5 * (a + b)
            if inside(mid) == inside_a:
                a = mid
            else:
                b = mid
            if abs(b - a) < 1e-13:
                break
        return 0.5 * (a + b)

    t_lo = float(scan[first])
    if first > 0:
        t_lo = refine(float(scan[first - 1]), t_lo, False)
    t_hi = float(scan[last])
    if last + 1 < len(scan):
        t_hi = refine(t_hi, float(scan[last + 1]), True)
    return t_lo, t_hi


def _axis_sources(axis, values):
    """Source points along the coordinate axis ``axis``."""
    source = np.zeros((len(values), 3))
    source[:, axis] = values
    return source


def axis_tangent(index, t, s, map_axis=None):
    """Scene-space transported direction of an axis at a source parameter.

    This is the differential of the chart map along the axis, i.e.
    ``D H_s e_i`` evaluated at the source point.  It is computed by a
    central difference, which agrees with the analytic Jacobian to within
    ``1e-12`` and works for any map, straight or transported.
    """
    if map_axis is None:
        map_axis = lambda i, source, _s: H_s(source, _s)
    axis = int(index)
    h = 1e-6
    a = np.asarray(map_axis(axis, _axis_sources(axis, [t - h]), s))[0]
    b = np.asarray(map_axis(axis, _axis_sources(axis, [t + h]), s))[0]
    return (b - a) / (2.0 * h)


def axis_geometry(index, s, source_of=None, map_axis=None,
                  bounds=None):
    """Scene-space geometry of one axis at the chart parameter ``s``.

    This is the single source of truth for the drawn axis, its arrowhead
    and its label: they all read the *same* clipped interval and the *same*
    transported tangent, so a label can never detach from the tip it
    belongs to and the arrowhead can never disagree with the shaft.

    The return value is a dict with

    ``points``
        the drawn shaft, in scene coordinates;
    ``tip``
        the scene position of the visible *positive* end;
    ``screen_tangent``
        the unit screen direction of the shaft at the tip, i.e. the
        direction the arrowhead points;
    ``scene_tangent``
        the transported direction in the scene frame.
    """
    interval = axis_visible_interval(index, s, source_of=source_of,
                                     map_axis=map_axis, bounds=bounds)
    if interval is None:
        return None
    t_lo, t_hi = interval
    if map_axis is None:
        map_axis = lambda i, source, _s: H_s(source, _s)
    axis = int(index)
    values = np.linspace(t_lo, t_hi, AXIS_SAMPLES)
    mapped = np.asarray(map_axis(axis, _axis_sources(axis, values), s))
    points = chart_to_scene(mapped)
    if len(points) < 2:
        return None
    # The screen tangent is the projection of the *transported* direction at
    # the positive end, so the arrowhead is exactly tangent to the shaft
    # and always points along the positive source direction.
    scene_tangent = axis_tangent(axis, t_hi, s, map_axis=map_axis)
    screen_tangent = project_to_camera(points[-1][None, :])[0] \
        - project_to_camera(
            (points[-1] - scene_tangent * 1e-3)[None, :])[0]
    norm = float(np.linalg.norm(screen_tangent))
    if norm < 1e-12:
        screen_tangent = project_to_camera(points[-1][None, :])[0] \
            - project_to_camera(points[-2][None, :])[0]
        norm = float(np.linalg.norm(screen_tangent))
        if norm < 1e-12:
            return None
    return {
        "points": points,
        "tip": points[-1],
        "screen_tangent": screen_tangent / norm,
        "scene_tangent": scene_tangent,
        "t_hi": t_hi,
        "t_lo": t_lo,
    }

def net_sources():
    """Sources of the two sparse physical coordinate planes.

    Plane ``x_2 = 0`` holds constant-``x_3`` lines running along ``x_1`` and
    constant-``x_1`` lines running along ``x_3``.  Plane ``x_3 = 0`` holds
    constant-``x_2`` lines running along ``x_1`` and constant-``x_1`` lines
    running along ``x_2``.  The two planes share the ``x_1`` axis, which is
    drawn once (the ``x_2 = 0`` line of the second plane is skipped).

    Every point is a fixed physical-chart source.  ``make_net`` draws its
    ``H_s`` image, so line identity survives the warp and the same source
    can be read as the orthogonal design grid at ``s = 1``.
    """
    sources = []
    along_x1 = np.linspace(*NET_X1_SPAN, NET_SAMPLES)
    for x3 in NET_X3_OFFSETS:
        sources.append(np.column_stack([
            along_x1, np.zeros_like(along_x1),
            np.full_like(along_x1, float(x3))]))
    for x1 in NET_X1_OFFSETS:
        along_x3 = np.linspace(*NET_X3_SPAN, NET_SAMPLES)
        sources.append(np.column_stack([
            np.full_like(along_x3, float(x1)), np.zeros_like(along_x3),
            along_x3]))
    for x2 in NET_X2_OFFSETS:
        if x2 == 0.0:
            continue
        sources.append(np.column_stack([
            along_x1, np.full_like(along_x1, float(x2)),
            np.zeros_like(along_x1)]))
    for x1 in NET_X1_OFFSETS:
        along_x2 = np.linspace(*NET_X2_SPAN, NET_SAMPLES)
        sources.append(np.column_stack([
            np.full_like(along_x2, float(x1)), along_x2,
            np.zeros_like(along_x2)]))
    return sources


def z_net_sources():
    """The orthogonal design grid: the same planes, read in ``z`` coordinates.

    ``H_1`` carries the physical plane ``x_2 = 0`` onto the parabolic
    surface ``z_2 = z_1^2``, not onto the plane ``z_2 = 0``.  The design grid
    is therefore genuinely new geometry -- the same coordinate planes in the
    design chart -- and is revealed, not morphed into.
    """
    return net_sources()


def _axis_line(index, spans):
    values = np.linspace(*spans[index], AXIS_SAMPLES)
    source = np.zeros((AXIS_SAMPLES, 3))
    source[:, index] = values
    return source


def axis_source(index):
    """The design (``z``) axis as a straight source line."""
    return _axis_line(index, AXIS_SPANS)


def physical_axis_source(index):
    """The black physical (``x``) axis as a straight source line."""
    return _axis_line(index, PHYSICAL_AXIS_SPANS)


def axis_tip(index, s):
    """Scene position and screen direction of the tip of the physical axis.

    The tip is read from :func:`axis_geometry`, which is the *same* helper
    the drawn axis and its arrowhead use.  The old code clipped the label
    anchor to the subject box while the axis itself was clipped to the
    wider axis box, so at ``s=0`` the ``x_2`` arrowhead sat 217 raster
    pixels away from the ``x_2`` label that belonged to it.
    """
    geometry = axis_geometry(index, s, source_of=physical_axis_source,
                             map_axis=lambda i, source, _s: H_s(source, _s),
                             bounds=(AXIS_LO, AXIS_HI))
    if geometry is None:
        return None, None
    return geometry["tip"], geometry["screen_tangent"]


def screen_offset_to_scene(delta_screen, at_scene_point):
    """Scene-space vector whose projection is the screen vector ``delta_screen``.

    The camera rotates the scene before projecting, so a screen direction is
    lifted back with the inverse rotation; the perspective factor is read off
    the point the offset is applied at.
    """
    camera = reference_camera()
    rotation = camera.get_rotation_matrix()
    point = np.asarray(at_scene_point, dtype=float)
    depth = float(np.dot(point - camera.frame_center, rotation[2]))
    factor = camera.get_focal_distance() / max(
        camera.get_focal_distance() - depth, 1e-6)
    scale = camera.get_zoom() * factor
    screen = np.array([float(delta_screen[0]), float(delta_screen[1]), 0.0])
    return rotation.T @ screen / max(scale, 1e-9)


def _label_pristine(label):
    """Snapshot the leaf points of a label.

    An ``SVGMobject`` keeps an empty point array of its own, so the glyph
    geometry lives in the leaves; restoring those is what makes repeated
    placement idempotent.
    """
    return [(leaf, leaf.points.copy())
            for leaf in label.family_members_with_points()]


def _place_label(label, target_scene, pristine):
    """Place a flat label at ``target_scene`` without ever rotating it.

    The labels are registered with ``add_fixed_orientation_mobjects``, so the
    camera adds a label's own points to its projected centre as *screen*
    offsets.  A label left unrotated is therefore drawn upright and
    axis-aligned on screen at every frame, at full size, whatever the
    projection does.  Rotating it here as well would tilt the glyph by the
    angle between the screen vertical and the label normal, which is what
    made the ``x`` and ``z`` labels appear to spin during the morph.

    Only the position follows the axis tip: the pristine glyph points are
    restored first, so repeated updates translate the same geometry and can
    never accumulate a transform.
    """
    for leaf, points in pristine:
        leaf.points = points.copy()
    label.move_to(np.asarray(target_scene, dtype=float))
    return label


def label_screen_rect(label):
    """The raster rectangle a fixed-orientation label actually occupies.

    ``ThreeDCamera.transform_points_pre_display`` draws a fixed-orientation
    mobject as ``points + (project(centre) - centre)``, where ``centre`` is
    ``mobject.get_center()`` -- the bounding-box centre, *not* the centroid
    of the point array.  Reproducing that exact expression is what makes
    this helper agree with the renderer for an asymmetric glyph, where the
    two centres genuinely differ.

    A label's ``get_all_points()`` therefore live in a local frame, not in
    scene coordinates, and projecting them directly collapses the glyph to a
    few pixels.
    """
    points = np.concatenate([leaf.points
                             for leaf in label.family_members_with_points()])
    centre = np.asarray(label.get_center(), dtype=float)
    centre_screen = project_to_camera(centre[None, :])[0]
    screen = centre_screen[None, :] + (points - centre)[:, :2]
    px = projected_to_pixels(screen)
    return (float(px[:, 0].min()), float(px[:, 0].max()),
            float(px[:, 1].min()), float(px[:, 1].max()))


def rects_overlap(a, b, margin=0.0):
    """Whether two ``(xmin, xmax, ymin, ymax)`` raster boxes intersect."""
    return not (a[1] + margin < b[0] or b[1] + margin < a[0]
                or a[3] + margin < b[2] or b[3] + margin < a[2])



_TRAJECTORY_CACHE: dict = {}


def build_trajectory(x0, samples=PATH_SAMPLES):
    """Exact closed-loop curve of one seed, sampled uniformly in arc length.

    A dense model-time solution is resampled uniformly in arc length for the
    complete static curve; only the state marker reads the model clock.
    """
    x0 = np.asarray(x0, dtype=float)
    key = (tuple(x0), int(samples))
    cached = _TRAJECTORY_CACHE.get(key)
    if cached is not None:
        return cached
    times = np.linspace(T_MODEL_START, T_MODEL_END, FINE_SAMPLES)
    points = np.array([analytic_state(t, x0) for t in times])
    steps = np.linalg.norm(np.diff(points, axis=0), axis=1)
    arc = np.concatenate([[0.0], np.cumsum(steps)])


    targets = np.linspace(0.0, float(arc[-1]), int(samples))
    times_arc = np.interp(targets, arc, times)
    points_arc = np.array([analytic_state(t, x0) for t in times_arc])
    data = {"x0": x0, "times": times, "points": points, "arc": arc,
            "times_arc": times_arc, "points_arc": points_arc}
    _TRAJECTORY_CACHE[key] = data
    return data


# --------------------------------------------------------------------------- #
# Camera helpers used by the layout tests.
# --------------------------------------------------------------------------- #

_REFERENCE_CAMERA = None


def reference_camera():
    """A camera carrying the scene orientation, for geometry checks.

    Cached: the clip path asks for it once per interpolated boundary point,
    and constructing a ``ThreeDCamera`` each time dominated the render.  The
    camera is derived purely from the module constants, so caching it is
    safe.
    """
    global _REFERENCE_CAMERA
    if _REFERENCE_CAMERA is not None:
        return _REFERENCE_CAMERA
    camera = ThreeDCamera()
    camera.frame_center = np.array(CAMERA_FRAME_CENTER, dtype=float)
    camera.set_phi(CAMERA_PHI)
    camera.set_theta(CAMERA_THETA)
    camera.set_zoom(CAMERA_ZOOM)
    camera.set_focal_distance(CAMERA_FOCAL_DISTANCE)
    camera.reset_rotation_matrix()
    _REFERENCE_CAMERA = camera
    return camera


def project_to_camera(points):
    """Screen (x, y) coordinates of scene points under the scene camera."""
    points = np.atleast_2d(np.asarray(points, dtype=float))
    return reference_camera().project_points(points)[:, :2]



# --------------------------------------------------------------------------- #
# Scene elements.
# --------------------------------------------------------------------------- #

def projected_to_pixels(points):
    """Raster pixel coordinates of camera-projected screen points.

    The cairo context maps *already projected* points -- that is, points
    that already carry the camera zoom -- onto the raster with

    ``px = (p_x - fc_x) * pixel_width / frame_width + pixel_width / 2``

    and the mirrored formula in y, where ``fc`` is the camera frame
    centre.  There is no further zoom division: the zoom is already
    baked into the projected coordinates.
    """
    points = np.atleast_2d(np.asarray(points, dtype=float))
    center = np.asarray(CAMERA_FRAME_CENTER, dtype=float)
    return np.column_stack([
        (points[:, 0] - center[0]) * PIXEL_WIDTH / FRAME_WIDTH
        + PIXEL_WIDTH / 2,
        -(points[:, 1] - center[1]) * PIXEL_HEIGHT / FRAME_HEIGHT
        + PIXEL_HEIGHT / 2,
    ])

#: minimum distance, in raster pixels, between any subject geometry and the
#: raster border.  The subject -- axes, trajectories, markers and labels --
#: must keep this clearance at every chart parameter and model time.
RASTER_CLEARANCE_PX = 8.0


#: cairo draws a stroke of ``width * 0.01`` scene units, and the camera
#: renders one scene unit as ``PIXEL_WIDTH / FRAME_WIDTH`` pixels.
CAIRO_LINE_WIDTH_MULTIPLE = 0.01
PIXELS_PER_SCENE_UNIT = PIXEL_WIDTH / FRAME_WIDTH


def stroke_padding_px(width):
    """Half-width of a stroked path, in raster pixels."""
    return 0.5 * width * CAIRO_LINE_WIDTH_MULTIPLE * PIXELS_PER_SCENE_UNIT


def radius_padding_px(radius):
    """Radius of a filled disc, in raster pixels."""
    return radius * PIXELS_PER_SCENE_UNIT

def net_visible_runs(scene_points):
    """Contiguous runs of a mapped net line that the raster actually shows.

    The background net is clipped in screen space, not in chart space, so a
    lattice line that leaves the frame is *cut at the border* rather than
    dropped.  That matters now that the lattice is deliberately wider than
    the raster: a segment whose two endpoints are both off-screen can still
    cross the visible area, and rejecting it outright would delete exactly
    the lines that reach the frame edges.

    The clip is a proper segment clip (Liang-Barsky) against the projected
    segment, followed by a mask of the reserved equation-panel rectangle.

    Two different kinds of point end up in a run, and they are not the same
    thing:

    * the *sampled anchors* are exact ``H_s`` images of source samples;
    * a *boundary* point is obtained by inverting the clip fraction onto the
      3D chord (perspective-correctly -- see
      :func:`_scene_at_screen_fraction`) and therefore lies on the rendered
      chordal approximation of the exact mapped curve, not on the curve
      itself.  Its deviation is the chord sagitta of the sampling.

    Neither kind changes a line's identity: both remain on the same fixed
    source line, so the one-to-one correspondence with the sources is
    preserved.  Only the boundary point additionally carries chord error,
    which is bounded and measured in the tests.
    """
    scene_points = np.asarray(scene_points, dtype=float)
    if len(scene_points) < 2:
        return []
    px = projected_to_pixels(project_to_camera(scene_points))
    pad = NET_WIDTH * 0.5 + 1.0
    x0, x1 = -pad, PIXEL_WIDTH + pad
    y0, y1 = -pad, PIXEL_HEIGHT + pad

    pieces = []
    first_point = px[0]
    first_visible = _point_inside(first_point, x0, x1, y0, y1)
    current = [scene_points[0]] if first_visible else []
    for index in range(len(px) - 1):
        a, b = px[index], px[index + 1]
        a_in = _point_inside(a, x0, x1, y0, y1)
        b_in = _point_inside(b, x0, x1, y0, y1)
        if a_in and b_in:
            current.append(scene_points[index + 1])
            continue
        clipped = _clip_segment(a, b, x0, x1, y0, y1)
        if clipped is None:
            # the whole segment is outside: close any open run
            if len(current) > 1:
                pieces.append(np.array(current, dtype=float))
            current = []
            continue
        ta, tb = clipped
        if ta > 0.0:
            # entering the raster: start a new run at the boundary
            if len(current) > 1:
                pieces.append(np.array(current, dtype=float))
            start_scene = _scene_at_screen_fraction(scene_points, index, ta)
            current = [start_scene]
        current.append(_scene_at_screen_fraction(scene_points, index, tb))
        if tb < 1.0:
            if len(current) > 1:
                pieces.append(np.array(current, dtype=float))
            current = []
    if len(current) > 1:
        pieces.append(np.array(current, dtype=float))

    # Mask every reserved equation-card rectangle, segment by segment: the
    # top-left system card and the independent bottom-left conversion card.
    # The splits must be *nested*, not sequential: splitting a run against
    # one box and then splitting each result against the next would
    # re-admit the part the first box removed.
    accepted = []
    for piece in pieces:
        frontier = [piece]
        for left, top, right, bottom in RESERVED_CARD_PX:
            nested = []
            for run in frontier:
                nested.extend(_split_around_box(run, left - pad, top - pad,
                                                right + pad, bottom + pad))
            frontier = [run for run in nested if len(run) > 1]
        accepted.extend(frontier)
    return accepted


def _point_inside(point, x0, x1, y0, y1):
    return x0 <= point[0] <= x1 and y0 <= point[1] <= y1


def _camera_depth(points):
    """Camera-space depth of scene points along the view axis."""
    camera = reference_camera()
    rotation = camera.get_rotation_matrix()
    points = np.atleast_2d(np.asarray(points, dtype=float))
    return (points - camera.frame_center) @ rotation[2]


def _scene_at_screen_fraction(scene_points, index, t):
    """Scene point on a chord whose projection is at screen fraction ``t``.

    A raster clip works in *projected* coordinates, so the ``t`` it returns
    is a fraction along the projected segment, not along the 3D chord.  The
    camera divides by ``(f - z)``, so the two differ as soon as the segment
    has finite depth extent: interpolating the 3D endpoints with the screen
    ``t`` would reproject to the wrong place (measurably so at any realistic
    focal distance, and grossly so at a short one).

    The relation between the chord parameter ``s`` and the screen fraction
    ``t`` is the standard perspective-correct one, with ``w = 1 / (f - z)``:

        ``t = s w_A / ((1 - s) w_B + s w_A)``,

    which inverts to the expression used below,

        ``s = t w_B / ((1 - t) w_A + t w_B)``.

    Note the weights swap between the two forms: the forward relation puts
    ``w_A`` (the *nearer* endpoint's weight, the one being approached) on
    the numerator, and the inverse puts ``w_B`` there.  With an enormous
    focal distance ``w_A == w_B`` both reduce to ``s = t``, so the
    near-orthographic case is unchanged.
    """
    a = scene_points[index]
    b = scene_points[index + 1]
    camera = reference_camera()
    focal = camera.get_focal_distance()
    depth = _camera_depth(np.vstack([a, b]))
    w_a = 1.0 / (focal - depth[0])
    w_b = 1.0 / (focal - depth[1])
    denominator = (1.0 - float(t)) * w_a + float(t) * w_b
    if abs(denominator) < 1e-18:
        s = float(t)
    else:
        s = float(t) * w_b / denominator
    return a + s * (b - a)


def _clip_segment(a, b, x0, x1, y0, y1):
    """Liang-Barsky clip of raster segment ``a -> b``; ``(ta, tb)`` or None."""
    ax, ay = float(a[0]), float(a[1])
    bx, by = float(b[0]), float(b[1])
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - x0), (dx, x1 - ax),
                 (-dy, ay - y0), (dy, y1 - ay)):
        if p == 0.0:
            if q < 0.0:
                return None
            continue
        r = q / p
        if p < 0.0:
            if r > t1:
                return None
            t0 = max(t0, r)
        else:
            if r < t0:
                return None
            t1 = min(t1, r)
    if t0 > t1:
        return None
    return t0, t1


def _split_around_box(piece, left, top, right, bottom):
    """Split a clipped run where it crosses the reserved panel rectangle."""
    px = projected_to_pixels(project_to_camera(piece))
    pieces, current = [], [piece[0]]
    for index in range(len(px) - 1):
        a, b = px[index], px[index + 1]
        crosses = _segment_hits_box(a, b, left, top, right, bottom)
        if crosses:
            hits = _segment_box_intervals(a, b, left, top, right, bottom)
            enter, leave = hits
            if enter > 0.0:
                current.append(_scene_at_screen_fraction(piece, index, enter))
            if len(current) > 1:
                pieces.append(np.array(current, dtype=float))
            current = []
            resume = max(leave, 0.0)
            current.append(_scene_at_screen_fraction(piece, index, resume))
        else:
            current.append(piece[index + 1])
    if len(current) > 1:
        pieces.append(np.array(current, dtype=float))
    return pieces


def _segment_box_intervals(a, b, left, top, right, bottom):
    """Liang-Barsky ``(t_enter, t_leave)`` of a segment against a box."""
    ax, ay = float(a[0]), float(a[1])
    bx, by = float(b[0]), float(b[1])
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - left), (dx, right - ax),
                 (-dy, ay - top), (dy, bottom - ay)):
        if p == 0.0:
            continue
        r = q / p
        if p < 0.0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
    return t0, t1


def _segments_enter_box(px, left, top, right, bottom):
    """Whether any polyline segment of ``px`` touches the given raster box."""
    for a, b in zip(px[:-1], px[1:]):
        if _segment_hits_box(a, b, left, top, right, bottom):
            return True
    return False


def _segment_hits_box(a, b, left, top, right, bottom):
    """Liang-Barsky clip test of a segment against an axis-aligned box."""
    x0, y0 = float(a[0]), float(a[1])
    x1, y1 = float(b[0]), float(b[1])
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - left), (dx, right - x0),
                 (-dy, y0 - top), (dy, bottom - y0)):
        if p == 0.0:
            if q < 0.0:
                return False
            continue
        r = q / p
        if p < 0.0:
            if r > t1:
                return False
            t0 = max(t0, r)
        else:
            if r < t0:
                return False
            t1 = min(t1, r)
    return t0 <= t1


def set_polyline_runs(mobject, runs):
    """Rewrite ``mobject`` as the given disjoint polyline runs."""
    mobject.clear_points()
    mobject.start_new_path(runs[0][0])
    for index, run in enumerate(runs):
        if index:
            mobject.start_new_path(run[0])
        mobject.add_points_as_corners(run[1:])
    return mobject


def _could_reach_raster(scene_points, pad=2.0):
    """Whether a mapped line's bounding box can touch the raster at all.

    Purely conservative: it answers ``True`` whenever there is any chance a
    pixel of the line is visible, so the exact clip still decides.  Its only
    job is to reject the hundreds of far-off source lines that the widened
    lattice produces before paying for the segment clip.
    """
    px = projected_to_pixels(project_to_camera(scene_points))
    return not (px[:, 0].max() < -pad or px[:, 0].min() > PIXEL_WIDTH + pad
                or px[:, 1].max() < -pad or px[:, 1].min() > PIXEL_HEIGHT + pad)


def _net_lines(sources, color=NET_COLOR, width=NET_WIDTH):
    """Bare line mobjects for a set of grid sources."""
    group = VGroup()
    for _ in sources:
        line = VMobject(color=color, stroke_width=width, fill_opacity=0.)
        line.set_stroke(opacity=NET_OPACITY)
        group.add(line)
    return group


def make_net(warp, reveal=None):
    """The warped physical grid: ``H_s`` images of the two source planes.

    Geometry is rebuilt only when ``s`` moves; the opacity follows the
    reveal tracker on every frame, because the warped mesh fades out as the
    orthogonal design mesh fades in.
    """
    sources = net_sources()
    net = _net_lines(sources)
    cache = {"s": None}

    def opacity_now():
        factor = 1.0 if reveal is None else 1.0 - float(reveal.get_value())
        return NET_OPACITY * max(factor, 0.0)

    def update(group):
        s = float(warp.get_value())
        if cache["s"] != s:
            cache["s"] = s
            for line, source in zip(group, sources):
                mapped = chart_to_scene(H_s(source, s))
                if not _could_reach_raster(mapped):
                    line.set_points_as_corners([mapped[0], mapped[0]])
                    line.set_stroke(opacity=0.0)
                    continue
                runs = net_visible_runs(mapped)
                if not runs:
                    line.set_points_as_corners([mapped[0], mapped[0]])
                    line.set_stroke(opacity=0.0)
                    continue
                set_polyline_runs(line, runs)
        opacity = opacity_now()
        for line in group:
            line.set_stroke(opacity=opacity if _axis_is_visible(line) else 0.0)
        return group

    net.add_updater(update)
    update(net)
    net.set_z_index(0)
    net.source_lines = tuple(sources)
    return net


def make_z_net(reveal):
    """The orthogonal design grid, revealed as the warped mesh fades.

    Its geometry is fixed -- the design chart is linear -- so the runs are
    clipped once and only the opacity is updated.
    """
    sources = z_net_sources()
    znet = _net_lines(sources)
    for line, source in zip(znet, sources):
        mapped = chart_to_scene(source)
        runs = net_visible_runs(mapped)
        if runs:
            set_polyline_runs(line, runs)
        else:
            line.set_points_as_corners([mapped[0], mapped[0]])

    def update(group):
        opacity = NET_OPACITY * float(reveal.get_value())
        for line in group:
            line.set_stroke(opacity=opacity if _axis_is_visible(line) else 0.0)
        return group

    znet.add_updater(update)
    update(znet)
    znet.set_z_index(0)
    znet.source_lines = tuple(sources)
    return znet


def _x_axis_opacity(reveal):
    """Gray physical images: full while they are the frame, a ghost after."""
    factor = 1.0 if reveal is None else float(reveal.get_value())
    return 1.0 - (1.0 - X_AXIS_GHOST_OPACITY) * factor


def make_frame(warp, reveal=None):
    """The gray dashed images of the original physical axes.

    They are dashed so that, where they coincide exactly with the solid
    deep-blue design axes at ``s = 1``, the two families remain readable
    without moving either axis.
    """
    frame = _make_axis_frame(
        warp, lambda index, source, s: H_s(source, s),
        (X_AXIS_COLOR, X_AXIS_COLOR, X_AXIS_COLOR),
        dash=(X_DASH_COUNT, X_DASH_RATIO),
        source_of=physical_axis_source, bounds=(AXIS_LO, AXIS_HI),
        opacity_source=lambda: _x_axis_opacity(reveal),
        width=X_AXIS_WIDTH, z_index=X_AXIS_Z_INDEX)
    for head in frame.arrowheads:
        head.set_z_index(Z_AXIS_Z_INDEX)
    return frame


def make_design_frame(reveal):
    """The straight, solid deep-blue design-coordinate axes."""
    return _make_axis_frame(
        None, lambda index, source, _s: source,
        (Z_AXIS_COLOR, Z_AXIS_COLOR, Z_AXIS_COLOR),
        source_of=axis_source, bounds=(AXIS_LO, AXIS_HI),
        opacity_source=lambda: float(reveal.get_value()),
        width=Z_AXIS_WIDTH, z_index=Z_AXIS_Z_INDEX)


def _make_axis_frame(warp, map_axis, colors, dash=None, source_of=axis_source,
                     bounds=None, opacity_source=None, width=X_AXIS_WIDTH,
                     z_index=1):
    """Build an axis frame whose lines are ``map_axis`` images of the axes.

    ``dash`` is an optional ``(num_dashes, dashed_ratio)`` pattern.  A dashed
    axis carries exactly the same geometry as a solid one: the stroke is only
    broken into sub-curves, never shifted, shortened or offset.

    ``opacity_source`` is a callable returning the current opacity, so a
    frame can fade with the reveal tracker without an opacity animation
    fighting the geometry updater.

    The frame, its arrowheads and the axis labels all read the same
    :func:`axis_geometry`, so the drawn shaft, the head and the label can
    never disagree about where the end of the axis is.
    """
    frame = VGroup()
    lines, heads = [], []
    for color in colors:
        line = VMobject(color=color, stroke_width=width, fill_opacity=0.)
        head = VMobject(color=color, stroke_width=0., fill_opacity=1.)
        lines.append(line)
        heads.append(head)
        frame.add(line, head)

    def base_opacity():
        return 1.0 if opacity_source is None else float(opacity_source())

    def update(group):
        s = float(warp.get_value()) if warp is not None else 1.0
        base = base_opacity()
        for index, (line, head, color) in enumerate(zip(lines, heads, colors)):
            geometry = axis_geometry(index, s, source_of=source_of,
                                     map_axis=map_axis, bounds=bounds)
            if geometry is None:
                line.set_points_as_corners([np.zeros(3), np.zeros(3)])
                head.set_points_as_corners([np.zeros(3)] * 3)
                head.set_fill(opacity=0.0)
                continue
            line.set_points_as_corners(geometry["points"])
            _set_arrow_head(head, geometry["tip"],
                            geometry["screen_tangent"],
                            length=AXIS_TIP_LENGTH_PX / PIXELS_PER_SCENE_UNIT,
                            base=AXIS_TIP_BASE_PX / PIXELS_PER_SCENE_UNIT)
            head.set_fill(color=color, opacity=base)
            if dash is None:
                line.set_stroke(color=color, width=width, opacity=base)
            else:
                line.set_stroke(opacity=0.0)
        return group

    frame.add_updater(update)
    update(frame)
    frame.axis_lines = tuple(lines)
    frame.arrowheads = tuple(heads)
    frame.set_z_index(z_index)
    if dash is None:
        frame.dashed_lines = ()
        return frame

    # Dashed frame: the solid line keeps its exact geometry but is drawn
    # invisible, and one dash holder per axis carries the visible stroke.
    dashes = []
    for line in lines:
        line.set_stroke(opacity=0.)
        holder = VMobject(color=line.get_stroke_color(),
                          stroke_width=width, fill_opacity=0.)
        dashes.append(holder)
        frame.add(holder)

    def update_dashes(group):
        base = base_opacity()
        for line, holder in zip(lines, dashes):
            if not _axis_is_visible(line) or base <= 0.0:
                holder.set_points_as_corners([np.zeros(3)] * 3)
                holder.set_stroke(opacity=0.)
                continue
            holder.become(DashedVMobject(
                line, num_dashes=dash[0], dashed_ratio=dash[1],
                color=line.get_stroke_color()))
            holder.set_z_index(z_index)
            holder.set_stroke(width=width, opacity=base)
        return group

    frame.dashed_lines = tuple(dashes)
    frame.add_updater(update_dashes)
    update_dashes(frame)
    return frame


def _axis_is_visible(line):
    """Whether an axis line currently carries a real, nonzero-length span."""
    anchors = line.get_anchors()
    if len(anchors) < 2 or np.allclose(anchors, 0.):
        return False
    return bool(np.linalg.norm(anchors[-1] - anchors[0]) > 1e-9)


def scene_point_at_depth(projected_xy, depth):
    """Scene point that projects to ``projected_xy`` at camera depth ``depth``.

    The camera projects a scene point ``p`` as ``(p @ R) * factor * zoom``,
    where ``factor = f / (f - depth)``.  Inverting that for a *known* depth
    gives the scene point whose projection is exactly the requested screen
    point.  Building the arrowhead this way keeps its projected size
    independent of the scene scale and of the perspective factor.
    """
    camera = reference_camera()
    rotation = camera.get_rotation_matrix()
    factor = camera.get_focal_distance() / max(
        camera.get_focal_distance() - depth, 1e-6)
    scale = camera.get_zoom() * factor
    camera_point = np.array([float(projected_xy[0]) / scale,
                              float(projected_xy[1]) / scale,
                              float(depth)])
    return rotation.T @ camera_point


def _set_arrow_head(head, tip, direction, length=None, base=None):
    """Set a filled arrowhead whose apex is the scene-space ``tip``.

    The head is built in *projected* space: the apex is the tip, and the
    two base corners are placed symmetrically behind it, perpendicular to
    the projected tangent.  All three corners are then lifted into the
    scene at the tip's own depth, so the head is a flat triangle that
    always faces the viewer and never foreshortens into a blob.

    The old construction used a 3-D cone around the tangent, with a helper
    vector that switched between ``e_z`` and ``e_y`` once the tangent came
    within 0.9 of either.  On the receding ``x_2`` axis the transported
    tangent is ``(0, 1, 2*lambda*b)``, whose ``e_z`` component is above
    0.9 for a large part of the morph, so the head flipped its orientation
    in mid-morph and its base ring projected almost onto the apex.  On
    screen that reads as a blob rather than an arrow, and the flip is what
    put the arrow on the wrong end of the axis.

    ``length`` and ``base`` are in *projected* units (raster pixels divided
    by the pixels-per-unit of the raster).
    """
    tip = np.asarray(tip, dtype=float)
    direction = np.asarray(direction, dtype=float)
    norm = float(np.linalg.norm(direction))
    if norm < 1e-12:
        head.set_points_as_corners([np.zeros(3)] * 3)
        head.set_fill(opacity=0.)
        return
    direction = direction / norm
    # A projected-space perpendicular to the tangent.
    perpendicular = np.array([-direction[1], direction[0]])
    if length is None:
        length = AXIS_TIP_LENGTH_PX / PIXELS_PER_SCENE_UNIT
    if base is None:
        base = AXIS_TIP_BASE_PX / PIXELS_PER_SCENE_UNIT
    tip_projected = project_to_camera(tip[None, :])[0]
    depth = float(np.dot(tip - reference_camera().frame_center,
                          reference_camera().get_rotation_matrix()[2]))
    back_projected = tip_projected - length * direction
    left_projected = back_projected + base * perpendicular
    right_projected = back_projected - base * perpendicular
    head.set_points_as_corners([
        scene_point_at_depth(tip_projected, depth),
        scene_point_at_depth(left_projected, depth),
        scene_point_at_depth(right_projected, depth),
        scene_point_at_depth(tip_projected, depth),
    ])




def make_origin_marker():
    """The equilibrium, drawn as a small solid dot at the chart origin."""
    dot = Dot3D(point=chart_to_scene(np.zeros(3)), radius=ORIGIN_RADIUS,
                color=TEXT_COLOR, stroke_width=0., fill_opacity=1.)
    dot.set_z_index(5)
    return dot


def make_trajectory_curve(x0, warp, color=TRAIL_COLORS[0]):
    """One complete closed-loop trajectory, as a static ``H_s`` image.

    The drawn curve is the ``H_s`` image of the exact physical solution over
    the full model interval.  It never reads the model clock: only the chart
    parameter deforms this complete static path, with no history tail.  At
    ``s = 0`` it is the physical solution; at ``s = 1`` it is the design
    solution ``z(t) = Phi(x(t))``.
    """
    data = build_trajectory(x0)
    curve = VMobject(color=color, stroke_width=TRAIL_WIDTH, fill_opacity=0.)
    cache = {"s": None, "mapped": None}

    def update(mob):
        s = float(warp.get_value())
        if cache["s"] != s:
            cache["s"] = s
            cache["mapped"] = clip_to_subject(H_s(data["points_arc"], s))
        mapped = cache["mapped"]
        if mapped is None:
            mob.set_points_as_corners([np.zeros(3), np.zeros(3)])
            mob.set_stroke(opacity=0.0)
            return mob
        mob.set_points_as_corners(chart_to_scene(mapped))
        mob.set_stroke(opacity=TRAIL_OPACITY)
        return mob

    curve.add_updater(update)
    update(curve)
    return curve


def make_state_dot(x0, clock, warp, color=TRAIL_COLORS[0]):
    """Solid state marker riding the analytic closed-loop solution."""
    seed = np.asarray(x0, dtype=float)
    dot = Dot3D(point=chart_to_scene(H_s(analytic_state(T_MODEL_START, seed), 0.)),
                radius=DOT_RADIUS, color=color,
                stroke_width=0., fill_opacity=1.)
    dot.set_z_index(6)

    def update(mob):
        target = chart_to_scene(
            H_s(analytic_state(float(clock.get_value()), seed),
                float(warp.get_value())))
        mob.shift(target - mob.get_center())
        return mob

    dot.add_updater(update)
    return dot


def _axis_label_anchor(index, s, source_of, map_axis, inside, side_sign):
    """Scene position for a label riding an axis tip, upright and unrotated.

    ``inside`` is the distance back along the shaft, in scene units, and
    ``side_sign`` picks one perpendicular side.  The two labels of a pair of
    exactly coincident axes use the same ray and opposite sides, so neither
    the stroke nor the other glyph is overprinted and no axis is offset.
    """
    geometry = axis_geometry(index, s, source_of=source_of,
                             map_axis=map_axis, bounds=(AXIS_LO, AXIS_HI))
    if geometry is None:
        return None
    tip = geometry["tip"]
    unit = geometry["screen_tangent"]
    normal = np.array([-unit[1], unit[0]])
    along = -inside * unit
    side = side_sign * AXIS_LABEL_SIDE_OFFSET * normal
    return (tip + screen_offset_to_scene(along, tip)
            + screen_offset_to_scene(side, tip))


def make_axis_labels(warp, reveal=None):
    """The three gray labels of the transported physical axes."""
    labels, pristine = [], []
    for tex in (r"x_1", r"x_2", r"x_3"):
        label = MathTex(tex, color=X_AXIS_COLOR,
                        font_size=AXIS_LABEL_FONT_SIZE,
                        tex_template=BOLD_TEX_TEMPLATE)
        labels.append(label)
        pristine.append(_label_pristine(label))

    def update(_mob):
        s = float(warp.get_value())
        # the gray labels leave with the reveal: at s = 1 the ghost x1 label
        # would sit on top of the z3 label
        opacity = 1.0 - min(1.0, 2.0 * (0.0 if reveal is None
                                        else float(reveal.get_value())))
        for index, label in enumerate(labels):
            target = _axis_label_anchor(
                index, s, physical_axis_source,
                lambda i, source, _s: H_s(source, _s),
                AXIS_LABEL_GAP, 1.0)
            if target is None:
                continue
            _place_label(label, target, pristine[index])
            label.set_opacity(opacity)
        return _mob

    for label in labels:
        label.add_updater(update)
    return VGroup(*labels)


def make_design_axis_labels(reveal):
    """The three deep-blue labels of the straight design axes.

    They are placed once, at ``s = 1``: the design axes do not move.  Each
    label sits further inside its tip than the gray label of the coincident
    physical axis and on the opposite side of the shaft.
    """
    labels = []
    for index, tex in enumerate((r"z_1", r"z_2", r"z_3")):
        label = MathTex(tex, color=Z_AXIS_COLOR,
                        font_size=AXIS_LABEL_FONT_SIZE,
                        tex_template=BOLD_TEX_TEMPLATE)
        pristine = _label_pristine(label)
        target = _axis_label_anchor(
            index, 1.0, axis_source,
            lambda i, source, _s: source,
            AXIS_LABEL_GAP + AXIS_LABEL_SEPARATION, -1.0)
        if target is not None:
            _place_label(label, target, pristine)
        labels.append(label)

    def update(_mob):
        opacity = max(0.0, 2.0 * float(reveal.get_value()) - 1.0)
        for label in labels:
            label.set_opacity(opacity)
        return _mob

    for label in labels:
        label.add_updater(update)
    update(None)
    return VGroup(*labels)


# --------------------------------------------------------------------------- #
# Equation card.
# --------------------------------------------------------------------------- #

#: the physical system, in the physical coordinates
PHYSICAL_SYSTEM_TEX = (r"\left\{\begin{array}{@{}l@{}}"
                       r"\dot x_1 = x_1^2+x_2\\"
                       r"\dot x_2 = x_3\\"
                       r"\dot x_3 = u"
                       r"\end{array}\right.")
#: the control law, split into its two named parts
CONTROL_TEX = (r"\begin{array}{@{}l@{}}"
               r"u=\underbrace{-2z_2^2-2z_1z_3}_{\text{compensation}}\\[2pt]"
               r"\quad+\underbrace{-2z_1-4z_2-3z_3}_{\text{stabilization}}"
               r"\end{array}")
#: the linear closed loop in the design coordinates
LINEAR_SYSTEM_TEX = (r"\left\{\begin{array}{@{}l@{}}"
                     r"\dot z_1 = z_2\\"
                     r"\dot z_2 = z_3\\"
                     r"\dot z_3 = -2z_1-4z_2-3z_3"
                     r"\end{array}\right.")

#: the warp phase: the chart is the only thing that moves
WARP_HEAD_TEX = r"q=H_s(x)"
WARP_SYSTEM_TEX = (r"\left\{\begin{array}{@{}l@{}}"
                   r"q_1 = x_1\\"
                   r"q_2 = x_2+s\,x_1^2\\"
                   r"q_3 = x_3+2s\,x_1\left(x_2+x_1^2\right)"
                   r"\end{array}\right.")
#: fraction of ``s`` over which the card hands over from plant to warp
WARP_CARD_RAMP = 0.06

EQUATION_FONT_SIZE = 30
EQUATION_PANEL_LEFT_PX, EQUATION_PANEL_TOP_PX = 40.0, 30.0
#: opaque paper margin around the equations, in raster pixels
PANEL_PADDING_PX = 14.0
#: a hairline border, so anything the opaque panel covers reads as
#: 'behind the panel' rather than as a missing stroke
PANEL_BORDER_COLOR = "#E2E8F0"
#: the raster rectangle of the actual card, refreshed by the panel builder
RESERVED_CARD_PX = ((26.0, 16.0, 760.0, 330.0),)

class _DigitReadout(VGroup):
    """A fixed readout whose glyphs are built once and never rebuilt.

    ``DecimalNumber.set_value`` replaces the number's submobjects, and a
    mobject created after the panel was fixed in frame is no longer
    registered with the camera -- the digits would leave the card and tilt
    with the view.  Here every slot carries its own glyphs from the start,
    so an update only flips opacities.
    """

    DIGITS = "0123456789"

    def __init__(self, value=0.0, num_decimal_places=2,
                 font_size=EQUATION_FONT_SIZE, color=TEXT_COLOR):
        super().__init__()
        self._decimals = int(num_decimal_places)
        self._value = None
        for char in f"{0.0:.{self._decimals}f}":
            chars = "." if char == "." else self.DIGITS
            slot = VGroup()
            for glyph_char in chars:
                slot.add(MathTex(glyph_char, font_size=font_size,
                                 color=color, tex_template=BOLD_TEX_TEMPLATE))
            for glyph in slot:
                glyph.align_to(slot[0], np.array([0., -1., 0.]))
            slot.chars = {glyph_char: glyph
                          for glyph_char, glyph in zip(chars, slot)}
            self.add(slot)
        self.arrange(np.array([1., 0., 0.]), buff=0.05,
                     aligned_edge=np.array([0., -1., 0.]))
        self.show(value, 1.0)

    def show(self, value, opacity=1.0):
        """Display ``value`` by revealing one prebuilt glyph per slot."""
        self._value = float(value)
        text = f"{max(self._value, 0.0):.{self._decimals}f}"
        if len(text) != len(self.submobjects):
            text = text[-len(self.submobjects):]
        for slot, char in zip(self.submobjects, text):
            for glyph_char, glyph in slot.chars.items():
                glyph.set_opacity(opacity if glyph_char == char else 0.0)
        return self

    def get_value(self):
        return 0.0 if self._value is None else self._value


def _card_around(block, left_px, top_px, right_px=None):
    """Place ``block`` at a raster corner and give it an opaque white card.

    The placement is computed from the *family* bounds: an ``SVGMobject``
    keeps an empty point array of its own, so the geometry lives in its
    children.  All four edges are measured after the shift, in one
    coordinate system, and the card is sized from those edges so it always
    covers what is printed.
    """
    family = block.family_members_with_points()
    left_edge = min(mm.get_left()[0] for mm in family)
    top_edge = max(mm.get_top()[1] for mm in family)
    right_edge = max(mm.get_right()[0] for mm in family)
    if right_px is not None:
        # align the *right* edge instead, so the card hugs the empty corner
        left_px = right_px - (right_edge - left_edge) * PIXEL_WIDTH / FRAME_WIDTH
    left = (left_px - PIXEL_WIDTH / 2) * FRAME_WIDTH / PIXEL_WIDTH
    top = (PIXEL_HEIGHT / 2 - top_px) * FRAME_HEIGHT / PIXEL_HEIGHT
    block.shift(np.array([left - left_edge, top - top_edge, 0.0]))
    family = block.family_members_with_points()
    left_edge = min(mm.get_left()[0] for mm in family)
    right_edge = max(mm.get_right()[0] for mm in family)
    top_edge = max(mm.get_top()[1] for mm in family)
    bottom_edge = min(mm.get_bottom()[1] for mm in family)
    pixel_bbox = (left_px, top_px,
                  left_px + (right_edge - left_edge) * PIXEL_WIDTH / FRAME_WIDTH,
                  top_px + (top_edge - bottom_edge) * PIXEL_HEIGHT / FRAME_HEIGHT)
    card = Rectangle(
        width=(pixel_bbox[2] - pixel_bbox[0] + 2 * PANEL_PADDING_PX)
        * FRAME_WIDTH / PIXEL_WIDTH,
        height=(pixel_bbox[3] - pixel_bbox[1] + 2 * PANEL_PADDING_PX)
        * FRAME_HEIGHT / PIXEL_HEIGHT,
        stroke_color=PANEL_BORDER_COLOR, stroke_width=1.6,
        fill_color=WHITE, fill_opacity=1.)
    card.move_to(np.array([0.5 * (left_edge + right_edge),
                           0.5 * (top_edge + bottom_edge), 0.0]))
    card.set_z_index(9)
    block.set_z_index(10)
    card_pixel_bbox = (pixel_bbox[0] - PANEL_PADDING_PX,
                       pixel_bbox[1] - PANEL_PADDING_PX,
                       pixel_bbox[2] + PANEL_PADDING_PX,
                       pixel_bbox[3] + PANEL_PADDING_PX)
    return card, pixel_bbox, card_pixel_bbox


def make_equation_panel(warp=None, reveal=None, clock=None):
    """One opaque top-left card carrying the three phases of the film.

    * plant -- the physical system and the control law, its compensation and
      stabilization terms underbraced;
    * warp -- the chart substitution ``q = H_s(x)`` with the live ``s`` and
      the (frozen) model time, so the card states exactly what moves and
      what does not;
    * design -- the linear closed loop in ``z``.

    The card is sized from the union of the three blocks, so it never moves
    or resizes when the phase changes, and its raster rectangle becomes the
    mask the background net is cut around.
    """
    global RESERVED_CARD_PX
    physical = MathTex(PHYSICAL_SYSTEM_TEX, font_size=EQUATION_FONT_SIZE,
                       color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    control = MathTex(CONTROL_TEX, font_size=EQUATION_FONT_SIZE,
                      color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    physical_block = VGroup(physical, control).arrange(
        np.array([0., -1., 0.]), buff=0.32,
        aligned_edge=np.array([-1., 0., 0.]))
    head = MathTex(WARP_HEAD_TEX, font_size=EQUATION_FONT_SIZE,
                   color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    system = MathTex(WARP_SYSTEM_TEX, font_size=EQUATION_FONT_SIZE,
                     color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    status = VGroup(
        MathTex(r"s=", font_size=EQUATION_FONT_SIZE, color=TEXT_COLOR,
                tex_template=BOLD_TEX_TEMPLATE),
        _DigitReadout(0.0, num_decimal_places=2,
                      font_size=EQUATION_FONT_SIZE,
                      color=TEXT_COLOR),
        MathTex(r"\quad t=", font_size=EQUATION_FONT_SIZE, color=TEXT_COLOR,
                tex_template=BOLD_TEX_TEMPLATE),
        _DigitReadout(0.0, num_decimal_places=2,
                      font_size=EQUATION_FONT_SIZE,
                      color=TEXT_COLOR),
        MathTex(r"\;\text{(frozen)}", font_size=EQUATION_FONT_SIZE,
                color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE),
    ).arrange(np.array([1., 0., 0.]), buff=0.10,
              aligned_edge=np.array([0., -1., 0.]))
    s_number, t_number = status[1], status[3]
    warp_block = VGroup(head, system, status).arrange(
        np.array([0., -1., 0.]), buff=0.26,
        aligned_edge=np.array([-1., 0., 0.]))
    linear = MathTex(LINEAR_SYSTEM_TEX, font_size=EQUATION_FONT_SIZE,
                     color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    block = VGroup(physical_block, warp_block, linear)
    card, pixel_bbox, card_pixel_bbox = _card_around(
        block, EQUATION_PANEL_LEFT_PX, EQUATION_PANEL_TOP_PX)
    # Every block starts at the same left/top corner -- the *card's* printed
    # corner, not one block's -- so the card never shifts when the phase
    # changes and no block pokes out of it.
    printed_left = block.get_left()[0]
    printed_top = block.get_top()[1]
    for other in (warp_block, linear):
        other.align_to(np.array([printed_left, 0., 0.]),
                       np.array([-1., 0., 0.]))
        other.align_to(np.array([0., printed_top, 0.]),
                       np.array([0., 1., 0.]))

    panel = VGroup(card, physical_block, warp_block, linear)
    panel.card = card
    panel.physical_block = physical_block
    panel.physical = physical
    panel.control = control
    panel.warp_block = warp_block
    panel.warp_head = head
    panel.warp_system = system
    panel.s_number = s_number
    panel.t_number = t_number
    panel.linear = linear
    panel.pixel_bbox = pixel_bbox
    panel.card_pixel_bbox = card_pixel_bbox
    panel.physical_tex = PHYSICAL_SYSTEM_TEX
    panel.control_tex = CONTROL_TEX
    panel.warp_tex = WARP_SYSTEM_TEX
    panel.linear_tex = LINEAR_SYSTEM_TEX

    def phase_opacities():
        s = 0.0 if warp is None else float(warp.get_value())
        r = 0.0 if reveal is None else float(reveal.get_value())
        ramp = 0.0 if warp is None else min(max(s / WARP_CARD_RAMP, 0.0), 1.0)
        # sequential hand-over: the warp card leaves in the first half of the
        # reveal, the linear card arrives in the second, never both at once
        leave = 1.0 - min(1.0, 2.0 * r)
        arrive = max(0.0, 2.0 * r - 1.0)
        return (1.0 - ramp) * leave, ramp * leave, arrive

    def sync(number, value, opacity):
        # Only opacities move: no glyph is ever rebuilt, so the readout
        # keeps its camera registration and its stacking order.
        number.show(value, opacity)

    def update(mob):
        plant, carried, design = phase_opacities()
        physical_block.set_opacity(plant)
        warp_block.set_opacity(carried)
        linear.set_opacity(design)
        sync(s_number, 0.0 if warp is None else float(warp.get_value()),
             carried)
        sync(t_number, 0.0 if clock is None else float(clock.get_value()),
             carried)
        return mob

    panel.add_updater(update)
    update(panel)
    RESERVED_CARD_PX = (card_pixel_bbox,)
    return panel


def equation_panel_clearance(panel, samples=11):
    """True when the equation card is opaque, complete and net-free.

    Legibility is guaranteed by construction: the card is opaque white paper
    that covers its equations, the background net is masked out of its
    rectangle at every sampled chart parameter, and the card stays inside
    the raster.
    """
    left, top, right, bottom = panel.pixel_bbox
    if (left < 20 or top < 20 or right > PIXEL_WIDTH - 20
            or bottom > PIXEL_HEIGHT - 20):
        return False
    if float(panel.card.get_fill_opacity()) < 1.0:
        return False
    if panel.card.get_fill_color() != WHITE:
        return False
    card_left, card_top, card_right, card_bottom = panel.card_pixel_bbox
    if (card_left > left or card_top > top or card_right < right
            or card_bottom < bottom):
        return False
    for s in np.linspace(0.0, 1.0, int(samples)):
        for source in net_sources():
            runs = net_visible_runs(chart_to_scene(H_s(source, s)))
            for run in runs:
                px = projected_to_pixels(project_to_camera(run))
                inside = ((px[:, 0] >= card_left) & (px[:, 0] <= card_right)
                          & (px[:, 1] >= card_top)
                          & (px[:, 1] <= card_bottom))
                if inside.any():
                    return False
    return True




# Keep every render inside this topic directory.  The delivery copy lives in
# the per-scene subdirectory FeedbackLinearization3DClosedLoop/1080p30/.
here = Path(__file__).resolve().parent
config.media_dir = str(here / 'media')
config.tex_dir = str(here / 'media' / 'Tex')
config.video_dir = str(here / 'media' / 'videos')
config.images_dir = str(here / 'media' / 'images')
config.background_color = WHITE


class FeedbackLinearization3DClosedLoop(ThreeDScene):
    """Closed-loop feedback linearization of a relative-degree-three plant."""

    def construct(self):
        self.camera.background_color = WHITE
        self.set_camera_orientation(
            phi=CAMERA_PHI, theta=CAMERA_THETA, zoom=CAMERA_ZOOM,
            focal_distance=CAMERA_FOCAL_DISTANCE,
            frame_center=np.array(CAMERA_FRAME_CENTER, dtype=float),
        )
        clock = ValueTracker(T_MODEL_START)
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        self.design_clock = clock
        self.replay_clock = clock
        self.warp = warp
        self.reveal = reveal

        # The card is built first: its raster rectangle is the mask the
        # background nets are cut around, and the net builders read it.
        equations = make_equation_panel(warp, reveal, clock)
        net = make_net(warp, reveal)
        z_net = make_z_net(reveal)
        frame = make_frame(warp, reveal)
        design_axes = make_design_frame(reveal)
        origin = make_origin_marker()
        paths = VGroup(*[make_trajectory_curve(seed, warp, color)
                         for seed, color in zip(HIGHLIGHT_SEEDS, TRAIL_COLORS)])
        dots = VGroup(*[make_state_dot(seed, clock, warp, color)
                        for seed, color in zip(HIGHLIGHT_SEEDS, TRAIL_COLORS)])
        labels = make_axis_labels(warp, reveal)
        design_labels = make_design_axis_labels(reveal)

        self.net = net
        self.z_net = z_net
        self.axis_frame = frame
        self.design_axes = design_axes
        self.paths = paths
        self.dots = dots
        self.equations = equations
        self.design_labels = design_labels

        for group in (net, z_net, frame, design_axes, origin, paths, dots):
            group.update(0)
        labels.update(0)
        design_labels.update(0)
        equations.update(0)
        self.add(net, z_net, frame, design_axes, origin, paths, dots)
        self.add_fixed_orientation_mobjects(*labels, *design_labels)
        self.add_fixed_in_frame_mobjects(equations)
        self.wait(T_ESTABLISH)

        self.stage_history = [("physical", 0.0)]
        self.layer_history = ["warped_grid", "design_grid", "x_images",
                              "z_axes", "trails", "state_markers"]
        # 1. Physical playback at s = 0, linear video-to-model time.
        self.play(clock.animate.set_value(T_MODEL_END),
                  run_time=T_RUN, rate_func=linear)

        # 2. Forward chart warp with the model clock frozen at t = T_MODEL_END.
        self.stage_history.append(("warp", 1.0))
        self.play(warp.animate.set_value(1.0),
                  run_time=T_WARP, rate_func=smooth_rate)

        # 3. Reveal the orthogonal design grid, the straight z axes and the
        #    linear closed-loop equations.
        self.stage_history.append(("reveal", 1.0))
        self.play(reveal.animate.set_value(1.0),
                  run_time=T_REVEAL, rate_func=smooth_rate)

        # 4. Reset to the same initial states and replay the linear system
        #    with the identical linear map and wall-clock duration.
        self.stage_history.append(("reset", 0.0))
        self.play(dots.animate.set_opacity(0.0), run_time=T_RESET / 2)
        clock.set_value(T_MODEL_START)
        self.update_mobjects(0.)
        self.play(dots.animate.set_opacity(1.0), run_time=T_RESET / 2)

        self.stage_history.append(("linear", 1.0))
        self.play(clock.animate.set_value(T_MODEL_END),
                  run_time=T_REPLAY, rate_func=linear)

        for group in (net, z_net, frame, design_axes, origin, paths, dots):
            group.clear_updaters()
            for mob in group:
                mob.clear_updaters()
        for label in (*labels, *design_labels):
            label.clear_updaters()
        equations.clear_updaters()
        self.wait(T_FREEZE)





def smooth_rate(alpha):
    """Slow in, slow out: the chart morph is one continuous deformation."""
    alpha = float(alpha)
    return alpha * alpha * (3.0 - 2.0 * alpha)
