#!/usr/bin/env python3
"""3-D closed-loop feedback linearization, seen through a coordinate chart.

The plant (relative degree three, output ``y = x1``) is

    xdot1 = x1**2 + x2, xdot2 = x3, xdot3 = u,   y = x1,

and the design coordinates ``z = Phi(x) = (x1, x2 + x1**2, x3 + 2 x1 (x2 + x1**2))``
turn the closed loop into the linear system ``zdot = A z`` with
``A = [[0, 1, 0], [0, 0, 1], [-2, -4, -3]]``.

The video first presents the linear closed loop in the design coordinates z,
the exact conversion z = Phi(x), colored straight z axes, and black physical
x axes drawn through H_1. The colored z axes then disappear as the black
physical axes deform through H_s back to the x chart; the video ends with the
coupled physical-coordinate closed-loop equations. The homotopy is the plain
linear blend of identity and the chart map,

    H_s(x) = (1-s) x + s Phi(x),    s in [0,1],

with exact endpoints H_0=id and H_1=Phi. There is no extra, purely visual
term: every drawn object is the H_s image of a fixed source line. In
particular the physical x2 axis maps to (0, b, 0) for every s, so it stays
straight while the x1 axis bends into the cubic (a, a^2, 2a^3). The
coordinate net, black physical axes, complete highlighted paths and state
dots share H_s. Colored z axes are straight and are shown only in the
opening design-chart phase; a fixed top-right legend names the two axis
families (black = H_s image of the physical x axes, colored = the straight z
axes). There is no vector-field or streamline overlay. The model clock
freezes during the chart morph.
Timeline: the picture opens in the design chart (s = 1) and the closed loop
runs there; the model clock is then frozen and the chart morphs back to the
physical chart (s = 1 -> 0) with every object deforming together.  The
highlighted trajectories are complete static curves over the whole model
interval: they never grow and they never carry a fading tail, so the whole
solution set stays visible and comparable in both charts.  Only the solid
state markers move; they fade out before the shared model clock rewinds and
fade back in at the seeds for the physical-chart replay.

Drawing contract
----------------
* One model-time ``ValueTracker`` drives the state dots. A second tracker
  carries the chart parameter ``s``; it is a presentation parameter, never a
  dynamics clock.
* The model clock is frozen while the chart morphs.
* Colored straight z axes disappear as the black physical x axes deform by
  H_s; labels identify their respective coordinates truthfully. A fixed
  legend card names both families for the whole opening phase.
* A strengthened blue-gray coordinate net remains mapped by H_s throughout.
  The lattice is defined in the physical chart with one uniform coordinate
  step, so the x-space endpoint shows square front-facing cells; the z-space
  opening and every intermediate frame show the same lattice warped by the
  nonlinear transport. The net bleeds to the frame edges at the two chart
  endpoints.  A fixed top-left card shows the design system, then the
  expanded physical system; an independent fixed bottom-left card shows
  both directions of the coordinate conversion at one shared rendered
  size and style for the whole timeline, morph included.  No equations
  are shown at intermediate s on the system card.
* 16:9 output, 1920x1080.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import (
    DashedVMobject,
    DecimalNumber,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    Dot3D,
    Line,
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
)
from manim.mobject.text.numbers import string_to_mob_map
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
# It is deliberately much larger than the subject: the net is clipped in
# screen space, not in chart space, so it can run past the raster border
# and bleed to the frame edges instead of stopping mid-composition.
CHART_X_MIN, CHART_X_MAX = -14.0, 14.0
CHART_Y_MIN, CHART_Y_MAX = -14.0, 14.0
CHART_Z_MIN, CHART_Z_MAX = -20.0, 20.0
CHART_LO = np.array([CHART_X_MIN, CHART_Y_MIN, CHART_Z_MIN])
CHART_HI = np.array([CHART_X_MAX, CHART_Y_MAX, CHART_Z_MAX])
CHART_CENTER = 0.5 * (CHART_LO + CHART_HI)

# The subject -- the three axes, the highlighted trajectories and the state
# markers -- is clipped to its own box.  The subject must stay inside the
# raster, while the net is free to run past the frame border.
#
# The box is sized so that at the *x-chart endpoint* ``s=0`` every physical
# axis reaches out towards the frame edge: the ``x_1`` axis then runs
# straight across the frame, the ``x_3`` axis straight up it, and the
# ``x_2`` axis recedes diagonally to the left edge.  At ``s=1`` the same
# box is what caps the transported ``x_1`` axis, which is the cubic
# ``(a, a^2, 2a^3)``: its third coordinate is bounded by the ``z`` bound,
# which keeps it inside the raster as well.
#
# The box is far wider than the trajectories need (their chart coordinates
# stay within about +/-1.5, +/-2.4, +/-3.1): the extra room is what lets the
# axes run out to the border instead of stopping near the origin.
SUBJECT_X_MIN, SUBJECT_X_MAX = -6.10, 6.10
SUBJECT_Y_MIN, SUBJECT_Y_MAX = -13.40, 13.40
SUBJECT_Z_MIN, SUBJECT_Z_MAX = -3.30, 3.30
SUBJECT_LO = np.array([SUBJECT_X_MIN, SUBJECT_Y_MIN, SUBJECT_Z_MIN])
SUBJECT_HI = np.array([SUBJECT_X_MAX, SUBJECT_Y_MAX, SUBJECT_Z_MAX])

# The axes get their own box.  The subject box above is what keeps the
# trajectories on the raster, and widening it for the sake of one axis would
# let the paths run off the frame.  The axis box is therefore wider along
# ``x_2`` -- the receding direction, which the near-front view foreshortens
# the most -- so the black ``x_2`` axis reads as a real axis in the opening
# without touching the trajectory clipping.
#
# The near-front view at ``phi = 88`` puts ``x_2`` almost along the view
# direction, so one chart unit of ``x_2`` projects to only ``6.9`` px: the
# axis needs a long source span to read as an axis at all.  ``42`` gives
# about ``580`` px of projected length, which is a real axis on the raster
# while still keeping its shaft, arrowhead and label inside the frame.  The
# span is bounded by the raster, not by taste: at this camera angle a
# longer source would simply clip.
AXIS_CLIP_Y = 42.0
AXIS_LO = np.array([SUBJECT_X_MIN, -AXIS_CLIP_Y, SUBJECT_Z_MIN])
AXIS_HI = np.array([SUBJECT_X_MAX, AXIS_CLIP_Y, SUBJECT_Z_MAX])

# Affine display scale from chart coordinates to scene coordinates.  It is
# deliberately *uniform*: one and the same factor in all three directions,
# so no direction is stretched into a parallelogram.  Uniform scale is what
# makes the displayed lattice's cells square *at the physical x-chart
# endpoint* ``s=0``, where the lattice lines are the straight physical
# coordinate lines; at any other chart parameter ``H_s`` warps them and the
# cells are curved, not square.  Unlike the model homotopy itself, this is
# a display transformation and not a physical-coordinate transformation.
SCENE_SCALE = np.array([1.15, 1.15, 1.15]) * 1.0
#: delivered frame: 16:9, matching the planar reference
PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE = 1920, 1080, 30
FRAME_HEIGHT = 8.0
FRAME_WIDTH = FRAME_HEIGHT * PIXEL_WIDTH / PIXEL_HEIGHT

# Camera: a near-front view, orthographic in effect.  The third physical
# axis ``x_3`` points straight up the screen, ``x_1`` is the
# near-horizontal front axis, and ``x_2`` recedes into the screen with only
# a modest screen tilt, so the physical ``x_1``-``x_3`` plane is seen very
# close to face-on.  The frame centre is the chart origin, so the origin is
# drawn at the centre of the frame.
#
# The focal distance is enormous on purpose: the projection factor is
# ``f / (f - depth)``, so at this distance it differs from one by less than
# 0.02 % across the whole scene and the projection is orthographic to
# within a factor of ``1 + 2e-7``.  That is what makes equal world spacing
# project to equal screen spacing, so the endpoint grid gaps are uniform
# rather than shrinking with depth.
#
# ``theta = -88`` is chosen for the *opening* coverage, not for the endpoint.
# Manim builds the orientation as ``Rz(gamma) @ Rx(-phi) @ Rz(-theta - 90)``
# with ``gamma = 0``, so the third column of the first row is ``R02 = 0``
# *independently of phi*: the projected screen ``x`` of a point of the
# lattice plane depends on the chart pair ``(a, c)`` only through the first
# coordinate, ``screen_x = R00 a + R01 a^2``.  The constant-``x_3`` offset
# ``c`` therefore cannot move a line horizontally; it only decides where the
# line sits vertically.  That parabola has a vertex at ``a* = -R00 / (2R01)``,
# and everything left of its image is unreachable no matter what offsets are
# used -- so the horizontal fold is a property of *theta* alone.
#
# At ``theta = -84`` the vertex lands at pixel ``x = 629``, so a third of the
# frame could never be covered and widening the offset range only stacked
# strokes into a dark band at that fold.  ``theta = -88`` moves the vertex
# out of the raster entirely (``x = -40``) while keeping the projected
# ``x_1``/``x_3`` pitches equal to within 0.1 % and leaving ``x_2`` clearly
# separable from ``x_1``.  The full frame width is then reachable from a
# fixed offset range of roughly ``c in [-270, 1880]``.
#
# ``phi`` is *decoupled* from that fold: it only rotates the scene about the
# horizontal screen axis, i.e. it sets how much of the receding ``x_2``
# direction survives the projection.  ``phi = 88`` foreshortened one chart
# unit of ``x_2`` to 6.9 px; ``phi = 87.75`` lifts that to 7.3 px and the
# screen tilt of ``x_2``/``z_2`` to 48.3 degrees, while the front-plane
# aspect stays 1.0002, ``R02`` stays 0, the fold stays at ``x = -40`` and the
# near-orthographic depth behaviour is unchanged.  That is the whole effect
# of the "less foreshortened ``x_2``/``z_2``" revision.
CAMERA_PHI = 87.75 * DEGREES
CAMERA_THETA = -88 * DEGREES
CAMERA_ZOOM = 0.90
CAMERA_FOCAL_DISTANCE = 1.0e6
CAMERA_FRAME_CENTER = np.array([0.0, 0.0, 0.0])


# --------------------------------------------------------------------------- #
# Style tokens (ANIMATION_STYLE_GUIDE.md sections 2 and 4.2).
# --------------------------------------------------------------------------- #

#: axes, arrowheads and the equilibrium marker
AXES_COLOR = "#333333"
#: strengthened coordinate net, replacing the removed streamline layer
NET_COLOR = "#718A9B"
#: highlighted closed-loop trajectories
PATH_COLOR = "#C026A7"
#: distinct colors identify the three design-coordinate axes
Z_AXIS_COLORS = ("#4C78A8", "#E39C37", "#5A9B72")

#: dash pattern of the design-coordinate axes; the coincident physical axes
#: stay solid black so the two frames remain visually distinguishable without
#: any geometric offset
Z_DASH_COUNT = 13
Z_DASH_RATIO = 0.62

#: draw order of the design-coordinate axes.  They sit above the black
#: physical axes, which are geometrically coincident with them at s=1, so
#: the coloured dashes stay visible where the two frames overlap.
DESIGN_AXIS_Z_INDEX = 2

#: The design ``z`` axes and the physical ``x`` axes are geometrically
#: coincident at ``s=1`` for ``x_2``/``z_2`` and ``x_3``/``z_3``.  Their
#: labels therefore ride the same ray, on *opposite* screen sides, and are
#: separated along it: the black ``x`` label sits just inside the tip, the
#: coloured ``z`` label a further ``AXIS_LABEL_SEPARATION`` along the same
#: direction.  No axis is offset; only the labels move.
AXIS_LABEL_SEPARATION = 0.66

#: mapped coordinate net, visible but subordinate to axes and trajectories
NET_WIDTH, NET_OPACITY = 1.4, .38
AXIS_WIDTH = 2.6

#: a highlighted trajectory is one complete static stroke of defined weight
PATH_WIDTH, PATH_OPACITY = 3.0, .85

DOT_RADIUS, ORIGIN_RADIUS = .105, .07
#: axis label font size.  The labels are drawn fixed-orientation, so they
#: are seen upright and at full size whatever the projection does; the size
#: is generous enough to stay legible at 1080p.
AXIS_LABEL_FONT_SIZE = 44
AXIS_LABEL_GAP = .72         # scene units inside the axis tip
BOLD_TEX_TEMPLATE = TexTemplate()
BOLD_TEX_TEMPLATE.add_to_document(r"\boldmath")

# The background lattice is a *single* coordinate plane, not a stack of
# three-dimensional layers.  It lies in the physical ``x_1``-``x_3`` plane
# ``x_2 = 0`` and consists of two families of equally spaced straight
# lines: constant ``x_3`` running along ``x_1``, and constant ``x_1``
# running along ``x_3``.  One plane rather than many depth layers is what
# keeps the endpoint frame free of overlapping ghost lattices.
#
# The lattice is defined once, in the physical chart, and never replaced:
# every line the video draws at any chart parameter is the ``H_s`` image of
# one of these fixed source lines, so the square endpoint grid and the
# bent opening grid correspond one-to-one.  At ``s=0`` the drawn lines are
# the straight physical lines themselves and, under the orthographic
# near-front camera and the uniform display scale, their consecutive gaps
# are equal horizontally and vertically -- the cells are square.  At any
# other chart parameter the same lines are transported by ``H_s`` and bend,
# and their spacing changes; that curvature is the point of the morph.
#
# The offsets carry one and the same coordinate step in both families.
# The ``x_1`` family runs further because the frame is wider than it is
# tall: an ``x_1`` offset is visible while ``|x_1| * pitch_x < 960`` px and
# an ``x_3`` offset while ``|x_3| * pitch_y < 540`` px, with the pitches
# differing by less than one pixel.  The spans overshoot both offset sets
# so the lines run past the raster border and bleed to the frame edges at
# ``s=0``.  The lattice stays deliberately sparse: it is a background
# reference, not a field, well behind the black axes and magenta paths.
NET_STEP = 1.0
#: Coordinate step shared by *both* grid families.
#:
#: At the endpoint ``s=0`` the plane is the identity chart, so a
#: constant-``x_3`` line sits at raster row ``540 - pitch * c`` and a
#: constant-``x_1`` line at column ``960 + pitch * b``, with the same
#: ``pitch = 139.6`` px per chart unit.  Using one and the same step in both
#: families is therefore exactly what makes the endpoint cells square.
#:
#: The step is 1 rather than 2 because the frame is only ``1080 / 139.6 =
#: 7.7`` cells tall: at step 2 just three rows fit and the top and bottom
#: bands stay empty (measured worst endpoint gap 217 px), while at step 1
#: seven rows fit and the lattice reaches the border (worst gap 77 px).  The
#: extra density is 10 more lines, not a dense field.
NET_STEP = 1.0
NET_X3_ENDPOINT_STEP = NET_STEP
#: Uniform step of the *opening* crossing ``a0``, in chart units.
#:
#: Screen ``x`` of the lattice plane depends on the chart pair ``(a, c)``
#: only through ``a`` (``R02 = 0``), so the opening pitch is set by the
#: ``a0`` sampling, not by ``c``.  A uniform ``a0`` mesh therefore gives
#: uniform opening screen columns, while a uniform ``c`` mesh does not: with
#: ``c = -2 a0^3`` the mapping is cubic, so ``dc/da0`` vanishes at the
#: origin and a uniform ``c`` step bunches strokes into a dark band there.
NET_X3_A0_STEP = 0.5
#: Range of the opening crossing ``a0``, in chart units.
#:
#: The viewport needs ``a0`` from ``-11.47`` (pixel 0) to ``+5.73`` (pixel
#: 1920); the mesh runs a little past both so the lattice bleeds off the
#: border instead of stopping short.
NET_X3_A0_LO, NET_X3_A0_HI = -11.6, 5.9


def _x3_offsets():
    """Constant-``x_3`` offsets: uniform near the axis, ``a0``-uniform far out.

    The two requirements are disjoint, not competing:

    * the endpoint is square, and it only ever shows ``|c| <= 3.86``, so the
      *small* offsets must keep a uniform ``c`` step;
    * the opening needs uniform screen columns, and it reaches ``|c|`` of
      hundreds, where the same lines are far off the raster at ``s=0``.

    So the small offsets are taken from a uniform ``c`` mesh and the rest
    from a uniform ``a0`` mesh, with the ``a0`` mesh's own ``c`` values
    taking over strictly beyond the endpoint-visible band.  Every entry is still a
    single fixed straight line ``x_3 = c`` in the same plane, so line
    identity, the ``H_s`` correspondence and the one-plane construction are
    untouched.
    """
    # The uniform band must be *purely* uniform: the crossing mesh is kept
    # strictly outside it, so no ``a0`` offset can land between two band
    # offsets and break the equal spacing the endpoint depends on.
    band = 6.0
    visible = np.arange(-band, band + 1e-9, NET_X3_ENDPOINT_STEP)
    a0 = np.arange(NET_X3_A0_LO, NET_X3_A0_HI + 1e-9, NET_X3_A0_STEP)
    outer = -2.0 * a0 ** 3
    keep = np.abs(outer) > band + NET_X3_ENDPOINT_STEP + 1e-9
    merged = np.concatenate([outer[keep], visible])
    return tuple(float(v) for v in np.unique(np.round(merged, 9)))


NET_X3 = _x3_offsets()
NET_X1 = tuple(float(v) for v in np.arange(-6.0, 6.0 + 1e-9, NET_STEP))
NET_SPAN_X1 = (-40.0, 40.0)
#: Half-width of the ``x_3`` window sampled for each constant-``x_1`` line,
#: centred on ``-2 x_1^3`` (see ``net_sources``).  Wide enough to span the
#: raster vertically at the opening parameter.
NET_X3_WINDOW = 40.0
#: Floor for the per-line ``x_1`` half-window.  The window scales as
#: ``2.5 / a0^2`` so it brackets the narrow on-raster band; the floor keeps
#: near-axis lines sweeping a useful length.
NET_X1_WINDOW_MIN = 0.12
#: The ``x_3`` span the lattice is sampled over: past both the widest
#: per-line window (``-2 x_1^3 +- NET_X3_WINDOW``) and the outermost offset,
#: so every line can run off the raster border instead of stopping short.
_NET_SPAN_X3_HALF = max(2.0 * max(abs(v) for v in NET_X1) ** 3 + NET_X3_WINDOW,
                        max(abs(v) for v in NET_X3) + NET_X3_WINDOW)
NET_SPAN_X3 = (-_NET_SPAN_X3_HALF, _NET_SPAN_X3_HALF)
#: Dense enough that the drawn polyline follows the bent curve to well under
#: a pixel (measured worst chord error 0.73 px at this density, against a
#: 4 px bound), without paying for the far more expensive 2401-sample mesh:
#: the widened lattice leaves hundreds of lines on screen at the opening, so
#: per-line cost dominates the render.
NET_SAMPLES = 601
# The drawn axes are the H_s images of these physical source segments.  They
# are clipped to the chart box, so their span controls how far the colored
# design axes reach.  These are the *design* spans and stay as designed; the
# black physical axes use the longer ``PHYSICAL_AXIS_SPANS`` below.
#: The design (``z``) axes.  The ``z_2`` span is long for the same reason
#: the physical ``x_2`` one is: at ``phi = 88`` the ``x_2`` direction is
#: nearly the view direction, so one chart unit projects to only ``6.9`` px
#: and a short source would draw a stub instead of an axis.  The axis clip
#: box, not the span, decides where the tip lands.
AXIS_SPANS = (
    (-6.00, 6.00),
    (-32.00, 32.00),
    (-3.20, 3.20),
)

#: The black physical axes are lengthened so their tips approach the raster
#: edges at the *x-chart endpoint* ``s=0``, where each axis is a straight
#: physical line.  The spans are much longer than the subject box, so the
#: box -- not the span -- decides where each tip lands, and the tip is the
#: last point of the box crossing.
#
# The box bounds them from both directions.  At ``s=1`` the drawn ``x_1``
#: axis is the cubic ``(a, a^2, 2a^3)``, so the ``z`` bound caps ``|a|``
#: at ``(3.60 / 2)**(1/3) ~ 1.21`` and the axis stays inside the raster;
#: the drawn ``x_2`` axis is ``(0, b, lambda b^2)`` with ``lambda`` peaking
#: at ``0.4``, so ``|b|`` is capped at ``sqrt(3.60 / 0.4) ~ 3.00``.  The
#: straight ``x_3`` axis is bounded only by the box.  Every end is the
#: longest span that keeps the shaft, the arrowhead and both labels inside
#: the frame with a safe margin at every chart parameter.
PHYSICAL_AXIS_SPANS = (
    (-8.00, 8.00),
    (-42.00, 42.00),
    (-4.00, 4.00),
)
#: Number of samples the *visible* part of an axis is drawn with.  The
#: samples are spread uniformly over the visible source interval, so the
#: drawn shaft is the exact image of the source line under ``H_s`` and its
#: ends move continuously with the chart parameter.
AXIS_SAMPLES = 121
#: Arrowhead size, in raster pixels.  The head is built in *projected*
#: space, so it stays a legible arrow even on an axis that recedes almost
#: along the view direction, where a head of fixed scene size would project
#: to a sliver.  ``AXIS_TIP_LENGTH_PX`` is the distance from the apex to
#: the centre of the base; ``AXIS_TIP_BASE_PX`` is the *half* width of the
#: base, so the full base of the triangle is twice this.
AXIS_TIP_LENGTH_PX = 36.0
AXIS_TIP_BASE_PX = 13.0
#: stroke width of the hollow design (z) arrowheads; the physical (x)
#: arrowheads stay solid filled
AXIS_TIP_STROKE_WIDTH = 2.0
#: Number of samples used to *bracket* an axis clip boundary before it is
#: refined by bisection.  The bracket only has to be fine enough to contain
#: the boundary; the bisection then delivers the boundary itself, so the
#: visible end of an axis is a continuous function of the chart parameter.
AXIS_CLIP_SCAN = 1025
#: Legacy scene-unit sizes of the arrowhead.  The drawn head is measured in
#: raster pixels (``AXIS_TIP_LENGTH_PX`` / ``AXIS_TIP_BASE_PX``); these two
#: are kept only as the scene-unit equivalent of those sizes, so external
#: geometry checks can express the head size in scene units.
AXIS_TIP_LENGTH = AXIS_TIP_LENGTH_PX * FRAME_WIDTH / PIXEL_WIDTH
AXIS_TIP_BASE = AXIS_TIP_BASE_PX * FRAME_HEIGHT / PIXEL_HEIGHT

#: perpendicular screen offset of an axis label, in scene units.  The x and
#: z labels of a coincident axis are pushed to *opposite* sides, so neither
#: the axis stroke nor the other label overprints them.
AXIS_LABEL_SIDE_OFFSET = 0.20

#: The receding design ``z_2`` axis passes straight through the highlighted
#: trajectory cluster near the origin, so its label hugs the axis tip and
#: rides beside the shaft instead of sitting deep inside the cluster.
Z2_LABEL_INSET = 0.15          # scene units inside the tip
Z2_LABEL_SIDE_OFFSET = 0.50    # scene units across the shaft

#: Per-axis screen-space push for the black ``x`` labels, in units of
#: ``LABEL_SEPARATION``.  These are chosen against the *fixed* coloured
#: ``z`` geometry, which does not move with ``s``: the near-front view puts
#: the ``z_3`` label close above the ``x_2`` tip, so ``x_2`` is pushed down
#: and to the right of its own tip instead of up into that glyph.
#:
#: The ``x_2`` push is to the *right* and down.  With the corrected
#: arrowhead the ``x_2`` axis now really ends at the positive source
#: parameter, so its tip rides much higher on the raster than it used to,
#: and the old leftward push drove the ``x_2`` glyph straight through the
#: ``x_3`` glyph for the whole middle of the morph.  Pushing right and
#: down separates the two at every chart parameter.
_LABEL_SCREEN_OFFSETS = (
    (-0.45, 1.0),
    (2.8, -2.0),
    (-1.0, 0.35),
)

#: most a label may move in one settle pass, in raster pixels.  Clamping
#: keeps the resolve loop convergent: an unclamped split can jump a label
#: to the far side of the frame in a single step.
LABEL_SEPARATION = 0.26   # scene units; ~35 px

# sampling
FINE_SAMPLES = 1201
PATH_SAMPLES = 150

# Narrative: design-chart run -> chart morph with frozen clock -> replay.
T_ESTABLISH = 1.0
T_RUN = 12.0                # wall time of the design-chart run
T_MORPH = 8.0               # wall time of the chart morph, clock frozen
T_REPLAY_HANDOFF = 0.8       # fade old state markers before replay reset
T_REPLAY = 9.0               # wall time of the physical-chart replay
T_FREEZE = 1.2
T_MODEL_START = 0.0
T_MODEL_END = 8.0
T_TOTAL = (T_ESTABLISH + T_RUN + T_MORPH + T_REPLAY_HANDOFF
           + T_REPLAY + T_FREEZE)


def decelerating_rate(alpha):
    """Video-to-model-time map ``t = T_MODEL_END * (video fraction)**2``.

    This is a playback choice only: it slows the early, still-large part of
    the contraction down so the visible motion occupies most of the run.  The
    dynamics are untouched, and the map is declared here and in the README.
    """
    return float(alpha) ** 2


def model_time_at(video_fraction):
    """Model time at a fraction of the run, under :func:`decelerating_rate`."""
    return T_MODEL_START + (T_MODEL_END - T_MODEL_START) \
        * decelerating_rate(video_fraction)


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

def _opening_crossing(x3):
    """The ``x_1`` at which a constant-``x_3`` line crosses the raster centre.

    At the opening chart parameter the line ``x_3 = c`` maps to
    ``(a, a^2, c + 2a^3)``.  Its raster row is
    ``540 - pitch * (R10 a + R11 a^2 + R12 (c + 2a^3))``, so the crossing is
    the root of a cubic in ``a``.  Sampling the line around that root is what
    lets a few samples land inside the narrow on-raster band; the line itself
    is unchanged.
    """
    camera = reference_camera()
    rotation = camera.get_rotation_matrix()
    r10, r11, r12 = rotation[1]
    # f(a) = 2 r12 a^3 + r11 a^2 + r10 a + r12 x3, monotone enough near the
    # crossing for a bracketed bisection over a window wide enough to hold
    # every offset in use.
    def f(a):
        return 2.0 * r12 * a ** 3 + r11 * a * a + r10 * a + r12 * x3
    lo, hi = -24.0, 24.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(lo) * f(mid) <= 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def net_sources():
    """Lines of the physical ``x_1``-``x_3`` coordinate plane ``x_2 = 0``.

    The lattice is a *single* plane holding two families of equally spaced
    straight lines:

    * a constant-``x_3`` line, running along ``x_1``;
    * a constant-``x_1`` line, running along ``x_3``.

    Both families come first in the returned list as the ``x_3`` offsets
    and then as the ``x_1`` offsets, which is the order the tests use to
    tell them apart.  Every point has ``x_2 = 0``.

    These sources are fixed for the whole video.  ``make_net`` draws their
    ``H_s`` images, so a line keeps its identity across the morph and the
    square endpoint grid is in exact one-to-one correspondence with the
    bent opening grid -- nothing is rebuilt, crossfaded or snapped.
    """
    sources = []
    zero = np.zeros(NET_SAMPLES)
    # A constant-``x_3`` line at ``x_3 = c`` maps at the opening parameter to
    # ``(a, a^2, c + 2a^3)``, which stays on the raster only where
    # ``c + 2a^3`` is small -- a very narrow band of ``a`` for the far
    # offsets.  Sampling a fixed wide ``a`` window cannot land in that band
    # (near ``a = -6`` the projected ``y`` moves thousands of pixels per
    # sample), so each line is sampled over an ``x_1`` window *centred on*
    # its own crossing ``a0 = -cbrt(c/2)``.  This is the same straight line
    # in the same plane; only the sampled range differs, so line identity,
    # pitch and the one-plane construction are all unchanged.
    wide_x1 = np.linspace(*NET_SPAN_X1, NET_SAMPLES // 2)
    for x3 in NET_X3:
        centre = _opening_crossing(float(x3))
        # Two different chart parameters want opposite sampling of the same
        # straight line.  The endpoint (``s=0``) needs a wide ``x_1`` window
        # to span the raster horizontally; the opening (``s=1``) needs dense
        # samples inside a narrow band around ``a0 = cbrt(-c/2)``, because
        # there ``y`` depends on ``c + 2a^3`` and moves thousands of pixels
        # per unit of ``a``.  So the line is sampled over the union: a coarse
        # wide sweep plus a fine cluster at the crossing.  It is still the
        # same single straight line -- identity, pitch and the one-plane
        # construction are untouched.
        half = max(2.5 / max(centre * centre, 1e-9), 0.12)
        fine_x1 = np.linspace(centre - half, centre + half, NET_SAMPLES // 2)
        span_x1 = np.unique(np.concatenate([wide_x1, fine_x1]))
        sources.append(np.column_stack(
            [span_x1, np.zeros(len(span_x1)),
             np.full(len(span_x1), x3)]))
    # A constant-``x_1`` line at ``x_1 = b`` is drawn over a ``x_3`` window
    # *centred on* ``-2 b^3``.  At the opening chart parameter such a line
    # maps to ``(b, b^2, c + 2b^3)``, i.e. a vertical stroke whose screen
    # ``y`` is set by ``c + 2b^3``; centring the window there is what keeps
    # the stroke on the raster instead of projecting it thousands of pixels
    # away.  The line is still the same straight physical line in the same
    # ``x_2 = 0`` plane, at the same coordinate pitch -- only how much of it
    # is sampled differs, which is a rendering range, not a new lattice.
    wide_x3 = np.linspace(*NET_SPAN_X3, NET_SAMPLES // 2)
    for x1 in NET_X1:
        centre = -2.0 * float(x1) ** 3
        # Same union argument as above, on the other axis: the endpoint needs
        # the line sampled across the raster vertically, the opening needs a
        # fine cluster where ``c + 2b^3`` cancels.
        fine_x3 = np.linspace(centre - NET_X3_WINDOW,
                              centre + NET_X3_WINDOW, NET_SAMPLES // 2)
        span = np.unique(np.concatenate([wide_x3, fine_x3]))
        sources.append(np.column_stack(
            [np.full(len(span), x1), np.zeros(len(span)), span]))
    return sources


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



def _label_obstacles(index, s):
    """Raster box of the tip geometry a label must keep clear of.

    Only the arrowhead and a short stub of shaft behind it count: the label
    rides just inside its own tip, and the rest of a long shaft necessarily
    passes the label area for the near-horizontal axes.

    The box is built from the *same* :func:`axis_geometry` the drawn head
    and the label use, so it measures the geometry that is really drawn.
    """
    geometry = axis_geometry(index, s, source_of=physical_axis_source,
                             map_axis=lambda i, source, _s: H_s(source, _s),
                             bounds=(AXIS_LO, AXIS_HI))
    if geometry is None:
        return None
    scene = geometry["points"]
    tip = geometry["tip"]
    unit = geometry["screen_tangent"]
    distances = np.linalg.norm(scene - tip, axis=1)
    near = scene[distances <= 0.30]
    if not len(near):
        near = scene[-2:]
    back = tip + screen_offset_to_scene(
        -AXIS_TIP_LENGTH_PX / PIXELS_PER_SCENE_UNIT * unit, tip)
    perpendicular = np.array([-unit[1], unit[0]])
    side = screen_offset_to_scene(
        AXIS_TIP_BASE_PX / PIXELS_PER_SCENE_UNIT * perpendicular, tip)
    corners = [tip, back + side, back - side]
    px = projected_to_pixels(project_to_camera(np.vstack([near, corners])))
    pad = 2.0
    return (float(px[:, 0].min()) - pad, float(px[:, 0].max()) + pad,
            float(px[:, 1].min()) - pad, float(px[:, 1].max()) + pad)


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


def _coarse_visible_sources(sources, s, coarse=41, pad=40.0):
    """Vectorised ``could this source line touch the raster?`` mask.

    Each source line is straight, so mapping a handful of points along it
    and bounding their projection is a sound conservative test: a line whose
    coarse box is far outside the raster cannot have any visible pixel.  The
    survivors still go through the exact segment clip, so this only decides
    what is worth clipping.
    """
    count = len(sources)
    if count == 0:
        return np.zeros(0, dtype=bool)
    t = np.linspace(0.0, 1.0, int(coarse))[:, None]
    stack = np.stack([src[0][None, :] * (1.0 - t) + src[-1][None, :] * t
                      for src in sources])
    mapped = chart_to_scene(H_s(stack.reshape(-1, 3), s)).reshape(
        count, int(coarse), 3)
    px = projected_to_pixels(project_to_camera(mapped.reshape(-1, 3))).reshape(
        count, int(coarse), 2)
    inside = ((px[:, :, 0].max(axis=1) >= -pad)
              & (px[:, :, 0].min(axis=1) <= PIXEL_WIDTH + pad)
              & (px[:, :, 1].max(axis=1) >= -pad)
              & (px[:, :, 1].min(axis=1) <= PIXEL_HEIGHT + pad))
    return inside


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


def make_net(warp):
    """The warped coordinate net: H_s images of the physical net.

    The lattice geometry only depends on the chart parameter ``s``, so it
    is rebuilt only when ``s`` actually moves.  During the long model
    runs the parameter is constant and the whole lattice would otherwise
    be re-mapped on every single frame.
    """
    net = VGroup()
    sources = net_sources()
    for _source in sources:
        line = VMobject(color=NET_COLOR, stroke_width=NET_WIDTH, fill_opacity=0.)
        line.set_stroke(opacity=NET_OPACITY)
        net.add(line)

    cache = {"s": None}

    def update(group):
        s = float(warp.get_value())
        if cache["s"] == s:
            return group
        cache["s"] = s
        # Vectorised coarse pre-pass.  Mapping and projecting every source
        # line one at a time is the render's dominant cost once the lattice
        # overshoots the raster (hundreds of lines reach the opening frame),
        # so the cheap coarse decision is made for all of them at once and
        # only the survivors go through the exact per-line clip.
        keep = _coarse_visible_sources(sources, s)
        for index, (line, source) in enumerate(zip(group, sources)):
            if not keep[index]:
                mapped = chart_to_scene(H_s(source, s))
                degenerate = np.array([mapped[0], mapped[0]], dtype=float)
                set_polyline_runs(line, [degenerate])
                line.set_stroke(opacity=0.0)
                continue
            mapped = chart_to_scene(H_s(source, s))
            if not _could_reach_raster(mapped):
                # Cheap conservative rejection.  The lattice deliberately
                # overshoots the raster so that its opening image can cover
                # the whole frame, which leaves hundreds of source lines
                # whose transported image is nowhere near the picture at
                # this chart parameter.  Testing their bounding box costs a
                # few microseconds; the exact segment clip below costs
                # milliseconds.  A line is skipped only when its box is
                # wholly outside the raster, so this can never hide visible
                # geometry.
                degenerate = np.array([mapped[0], mapped[0]], dtype=float)
                set_polyline_runs(line, [degenerate])
                line.set_stroke(opacity=0.0)
                continue
            runs = net_visible_runs(mapped)
            if not runs:
                # Fully masked out of the raster at this chart parameter:
                # keep a degenerate span on the mapped curve rather than a
                # zero point, so the anchors stay the H_s image.
                degenerate = np.array([mapped[0], mapped[0]], dtype=float)
                set_polyline_runs(line, [degenerate])
                line.set_stroke(opacity=0.0)
                continue
            set_polyline_runs(line, runs)
            line.set_stroke(opacity=NET_OPACITY)
        return group

    net.add_updater(update)
    update(net)
    net.set_z_index(0)
    net.source_lines = tuple(sources)
    return net


def make_frame(warp):
    """The three black physical axes, transported through the chart map.

    They use the lengthened ``PHYSICAL_AXIS_SPANS``, unlike the colored
    ``z`` axes, which keep their design spans.
    """
    return _make_axis_frame(
        warp, lambda index, source, s: H_s(source, s),
        (AXES_COLOR, AXES_COLOR, AXES_COLOR),
        source_of=physical_axis_source, bounds=(AXIS_LO, AXIS_HI))


def make_design_frame():
    """The straight, colored design-coordinate axes at s=1."""
    frame = _make_axis_frame(
        None, lambda index, source, _s: source, Z_AXIS_COLORS,
        dash=(Z_DASH_COUNT, Z_DASH_RATIO), source_of=axis_source,
        bounds=(AXIS_LO, AXIS_HI))
    # The design axes are drawn above the black physical axes: at s=1 the
    # z_2 and z_3 axes are geometrically coincident with the x_2 and x_3
    # axes, and the coloured dashes have to stay visible there.
    frame.set_z_index(DESIGN_AXIS_Z_INDEX)
    for member in frame.family_members_with_points():
        member.set_z_index(DESIGN_AXIS_Z_INDEX)
    return frame


def _make_axis_frame(warp, map_axis, colors, dash=None, source_of=axis_source,
                     bounds=None):
    """Build an axis frame whose lines are ``map_axis`` images of the axes.

    ``dash`` is an optional ``(num_dashes, dashed_ratio)`` pattern.  Dashed
    axes carry exactly the same geometry as solid ones: the stroke is only
    broken into sub-curves, never shifted, shortened, or offset.
    ``source_of`` selects which span the frame is drawn from: the black
    physical axes and the colored design axes are deliberately different
    lengths.  ``bounds`` is the clip box in chart coordinates.

    The frame, its arrowheads and the axis labels all read the same
    :func:`axis_geometry`, so the drawn shaft, the head and the label can
    never disagree about where the end of the axis is.
    """
    frame = VGroup()
    lines, heads = [], []
    for color in colors:
        line = VMobject(color=color, stroke_width=AXIS_WIDTH, fill_opacity=0.)
        # The design axes carry a *hollow* arrowhead -- stroked, not filled --
        # so that the tip of a dashed z axis is distinguishable from the
        # solid filled tip of the coincident black x axis.  The physical
        # axes keep a solid filled head.
        if dash is None:
            head = VMobject(color=color, stroke_width=0., fill_opacity=1.)
        else:
            head = VMobject(color=color, stroke_width=AXIS_TIP_STROKE_WIDTH,
                            fill_opacity=0.)
        lines.append(line)
        heads.append(head)
        frame.add(line, head)

    def update(group):
        s = float(warp.get_value()) if warp is not None else 1.0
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
            if dash is None:
                head.set_fill(color=color, opacity=1.)
            else:
                head.set_fill(opacity=0.)
                head.set_stroke(color=color,
                                width=AXIS_TIP_STROKE_WIDTH, opacity=1.)
        return group

    frame.add_updater(update)
    update(frame)
    frame.axis_lines = tuple(lines)
    frame.arrowheads = tuple(heads)
    frame.set_z_index(1)
    if dash is None:
        frame.dashed_lines = ()
        return frame

    # Dashed design axes: the solid line keeps its exact geometry but is drawn
    # invisible, and one dash holder per z axis carries the visible broken
    # stroke.  Both spans run from the same first to the same last anchor.
    dashes = []
    for line in lines:
        line.set_stroke(opacity=0.)
        holder = VMobject(color=line.get_stroke_color(),
                          stroke_width=AXIS_WIDTH, fill_opacity=0.)
        dashes.append(holder)
        frame.add(holder)

    def update_dashes(group):
        for line, holder in zip(lines, dashes):
            if not _axis_is_visible(line):
                holder.set_points_as_corners([np.zeros(3)] * 3)
                holder.set_stroke(opacity=0.)
                continue
            holder.become(DashedVMobject(
                line, num_dashes=Z_DASH_COUNT, dashed_ratio=Z_DASH_RATIO,
                color=line.get_stroke_color()))
            # ``become`` copies the dash object's style, including its
            # z-index; the design axes must stay above the coincident black
            # physical axes so the dashes are actually visible.
            holder.set_z_index(DESIGN_AXIS_Z_INDEX)
            holder.set_stroke(width=AXIS_WIDTH, opacity=1.)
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
                 color=AXES_COLOR, stroke_width=0., fill_opacity=1.)
    dot.set_z_index(4)
    return dot




def make_trajectory_curve(x0, warp):
    """The complete closed-loop trajectory of one seed, as a static curve.

    The drawn curve is the H_s image of the exact physical solution over the
    full model interval. It never reads the model clock: only the chart
    parameter deforms this complete static path, with no history tail.
    """
    data = build_trajectory(x0)
    curve = VMobject(color=PATH_COLOR, stroke_width=PATH_WIDTH, fill_opacity=0.)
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
        mob.set_stroke(opacity=PATH_OPACITY)
        return mob

    curve.add_updater(update)
    update(curve)
    return curve


def make_state_dot(x0, clock, warp):
    """Solid state marker riding the analytic closed-loop solution."""
    seed = np.asarray(x0, dtype=float)
    dot = Dot3D(point=chart_to_scene(H_s(analytic_state(T_MODEL_START, seed), 1.0)),
                radius=DOT_RADIUS, color=PATH_COLOR,
                stroke_width=0., fill_opacity=1.)

    def update(mob):
        target = chart_to_scene(
            H_s(analytic_state(float(clock.get_value()), seed),
                float(warp.get_value())))
        mob.shift(target - mob.get_center())
        return mob

    dot.add_updater(update)
    return dot


def make_axis_labels(warp):
    """Create the three transported physical-axis labels.

    Each label rides the tip of its drawn axis. In particular, at ``s=1``
    the physical ``x_1`` axis is the curve ``(a,a^2,2a^3)``, not Cartesian
    ``z_1``.
    """
    labels = []
    pristine = []
    for index, tex in enumerate((r"x_1", r"x_2", r"x_3")):
        label = MathTex(tex, color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                        tex_template=BOLD_TEX_TEMPLATE)
        labels.append(label)
        pristine.append(_label_pristine(label))

    def update(_mob):
        s = float(warp.get_value())
        for index, label in enumerate(labels):
            geometry = axis_geometry(
                index, s, source_of=physical_axis_source,
                map_axis=lambda i, source, _s: H_s(source, _s),
                bounds=(AXIS_LO, AXIS_HI))
            if geometry is None:
                continue
            # The label rides the *same* tip the arrowhead is drawn on, so
            # the two can never drift apart.
            tip_scene = geometry["tip"]
            unit = geometry["screen_tangent"]
            # Each label rides just *inside* its own tip and is then pushed
            # along a fixed screen direction that depends only on which axis
            # it belongs to.  A fixed per-axis direction is what keeps the
            # three glyphs from ever converging on one another: the axes
            # themselves crowd together near ``s=1``, so an offset derived
            # from the local axis geometry would crowd with them.  The push
            # is a pure screen-space translation, so the glyphs stay upright
            # and unrotated, and it is a function of ``s`` alone, so the
            # layout is deterministic.
            along = -AXIS_LABEL_GAP * unit
            side = AXIS_LABEL_SIDE_OFFSET * np.array([-unit[1], unit[0]])
            # the design (z) arrowheads are fixed screen geometry near
            # the same tips, so a label that lands on one is nudged
            # clear of it in the direction of its own offset
            extra = np.asarray(_LABEL_SCREEN_OFFSETS[index]) * LABEL_SEPARATION
            target = tip_scene + screen_offset_to_scene(along, tip_scene) \
                + screen_offset_to_scene(side, tip_scene) \
                + screen_offset_to_scene(extra, tip_scene)
            _place_label(label, target, pristine[index])
        return _mob

    for label in labels:
        label.add_updater(update)
    return VGroup(*labels)


def make_design_axis_labels():
    """Place colored labels on the straight design-coordinate axes.

    The ``z`` label sits inside the tip of its axis, further in than the
    coincident black ``x`` label and pushed to the *opposite* screen side.
    Neither the axis stroke nor the other label overprints it.  Only the
    labels move; the axes stay geometrically coincident.
    """
    labels = []
    for index, (tex, color) in enumerate(zip((r"z_1", r"z_2", r"z_3"),
                                             Z_AXIS_COLORS)):
        label = MathTex(tex, color=color, font_size=AXIS_LABEL_FONT_SIZE,
                        tex_template=BOLD_TEX_TEMPLATE)
        pristine = _label_pristine(label)
        geometry = axis_geometry(
            index, 1.0, source_of=axis_source,
            map_axis=lambda i, source, _s: source,
            bounds=(AXIS_LO, AXIS_HI))
        if geometry is not None:
            tip = geometry["tip"]
            unit = geometry["screen_tangent"]
            normal = np.array([-unit[1], unit[0]])
            along = -(AXIS_LABEL_GAP + AXIS_LABEL_SEPARATION) * unit
            side = -AXIS_LABEL_SIDE_OFFSET * normal
            if index == 1:
                # the receding z2 axis runs through the trajectory cluster
                # near the origin: hug the tip and ride beside the shaft so
                # the glyph stays clear of the magenta ink
                along = -Z2_LABEL_INSET * unit
                side = Z2_LABEL_SIDE_OFFSET * normal
            target = tip + screen_offset_to_scene(along, tip) \
                + screen_offset_to_scene(side, tip)
            _place_label(label, target, pristine)
        labels.append(label)
    return VGroup(*labels)


#: fixed legend card at the top-right of the raster.  Like the two equation
#: cards it is opaque white paper, so the background net is masked out of it;
#: its rectangle is a fixed constant, so the mask never depends on how a
#: particular font happens to measure.
LEGEND_RESERVED_PX = (1470.0, 24.0, 1900.0, 240.0)
LEGEND_FONT_SIZE = 19
LEGEND_SAMPLE_WIDTH = 0.48       # scene units, one legend stroke sample
LEGEND_ROW_BUFF = 0.10
LEGEND_SAMPLE_GAP = 0.14
LEGEND_PADDING_PX = 16.0


def prewarm_numeric_glyphs():
    """Compile the legend readout digits before the first wait."""
    for character in "0123456789.-":
        if character not in string_to_mob_map:
            string_to_mob_map[character] = MathTex(character)


def _legend_readout(clock):
    """``t = <model time>`` row, driven by the model clock.

    The same idiom the two planar scenes use for their card readouts: one
    bold ``t=`` label and a live two-decimal number, so the audience can see
    the physics freeze during the chart morph and resume at the replay.
    """
    label = MathTex(r"t=", color=AXES_COLOR, font_size=LEGEND_FONT_SIZE,
                    tex_template=BOLD_TEX_TEMPLATE)
    number = DecimalNumber(float(clock.get_value()), num_decimal_places=2,
                           font_size=LEGEND_FONT_SIZE, color=AXES_COLOR)
    row = VGroup(label, number).arrange(RIGHT, buff=0.12)
    row.number = number
    return row


def make_legend(clock, camera=None):
    """Fixed card naming the two axis families.

    ``camera`` is the scene's ``ThreeDCamera``: ``DecimalNumber.set_value``
    replaces the digit submobjects on every update, and the camera registered
    the *previous* family as fixed-in-frame, so the updater must unregister
    the old family and re-register the new one -- otherwise the fresh digits
    are projected as ordinary 3D geometry and vanish.

    Black solid = the ``H_s`` image of the physical ``x`` axes.  They never
    stop being those axes: even at ``s=1`` the ``x_1`` image is the cubic
    ``(a, a^2, 2a^3)``, not the Cartesian ``z_1`` line.  Colored dashed =
    the straight design ``z`` axes, one colour per coordinate, shown while
    the opening chart is the design chart.

    The rows are laid out inside one fixed raster rectangle, so the net mask
    that keeps the card legible is a module constant.
    """
    left_px, top_px, right_px, bottom_px = LEGEND_RESERVED_PX
    unit_x = FRAME_WIDTH / PIXEL_WIDTH
    unit_y = FRAME_HEIGHT / PIXEL_HEIGHT

    def sample(color, dashed):
        line = Line(LEFT * LEGEND_SAMPLE_WIDTH / 2,
                    RIGHT * LEGEND_SAMPLE_WIDTH / 2,
                    color=color, stroke_width=AXIS_WIDTH)
        if not dashed:
            return line
        return DashedVMobject(line, num_dashes=Z_DASH_COUNT,
                              dashed_ratio=Z_DASH_RATIO, color=color)

    rows = [VGroup(
        sample(AXES_COLOR, False),
        MathTex(r"H_s(x\text{-axes})", color=AXES_COLOR,
                font_size=LEGEND_FONT_SIZE, tex_template=BOLD_TEX_TEMPLATE),
    )]
    for tex, color in zip((r"z_1", r"z_2", r"z_3"), Z_AXIS_COLORS):
        rows.append(VGroup(
            sample(color, True),
            MathTex(tex, color=color, font_size=LEGEND_FONT_SIZE,
                    tex_template=BOLD_TEX_TEMPLATE),
        ))
    # The faint mapped source grid gets its own row, drawn with the net's
    # own colour and stroke so the sample names the real thing.  It is
    # appended *before* the arrangement loop so its sample and its label
    # are laid out exactly like the other rows.
    net_sample = Line(LEFT * LEGEND_SAMPLE_WIDTH / 2,
                      RIGHT * LEGEND_SAMPLE_WIDTH / 2,
                      color=NET_COLOR, stroke_width=NET_WIDTH)
    rows.append(VGroup(
        net_sample,
        MathTex(r"H_s(\text{source grid})", color=NET_COLOR,
                font_size=LEGEND_FONT_SIZE, tex_template=BOLD_TEX_TEMPLATE),
    ))
    for row in rows:
        row.arrange(RIGHT, buff=LEGEND_SAMPLE_GAP)
    # The fade must target an existing member of the scene family so Manim
    # keeps the card intact when it adds animation targets.
    z_rows = VGroup(*rows[1:4]).arrange(DOWN, buff=LEGEND_ROW_BUFF,
                                        aligned_edge=LEFT)
    readout = _legend_readout(clock)
    block = VGroup(rows[0], z_rows, rows[4], readout).arrange(
        DOWN, buff=LEGEND_ROW_BUFF, aligned_edge=LEFT)

    # The block's top-left lands one padding inside the reserved rectangle;
    # the pixel -> scene map is the same one ``projected_to_pixels`` inverts.
    pad = LEGEND_PADDING_PX
    block.shift(np.array([
        (left_px + pad) * unit_x - FRAME_WIDTH / 2 - float(block.get_left()[0]),
        (PIXEL_HEIGHT / 2 - (top_px + pad)) * unit_y
        - float(block.get_top()[1]),
        0.0,
    ]))
    card = Rectangle(
        width=(right_px - left_px) * unit_x,
        height=(bottom_px - top_px) * unit_y,
        stroke_width=0., fill_color=WHITE, fill_opacity=1.,
    )
    card.move_to(np.array([
        ((left_px + right_px) / 2) * unit_x - FRAME_WIDTH / 2,
        (PIXEL_HEIGHT / 2 - (top_px + bottom_px) / 2) * unit_y,
        0.0,
    ]))
    card.set_z_index(9)
    block.set_z_index(10)
    legend = VGroup(card, block)
    legend.card = card
    legend.block = block
    legend.x_row = rows[0]
    legend.z_rows = z_rows
    legend.grid_row = rows[4]
    legend.readout = readout
    legend.t_value = readout.number
    legend.card_pixel_bbox = LEGEND_RESERVED_PX

    def update_readout(mobject):
        if camera is not None:
            # set_value replaces the digit family, and the camera registered
            # the *previous* family as fixed-in-frame: unregister the old
            # glyphs, then register the fresh ones after the style fix-up
            camera.remove_fixed_in_frame_mobjects(readout.number)
        readout.number.set_value(float(clock.get_value()))
        # set_value regenerates the digit glyphs at z_index 0, which would
        # drop them behind the opaque card: keep the whole family above it
        readout.number.set_z_index(block.z_index)
        if camera is not None:
            camera.add_fixed_in_frame_mobjects(readout.number)
        return mobject

    # The readout keeps tracking the clock independently of the z-row fade.
    readout.add_updater(update_readout)
    update_readout(readout)
    return legend


# Both systems are typeset left-aligned as a block: an ``array`` with a
# single left column lines the rows up on their left edge instead of
# stacking them on a common ``=``, which is what an ``&`` after the equals
# sign would do.  The physical third row keeps its continuation on a second
# line of the *same* equation (an ``aligned`` block inside the row), so it
# never reads as a fourth equation.
DESIGN_SYSTEM_TEX = (r"\left\{\begin{array}{@{}l@{}}"
                     r"\dot z_1 = z_2\\"
                     r"\dot z_2 = z_3\\"
                     r"\dot z_3 = -2z_1-4z_2-3z_3"
                     r"\end{array}\right.")

# The coordinate conversion is typeset as two independent left-aligned
# blocks -- one per direction -- instead of one long line per direction.
# The user requires every displayed equation to share one actual rendered
# size and style, so the conversion is set at the same nominal font size as
# the two systems; the only way it fits beside the vertical axis is to
# break each direction into a short left column of components.  Both
# directions are kept and each stays left aligned.
CONVERSION_TEX = (r"\begin{array}{@{}l@{}}"
                  r"z=\Phi(x)=(x_1,\\"
                  r"x_2+x_1^2,\\"
                  r"x_3+2x_1(x_2+x_1^2))"
                  r"\end{array}")
CONVERSION_INVERSE_TEX = (r"\begin{array}{@{}l@{}}"
                          r"x=\Phi^{-1}(z)=(z_1,\\"
                          r"z_2-z_1^2,\\"
                          r"z_3-2z_1z_2)"
                          r"\end{array}")
PHYSICAL_SYSTEM_TEX = (
    r"\left\{\begin{array}{@{}l@{}}"
    r"\dot x_1 = x_1^2+x_2\\"
    r"\dot x_2 = x_3\\"
    r"\dot x_3 = \begin{aligned}[t]"
    r"&-2x_1-(2x_1+3)x_3\\"
    r"&{}-2(x_2+x_1^2)(x_2+3x_1^2+3x_1+2)"
    r"\end{aligned}"
    r"\end{array}\right.")
# One nominal size for every displayed equation.  ``EQUATION_FONT_SIZE`` is
# a *request*: what must match between the two systems and the conversion is
# the rendered glyph size, and that is asserted against the typeset family
# members rather than against this constant alone.
EQUATION_FONT_SIZE = 24
EQUATION_PANEL_LEFT_PX, EQUATION_PANEL_TOP_PX = 40.0, 30.0

#: opaque paper margin around the equations, in raster pixels
PANEL_PADDING_PX = 14.0

#: raster rectangle of the **actual** top-left system card, which is also
#: the rectangle the background net is masked out of.  It is measured from
#: the typeset system block exactly as ``make_equation_panel`` computes it:
#: the card is ``PANEL_PADDING_PX`` larger on every side than the printed
#: equations at ``EQUATION_PANEL_LEFT_PX``/``EQUATION_PANEL_TOP_PX``.  The
#: bottom edge is 205.3 -- the equations end at 191.3 and the card adds
#: 14 px of paper below them.  It is *not* a wider safety margin: an
#: earlier layout stacked the coordinate conversion underneath the design
#: system, which made this box 273.8 tall, and that taller box would now
#: erase 68.5 px of lattice below a card that no longer reaches there.
PANEL_RESERVED_PX = (26.0, 16.0, 734.3, 205.3)

#: every reserved card rectangle the background net is masked out of.  The
#: top-left entry is the system card, the bottom-left entry the independent
#: conversion card.  Both are opaque paper, so a net stroke that would run
#: into either one is dropped rather than drawn underneath it.  The
#: bottom-left entry is the conversion card's own box, measured from the
#: typeset block: the card is ``PANEL_PADDING_PX`` larger on every side
#: than the printed equations, which sit at ``CONVERSION_PANEL_LEFT_PX``
#: from the left and ``CONVERSION_PANEL_BOTTOM_PX`` from the bottom.
RESERVED_CARD_PX = (PANEL_RESERVED_PX,
                    (26.0, 786.8, 364.3, 1064.0),
                    LEGEND_RESERVED_PX)

#: raster position of the *equations* on the bottom-left conversion card,
#: measured from the left and from the bottom edge of the raster.
CONVERSION_PANEL_LEFT_PX, CONVERSION_PANEL_BOTTOM_PX = 40.0, 30.0


def _card_around(block, left_px, top_px):
    """Place ``block`` at a raster corner and give it an opaque white card.

    The placement is computed from the *family* bounds: an ``SVGMobject``
    keeps an empty point array of its own, so the geometry lives in its
    children.  All four edges are measured after the shift, in one
    coordinate system, and the card is sized from those edges so it always
    covers what is printed.
    """
    family = block.family_members_with_points()
    left = (left_px - PIXEL_WIDTH / 2) * FRAME_WIDTH / PIXEL_WIDTH
    top = (PIXEL_HEIGHT / 2 - top_px) * FRAME_HEIGHT / PIXEL_HEIGHT
    left_edge = min(mm.get_left()[0] for mm in family)
    top_edge = max(mm.get_top()[1] for mm in family)
    block.shift(np.array([left - left_edge, top - top_edge, 0.0]))
    family = block.family_members_with_points()
    left_edge = min(mm.get_left()[0] for mm in family)
    right_edge = max(mm.get_right()[0] for mm in family)
    top_edge = max(mm.get_top()[1] for mm in family)
    bottom_edge = min(mm.get_bottom()[1] for mm in family)
    # the raster box of the equations themselves; the card is larger
    pixel_bbox = (left_px, top_px,
                  left_px + (right_edge - left_edge) * PIXEL_WIDTH / FRAME_WIDTH,
                  top_px + (top_edge - bottom_edge) * PIXEL_HEIGHT / FRAME_HEIGHT)
    card = Rectangle(
        width=(pixel_bbox[2] - pixel_bbox[0] + 2 * PANEL_PADDING_PX)
        * FRAME_WIDTH / PIXEL_WIDTH,
        height=(pixel_bbox[3] - pixel_bbox[1] + 2 * PANEL_PADDING_PX)
        * FRAME_HEIGHT / PIXEL_HEIGHT,
        stroke_width=0., fill_color=WHITE, fill_opacity=1.)
    card.move_to(np.array([0.5 * (left_edge + right_edge),
                           0.5 * (top_edge + bottom_edge), 0.0]))
    # The card must be *behind* the equations: in a group the first child is
    # drawn first, so the card goes first and the equations go on top of it.
    card.set_z_index(9)
    block.set_z_index(10)
    card_pixel_bbox = (pixel_bbox[0] - PANEL_PADDING_PX,
                       pixel_bbox[1] - PANEL_PADDING_PX,
                       pixel_bbox[2] + PANEL_PADDING_PX,
                       pixel_bbox[3] + PANEL_PADDING_PX)
    return card, pixel_bbox, card_pixel_bbox


def make_equation_panel(warp=None, fix_in_frame=None):
    """Pre-typeset the design equations, the x system, and the conversion.

    Two independent cards are built:

    * the **top-left system card** shows the design system in the opening
      phase and the expanded physical system at the endpoint; the two
      systems replace each other in place, so the block never shifts when
      the phase changes;
    * the **bottom-left conversion card** shows both directions of the
      coordinate conversion, independently of either system.  It stays
      visible for the whole timeline -- including the morph -- because the
      coordinate relation is what makes the deformation readable, and it is
      not part of the design system and must not be faded with it.

    The composition fills the frame edge to edge, so both cards are drawn
    on their own opaque white paper and the background net is masked out
    of both reserved rectangles.
    """
    color = AXES_COLOR
    # One nominal font size and one bold template for every displayed
    # equation.  The two systems and the conversion therefore have the same
    # *rendered* glyph size and style, which is what the tests assert.
    design = MathTex(DESIGN_SYSTEM_TEX, font_size=EQUATION_FONT_SIZE,
                     color=color, tex_template=BOLD_TEX_TEMPLATE)
    conversion = MathTex(CONVERSION_TEX, font_size=EQUATION_FONT_SIZE,
                         color=color, tex_template=BOLD_TEX_TEMPLATE)
    conversion_inverse = MathTex(CONVERSION_INVERSE_TEX,
                                 font_size=EQUATION_FONT_SIZE,
                                 color=color, tex_template=BOLD_TEX_TEMPLATE)
    physical = MathTex(PHYSICAL_SYSTEM_TEX, font_size=EQUATION_FONT_SIZE,
                       color=color, tex_template=BOLD_TEX_TEMPLATE)
    # The two systems replace each other in place, so they share one left
    # edge and one vertical centre: the block never shifts when the phase
    # changes.  Both are left-aligned blocks, so the rows of either system
    # line up on their own left edge.
    physical.move_to(design.get_center())
    physical.align_to(design, np.array([-1., 0., 0.]))
    design_group = VGroup(design)
    equations = VGroup(design_group, physical)
    card, pixel_bbox, card_pixel_bbox = _card_around(
        equations, EQUATION_PANEL_LEFT_PX, EQUATION_PANEL_TOP_PX)

    # The conversion is an independent block: both directions are left
    # aligned on their own column and stacked, and the whole block is
    # anchored to the bottom-left corner of the raster.
    conversion_inverse.next_to(conversion, DOWN,
                               aligned_edge=np.array([-1., 0., 0.]), buff=0.12)
    conversion_block = VGroup(conversion, conversion_inverse)
    conversion_top_px = (PIXEL_HEIGHT - CONVERSION_PANEL_BOTTOM_PX
                         - conversion_block.height * PIXEL_HEIGHT / FRAME_HEIGHT)
    conversion_block_card, conversion_pixel_bbox, conversion_card_pixel_bbox = \
        _card_around(conversion_block, CONVERSION_PANEL_LEFT_PX,
                     conversion_top_px)

    panel = VGroup(card, equations, conversion_block_card, conversion_block)
    panel.add_updater(lambda mob: mob)
    panel.card = card
    panel.equations = equations
    panel.design = design
    panel.design_group = design_group
    panel.conversion = conversion
    panel.conversion_inverse = conversion_inverse
    panel.physical = physical
    panel.design_tex = DESIGN_SYSTEM_TEX
    panel.conversion_tex = CONVERSION_TEX
    panel.conversion_inverse_tex = CONVERSION_INVERSE_TEX
    panel.physical_tex = PHYSICAL_SYSTEM_TEX
    panel.phase = "design"
    panel.pixel_bbox = pixel_bbox
    panel.card_pixel_bbox = card_pixel_bbox
    panel.conversion_block = conversion_block
    panel.conversion_block_card = conversion_block_card
    panel.conversion_pixel_bbox = conversion_pixel_bbox
    panel.conversion_card_pixel_bbox = conversion_card_pixel_bbox
    return panel


def equation_panel_clearance(panel, samples=11):
    """True when both fixed equation cards are guaranteed to stay legible.

    The composition now fills the frame edge to edge, so legibility is
    guaranteed by construction rather than by empty space:

    * each card is drawn on opaque white paper that covers its equations,
    * the background net is masked out of both card rectangles at every
      sampled chart parameter, so no net line runs into either paper,
    * each card completely covers its equation raster box and stays inside
      the raster.

    Geometry that passes *behind* an opaque card is simply occluded, which
    is why the cards are the things that must be complete and opaque.
    """
    cards = ((panel.card, panel.pixel_bbox, panel.card_pixel_bbox),
             (panel.conversion_block_card, panel.conversion_pixel_bbox,
              panel.conversion_card_pixel_bbox))
    for card, box, card_box in cards:
        left, top, right, bottom = box
        if (left < 20 or top < 20 or right > PIXEL_WIDTH - 20
                or bottom > PIXEL_HEIGHT - 20):
            return False
        if float(card.get_fill_opacity()) < 1.0:
            return False
        if card.get_fill_color() != WHITE:
            return False
        card_left, card_top, card_right, card_bottom = card_box
        if (card_left > left or card_top > top or card_right < right
                or card_bottom < bottom):
            return False
    for s in np.linspace(0.0, 1.0, int(samples)):
        for source in net_sources():
            runs = net_visible_runs(chart_to_scene(H_s(source, s)))
            for _, _, card_box in cards:
                card_left, card_top, card_right, card_bottom = card_box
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
        prewarm_numeric_glyphs()
        self.camera.background_color = WHITE
        self.set_camera_orientation(
            phi=CAMERA_PHI, theta=CAMERA_THETA, zoom=CAMERA_ZOOM,
            focal_distance=CAMERA_FOCAL_DISTANCE,
            frame_center=np.array(CAMERA_FRAME_CENTER, dtype=float),
        )
        clock = ValueTracker(T_MODEL_START)
        warp = ValueTracker(1.0)
        self.design_clock = clock
        self.warp = warp

        net = make_net(warp)
        self.net = net
        frame = make_frame(warp)
        design_axes = make_design_frame()
        self.axis_frame = frame
        self.design_axes = design_axes
        origin = make_origin_marker()
        paths = VGroup(*[make_trajectory_curve(seed, warp)
                         for seed in HIGHLIGHT_SEEDS])
        dots = VGroup(*[make_state_dot(seed, clock, warp)
                        for seed in HIGHLIGHT_SEEDS])
        self.paths = paths
        self.dots = dots
        labels = make_axis_labels(warp)
        design_labels = make_design_axis_labels()
        self.design_labels = design_labels
        equations = make_equation_panel(warp)
        self.equations = equations
        legend = make_legend(clock, self.camera)
        self.legend = legend
        equations.design.set_opacity(1.)
        equations.physical.set_opacity(0.)
        # The coordinate conversion is independent of both systems: it stays
        # visible for the whole timeline, including the chart morph, so the
        # relation between the two charts remains readable while the axes
        # deform.  It is therefore never faded with the design system.
        equations.conversion_block.set_opacity(1.)
        equations.phase = "design"

        for group in (net, frame, design_axes, origin, paths, dots):
            group.update(0)
        labels.update(0)
        equations.update(0)
        self.add(net, frame, design_axes, origin, paths, dots)
        self.add_fixed_orientation_mobjects(*labels, *design_labels)
        self.add_fixed_in_frame_mobjects(equations, legend)
        self.wait(T_ESTABLISH)

        self.stage_history = [("design", equations.phase)]
        self.layer_history = ["net", "physical_axes", "design_axes",
                              "trajectories", "state_markers"]
        self.play(clock.animate.set_value(T_MODEL_END),
                  run_time=T_RUN, rate_func=decelerating_rate)

        self.stage_history.append(("morph", "morph"))
        design_axes.clear_updaters()
        self.play(warp.animate.set_value(0.0),
                  design_axes.animate.set_opacity(0.),
                  design_labels.animate.set_opacity(0.),
                  legend.z_rows.animate.set_opacity(0.),
                  equations.design.animate.set_opacity(0.),
                  run_time=T_MORPH, rate_func=smooth_rate)
        self.play(dots.animate.set_opacity(0.0),
                  equations.physical.animate.set_opacity(1.0),
                  run_time=T_REPLAY_HANDOFF / 2)
        equations.phase = "physical"
        self.stage_history.append(("physical", equations.phase))

        clock.set_value(T_MODEL_START)
        self.update_mobjects(0.)
        self.play(dots.animate.set_opacity(1.0),
                  run_time=T_REPLAY_HANDOFF / 2)

        self.replay_clock = clock
        self.play(clock.animate.set_value(T_MODEL_END),
                  run_time=T_REPLAY, rate_func=decelerating_rate)

        for group in (net, frame, design_axes, origin, paths, dots):
            group.clear_updaters()
            for mob in group:
                mob.clear_updaters()
        for label in (*labels, *design_labels):
            label.clear_updaters()
        equations.clear_updaters()
        legend.clear_updaters()
        legend.readout.clear_updaters()
        self.wait(T_FREEZE)





def smooth_rate(alpha):
    """Slow in, slow out: the chart morph is one continuous deformation."""
    alpha = float(alpha)
    return alpha * alpha * (3.0 - 2.0 * alpha)
