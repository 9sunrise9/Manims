#!/usr/bin/env python3
"""3-D Lyapunov level surfaces of a stable linear node, in state space.

Model (``x = (x1, x2, x3)`` is the state, ``t`` is model time)::

    xdot = A x,   A = diag(-0.10, -0.20, -0.30),   x(0) = (1, 1, 2),  0 <= t <= 30

so the unique equilibrium is the origin and the exact solution is

    x(t) = (e^{-0.10 t}, e^{-0.20 t}, 2 e^{-0.30 t}).

The Lyapunov function is the quadratic

    V(x) = 4 x1^2 + 2 x2^2 + x3^2,      Vdot(x) = -0.80 x1^2 - 0.80 x2^2 - 0.60 x3^2,

which is positive definite, radially unbounded, and strictly decreasing along
every nonzero solution.  For ``c > 0`` the level set ``S_c = {V = c}`` is the
ellipsoid with semiaxes ``(sqrt(c)/2, sqrt(c/2), sqrt(c))``; the sublevel sets
are positively invariant and ``S_c`` contracts homothetically about the origin.

Drawing contract
----------------
* The three axes are the state coordinates ``x1, x2, x3``.  The vertical axis is
  a state, not the value of ``V``: the graph of ``V`` would live in R^4, so no
  bowl and no graph is drawn anywhere.
* One model-time ``ValueTracker`` drives the state marker, the travelled
  history, the active gold level surface, the travelling field bands, the
  state glow and the live read-out.  The shell is drawn at
  ``c(t) = V(x(t))`` and the marker sits on it.
* The active level surface is a *filled*, translucent gold mesh, not a
  wire-only shell.  Its vertices satisfy ``V = c(t)`` exactly; the flat
  faces between them are chords, so they lie a hair inside the exact
  ellipsoid -- the same chordal approximation the wireframe always made,
  and now visible as a material rather than as a net of lines.
* The mesh is lit by one key light above and to the left of the camera: the
  lit side is a pale gold, the turned-away side a deep amber.  Because the
  shell is translucent and the camera is a perspective camera, the facets are
  painted in two layers -- every back-facing facet before every front-facing
  one -- recomputed at each level of the contraction, because the facing of a
  facet is not scale free.  The *outline* of the bounded region
  ``{V <= c(t)}`` -- on screen the outline of the
  projected ellipsoid, and the projection of a convex region is the convex
  hull of its outline -- is filled with a very light warm shadow, so the
  inside of the shell reads differently from the untouched white exterior.
* The field has two families, and only two.  A few *global context
  orbits* run from the inset box inward to the fixed positive cutoff and
  carry the integral-curve context of the node.  A handful of
  *neighbouring orbits* beside the selected trajectory are exact
  transverse solutions, and each one is drawn over the *whole* of its
  visible part -- from the outer clip down to the same fixed cutoff.  There
  is no screen-space coverage pass and no field of short windows: a field
  of many short pieces reads on screen as disconnected dashes rather than
  as streamlines.  Every drawn anchor lies exactly on one exact orbit
  ``u -> exp(A u) q`` -- not an arrow, not a tangent displacement, not
  ``-grad V``.
* The drawn outer end of every orbit is clipped to the *projected*
  viewport, not only to the model box.  The box is axis-aligned in state
  space while the picture is a rectangle in screen space, so a point that
  sits on the inset face of the box can still project outside the frame.
  The clip shortens the drawn flow-time interval and never bends the
  orbit: the part that remains is the exact orbit, and its anchors stay
  inside the frame with the declared margin.
* The neighbours of the selected trajectory are exact *different* orbits:
  their seed is the neighbouring state ``p + eta`` at the local flow time
  ``u = 0``, with ``eta . f(p) = 0``, so the window contains ``u = 0`` and
  its anchor there is the neighbour itself.  No flow time maps such a
  neighbour onto the selected trajectory -- the two are distinct integral
  curves -- so no such flow time is solved for.  The transverse direction
  differs from neighbour to neighbour, so they fan out around the
  selected trajectory instead of running parallel beside it.
* The field stops on the fixed ellipsoid ``V = STREAMLINE_INNER_LEVEL``,
  one quarter of the final displayed level ``c(30)``.  The level never
  moves during playback, so the field reaches *inside* every displayed
  shell without ever touching the equilibrium and without following the
  contracting shell.
* The geometry is built once and never moves; only strokes change.  The
  strokes are carried by *compound buckets*: one path object per (phase
  bin, envelope level) pair, at most ``FIELD_MAX_OBJECTS = 1280`` of them,
  each holding the disconnected subpaths of all curve pieces that share
  that pair.  Pieces obey ``FIELD_MAX_ARC`` scene units and one
  ``FIELD_PHASE_BIN`` of flow time.
* The *final* envelope of a window -- its endpoint fade, the level taper,
  the screen-space thinning of the overpainted parts and the protection of
  the selected trajectory -- is a continuous function of the flow time.
  It is tabulated once, the geometry is cut wherever it crosses a
  quantisation threshold, and the drawn level is the nearest level of the
  envelope at the midpoint of the piece.  The quantisation error of the
  drawn product envelope x profile therefore stays below
  ``FIELD_BAND_TOLERANCE`` at every model time, at the midpoint *and* at
  the two ends of every piece -- including over the gold shell.
* The clearance of the two foreground marks is measured to their *projected
  footprints* -- the rim of the disc the scene draws -- and includes the
  radius of the field stroke.  Every *drawn* chord is audited against that
  clearance, and the pieces that fail carry no ink: the model trajectories
  are never bent or moved.  The same audit is applied to the frame-plane
  blocks -- the equation panel and the live read-out -- with a gutter
  around them, so the field never crosses the typography.
* Per frame the updater evaluates the 64 bin-centre values of the band
  profile ``B(u, t) = (1 + cos(2 pi (u - t) / period)) / 2`` and restyles
  the buckets from two linear maps.  It creates no NumPy array: the
  profile, the crest vector and the style vectors are preallocated and
  every step writes in place, no points are rebuilt, and no mobject is
  created.  (Manim's own ``set_stroke`` still builds its small rgba array
  internally; that is outside this module.)
* Both endpoint tapers are computed once and are stationary.  The outer
  fade is the smoothstep over ``FIELD_FADE`` scene units; the inner fade is
  *level-based*: zero at the cutoff ``eps`` and full at ``2 eps = c(30)/2``,
  so it is already finished wherever a curve crosses any displayed shell.
* The upper-right corner carries the three system equations followed by the
  Lyapunov function in vector form, ``V(x) = x^T P x`` with
  ``P = diag(4, 2, 1)``.  The derivative is computed and tested internally
  but is deliberately not displayed.  The lower-right corner carries a
  compact live read-out of ``x(t)`` and ``V(x(t))``, typeset from pre-built
  glyph slots so no TeX is compiled per frame.  Both blocks are fixed in the
  frame plane, and the 3-D composition is placed so that neither the panel,
  the read-out, the labels, the shell nor the curves ever collide.
* No snapping, fading, or recentring at the end.  ``c(30) > 0`` and
  ``x(30) != 0``; the final frame freezes the true nonzero endpoint.  The
  endpoint marker is deliberately smaller than the state marker of the motion
  section, and the equilibrium marker is smaller still, so the true nonzero
  endpoint stays visibly distinct from the equilibrium instead of being
  swallowed by it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    WHITE,
    Circle,
    MathTex,
    ThreeDAxes,
    ThreeDCamera,
    ThreeDScene,
    VGroup,
    ValueTracker,
    VMobject,
    config,
    linear,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# --------------------------------------------------------------------------- #
# Delivered frame: 1920x1440, 4:3, 30 fps, 30 s.
#
# The raster was raised from 1440x1080 to 1920x1440 without touching the
# layout: the frame height stays 8 scene units and the frame width follows
# from the 4:3 aspect ratio, so every distance in the composition is the same
# number of scene units as before and only the number of pixels per scene
# unit changes (135 -> 180).  Nothing is upscaled: the render is genuinely
# 1920x1440.
# --------------------------------------------------------------------------- #

PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE = 1920, 1440, 30
FRAME_HEIGHT = 8.0
FRAME_WIDTH = FRAME_HEIGHT * PIXEL_WIDTH / PIXEL_HEIGHT

# --------------------------------------------------------------------------- #
# Render settings: the deliverable spec, not a CLI guess.
# --------------------------------------------------------------------------- #

config.pixel_width, config.pixel_height, config.frame_rate = PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE
config.frame_height, config.frame_width = FRAME_HEIGHT, FRAME_WIDTH
config.background_color = WHITE
# crisp, small H.264: the thin gold wireframe must not ring on the white canvas
config.video_encoder_options = dict(film_utils.H264_SLOW)

# Keep every render inside this topic directory.
here = Path(__file__).resolve().parent
film_utils.set_flat_media(config, here)

#: The margin, in scene units, kept between a drawn object and the edge of
#: the camera frame.  The drawn streamlines are clipped to the viewport
#: this margin leaves, so that no drawn ink is cut off by the frame.
FRAME_MARGIN = 0.10

#: The guard band, in scene units, that the viewport clip keeps *inside*
#: ``FRAME_MARGIN``.  The clip is found by bisection on the projected
#: geometry, so the drawn anchors would otherwise land exactly on the
#: margin -- to within the last bit of a float.  The guard band moves the
#: clip a little further inwards, so the drawn ink is unambiguously inside
#: the audited margin instead of exactly on it.
FRAME_CLIP_GUARD = 1e-3


# --------------------------------------------------------------------------- #
# Model.
# --------------------------------------------------------------------------- #

#: diagonal of the stable node; every coordinate decays at its own rate
ALPHA = np.array([0.10, 0.20, 0.30])
A_MATRIX = np.diag(-ALPHA)

#: diagonal of the positive-definite quadratic V(x) = x^T P x
P_DIAG = np.array([4.0, 2.0, 1.0])

#: the selected initial state, in model units
X0 = np.array([1.0, 1.0, 2.0])

T_START, T_END = 0.0, 30.0


def field(x) -> np.ndarray:
    """The system itself, ``f(x) = A x`` -- not ``-grad V``."""
    return A_MATRIX @ np.asarray(x, dtype=float)


def lyapunov(x) -> np.ndarray:
    """``V(x) = 4 x1^2 + 2 x2^2 + x3^2``, elementwise on a stack of states."""
    x = np.asarray(x, dtype=float)
    return np.sum(P_DIAG * x * x, axis=-1)


def lyapunov_gradient(x) -> np.ndarray:
    """``grad V(x) = (8 x1, 4 x2, 2 x3)``."""
    return 2.0 * P_DIAG * np.asarray(x, dtype=float)


def lyapunov_rate(x) -> np.ndarray:
    """``Vdot(x) = grad V(x) . f(x)`` -- negative for every ``x != 0``."""
    x = np.asarray(x, dtype=float)
    return np.sum(lyapunov_gradient(x) * field(x), axis=-1)


def state_at(t) -> np.ndarray:
    """The exact solution ``x(t)``, in model coordinates.

    A scalar model time gives one state; an array of model times gives the
    stack of states, which the overlap screen uses to sample the selected
    trajectory.
    """
    times = np.asarray(t, dtype=float)
    return X0 * np.exp(-ALPHA * times[..., None])


def level_at(t: float) -> float:
    """``c(t) = V(x(t))`` -- the level through the state at model time ``t``."""
    return float(lyapunov(state_at(t)))


def level_rate_at(t: float) -> float:
    """``d/dt V(x(t))`` along the exact solution; strictly negative."""
    return float(lyapunov_rate(state_at(t)))

# --------------------------------------------------------------------------- #
# The drawn field: exact 3-D streamlines of f(x) = A x.
#
# A streamline through the seed q is the exact stationary orbit
#
#     gamma_q(u) = exp(A u) q = (q1 e^{-0.10u}, q2 e^{-0.20u}, q3 e^{-0.30u}),
#
# so du is genuine flow time and d/du gamma_q(u) = f(gamma_q(u)) for *every*
# seed.  The drawn field has two families:
#
# * six *global* orbits, drawn from the inset box inward to the fixed
#   positive cutoff -- they carry the integral-curve context of the node;
# * five *neighbouring* orbits beside the selected trajectory, each drawn
#   over the whole of its visible part: from the outer clip down to the
#   same fixed cutoff.  There is no screen-space coverage pass and no
#   field of short windows: a field of many short pieces reads on screen
#   as disconnected dashes rather than as streamlines.  A window is
#   chosen by its projected length, but the travelling band inside it
#   still runs in genuine flow time: arc length selects *what* is drawn,
#   never *how fast* the brightness moves.
#
# The neighbouring orbits are exact neighbouring solutions.  At a station
# ``p_j = x(t_j)`` with a transverse offset ``eta_j`` satisfying
# ``eta_j . f(p_j) = 0``, the neighbouring orbit is
#
#     gamma_{j,eta}(u) = exp(A u) (p_j + eta_j),
#
# and never ``x(t_j + u) + eta_j``: a constant offset is not a solution of
# this system.
# --------------------------------------------------------------------------- #

#: The few global context orbits.  They are exact orbits that reach the
#: fixed cutoff, and they are spread over the drawn box so that the global
#: structure of the node is readable.
FIELD_GLOBAL_SEEDS = (
    (-1.0, -0.6, -0.4),
    (-1.0, -1.0, -1.6),
    (1.0, -0.3, 0.0),
    (1.0, 0.6, -1.6),
    (1.0, 2.5, -0.4),
    (-1.0, 2.0, 0.4),
)

#: The drawn box.  The ranges hold the initial ellipsoid with a margin and
#: use one isotropic scale, so one model unit is the same length on all
#: three axes.  They are declared here because the candidate seeds are
#: placed on the faces of this box.
X_MIN, X_MAX = -1.85, 1.85
Y_MIN, Y_MAX = -2.55, 2.55
Z_MIN, Z_MAX = -3.40, 3.40

#: Fraction of the drawn box used as the outer clip, so an upstream end never
#: sits exactly on an axis tip.
STREAMLINE_BOX_MARGIN = 0.90

#: The global context orbits are drawn from the inset box inward; the local
#: windows are distributed over the *visible* projected box, which reaches
#: a little beyond the drawn box.
FIELD_VISIBLE_BOX = 1.18

#: Screen-space design targets, in delivered pixels.  The projection is
#: 180 px per scene unit at the delivery format.
PIXELS_PER_SCENE_UNIT = PIXEL_WIDTH / FRAME_WIDTH

#: The reference raster, in pixels per scene unit.  Every screen-space
#: design target below is written as the number of pixels it occupies at
#: this reference and is then scaled with the delivery raster.  The targets
#: are converted back into scene units by dividing by
#: ``PIXELS_PER_SCENE_UNIT``, so scaling them is what keeps the *geometry*
#: -- the distance between the neighbour orbits, the gutter around the
#: typography, the clearance around the foreground marks -- exactly as it
#: was, while the painted distances grow with the output.
REFERENCE_PIXELS_PER_SCENE_UNIT = 135.0

#: The factor that carries a reference-raster pixel target to the delivery
#: raster.
PIXEL_SCALE = PIXELS_PER_SCENE_UNIT / REFERENCE_PIXELS_PER_SCENE_UNIT

#: The number of *neighbouring* orbits drawn around the selected
#: trajectory.  They are exact transverse solutions, and each one is drawn
#: as a long connected piece -- from the view-space outer clip down to the
#: fixed positive cutoff -- so the field reads as streamlines and not as a
#: field of short dashes.
FIELD_NEIGHBOUR_COUNT = 5

#: The length of the *smooth fade* at each endpoint of a drawn field
#: piece, in pixels.  The fade is fixed and stationary.
FIELD_WINDOW_FADE_PX = 10.0 * PIXEL_SCALE

#: The offset of a neighbouring orbit from its station, in *pixels*: the
#: declared separation between the selected trajectory and the exact
#: neighbouring solution beside it.  The offset is *transverse* to the
#: field at the station, so the neighbour is a different integral curve
#: and not the same curve re-seeded later.
FIELD_NEIGHBOUR_PX = 26.0 * PIXEL_SCALE

#: The gutter, in pixels, kept between the field and the two frame-plane
#: blocks -- the equation panel and the live read-out.  A field piece that
#: enters the gutter carries no ink there; the model trajectories are
#: never bent or moved to avoid the blocks.
FIELD_PANEL_GUTTER_PX = 16.0 * PIXEL_SCALE

#: The overpainting limit of the density suppression: a neighbourhood of
#: the field that is this crowded keeps no ink, and a less crowded one is
#: thinned smoothly.  The suppression is local and stationary: it is
#: computed once, from the projected geometry, and never changes.
FIELD_DENSITY_MAX = 0.85

#: The share of the ink that survives in the most crowded neighbourhood.
#: The crowded part of the field is *thinned*, never deleted: a bundle of
#: windows still shows as a bundle, but no single window hides another.
FIELD_DENSITY_FLOOR = 0.30

#: The radius, in pixels, of the neighbourhood in which the overpainting
#: is measured.  A window that merely brushes a cell is not hidden by it,
#: so the count is spread over a neighbourhood of this radius.
FIELD_DENSITY_RADIUS_PX = 18.0 * PIXEL_SCALE

#: The size of the screen cell in which the local crowding of the field is
#: counted, in pixels.
FIELD_DENSITY_CELL_PX = 4.0 * PIXEL_SCALE

#: The gap kept between the *ink* of the field and the ink of a foreground
#: mark, in delivered pixels.  The clearance is measured to the projected
#: footprint of the mark -- not to its centre -- and it already includes the
#: radius of the field stroke itself, so a stroke whose centre sits on the
#: clearance circle still leaves ``FIELD_MARKER_CLEARANCE_PX`` of clean paper.
FIELD_MARKER_CLEARANCE_PX = 2.0 * PIXEL_SCALE

#: The length, in pixels, over which the clearance of the foreground marks
#: comes back to full strength.  A *smooth* ramp is required: the envelope of
#: a window is quantised into levels, and a hard edge would put the two ends
#: of one piece in different levels, breaking the quantisation bound.
FIELD_MARKER_FADE_PX = 8.0 * PIXEL_SCALE

#: The gap kept between the ink of the field and the ink of the selected
#: magenta trajectory, in delivered pixels, and the length over which that
#: protection fades back to full strength.  The protection is a smooth
#: function of the distance from the trajectory, not a binary test, so the
#: combined envelope stays continuous and can be quantised honestly.
FIELD_ORBIT_CLEARANCE_PX = 3.0 * PIXEL_SCALE
FIELD_ORBIT_FADE_PX = 6.0 * PIXEL_SCALE

#: A window piece this much covered by the selected magenta trajectory is
#: thinned to nothing: a piece that runs *along* the trajectory hides it,
#: while a piece that merely crosses it is left alone.
FIELD_TRAJECTORY_COVER = 0.6

#: A streamline is drawn from the drawn box inward until it reaches the
#: fixed ellipsoid ``{V = STREAMLINE_INNER_LEVEL}`` -- one quarter of the
#: *final* displayed level ``c(30)``, hence strictly smaller than every
#: displayed shell, including the last.  The level never moves during
#: playback: the mobile gold shell is not allowed to clip the field, and
#: the field never reaches the equilibrium.  The two statements are
#: different: ``V`` decreases continuously along every nonzero orbit and
#: tends to zero only as the flow time goes to infinity, so every orbit
#: that starts above the cutoff crosses the fixed level ``V = eps`` at one
#: unique *finite* flow time -- that crossing is exactly what the inner
#: end of the drawn segment is -- while *arrival at the equilibrium*
#: needs infinite flow time and is never drawn.
STREAMLINE_INNER_LEVEL = float(level_at(T_END) / 4.0)

#: the inner display envelope is complete at twice the cutoff
FIELD_FULL_LEVEL = 2.0 * STREAMLINE_INNER_LEVEL



#: Dense flow-time table of one orbit, used to invert the arc-length cut
#: and to evaluate the stationary envelope.
STREAMLINE_FLOW_SAMPLES = 4001

#: Maximum scene length of one drawn piece, in scene units.  At the delivery
#: resolution (180 px per scene unit) this is about 11 px, comparable with the
#: piece length of the planar reference field, so the chord of a piece cannot
#: bend visibly away from the exact orbit.  The bound is a length in *scene*
#: units, so raising the raster resolution does not change the geometry.
FIELD_MAX_ARC = 0.06

#: Model-time period of the travelling brightness band, in the same model time
#: as ``t``.  A crest sits at ``u = t + k * period``.
FIELD_BAND_PERIOD = 4.0

#: The phase coordinate is quantised into this many bins of
#: ``FIELD_PHASE_BIN = period / FIELD_PHASE_BINS = 0.0625`` model time.
#: Sampling the band profile once per bin centre bounds the phase error by
#: ``(pi / period) * bin / 2 = pi / FIELD_PHASE_BINS / 2``.
FIELD_PHASE_BINS = 64
FIELD_PHASE_BIN = FIELD_BAND_PERIOD / FIELD_PHASE_BINS

#: The stationary endpoint envelope is quantised to ``FIELD_ENV_LEVELS + 1``
#: levels spaced ``FIELD_ENV_STEP`` apart (zero plus 20 positive values).
FIELD_ENV_LEVELS = 20
FIELD_ENV_STEP = 0.05

#: The number of samples of the final envelope of one window, on its own
#: flow-time grid.  The tabulated envelope is the single source of truth
#: for the bucket levels, for the geometry cuts and for the coverage
#: measure, so the drawn styles and the drawn support cannot disagree.
ENVELOPE_TABLE_SAMPLES = 20001

#: Hard cap of bucket paths -- and therefore of style updates per frame.
FIELD_MAX_OBJECTS = FIELD_PHASE_BINS * FIELD_ENV_LEVELS

#: Tolerance of the drawn product ``E(u) B(u, t)`` against the exact one:
#: the phase quantisation contributes at most
#: ``pi / (2 * FIELD_PHASE_BINS)`` and the envelope rounding at most half a
#: level step, so this holds at every model time.
FIELD_BAND_TOLERANCE = 0.05

#: Scene-space length over which a curve fades out at its outer end.
#: Fixed in scene units, so the taper looks the same on every curve.
FIELD_FADE = 0.42

#: The level below which a piece never paints enough ink to matter, and the
#: level above which overlaps are judged.  Near the equilibrium every true
#: streamline of the stable node crowds toward the slow direction, so the
#: small projected gaps there are the image of genuinely distinct orbits.
FIELD_VISIBLE_ENVELOPE = 0.025
FIELD_SCREEN_LEVEL = 0.5


def streamline_point(seed, u):
    """The exact point ``exp(A u) q`` of the streamline through ``seed``."""
    seed = np.asarray(seed, dtype=float)
    u = np.asarray(u, dtype=float)
    return seed * np.exp(-ALPHA * u[..., None])


def frame_viewport() -> tuple[float, float]:
    """The half-extents of the frame, less the declared frame margin.

    These are the limits that the *projected* geometry of the scene has to
    respect: a drawn point whose screen coordinate leaves this rectangle
    would be cut off by the edge of the picture.  The limits are in scene
    units, the same units as the camera projection, so the check is the
    delivered picture and not a model-space surrogate.
    """
    return (FRAME_WIDTH / 2.0 - FRAME_MARGIN,
            FRAME_HEIGHT / 2.0 - FRAME_MARGIN)


def project_orbit(axes: ThreeDAxes, seed, flow) -> np.ndarray:
    """The screen coordinates of the points of one orbit at given flow times."""
    flow = np.atleast_1d(np.asarray(flow, dtype=float))
    model = np.asarray(seed, dtype=float) * np.exp(-ALPHA * flow[:, None])
    return project_to_camera(axes_to_scene(axes, model))


def clip_to_frame(axes: ThreeDAxes, seed, u_outer: float,
                  u_inner: float) -> float:
    """The outer flow time at which an orbit still lies inside the frame.

    The drawn outer end of an orbit has to satisfy *two* conditions.  The
    first is the model-space one: the orbit must not reach past the inset
    box of the drawn composition.  The second is the *projected* one: the
    orbit must not leave the picture.  The two are not the same condition,
    because the model box is an axis-aligned box in state space while the
    picture is a rectangle in screen space: a point well inside the model
    box can still project outside the frame.  This happened at the upstream
    end of the last neighbouring orbit, whose model point ``(0.26, 2.10,
    3.06)`` sits exactly on the inset face of the box and projects to
    ``y = 4.153`` in a frame whose half-height is ``4.0``.

    The outer end is therefore the *earlier* of the two crossings: the
    model-box crossing and the frame crossing.  The frame crossing is
    found on the projected geometry: the interval is sampled, the run of
    samples that lies inside the frame and reaches the inner end is found,
    and the boundary of that run is refined by bisection on the projected
    margin.  The orbit itself is never bent or moved: only the flow-time
    interval that is drawn is shortened, and the part that remains is the
    exact orbit.

    The returned flow time is the last one whose projected point is inside
    the viewport, so the drawn anchors are strictly inside it.  This is
    enough for the *drawn ink* as well: a drawn piece is a straight
    three-dimensional segment between two anchors, and a perspective
    projection carries a straight line to a straight line, so the drawn
    piece lies on the segment between the two projected anchors.  That
    segment stays inside the frame whenever both of its ends do, because
    the frame is convex.
    """
    seed = np.asarray(seed, dtype=float)
    half_width, half_height = frame_viewport()
    # the guard band: the drawn anchors land this far *inside* the audited
    # margin, so the clip is unambiguous rather than exactly on the limit
    half_width -= FRAME_CLIP_GUARD
    half_height -= FRAME_CLIP_GUARD

    def margin(flow) -> np.ndarray:
        """How far inside the frame a set of flow times projects."""
        projected = project_orbit(axes, seed, flow)
        return np.minimum(half_width - np.abs(projected[:, 0]),
                           half_height - np.abs(projected[:, 1]))

    # The samples of the drawn interval, from the outer end inwards.
    grid = np.linspace(float(u_outer), float(u_inner), 1201)
    inside = margin(grid) > 0.0
    if not bool(inside[-1]):
        # The inner end is outside the frame: there is no visible run to
        # keep, so the orbit is drawn exactly as the model box declares it.
        return float(u_outer)
    # The run of samples that reaches the inner end: the orbit may leave
    # the frame further out and come back, and the drawn piece must be the
    # part that is actually on the picture.
    start = len(inside) - 1
    while start > 0 and inside[start - 1]:
        start -= 1
    if start == 0:
        # The whole interval is inside the frame already.
        return float(u_outer)
    # The crossing lies between the last outside sample and the first
    # inside one; it is refined by bisection on the projected margin.
    low, high = float(grid[start - 1]), float(grid[start])
    for _ in range(200):
        middle = 0.5 * (low + high)
        if float(margin(np.array([middle]))[0]) > 0.0:
            high = middle
        else:
            low = middle
    return high


def streamline_span(axes: ThreeDAxes, seed) -> tuple[float, float]:
    """``(u_outer, u_inner)``: the drawn flow-time interval of one orbit.

    The outer end is the first face of the inset box that the upstream
    orbit meets, ``u = log(|q_i| / B_i) / alpha_i`` maximised over the
    non-zero coordinates, with ``B_i = STREAMLINE_BOX_MARGIN * half_i`` the
    inset extents.  It may lie on either side of the seed, because the
    seed itself may sit outside the box.  The inner end is the unique flow
    time where ``V(gamma_q(u))`` crosses the fixed
    ``STREAMLINE_INNER_LEVEL``: ``V`` is strictly decreasing in ``u``
    along every non-zero orbit of this system, so bracketing plus
    bisection is exact to machine precision.

    The model box alone is not enough to keep the drawn ink on the
    picture: the box is axis-aligned in state space, while the picture is
    a rectangle in screen space, so a point inside the box can project
    outside the frame.  The outer end is therefore additionally clipped to
    the *projected* viewport by :func:`clip_to_frame`, which shortens the
    drawn interval without touching the orbit itself.
    """
    seed = np.asarray(seed, dtype=float)
    box = STREAMLINE_BOX_MARGIN * np.array([X_MAX, Y_MAX, Z_MAX])
    exponents = np.where(
        np.abs(seed) > 0.0,
        np.log(np.maximum(np.abs(seed) / box, 1e-300)) / ALPHA,
        -np.inf)
    u_outer = float(exponents.max())
    cutoff = STREAMLINE_INNER_LEVEL

    def level_at(flow):
        ramp = np.exp(-2.0 * ALPHA * np.asarray(flow, dtype=float)[:, None])
        return np.sum(P_DIAG * (seed * seed)[None, :] * ramp, axis=1)

    if float(level_at(np.array([u_outer]))[0]) <= cutoff:
        raise ValueError("a candidate seed already lies inside the inner cutoff")
    lower, upper = u_outer, max(u_outer, 0.0) + 1.0
    while float(level_at(np.array([upper]))[0]) > cutoff:
        lower, upper = upper, 2.0 * upper
    for _ in range(200):
        middle = 0.5 * (lower + upper)
        if float(level_at(np.array([middle]))[0]) > cutoff:
            lower = middle
        else:
            upper = middle
    u_inner = 0.5 * (lower + upper)
    return clip_to_frame(axes, seed, u_outer, u_inner), u_inner


def inner_crossing(seed) -> float:
    """The flow time at which an orbit crosses the fixed inner level.

    ``V`` decreases strictly along every non-zero orbit of this system, so
    the crossing of the positive level ``STREAMLINE_INNER_LEVEL`` exists
    and is unique; it is found by bracketing and bisection.  The crossing
    is at a *finite* flow time -- only the arrival at the equilibrium
    needs infinite flow time -- so it is a legitimate end of a drawn
    window.
    """
    seed = np.asarray(seed, dtype=float)
    cutoff = STREAMLINE_INNER_LEVEL

    def level_at(flow):
        ramp = np.exp(-2.0 * ALPHA * np.asarray(flow, dtype=float)[:, None])
        return np.sum(P_DIAG * (seed * seed)[None, :] * ramp, axis=1)

    lower, upper = 0.0, 1.0
    while float(level_at(np.array([upper]))[0]) > cutoff:
        lower, upper = upper, 2.0 * upper
    for _ in range(200):
        middle = 0.5 * (lower + upper)
        if float(level_at(np.array([middle]))[0]) > cutoff:
            lower = middle
        else:
            upper = middle
    return 0.5 * (lower + upper)


def band_profile(u, t: float, phase: float = 0.0):
    """Smooth periodic brightness ``(1 + cos(2 pi (u - t - phase)/P)) / 2``."""
    u = np.asarray(u, dtype=float)
    return 0.5 * (1.0 + np.cos(
        2.0 * np.pi * (u - float(t) - float(phase)) / FIELD_BAND_PERIOD))


def smoothstep(x):
    """Clamped cubic smoothstep, elementwise."""
    x = np.clip(np.asarray(x, dtype=float), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def field_inner_envelope(level):
    """The stationary level-based inner taper of the drawn field.

    Zero at the fixed cutoff ``V = STREAMLINE_INNER_LEVEL`` and complete at
    ``V = FIELD_FULL_LEVEL = 2 eps``.  It is a display attribute of the
    field, not a moving boundary: whatever the active shell level is, the
    inner taper is already finished wherever a curve crosses that shell.
    """
    return smoothstep((np.asarray(level, dtype=float) - STREAMLINE_INNER_LEVEL)
                      / STREAMLINE_INNER_LEVEL)


# --------------------------------------------------------------------------- #
# Local windows of exact orbits.
#
# A *window* is a finite flow-time interval ``[u_a, u_b]`` of one exact
# orbit.  Its endpoints are chosen by its *projected* length, so the drawn
# piece occupies a known amount of screen; the travelling band inside it
# still runs in the genuine flow time ``u``, so the band is never
# normalised, never accelerated near the endpoint and never restarted at a
# window boundary.  Each window has a fixed fade at both of its ends.
# --------------------------------------------------------------------------- #

#: The fade of a local window, in scene units.  ``FIELD_WINDOW_FADE_PX`` is
#: the same length in delivered pixels.
FIELD_WINDOW_FADE = FIELD_WINDOW_FADE_PX / PIXELS_PER_SCENE_UNIT


def window_geometry(axes: ThreeDAxes, seed, u_a: float, u_b: float,
                    fade: float = None, level_taper: bool = False) -> dict:
    """The fixed geometry of one local window of an exact orbit.

    The window is the flow-time interval ``[u_a, u_b]`` of the exact orbit
    ``gamma_seed(u) = exp(A u) seed``.  It is cut into pieces that obey
    ``FIELD_MAX_ARC`` scene units and one ``FIELD_PHASE_BIN`` of flow time,
    and additionally wherever the *final* envelope crosses one of the
    ``FIELD_ENV_STEP``-spaced quantisation midpoints, so that every piece
    lives in exactly one (phase bin, envelope level) bucket.

    The fade is a *fixed* function of the distance from the two window
    ends: it is computed once, here, and never changes afterwards.  When
    ``level_taper`` is set, the stationary level-based inner taper of
    :func:`field_inner_envelope` multiplies the fade; that taper belongs
    to the global context orbits, whose inner end sits on the fixed
    positive cutoff.

    The *final* envelope -- the product of this fade, the density thinning
    and the protection of the selected trajectory -- is not known when the
    window is first laid out, because both of those factors are screen-space
    quantities of the whole field.  The window is therefore laid out here
    and *re-cut* by :func:`recut_window` once the final envelope exists;
    the anchors, the flow times and the arc lengths of the re-cut window
    belong to the same exact orbit, sampled more finely.
    """
    seed = np.asarray(seed, dtype=float)
    u_a, u_b = float(u_a), float(u_b)
    if u_b <= u_a:
        raise ValueError("a local window needs a positive flow-time span")
    if fade is None:
        fade = FIELD_WINDOW_FADE
    dense = np.linspace(u_a, u_b, STREAMLINE_FLOW_SAMPLES)
    model_table = seed * np.exp(-ALPHA * dense[:, None])
    scene_table = axes_to_scene(axes, model_table)
    chord = np.linalg.norm(np.diff(scene_table, axis=0), axis=1)
    arc_outward = np.concatenate(([0.0], np.cumsum(chord)))
    total = float(arc_outward[-1])

    # 1. arc cuts: no piece longer than FIELD_MAX_ARC of scene length
    margin = 0.98 * FIELD_MAX_ARC
    arc_targets = np.arange(0.0, total, margin)
    arc_cuts = np.interp(arc_targets, arc_outward, dense)
    # 2. phase-bin boundaries: no piece spans more than one phase bin
    first = int(np.ceil(u_a / FIELD_PHASE_BIN))
    last = int(np.floor(u_b / FIELD_PHASE_BIN))
    bin_cuts = np.arange(first, last + 1) * FIELD_PHASE_BIN

    def fade_at(flow):
        """The fixed endpoint fade of the window at a flow time."""
        flow = np.asarray(flow, dtype=float)
        arc = np.interp(flow, dense, arc_outward)
        distance = np.minimum(arc, float(total) - arc)
        return smoothstep(distance / fade)

    def level_at(flow):
        """``V`` along the orbit at a flow time."""
        ramp = np.exp(-2.0 * ALPHA * np.asarray(flow, dtype=float)[:, None])
        return np.sum(P_DIAG * (seed * seed)[None, :] * ramp, axis=1)

    def fade_envelope_at(flow):
        """The fade of the window, with the optional level taper."""
        value = fade_at(flow)
        if level_taper:
            value = value * field_inner_envelope(level_at(flow))
        return value

    u = np.unique(np.concatenate((
        np.asarray([u_a, u_b]), arc_cuts, bin_cuts)))
    u = u[(u >= u_a - 1e-12) & (u <= u_b + 1e-12)]
    model = seed * np.exp(-ALPHA * u[:, None])
    return {
        "seed": seed,
        "u_outer": u_a,
        "u_inner": u_b,
        "u": u,
        "anchors": axes_to_scene(axes, model),
        "level": np.sum(P_DIAG * model * model, axis=1),
        "arc": np.interp(u, dense, arc_outward),
        "total": total,
        "dense": dense,
        "dense_scene": scene_table,
        "arc_outward": arc_outward,
        "fade": fade,
        "level_taper": level_taper,
        "fade_envelope_at": fade_envelope_at,
    }


def tabulate_envelope(envelope_at, u_a: float, u_b: float) -> tuple:
    """The final envelope of a window, tabulated on a fine flow-time grid.

    The envelope of a window is a *continuous* function of the flow time:
    the endpoint fade is a smoothstep, the level taper is a smoothstep, the
    density factor is a bilinear sample of the screen grid and the two
    clearances are smoothsteps.  It is therefore tabulated once, on a fine
    grid, and the drawn geometry is cut where the *tabulated* envelope
    crosses a quantisation threshold.

    The tabulated function is the single source of truth: the bucket
    levels, the coverage measure and the tests all read it, so the drawn
    styles and the drawn support can never disagree.

    The returned tuple is ``(grid, values)``.
    """
    grid = np.linspace(u_a, u_b, ENVELOPE_TABLE_SAMPLES)
    values = np.asarray(envelope_at(grid), dtype=float)
    return grid, values


def envelope_threshold_cuts(grid: np.ndarray, values: np.ndarray) -> np.ndarray:
    """The flow times at which the envelope crosses a quantisation level.

    The envelope is quantised into levels spaced ``FIELD_ENV_STEP`` apart,
    so the geometry has to be cut wherever the envelope crosses one of the
    half-step thresholds: a piece that crossed a threshold without a cut
    would have its two ends in different levels and would break the bound
    of the drawn envelope.

    The crossings are found on the tabulated envelope and refined by
    bisection *on the table*, so the cut lands exactly where the envelope
    that the levels are read from crosses the threshold.
    """
    cuts = []
    for threshold in np.arange(0.5 * FIELD_ENV_STEP, 1.0, FIELD_ENV_STEP):
        sides = values >= threshold
        boundaries = np.nonzero(sides[:-1] != sides[1:])[0]
        for boundary in boundaries:
            low = float(grid[boundary])
            high = float(grid[boundary + 1])
            low_side = bool(sides[boundary])
            for _ in range(60):
                middle = 0.5 * (low + high)
                value = float(np.interp(middle, grid, values))
                matches_low = bool(value >= threshold) == low_side
                if matches_low:
                    low = middle
                else:
                    high = middle
            cuts.append(0.5 * (low + high))
    return np.asarray(cuts, dtype=float)


def inside_blocks(pixels: np.ndarray, blocks: list) -> np.ndarray:
    """Whether each drawn segment enters one of the frame-plane blocks.

    The blocks are the equation panel and the live read-out, grown by the
    declared gutter.  A segment that enters one of them carries no ink:
    the field must not be drawn across the typography.

    The measure is made on the drawn segment, not on its endpoints, so a
    segment that only clips the corner of a block is caught as well.
    """
    points = np.asarray(pixels, dtype=float)
    if len(points) < 2 or not blocks:
        return np.zeros(0, dtype=bool)
    first = points[:-1]
    last = points[1:]
    failed = np.zeros(len(first), dtype=bool)
    for x0, x1, y0, y1 in blocks:
        inside = ((np.minimum(first[:, 0], last[:, 0]) < x1)
                  & (np.maximum(first[:, 0], last[:, 0]) > x0)
                  & (np.minimum(first[:, 1], last[:, 1]) < y1)
                  & (np.maximum(first[:, 1], last[:, 1]) > y0))
        failed |= inside
    return failed


def recut_window(axes: ThreeDAxes, window: dict, envelope_at,
                 footprints: list = ()) -> dict:
    """Re-cut one window against its *final* envelope.

    The final envelope of a window is the product of its own endpoint fade,
    the level taper of the global context orbits, the screen-space density
    thinning and the protection of the selected trajectory.  The last two
    are properties of the whole field, so they are only known once every
    window has been laid out.

    The re-cut keeps the exact orbit, the exact flow-time interval and the
    exact arc lengths of the original window; only the *sample* flow times
    change: the arc cuts, the phase-bin cuts and the crossings of the final
    envelope are merged and the anchors are recomputed on the same exact
    orbit.

    The drawn chords are finally audited against the footprints of the
    foreground marks: a piece whose chord would put ink on a mark is
    suppressed, and the geometry is split at its ends so that the
    neighbouring pieces keep their own clearance.
    """
    seed = window["seed"]
    u_a, u_b = window["u_outer"], window["u_inner"]
    dense = window["dense"]
    arc_outward = window["arc_outward"]
    total = window["total"]
    fade = window["fade"]
    level_taper = window["level_taper"]

    # The fade of the window is tabulated on the dense table: it is a
    # function of the arc length, and the arc table is already there.
    arc = np.interp(dense, dense, arc_outward)
    fade_table = smoothstep(
        np.minimum(arc, float(total) - arc) / fade)
    if level_taper:
        ramp = np.exp(-2.0 * ALPHA * dense[:, None])
        level_table = np.sum(
            P_DIAG * (seed * seed)[None, :] * ramp, axis=1)
        fade_table = fade_table * field_inner_envelope(level_table)

    def base_envelope_at(flow):
        """The fade of the window, with the optional level taper."""
        return np.interp(np.asarray(flow, dtype=float), dense, fade_table)

    # 1. the arc cuts and the phase-bin cuts of the original window
    margin = 0.98 * FIELD_MAX_ARC
    arc_targets = np.arange(0.0, total, margin)
    arc_cuts = np.interp(arc_targets, arc_outward, dense)
    first = int(np.ceil(u_a / FIELD_PHASE_BIN))
    last = int(np.floor(u_b / FIELD_PHASE_BIN))
    bin_cuts = np.arange(first, last + 1) * FIELD_PHASE_BIN
    # 2. the crossings of the *final* envelope: these are the cuts that
    #    make the quantisation bound true
    grid, values = tabulate_envelope(envelope_at, u_a, u_b)
    envelope_cuts = envelope_threshold_cuts(grid, values)
    # 3. the crossings of the clearance of the foreground marks: a drawn
    #    piece that straddles the clearance circle would have its chord
    #    reach closer to the mark than either of its ends
    clearance_cuts = np.asarray(window.get("clearance_cuts", ()), dtype=float)

    u = np.unique(np.concatenate((
        np.asarray([u_a, u_b]), arc_cuts, bin_cuts, envelope_cuts,
        clearance_cuts)))
    u = u[(u >= u_a - 1e-12) & (u <= u_b + 1e-12)]
    model = seed * np.exp(-ALPHA * u[:, None])

    # 4. the *drawn* chords are audited twice: against the clearance of
    #    the foreground marks, and against the frame-plane blocks -- the
    #    equation panel and the live read-out.  A chord that fails either
    #    audit is suppressed, and the geometry is split at its ends so
    #    that the neighbouring pieces keep their own clearance.  The
    #    suppression is a property of the fixed geometry, so it is
    #    stationary for the whole run.  The model trajectories are never
    #    bent or moved: only their ink is withheld.
    suppressed = np.zeros(len(u) - 1, dtype=bool)
    blocks = frame_blocks()
    for _ in range(4):
        drawn = project_scene_to_pixels(axes_to_scene(axes, model))
        failed = np.zeros(len(u) - 1, dtype=bool)
        if footprints:
            clearance = segment_clearance(drawn, footprints)
            failed |= clearance < FIELD_MARKER_CLEARANCE_PX
        failed |= inside_blocks(drawn, blocks)
        if not np.any(failed):
            break
        # a failed piece is split at its own ends, so that the
        # neighbouring pieces keep their own clearance
        extra = []
        for index in np.nonzero(failed)[0]:
            extra.append(u[index])
            extra.append(u[index + 1])
        u = np.unique(np.concatenate((u, np.asarray(extra))))
        u = u[(u >= u_a - 1e-12) & (u <= u_b + 1e-12)]
        model = seed * np.exp(-ALPHA * u[:, None])
    drawn = project_scene_to_pixels(axes_to_scene(axes, model))
    suppressed = inside_blocks(drawn, blocks)
    if footprints:
        suppressed |= (segment_clearance(drawn, footprints)
                       < FIELD_MARKER_CLEARANCE_PX)




    def tabulated_at(flow):
        """The final envelope of the window, read from its own table."""
        return np.interp(np.asarray(flow, dtype=float), grid, values)

    return {
        "seed": seed,
        "u_outer": u_a,
        "u_inner": u_b,
        "u": u,
        "anchors": axes_to_scene(axes, model),
        "level": np.sum(P_DIAG * model * model, axis=1),
        "arc": np.interp(u, dense, arc_outward),
        "suppressed": suppressed,
        "envelope": tabulated_at(u),
        "envelope_at": tabulated_at,
        "envelope_grid": grid,
        "envelope_values": values,
        "total": total,
        "dense": dense,
        "dense_scene": window["dense_scene"],
        "arc_outward": arc_outward,
        "fade": fade,
        "level_taper": level_taper,
        "fade_envelope_at": base_envelope_at,
    }


def window_span(axes: ThreeDAxes, seed, centre_u: float,
                min_px: float, max_px: float) -> tuple[float, float]:
    """The flow-time interval of a window of a given *projected* length.

    The endpoints are found by walking outwards from ``centre_u`` in flow
    time and measuring the length of the drawn polyline **in delivered
    camera pixels** -- the same projection the viewer sees, with the same
    perspective and the same vertical image flip.  So ``min_px`` and
    ``max_px`` really are pixels, and the window occupies a known amount of
    screen.  This selects what is drawn; it does not touch the dynamics:
    the band inside the window still runs with ``du/dt = 1``.

    The window is *symmetric* about its centre in flow time, so the
    projected centre of the window is the projected point of the orbit at
    its centre.  The search grows the window geometrically until it is at
    least ``min_px`` long, and then trims it back until it is no longer
    than ``max_px``.

    The *inner* end is never allowed past the crossing of the fixed
    positive inner level, so no window can reach the centre of the
    composition and form a knot there; the crossing is at a finite flow
    time, so the clamp is a real end of a real orbit.
    """
    seed = np.asarray(seed, dtype=float)
    centre_u = float(centre_u)
    inner = inner_crossing(seed)
    if centre_u > inner:
        centre_u = inner

    def projected_length(u_a: float, u_b: float) -> float:
        """The length of the drawn window, in delivered pixels."""
        samples = np.linspace(u_a, u_b, 49)
        points = seed * np.exp(-ALPHA * samples[:, None])
        pixels = project_to_pixels(axes, points)
        return float(np.linalg.norm(np.diff(pixels, axis=0), axis=1).sum())

    # grow the window symmetrically until it is long enough
    half = 0.25
    for _ in range(60):
        if projected_length(centre_u - half, centre_u + half) >= min_px:
            break
        half *= 1.35
    # the inner end may not pass the crossing of the fixed inner level
    if centre_u + half > inner:
        half = max(inner - centre_u, 1e-6)
    # and trim it back to the upper bound
    for _ in range(40):
        if projected_length(centre_u - half, centre_u + half) <= max_px:
            break
        half *= 0.8
    return float(centre_u - half), float(centre_u + half)


def projected_at(axes: ThreeDAxes, seed, flow: float) -> np.ndarray:
    """The delivered pixel of one point of an orbit."""
    point = np.asarray(seed, dtype=float) * np.exp(-ALPHA * float(flow))
    return project_to_pixels(axes, point[None, :])[0]


def project_to_pixels(axes: ThreeDAxes, model_points) -> np.ndarray:
    """The delivered-pixel positions of a set of model states.

    The frame plane has its y axis pointing *up*, while the delivered
    image has its rows counted from the top, so the vertical coordinate is
    flipped here.  Every screen-space measure of this scene is in these
    pixels, so the flip has to happen exactly once, here.
    """
    points = np.atleast_2d(np.asarray(model_points, dtype=float))
    scene = axes_to_scene(axes, points)
    projected = np.atleast_2d(project_to_camera(scene))[:, :2]
    return np.column_stack([
        projected[:, 0] * PIXELS_PER_SCENE_UNIT + PIXEL_WIDTH / 2.0,
        -projected[:, 1] * PIXELS_PER_SCENE_UNIT + PIXEL_HEIGHT / 2.0,
    ])


def project_scene_to_pixels(scene_points) -> np.ndarray:
    """The delivered pixels of points that are already in *scene* space.

    The window anchors are scene coordinates, and the screen-space measures
    of the field are in delivered pixels, so they have to be converted with
    the same convention as :func:`project_to_pixels` -- including the
    vertical flip of the image.
    """
    points = np.atleast_2d(np.asarray(scene_points, dtype=float))
    projected = np.atleast_2d(project_to_camera(points))[:, :2]
    return np.column_stack([
        projected[:, 0] * PIXELS_PER_SCENE_UNIT + PIXEL_WIDTH / 2.0,
        -projected[:, 1] * PIXELS_PER_SCENE_UNIT + PIXEL_HEIGHT / 2.0,
    ])


def transverse_offset(direction: np.ndarray, angle: float = 0.9) -> np.ndarray:
    """A unit vector perpendicular to ``direction``.

    The neighbour of a selected orbit must be a *transverse* perturbation,
    so that the neighbouring solution is a different integral curve and
    not the same curve re-seeded at another time.  The offset is built in
    the plane spanned by the two world axes least aligned with the
    direction, which keeps it well conditioned.

    The ``angle`` rotates the offset inside that plane.  Different
    neighbours use different angles, so they leave the selected trajectory
    in different directions instead of all running parallel beside it.
    """
    direction = np.asarray(direction, dtype=float)
    norm = float(np.linalg.norm(direction))
    if norm <= 0.0:
        raise ValueError("a transverse offset needs a non-zero direction")
    unit = direction / norm
    axis = int(np.argmin(np.abs(unit)))
    helper = np.zeros(3)
    helper[axis] = 1.0
    first = np.cross(unit, helper)
    first /= np.linalg.norm(first)
    second = np.cross(unit, first)
    second /= np.linalg.norm(second)
    return np.cos(angle) * first + np.sin(angle) * second


def orbit_stations(axes: ThreeDAxes) -> tuple:
    """The stations of the neighbouring orbits beside the selected trajectory.

    The stations are spread over the *model* time of the run, so that the
    neighbouring orbits are rooted at different places along the selected
    trajectory and do not all crowd its last few pixels.

    Each station carries a transverse offset ``eta`` with
    ``eta . f(p) = 0``, and the neighbouring orbit is the exact solution
    ``exp(A u) (p_j + eta)``.

    The offset is scaled so that its *projected* length is the declared
    separation from the trajectory: the neighbour is a genuine different
    integral curve that runs beside the selected one, and the offset is
    transverse, so the neighbour is never the selected orbit re-seeded at
    another time.

    The transverse *direction* differs from station to station -- the angle
    inside the transverse plane is spread over the run -- so the neighbours
    fan out around the selected trajectory instead of running parallel
    beside each other.
    """
    count = FIELD_NEIGHBOUR_COUNT
    times = np.linspace(T_START, T_END, count + 1)[:-1]
    stations = []
    for index, t_value in enumerate(times):
        t_value = float(t_value)
        point = state_at(t_value)
        direction = field(point)
        # the transverse plane is turned by an angle that differs from
        # station to station, so the neighbours fan out
        angle = 0.9 + 2.0 * np.pi * index / count
        unit = transverse_offset(direction, angle)
        # the offset is scaled so that its *projected* length is exactly
        # the declared separation from the trajectory.  The projection is
        # not linear, so the scale is solved for rather than read off: the
        # projected distance of the offset is measured and corrected.
        here = project_to_pixels(axes, point[None, :])[0]
        scale = 1.0
        for _ in range(12):
            there = project_to_pixels(axes, (point + unit * scale)[None, :])[0]
            measured = float(np.linalg.norm(there - here))
            if measured < 1e-9:
                break
            correction = FIELD_NEIGHBOUR_PX / measured
            scale *= correction
            if abs(correction - 1.0) < 1e-10:
                break
        offset = unit * scale
        stations.append((t_value, point, offset))
    return tuple(stations)


def neighbour_span(axes: ThreeDAxes, seed) -> tuple[float, float]:
    """The drawn flow-time interval of one neighbouring orbit.

    A neighbouring orbit is drawn over the *whole* of its visible part: it
    starts where it enters the drawn box -- the same view-space outer clip
    the global context orbits use -- and it ends on the same fixed
    positive cutoff ``V = eps``.  The result is one long connected piece,
    which is what makes the field read as streamlines instead of as a
    field of short dashes.

    The interval always contains ``u = 0``: the seed is the neighbouring
    state at the local flow time zero, so the station of the neighbour is
    inside its own drawn piece.
    """
    seed = np.asarray(seed, dtype=float)
    u_outer, u_inner = streamline_span(axes, seed)
    if not (u_outer <= 0.0 <= u_inner):
        raise ValueError("a neighbouring orbit must contain its own u = 0")
    return float(u_outer), float(u_inner)


def build_field(axes: ThreeDAxes) -> list:
    """Every drawn piece of the field, as a list of window dicts.

    The field has two families, and only two:

    * the *global context orbits*, drawn from the inset box inward to the
      fixed positive cutoff -- they carry the integral-curve context of the
      node;
    * a handful of *neighbouring orbits* beside the selected trajectory,
      whose seeds are exact transverse solutions and which are drawn as long
      connected pieces.

    There is no third family and no screen-space coverage pass: a field of
    many short windows reads on screen as a field of disconnected dashes
    rather than as streamlines.

    Every window is an exact orbit segment; the geometry is fixed for the
    whole run and independent of the shrinking shell.
    """
    windows: list[dict] = []

    # 1. the global context orbits
    for seed in FIELD_GLOBAL_SEEDS:
        u_outer, u_inner = streamline_span(axes, seed)
        windows.append(window_geometry(axes, seed, u_outer, u_inner,
                                       fade=FIELD_FADE, level_taper=True))

    # 2. the neighbouring orbits beside the selected trajectory.  The seed
    #    of a neighbour is the neighbouring state at the *local* flow time
    #    ``u = 0``: the neighbour is ``exp(A u) seed``, so ``u = 0`` is
    #    exactly the station itself.  The window is therefore centred on
    #    ``u = 0``.
    #
    #    There is no flow time at which ``exp(A u) seed = point`` for a
    #    *transverse* offset: the neighbour is a different integral curve,
    #    so no flow time maps it onto the selected trajectory.  Solving for
    #    such a flow time is impossible, and the previous attempt to do so
    #    moved the window off its station.
    #
    #    Each neighbour is drawn over the *whole* of its orbit inside the
    #    drawn box: from the view-space outer clip down to the same fixed
    #    positive cutoff the global orbits stop on.  A long connected
    #    piece reads as a streamline; a short one reads as a dash.
    for t_value, point, offset in orbit_stations(axes)[:FIELD_NEIGHBOUR_COUNT]:
        seed = point + offset
        u_outer, u_inner = neighbour_span(axes, seed)
        windows.append(window_geometry(axes, seed, u_outer, u_inner,
                                       fade=FIELD_FADE, level_taper=True))

    return windows



# --------------------------------------------------------------------------- #
# Level-set geometry.
# --------------------------------------------------------------------------- #

#: latitude fractions x3 / sqrt(c); symmetric, so the wireframe reads evenly
SHELL_LATITUDES = (-0.55, 0.0, 0.55)
#: azimuths of the meridians; 0 and pi/2 make the three semiaxes visible
SHELL_MERIDIANS = (0.0, np.pi / 4.0, np.pi / 2.0, 3.0 * np.pi / 4.0)
SHELL_LATITUDE_SAMPLES = 121
SHELL_MERIDIAN_SAMPLES = 161


def semiaxes(c: float) -> np.ndarray:
    """Semiaxes ``(sqrt(c)/2, sqrt(c/2), sqrt(c))`` of ``{V = c}``."""
    c = float(c)
    return np.array([np.sqrt(c) / 2.0, np.sqrt(c / 2.0), np.sqrt(c)])


def shell_surface_point(c: float, kind: str, index: int, angle) -> np.ndarray:
    """The exact surface point of one wireframe curve at parameter ``angle``.

    ``kind`` is ``"latitude"`` (``index`` selects ``SHELL_LATITUDES``) or
    ``"meridian"`` (``index`` selects ``SHELL_MERIDIANS``).  Every returned
    point satisfies ``V = c`` exactly; this is the reference the sampled
    polyline is measured against.
    """
    a, b, height = semiaxes(c)
    angle = np.asarray(angle, dtype=float)
    if kind == "latitude":
        fraction = SHELL_LATITUDES[index]
        radius = np.sqrt(1.0 - fraction * fraction)
        return np.stack([
            a * radius * np.cos(angle),
            b * radius * np.sin(angle),
            np.full_like(angle, height * fraction),
        ], axis=1)
    if kind == "meridian":
        azimuth = SHELL_MERIDIANS[index]
        return np.stack([
            a * np.sin(angle) * np.cos(azimuth),
            b * np.sin(angle) * np.sin(azimuth),
            height * np.cos(angle),
        ], axis=1)
    raise ValueError(f"unknown wireframe curve kind: {kind!r}")


def shell_curve_angles(kind: str) -> np.ndarray:
    """The sampled parameters of one wireframe curve, closed at both ends."""
    count = SHELL_LATITUDE_SAMPLES if kind == "latitude" else SHELL_MERIDIAN_SAMPLES
    return np.linspace(0.0, 2.0 * np.pi, count)


def shell_curves(c: float):
    """Sparse latitude/meridian samples of ``S_c``; every anchor has ``V = c``.

    The curves are closed (the first sample is repeated at the end) and they
    reach all three semiaxes, so the wireframe spans the true ellipsoid rather
    than an inscribed ellipsoid of its own.

    These are *samples*, not the surface itself.  :func:`make_level_shell` joins
    them with straight chords, and a chord between two anchors lies inside the
    exact ellipsoid: its interior points satisfy ``V < c``.  The deficit is
    second order in the sample step, so it is invisible at delivery resolution
    (see :func:`shell_chord_deviation` and :func:`shell_chord_sagitta`), but the
    drawn polyline is a chordal approximation of ``S_c`` and is never claimed to
    be pointwise exact.
    """
    curves = []
    for index in range(len(SHELL_LATITUDES)):
        curves.append(shell_surface_point(c, "latitude", index, shell_curve_angles("latitude")))
    for index in range(len(SHELL_MERIDIANS)):
        curves.append(shell_surface_point(c, "meridian", index, shell_curve_angles("meridian")))
    return curves


def shell_front_visible(points: np.ndarray, basis: np.ndarray,
                        eye_scene: np.ndarray,
                        centre: np.ndarray) -> np.ndarray:
    """Whether each point of the shell is on a *visible* (front) surface.

    A point of the ellipsoid ``{x^T P x = c}`` is visible from the eye when
    the surface there faces the eye.  The outward normal of the ellipsoid at
    ``x`` is ``P x`` in model coordinates, and the drawn scene is the affine
    image ``Y = C + B x`` of the model space.

    The visibility is decided in *model* space, where the normal is exact and
    no transpose can be got wrong.  The eye is pulled back through the same
    affine map, ``e = B^{-1} (eye - C)``, and the point is visible when

        (P x) . (e - x) > 0,

    which is the model-space form of "the surface normal points towards the
    eye".  It is equivalent to the drawn-space test
    ``n_Y . (eye - Y) > 0`` with ``n_Y = B^{-T} P x``, but it never has to
    transform a normal, so it is right for an anisotropic or sheared basis
    as well.

    This is the perspective predicate: it uses the *finite* eye and the
    *local* normal, so it is not a centre-depth halfspace.

    The returned array holds one flag per point of ``points``, which are
    model-space states.
    """
    points = np.atleast_2d(np.asarray(points, dtype=float))
    # the eye, pulled back into model coordinates
    eye_model = np.linalg.solve(basis, eye_scene - centre)
    # the model-space normal of the ellipsoid at each point
    normal_model = points * P_DIAG[None, :]
    towards_eye = eye_model[None, :] - points
    return np.einsum("ij,ij->i", normal_model, towards_eye) > 0.0




def assemble_visible_runs(points: np.ndarray, flags: np.ndarray) -> list:
    """The visible parts of a closed curve, as separate polylines.

    The curve is sampled once around the closed loop, and ``flags`` says
    which samples are visible.  The result is the list of the *visible*
    pieces of the curve, each one its own polyline.

    A visible run that the curve's parameter seam splits -- one that reaches
    the last sample and another that starts at the first -- is one visible
    run when the seam itself is visible, and the two halves are then joined
    into a single piece.  The seam is a sampling artefact, not a hidden part
    of the surface.

    Every other visible run stays its own piece: a genuinely hidden gap is
    never bridged, so the returned polylines are genuinely disconnected.
    """
    points = np.asarray(points, dtype=float)
    runs = visible_runs(flags)
    if not runs:
        return []
    if len(runs) == 1 and runs[0] == (0, len(flags) - 1):
        # the whole curve is visible: it is one piece
        return [points]
    pieces = [points[first:last + 1] for first, last in runs]
    # The seam join applies only to a *closed* curve, whose first and last
    # samples are the same point, and only when the two runs at the ends of
    # the array really are the two halves of one visible run.  That is the
    # case when the seam itself is *visible*: both of its samples -- the
    # last and the first -- are visible, so the run continues across the
    # seam.  The seam is a sampling artefact, not a hidden part of the
    # surface.
    #
    # A hidden gap *inside* the curve is real and is never bridged, and so
    # is a seam that is itself hidden: then the runs at the ends of the
    # array are two separate visible runs.
    closed = len(points) > 1 and bool(np.allclose(points[0], points[-1]))
    seam_connected = bool(flags[-1]) and bool(flags[0])
    if (closed and len(pieces) > 1 and runs[0][0] == 0
            and runs[-1][1] == len(flags) - 1 and seam_connected):
        # the visible run is split by the seam: join the two halves, with
        # the repeated seam sample appearing only once
        pieces = [np.vstack([pieces[-1][:-1], pieces[0]])] + pieces[1:-1]
    return pieces

def visible_runs(flags: np.ndarray) -> list:
    """The maximal runs of ``True`` in a boolean array, as index ranges.

    The ranges are inclusive on both ends.  A run that reaches the end of
    the array is reported as such, so that the caller can tell a run that
    the sampling seam split from a run that ends at the last sample.
    """
    flags = np.asarray(flags, dtype=bool)
    runs = []
    start = None
    for index, value in enumerate(flags):
        if value and start is None:
            start = index
        elif not value and start is not None:
            runs.append((start, index - 1))
            start = None
    if start is not None:
        runs.append((start, len(flags) - 1))
    return runs


def corners_to_cubic(points: np.ndarray) -> np.ndarray:
    """A polyline as the cubic control points of the path through it.

    The path is the sequence of straight segments between the given
    points: every anchor is a corner, and the two handles of each segment
    sit on it.  The result is the layout that
    :meth:`VMobject.set_points_as_corners` produces, so a piece drawn this
    way is the same polyline as one drawn that way in one piece.
    """
    points = np.atleast_2d(np.asarray(points, dtype=float))
    if len(points) < 2:
        return np.zeros((0, points.shape[1]))
    path = np.zeros((4 * (len(points) - 1), points.shape[1]))
    path[0::4] = points[:-1]
    path[3::4] = points[1:]
    path[1::4] = points[:-1] + (points[1:] - points[:-1]) / 3.0
    path[2::4] = points[:-1] + 2.0 * (points[1:] - points[:-1]) / 3.0
    return path


def shell_chord_deviation(c: float) -> float:
    """Largest relative level deficit ``(c - V) / c`` on the drawn chords.

    Sampling a curve of the ellipsoid at ``n`` evenly spaced parameters joins
    neighbours by chords; for the equatorial latitude the midpoint of a chord
    has ``V = c cos^2(pi / n)``, so the worst relative deficit is
    ``1 - cos^2(pi / n)``.  Every other latitude and meridian is sampled at
    least as finely, so this is the bound for the whole wireframe.  It is a
    property of the sampling, not of the level, so it is scale free.
    """
    steps = [SHELL_LATITUDE_SAMPLES - 1, SHELL_MERIDIAN_SAMPLES - 1]
    return float(max(1.0 - np.cos(np.pi / n) ** 2 for n in steps))


def shell_chord_sagitta(c: float) -> float:
    """Largest model-space gap between a drawn chord midpoint and ``S_c``.

    This is the geometric size of the approximation: the distance from the
    midpoint of each drawn chord to the exact surface point halfway along the
    same parameter interval.  It is what the viewer can actually see, and it
    shrinks with the level because it scales like the ellipsoid itself.
    """
    worst = 0.0
    for kind, indices in (("latitude", range(len(SHELL_LATITUDES))),
                          ("meridian", range(len(SHELL_MERIDIANS)))):
        angles = shell_curve_angles(kind)
        for index in indices:
            anchors = shell_surface_point(c, kind, index, angles)
            mid_parameter = 0.5 * (angles[:-1] + angles[1:])
            exact = shell_surface_point(c, kind, index, mid_parameter)
            drawn = 0.5 * (anchors[:-1] + anchors[1:])
            worst = max(worst, float(np.linalg.norm(drawn - exact, axis=1).max()))
    return worst


# --------------------------------------------------------------------------- #
# The filled level surface: an exact-vertex mesh of the same ellipsoid.
# --------------------------------------------------------------------------- #

#: azimuthal and polar resolution of the filled mesh.  The vertices lie on
#: ``{V = c}`` exactly; the flat faces between them are chords, exactly like
#: the chords of the wireframe, but now read as a material.
SHELL_U_SAMPLES = 56
SHELL_V_SAMPLES = 29


def shell_mesh(c: float):
    """The mesh of the exact ellipsoid ``{V = c}``, in model coordinates.

    Returns ``(vertices, faces)``.  ``vertices`` has shape ``(N, 3)`` and
    every vertex satisfies ``V = c`` exactly.  ``faces`` lists the corners of
    each flat face: four for a quad, three for the two polar caps.  The
    winding of every face is outward, so the faces can be filled together in
    one path without cancelling each other.
    """
    a, b, height = semiaxes(c)
    azimuth = np.linspace(0.0, 2.0 * np.pi, SHELL_U_SAMPLES, endpoint=False)
    polar = -0.5 * np.pi + np.pi * np.arange(1, SHELL_V_SAMPLES + 1) / (SHELL_V_SAMPLES + 1)

    vertices = [np.array([0.0, 0.0, -height])]
    for latitude in polar:
        radius = float(np.cos(latitude))
        ring = np.stack([
            a * radius * np.cos(azimuth),
            b * radius * np.sin(azimuth),
            np.full(SHELL_U_SAMPLES, height * float(np.sin(latitude))),
        ], axis=1)
        vertices.extend(list(ring))
    vertices.append(np.array([0.0, 0.0, height]))
    top = len(vertices) - 1

    def ring_indices(level: int) -> list[int]:
        start = 1 + level * SHELL_U_SAMPLES
        return [start + i for i in range(SHELL_U_SAMPLES)]

    faces: list[tuple[int, ...]] = []
    bottom = ring_indices(0)
    for i in range(SHELL_U_SAMPLES):
        faces.append((0, bottom[(i + 1) % SHELL_U_SAMPLES], bottom[i]))
    for level in range(SHELL_V_SAMPLES - 1):
        current, following = ring_indices(level), ring_indices(level + 1)
        for i in range(SHELL_U_SAMPLES):
            j = (i + 1) % SHELL_U_SAMPLES
            faces.append((current[i], current[j], following[j], following[i]))
    last = ring_indices(SHELL_V_SAMPLES - 1)
    for i in range(SHELL_U_SAMPLES):
        faces.append((top, last[i], last[(i + 1) % SHELL_U_SAMPLES]))
    return np.array(vertices), faces


def shell_mesh_normals(vertices: np.ndarray, faces, c: float) -> np.ndarray:
    """The exact outward unit normal at the centre of every face.

    The ellipsoid ``{x^T P x = c}`` carries the normal field
    ``n(x) ~ (x1/a^2, x2/b^2, x3/h^2)``.  Evaluating that field at the face
    centres gives a smooth shading ramp, including at the two poles, where
    the flat caps have no useful geometric normal of their own.
    """
    a, b, height = semiaxes(c)
    normals = np.zeros((len(faces), 3))
    for index, face in enumerate(faces):
        centre = vertices[list(face)].mean(axis=0)
        normal = np.array([
            centre[0] / (a * a),
            centre[1] / (b * b),
            centre[2] / (height * height),
        ])
        normals[index] = normal / np.linalg.norm(normal)
    return normals


def shell_mesh_chord_deficit(c: float) -> float:
    """Largest relative level deficit ``(c - V) / c`` inside a mesh face.

    The faces are chords between exact vertices, so their interiors lie just
    inside the ellipsoid, exactly like the chords of the wireframe.  The
    deficit is second order in the sampling step and therefore invisible at
    delivery resolution; it is reported here so the claim is measured rather
    than asserted.
    """
    vertices, faces = shell_mesh(c)
    worst = 0.0
    for face in faces:
        corners = vertices[list(face)]
        centre = corners.mean(axis=0)
        worst = max(worst, (c - float(lyapunov(centre))) / c)
    return float(worst)


def convex_hull_2d(points: np.ndarray) -> np.ndarray:
    """The convex hull of planar points, counter-clockwise.

    A monotone chain: the points are sorted once and scanned twice, keeping
    the points that make a left turn.  It is used on the *projected* mesh to
    get the outline of the shell on screen, which is the outline of the
    bounded region as well, because the projection of a convex body is the
    convex hull of the projected outline.
    """
    ordered = points[np.lexsort((points[:, 1], points[:, 0]))]

    def cross(o, a, b) -> float:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list[int] = []
    for index in range(len(ordered)):
        while len(lower) >= 2 and cross(ordered[lower[-2]], ordered[lower[-1]], ordered[index]) <= 0:
            lower.pop()
        lower.append(index)
    upper: list[int] = []
    for index in reversed(range(len(ordered))):
        while len(upper) >= 2 and cross(ordered[upper[-2]], ordered[upper[-1]], ordered[index]) <= 0:
            upper.pop()
        upper.append(index)
    hull = lower[:-1] + upper[:-1]
    return ordered[hull]


# --------------------------------------------------------------------------- #
# Delivered camera.
# --------------------------------------------------------------------------- #

#: fixed oblique camera; nothing in the scene ever moves it.  The elevation is
#: deliberately lower than the Lorenz scene's 62 deg: at a steep view the orbit
#: projects almost onto one line, and the depth cue has to come from the oblique
#: azimuth rather than from looking straight down on the x1-x2 plane.
CAMERA_PHI = 40 * np.pi / 180.0
CAMERA_THETA = -32 * np.pi / 180.0
CAMERA_ZOOM = 1.0
#: The Cairo ``ThreeDCamera`` subtracts ``frame_center`` twice on its way to
#: pixel coordinates, so a nonzero centre does not mean what ``project_points``
#: reports.  The frame therefore stays centred on the origin and the drawn
#: composition is centred by shifting the axes themselves (``SCENE_SHIFT``),
#: which keeps the analytic projection used by the tests exact.
CAMERA_FRAME_CENTER = np.array([0.0, 0.0, 0.0])

# --------------------------------------------------------------------------- #
# Drawn box: the ranges are declared with the candidate seeds above, because
# the twelve broad-coverage orbits are placed on the faces of this box.
# --------------------------------------------------------------------------- #

#: Scene units per model unit; one isotropic scale on all three axes.  The
#: panel is five compact rows and no longer carries the wide derivative row,
#: so the figure is drawn larger than in the previous revision (1.42 against
#: 1.3832) and the freed corner carries the live read-out.
UNITS_PER_MODEL_UNIT = 1.42

#: The projected composition is not symmetric about the origin -- the x3 label
#: sits at the top, the x1 label at the bottom right -- so the whole box is
#: translated until its projected bounding box sits inside the 4:3 frame.
#: The horizontal and vertical placement is governed by the two frame-plane
#: blocks: the equation panel in the upper right and the read-out in the
#: lower right.  The *depth* component is zero, so the composition is a rigid
#: translation in the frame plane rather than a slide along the camera's
#: viewing axis -- a depth shift would change the perspective foreshortening
#: of the very geometry that has to keep clear of the corners.  The shift acts
#: on the axes, so every drawn object is still built through ``axes.c2p`` and
#: the model geometry and the state-space meaning are untouched.
SCENE_SHIFT = np.array([-0.02, -0.42, 0.0])

# --------------------------------------------------------------------------- #
# Equation panel (upper-right corner, drawn in the frame plane).
# --------------------------------------------------------------------------- #

#: The five displayed lines: the three component system equations, then the
#: Lyapunov function in *vector* form and the matrix that defines it.  The
#: derivative is a mathematical fact of the model -- it is computed and
#: tested -- but the delivered panel deliberately does not show it.  These
#: strings are the exact words of the delivered model,
#: ``A = diag(-0.10, -0.20, -0.30)`` and ``P = diag(4, 2, 1)``.
EQUATION_TEX = (
    r"\dot x_1=-0.10x_1",
    r"\dot x_2=-0.20x_2",
    r"\dot x_3=-0.30x_3",
    r"V(x)=x^{\mathsf T}Px",
    r"P=\mathrm{diag}(4,2,1)",
)
EQUATION_FONT_SIZE = 26
EQUATION_BUFF = 0.12
#: frame coordinates of the panel's right edge and of its top edge
EQUATION_RIGHT = 5.05
EQUATION_TOP = 3.72

# --------------------------------------------------------------------------- #
# Live read-out (lower-right corner, drawn in the frame plane).
# --------------------------------------------------------------------------- #

#: Typeset ``x(t)`` and ``V(x(t))`` at a subordinate size, right-aligned under
#: the panel.  Every character is a pre-built glyph in a fixed slot, so the
#: row keeps one width and no TeX is compiled per frame.
READOUT_FONT_SIZE = 22
READOUT_DIGIT_BUFF = 0.035
READOUT_CHAR_BUFF = 0.05
READOUT_ROW_BUFF = 0.10
#: coordinate decimals and V decimals; V starts at 10.0000 and ends at 0.0099
READOUT_PLACES = 3
READOUT_LEVEL_PLACES = 4
#: frame coordinates of the read-out's right edge and of its bottom edge
READOUT_RIGHT = 5.05
READOUT_BOTTOM = -3.60

# --------------------------------------------------------------------------- #
# Lighting.
# --------------------------------------------------------------------------- #

#: The key light, in *camera* coordinates: to the left of the viewer, above it
#: and a little in front of it.  Deriving it from the delivered camera --
#: instead of guessing world coordinates -- keeps the lit side of the surface
#: the side the viewer reads as upper-left.
LIGHT_CAMERA_OFFSET = np.array([-0.45, 0.55, 0.70])

# --------------------------------------------------------------------------- #
# Style (ANIMATION_STYLE_GUIDE.md sections 2 and 4.2).
# --------------------------------------------------------------------------- #

C_AXIS = film_utils.AXIS_INK
C_STATE = film_utils.MAGENTA
C_SHELL = "#D39A24"
#: muted blue-gray of the drawn vector field: present, never loud
C_FIELD = "#5F7183"
#: the warm shadow inside the bounded region {V <= c}
C_INTERIOR = "#8A7A63"
#: The ends of the shading ramp of the filled surface.  The house gold
#: ``C_SHELL`` sits between them.  The ramp is deliberately *wide*: the
#: previous revision spanned only 35 luminance levels on the gold faces and
#: the shell read as a flat disc, so the dark end is pushed deeper and the
#: lit end much paler, which spans more than 50 levels.
C_SHELL_LIGHT = "#F2D88F"
C_SHELL_DARK = "#85550F"
#: The two ends of the diffuse ramp, in RGB, and the strength of the
#: specular highlight that is derived from the surface normal, the light
#: and the view direction.
SHELL_DARK_RGB = np.array([0x85, 0x55, 0x0F]) / 255.0
SHELL_LIGHT_RGB = np.array([0xF2, 0xD8, 0x8F]) / 255.0
#: The strength of the soft, wide specular highlight, and the exponent that
#: makes it wide rather than a sharp dot.
SHELL_SPECULAR = 0.10
SHELL_SPECULAR_POWER = 6.0
#: The strength of the weak fill light from the side opposite the key
#: light, which keeps the shadowed side from going flat.
SHELL_FILL = 0.18

W_AXIS = 2.4
W_SHELL = 1.3
W_HISTORY = 2.4
OP_HISTORY = 0.55
W_RING = 1.8
#: base stroke of a streamline and the extra ink one band crest adds.  The
#: band ink is lifted for the delivery check (1.5-1.8 width, 0.30-0.34
#: opacity); the base stays muted so the gold, the magenta orbit and the
#: read-out keep their hierarchy.
W_FIELD_BASE = 1.4
W_FIELD_BAND = 1.6
#: base / crest opacity; a crest reads 0.45, a quiet stretch 0.13
OP_FIELD_BASE = 0.13
OP_FIELD_BAND = 0.32

#: The ink radius of one drawn field stroke, in frame-plane scene units:
#: half of the widest band stroke.  Manim's Cairo camera draws a stroke of
#: width ``w`` as a line of ``w * 0.01`` scene units, so the widest band
#: stroke covers 0.03 scene units and two strokes touch when their centres
#: are 0.03 scene units apart.  The overlap screen measures the *share of
#: length* that one curve hides from another.
CAIRO_LINE_WIDTH = 0.01
FIELD_INK_RADIUS = 0.5 * (W_FIELD_BASE + W_FIELD_BAND) * CAIRO_LINE_WIDTH
#: the same ink radius in delivered pixels, for the screen-space measures
FIELD_INK_RADIUS_PX = FIELD_INK_RADIUS * PIXELS_PER_SCENE_UNIT
#: The opacity of one gold facet.  The camera looks through the near half at
#: the far half, so the body composites to roughly the sum of the two in the
#: middle of the shell.  The *front* half is the brighter one and the *back*
#: half the fainter one: the contrast between them is what makes the shell
#: read as a solid body with a lit front rather than as one flat wash.
OP_SURFACE_FRONT = 0.32
OP_SURFACE_BACK = 0.08
#: The opacity of the shadow inside the outline of ``{V <= c}``.  It is a light
#: touch, not a second surface: the gold facets already separate the shell
#: from the white canvas, and this only warms the body a little further.
OP_INTERIOR = 0.06
#: The crisp projected silhouette of the shell.  It is the outline of the
#: projected ellipsoid -- the exact boundary of ``{V <= c}`` on screen -- and
#: it is what makes the shell read as a *bounded* body when it has shrunk to
#: a small ellipse in the late frames.
W_SILHOUETTE = 2.2
OP_SILHOUETTE = 0.85
#: The rear-facing wireframe strokes are culled: seen through a translucent
#: shell they read as streaks across the body rather than as a surface
#: structure.  Only the front-facing half of the wire is drawn.
OP_SHELL_WIRE = 0.16

#: Two soft magenta discs under the state marker, in the same world plane.
#: Their radii are multiples of the marker radius, so they shrink with it and
#: cannot swallow the equilibrium at the endpoint; their opacities are low
#: enough that the white gap around the endpoint marker stays white.
GLOW_RADIUS_SCALES = (1.7, 2.6)
GLOW_OPACITIES = (0.16, 0.08)

#: The state marker is large enough to read as "the moving point" for the whole
#: motion, but it must not swallow the equilibrium at the endpoint.  Three
#: different distances are involved and must not be conflated:
#:
#: * Euclidean endpoint-to-origin distance in the 3-D scene: 0.070786071;
#: * the same separation after camera projection, in screen-plane scene units:
#:   0.060236692;
#: * that projected separation in delivered pixels: 10.842604.
#:
#: Only the last two describe what the viewer sees, and only the third is a
#: pixel measurement.  A 0.075-radius marker would cover the equilibrium at that
#: scale, so the marker shrinks smoothly toward the end (``R_DOT_END``); the
#: equilibrium disc is smaller still and sits on a white halo, so the two marks
#: stay separately readable.
R_DOT = 0.075
R_DOT_END = 0.021
#: model time over which the marker eases from R_DOT to R_DOT_END; expressed on
#: the model clock, not the video clock, so the shrink is a property of the
#: motion itself and not of a particular playback length
DOT_SHRINK_START = 24.0
DOT_SHRINK_END = 29.0
#: nominal radii; the projected footprint is slightly larger because the discs
#: live in the world x1-x2 plane and are seen obliquely
R_EQUILIBRIUM = 0.012
#: white disc under the equilibrium dot in the same world plane, so the dark
#: point does not vanish into the three axis strokes that meet at the origin
R_EQUILIBRIUM_HALO = 0.020
R_INITIAL_RING = 0.16

FONT_AXIS = 36
LABEL_GAP = 0.40

# Painting order.  The Cairo three-dimensional camera sorts by distance to the
# camera, which would put the near half of the translucent shell over the
# magenta orbit; every mobject in this scene therefore switches Manim's
# automatic 3-D shading off (``shade_in_3d = False``) and the explicit
# z-index below decides the order instead.
Z_AXES = 1
Z_INTERIOR = 2
Z_SURFACE = 3
Z_FIELD = 4
Z_SHELL = 5
Z_HISTORY = 6
Z_GLOW = 6.5
Z_EQUILIBRIUM = 7
Z_INITIAL = 8
Z_STATE = 9
Z_LABEL = 10
Z_PANEL = 11
Z_READOUT = 12

#: The two per-facet paint layers of the shell.  The shell is a closed convex
#: body, so from an exterior eye every non-tangent view ray meets a
#: back-facing facet at its far boundary and a front-facing one at its near
#: boundary; painting must therefore compose far-to-near, which puts the back
#: half in the lower band and the front half in the upper one.  Both bands lie
#: inside the shell's own band and below the field, so the surrounding layers
#: keep their intended order.  The renderer sorts the whole family by
#: ``z_index`` -- a stable sort -- and with ``shade_in_3d`` switched off for
#: every mobject in the scene that sort is the paint order.
Z_SURFACE_BACK = float(Z_SURFACE)
Z_SURFACE_FRONT = Z_SURFACE + 0.5 * (Z_FIELD - Z_SURFACE)

#: samples of the analytic orbit kept for the travelled history
HISTORY_SAMPLES = 901

# --------------------------------------------------------------------------- #
# Timeline [s]: hold the complete opening composition, move linearly, hold the
# nonzero endpoint.  The motion is the only place the model clock advances.
# --------------------------------------------------------------------------- #

T_ESTABLISH = 3.0
T_RUN = 25.0
T_HOLD = 2.0
T_TOTAL = T_ESTABLISH + T_RUN + T_HOLD


def camera_depth_key() -> np.ndarray:
    """The unit direction along which the delivered camera measures depth.

    It is read off the camera's own projection and never from the notation.
    The camera rotates points with ``points @ rotation.T`` and keeps the third
    component as the camera-space depth.  For row vectors the k-th component
    of ``points @ rotation.T`` is ``sum_j points[j] * rotation[k, j]``, i.e.
    ``points @ rotation[k, :]``; for ``k = 2`` that is the third **row** of the
    rotation matrix, not its third column.  The returned direction is checked
    against the camera's reported depths before it is used.
    """
    camera = reference_camera()
    key = camera.get_rotation_matrix()[2, :]
    probe = np.array([[0.3, -0.4, 0.9], [1.2, 0.5, -0.7], [-0.6, 0.1, 0.4]])
    if not np.allclose(probe @ key, camera.project_points(probe)[:, 2], atol=1e-12):
        raise AssertionError("camera_depth_key disagrees with project_points")
    return key / np.linalg.norm(key)


# --------------------------------------------------------------------------- #
# Scene elements.
# --------------------------------------------------------------------------- #

def make_axes() -> ThreeDAxes:
    """The three state axes, with one isotropic model-unit scale.

    The box is translated by ``SCENE_SHIFT`` so the projected composition --
    not the origin -- sits in the middle of the 4:3 frame.  The shift is a
    rigid translation of the whole scene: every drawn object is built through
    ``axes.c2p``, so model geometry and the state-space meaning are unchanged.
    """
    axes = ThreeDAxes(
        x_range=[X_MIN, X_MAX, 1],
        y_range=[Y_MIN, Y_MAX, 1],
        z_range=[Z_MIN, Z_MAX, 1],
        x_length=(X_MAX - X_MIN) * UNITS_PER_MODEL_UNIT,
        y_length=(Y_MAX - Y_MIN) * UNITS_PER_MODEL_UNIT,
        z_length=(Z_MAX - Z_MIN) * UNITS_PER_MODEL_UNIT,
        axis_config={
            "color": C_AXIS,
            "stroke_width": W_AXIS,
            "include_tip": True,
            "tip_width": 0.16,
            "tip_height": 0.14,
            "include_ticks": False,
            "include_numbers": False,
        },
    )
    axes.shift(SCENE_SHIFT)
    return axes


def make_axis_labels(axes: ThreeDAxes):
    """The axis labels: x1, x2, x3 past the arrow tips of the state axes.

    A label is a camera-facing piece of type, so its *drawn* extent is
    larger than the point it is placed at: the glyphs reach above the
    centre by half their height.  A label whose glyphs would leave the
    frame is therefore pulled back along its own axis until they fit, so
    that the composition never loses a label to the edge of the picture.
    """
    labels = []
    camera = reference_camera()
    limit = FRAME_HEIGHT / 2.0 - LABEL_FRAME_MARGIN
    for axis, tex in ((axes.x_axis, r"x_1"), (axes.y_axis, r"x_2"),
                      (axes.z_axis, r"x_3")):
        direction = np.asarray(axis.get_vector(), dtype=float)
        direction = direction / float(np.linalg.norm(direction))
        label = MathTex(tex, color=C_AXIS, font_size=FONT_AXIS)
        gap = LABEL_GAP
        for _ in range(40):
            label.move_to(axis.get_end() + gap * direction)
            points = np.vstack([sub.points for sub in label.get_family()
                                if len(sub.points)])
            projected = camera.project_points(points)[:, :2]
            if float(np.abs(projected[:, 1]).max()) <= limit:
                break
            # the label is too high: bring it back towards the axis tip
            gap -= 0.02
        labels.append(label)
    return labels


def light_direction() -> np.ndarray:
    """The unit vector, in world coordinates, pointing toward the key light.

    The light is placed relative to the *camera* and not to the world axes: it
    sits above and to the left of the viewer, so the lit side of the surface
    is the side the viewer reads as upper-left.
    """
    offset = LIGHT_CAMERA_OFFSET / np.linalg.norm(LIGHT_CAMERA_OFFSET)
    rotation = reference_camera().get_rotation_matrix()
    world = rotation.T @ offset
    return world / np.linalg.norm(world)


def shell_colour(lambert: float, specular: float = 0.0) -> str:
    """The gold tone of a face, from its diffuse and specular terms.

    ``lambert`` runs from -1 (turned away from the light) to +1 (facing
    it).  The diffuse ramp runs from the deep amber to the pale gold and
    passes through the house gold ``C_SHELL`` around the middle; it is
    *wide*, so the lit and the shadowed side of the shell are clearly
    different materials rather than one flat disc.

    ``specular`` is the Blinn-Phong term of the same face: it is computed
    from the surface normal, the light direction and the view direction,
    so the highlight follows the real curvature of the ellipsoid.  It is
    added to the diffuse tone, never painted on top of it in screen space.
    """
    weight = 0.5 * (float(lambert) + 1.0)
    weight = weight ** 1.6
    rgb = SHELL_DARK_RGB + (SHELL_LIGHT_RGB - SHELL_DARK_RGB) * weight
    rgb = np.clip(rgb + float(specular), 0.0, 1.0)
    return "#%02X%02X%02X" % tuple(int(round(255.0 * channel)) for channel in rgb)


FONT_AXIS = 36
LABEL_GAP = 0.40

#: The margin, in scene units, kept between a drawn label and the edge of
#: the frame.  A label that would leave the frame is pulled back towards
#: its axis tip instead.
LABEL_FRAME_MARGIN = 0.10


def make_level_shell(axes: ThreeDAxes, clock: ValueTracker) -> VGroup:
    """The active level surface ``S_{c(t)}``: a filled, shaded gold surface.

    Four parts share one homothety about the origin:

    * a translucent gold mesh whose vertices satisfy ``V = c(t)`` exactly and
      whose faces are shaded by the key light.  The *front* half and the
      *back* half carry different opacities: the camera looks through the
      near half at the far half, so a single opacity would composite to one
      flat wash, while the split reads as a lit front and a shadowed back;
    * the outline of the bounded region ``{V <= c(t)}``, which on screen is
      the outline of the projected ellipsoid, filled with a very light warm
      shadow so that the inside of the shell reads differently from the white
      exterior;
    * the sparse latitude/meridian wireframe, now faint, on top of the fill.
      Only its *front-facing* half is drawn: seen through a translucent
      shell the rear half reads as streaks across the body rather than as a
      surface structure;
    * a crisp silhouette along the same projected outline, which is what
      keeps the shell readable as a bounded body once it has shrunk to a
      small ellipse in the late frames.

    All of them are built once at ``c = 1`` and are then only rescaled by
    ``sqrt(c(t))``, which is exactly the homothety that maps ``S_1`` onto
    ``S_{c(t)}``.  No geometry is re-tessellated per frame.
    """
    centre = axes.c2p(0.0, 0.0, 0.0)
    vertices, faces = shell_mesh(1.0)
    light = light_direction()
    camera = reference_camera()
    # the affine map from model space to the drawn scene
    basis = np.column_stack([
        axes.c2p(1.0, 0.0, 0.0) - centre,
        axes.c2p(0.0, 1.0, 0.0) - centre,
        axes.c2p(0.0, 0.0, 1.0) - centre,
    ])
    # The eye sits where the camera projects from: the frame centre carried
    # ``focal_distance`` along the camera's viewing axis.  That axis is the
    # third row of the rotation matrix -- the same world direction along which
    # the camera measures depth -- so the eye is the frame centre plus this
    # unit direction times the focal distance.
    eye = CAMERA_FRAME_CENTER + camera.get_focal_distance() * camera_depth_key()

    # Lighting uses the analytic outward normal of the *ellipsoid*, which is
    # smooth and well defined at the poles, where the flat caps have no useful
    # geometric normal of their own.
    analytic_normals = shell_mesh_normals(vertices, faces, 1.0)
    lambert = np.array([float(np.dot(normal, light)) for normal in analytic_normals])

    # The specular highlight is a Blinn-Phong term of the *same* normal:
    # the half-vector between the light and the view direction, raised to a
    # small power so the highlight is broad and soft.  It is derived from
    # the surface normal, the light and the eye, so it follows the real
    # curvature of the ellipsoid and is not a screen-space decoration.
    to_eye = eye - centre
    to_eye = to_eye / np.linalg.norm(to_eye)
    half_vector = light + to_eye
    half_vector = half_vector / np.linalg.norm(half_vector)
    specular = np.array([
        float(np.dot(normal, half_vector)) for normal in analytic_normals])
    specular = np.clip(specular, 0.0, 1.0) ** SHELL_SPECULAR_POWER
    specular = SHELL_SPECULAR * specular

    # A weak fill from the side opposite the key light keeps the shadowed
    # side of the shell from collapsing into one flat tone.
    fill = SHELL_FILL * np.clip(
        np.array([float(np.dot(normal, -light)) for normal in analytic_normals]),
        0.0, 1.0)
    fill_colours = [
        shell_colour(value, float(specular[index]))
        for index, value in enumerate(lambert + fill)]

    # The paint layers use the outward normal of each flat facet.  A quad is
    # planar (its two latitude edges are parallel, so the four corners are
    # coplanar), and its winding is outward, so the cross product of its first
    # two edges is the outward normal.  Cairo fills the projected path of the
    # quad as two triangles along that diagonal; both give the same plane, so
    # the facet needs one normal and not an average of two.
    drawn_unit = vertices @ basis.T + centre
    facet_normals = np.zeros((len(faces), 3))
    facet_support = np.zeros(len(faces))
    for index, face in enumerate(faces):
        corners = drawn_unit[list(face)]
        normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        normal = normal / np.linalg.norm(normal)
        facet_normals[index] = normal
        # distance from the shell centre to the facet plane, measured along the
        # outward normal: positive for every outward-wound facet of this mesh
        facet_support[index] = float(normal @ (corners.mean(axis=0) - centre))

    # The shell is a closed convex body, so from an exterior eye every
    # non-tangent view ray meets it in exactly one interval: the *nearer*
    # boundary lies on a front-facing facet and the *farther* boundary on a
    # back-facing one.  Painting must compose far-to-near, so the back half is
    # painted first and the front half second.  Two facets of the same half
    # never overlap along a ray, so no order is needed inside either half.
    #
    # Under a *perspective* camera the facing of a facet is not scale free:
    # the eye is at a finite distance, so a facet that faces the eye at the
    # opening level can turn away as the shell contracts.  Because a homothety
    # leaves facet normals and their ratios unchanged, the facing test reduces
    # to one scalar per facet.  With ``n`` the outward unit normal, ``h`` the
    # support above and ``E`` the eye, the facet plane is
    # ``n . (p - C) = scale * h``; it faces away from the eye exactly when
    # ``n . (E - C) - scale * h <= 0``.  The classification is therefore
    # recomputed at every level from two precomputed scalars per facet.
    eye_offset = eye - centre
    facing_at_unit = facet_normals @ eye_offset

    def painter_layers(scale: float) -> tuple:
        """The two per-facet paint layers at one level ``c = scale^2``.

        Returns ``(back, front)``, the facet indices facing away from and
        toward the eye.  Both layers are assigned through each facet's own
        ``z_index`` rather than by re-sequencing the group: the renderer sorts
        the family by ``z_index`` and, with ``shade_in_3d`` switched off for
        the whole scene, that sort is the paint order.  Re-sequencing the
        group's submobjects instead would desynchronise the geometry update,
        which walks the facets in their canonical order.
        """
        facing = facing_at_unit - scale * facet_support
        return np.nonzero(facing <= 0.0)[0], np.nonzero(facing > 0.0)[0]

    # The facets are built once, in canonical mesh order, and each one keeps
    # its own geometry offset and its own colour for the whole animation.  The
    # update below walks this canonical list, so a facet's tone always belongs
    # to the facet that carries it.
    #
    # The *front* half and the *back* half of the shell carry different
    # opacities.  The camera looks through the near half at the far half, so
    # a single opacity would composite to one flat wash; splitting the two
    # is what makes the body read as a lit front and a shadowed back.
    surface = VGroup()
    offsets = []
    for index, face in enumerate(faces):
        corners = np.array([axes.c2p(*vertices[i]) for i in face])
        mobject = VMobject().set_points_as_corners(np.vstack([corners, corners[0]]))
        mobject.set_fill(color=fill_colours[index], opacity=OP_SURFACE_FRONT)
        mobject.set_stroke(width=0)
        surface.add(mobject)
        offsets.append(mobject.points - centre)

    # The shadow of the bounded region.  The projection of a convex body is
    # the convex hull of its projected outline, so the outline of the
    # projected mesh is exactly the outline of ``{V <= c}`` on screen.  It is
    # filled as a single screen-space polygon: the mesh's own faces cannot be
    # concatenated into one path, because the front and the back half of a
    # closed mesh have opposite winding on screen and would cancel instead
    # of filling.
    shadow = VMobject()
    shadow.set_fill(color=C_INTERIOR, opacity=OP_INTERIOR)
    shadow.set_stroke(width=0)

    # The crisp projected silhouette: the exact outline of ``{V <= c}`` on
    # screen.  It is what makes the shell read as a *bounded* body when it
    # has shrunk to a small ellipse in the late frames, where the facets
    # alone are only a few pixels across.
    silhouette = VMobject()
    silhouette.set_stroke(color=C_SHELL_DARK, width=W_SILHOUETTE,
                          opacity=OP_SILHOUETTE)
    silhouette.set_fill(opacity=0.0)

    # The wireframe.  Only the *visible* part of it is drawn: seen through a
    # translucent shell the hidden half reads as streaks across the body
    # rather than as a surface structure.  The visibility is the perspective
    # one -- the local surface normal must face the finite eye -- and it is
    # evaluated on the model-space points of the curve.
    model_curves = shell_curves(1.0)
    unit_curves = [np.array([axes.c2p(*point) for point in curve]) - centre
                   for curve in model_curves]
    curves = [VMobject().set_stroke(color=C_SHELL, width=W_SHELL,
                                    opacity=OP_SHELL_WIRE)
              for _ in unit_curves]
    wire = VGroup(*curves)

    shell = VGroup(shadow, surface, wire, silhouette)
    shell.set_z_index(Z_SHELL)
    shadow.set_z_index(Z_INTERIOR)
    surface.set_z_index(Z_SURFACE)
    wire.set_z_index(Z_SHELL)
    silhouette.set_z_index(Z_SHELL)

    def update_to(t_value: float) -> None:
        scale = float(np.sqrt(max(level_at(float(t_value)), 0.0)))
        # The facets are updated in canonical mesh order, each from its own
        # precomputed offset, so a facet's colour, geometry and paint layer
        # always describe the same piece of surface.
        if len(surface.submobjects) != len(offsets):
            raise AssertionError("the shell's facets were re-tessellated")
        for face, offset in zip(surface.submobjects, offsets):
            face.points = centre + scale * offset
        # The paint layers are recomputed at this scale and assigned to the
        # facets' own z-index.  The renderer sorts the whole family by
        # ``z_index`` -- a stable sort, so the canonical order survives inside
        # each layer -- and, with ``shade_in_3d`` off for every mobject in the
        # scene, that sort is the paint order.  Re-sequencing the group's
        # submobjects instead would leave the geometry update above walking a
        # different order than the one it zips against.
        back, front = painter_layers(scale)
        for index in back:
            surface.submobjects[index].set_z_index(Z_SURFACE_BACK)
            surface.submobjects[index].set_fill(opacity=OP_SURFACE_BACK)
        for index in front:
            surface.submobjects[index].set_z_index(Z_SURFACE_FRONT)
            surface.submobjects[index].set_fill(opacity=OP_SURFACE_FRONT)
        # the screen-space outline of the bounded region {V <= c}
        scene = (vertices * scale) @ basis.T + centre
        outline = convex_hull_2d(camera.project_points(scene)[:, :2])
        outline = np.column_stack([outline, np.zeros(len(outline))])
        shadow.set_points_as_corners(np.vstack([outline, outline[0]]))
        # the crisp silhouette follows the same outline
        silhouette.set_points_as_corners(np.vstack([outline, outline[0]]))
        # The wireframe is culled to its *visible* part: the hidden half,
        # seen through the translucent shell, reads as streaks across the
        # body.  The visibility is the perspective one -- the local surface
        # normal must face the finite eye -- and it is recomputed at this
        # level, because the shell has contracted and the eye is at a finite
        # distance.
        # Every visible run is kept, and a run that the closed curve's
        # parameter seam splits is kept as well: the seam is a sampling
        # artefact, not a hidden part of the surface, so the run is joined
        # across it.  A genuinely hidden gap is never bridged.
        #
        # The curves are closed: the first sample is repeated at the end, so
        # the seam falls between the last and the first sample.  A run that
        # reaches the end of the array and a run that starts at the
        # beginning are therefore two halves of one visible run, and they
        # are joined *without* repeating the shared sample.
        for curve, unit, model in zip(curves, unit_curves, model_curves):
            scaled = centre + scale * unit
            front = shell_front_visible(model * scale, basis, eye, centre)
            pieces = assemble_visible_runs(scaled, front)
            if not pieces:
                # the whole curve is hidden: it is culled
                curve.set_points_as_corners(scaled[:1])
                continue
            if len(pieces) == 1:
                # one visible piece: the curve is that piece
                curve.set_points_as_corners(pieces[0])
                continue
            # several visible pieces: each one is its own subpath, so a
            # hidden gap is never bridged by a connector
            curve.clear_points()
            for piece in pieces:
                curve.add_subpath(corners_to_cubic(piece))

    def update(mobject: VGroup) -> VGroup:
        update_to(clock.get_value())
        return mobject

    shell.update_to = update_to
    shell.add_updater(update)
    update_to(clock.get_value())
    shell.curves = curves
    shell.faces = surface
    shell.shadow = shadow
    shell.silhouette = silhouette
    return shell


def axes_to_scene(axes: ThreeDAxes, points) -> np.ndarray:
    """The exact affine image of model states on this axes mobject.

    ``ThreeDAxes.c2p`` is an affine map; sampling its origin and the three
    unit directions once and applying the resulting matrix is exact
    (verified against direct ``c2p`` calls) and maps dense tables without
    per-point Python calls.
    """
    points = np.atleast_2d(np.asarray(points, dtype=float))
    origin = np.asarray(axes.c2p(0.0, 0.0, 0.0), dtype=float)
    basis = np.vstack([
        np.asarray(axes.c2p(1.0, 0.0, 0.0), dtype=float) - origin,
        np.asarray(axes.c2p(0.0, 1.0, 0.0), dtype=float) - origin,
        np.asarray(axes.c2p(0.0, 0.0, 1.0), dtype=float) - origin,
    ])
    return origin + points @ basis.T


def segment_arrays(curve: dict) -> dict:
    """Per-piece bucket data: flow-time midpoint, phase bin, envelope level.

    The envelope level of a piece is rounded from the envelope at the
    piece's own **midpoint** -- the value the drawn style represents.  The
    geometry is cut wherever the *final* envelope crosses a quantisation
    threshold, so the envelope of the piece stays inside one level
    everywhere on the piece, and the drawn level is within half a step of
    the exact envelope at the midpoint.

    The rounding is *half up*, so a level is the nearest level of the
    quantisation and the half-step bound is the honest one.
    """
    mid = 0.5 * (curve["u"][:-1] + curve["u"][1:])
    envelope_mid = curve["envelope_at"](mid)
    bin_index = np.mod(
        np.floor((mid % FIELD_BAND_PERIOD) / FIELD_BAND_PERIOD * FIELD_PHASE_BINS),
        FIELD_PHASE_BINS).astype(int)
    envelope_level = np.clip(
        np.floor(envelope_mid / FIELD_ENV_STEP + 0.5), 0.0, float(FIELD_ENV_LEVELS)
    ).astype(int)
    # a piece whose drawn chord fails the clearance of a foreground mark
    # carries no ink at all: its level is zero, so it is never emitted
    suppressed = np.asarray(curve.get("suppressed", ()), dtype=bool)
    if suppressed.shape == envelope_level.shape:
        envelope_level = np.where(suppressed, 0, envelope_level)
    return {
        "mid": mid,
        "bin": bin_index,
        "level": envelope_level,
        "envelope_mid": envelope_mid,
    }


def _as_segments(geometry) -> np.ndarray:
    """The line pieces of ``geometry`` as an ``(M, 2, 2)`` endpoint array.

    A continuous polyline of ``n`` points carries ``n - 1`` pieces; an
    array that already holds one piece per entry (shape ``(M, 2, 2)``) is
    returned unchanged.  Every piece keeps its own two endpoints, so a
    disjoint pair of pieces is never read as one chain.
    """
    array = np.asarray(geometry, dtype=float)
    if array.ndim == 3:
        if array.shape[1:] != (2, 2):
            raise ValueError("a piece array must have the shape (M, 2, 2)")
        return array
    array = np.atleast_2d(array)
    if len(array) < 2:
        return np.zeros((0, 2, 2))
    return np.stack([array[:-1], array[1:]], axis=1)


def covered_fraction(geometry, other, radius: float) -> float:
    """The fraction of ``geometry``'s length that lies within ``radius``.

    ``geometry`` is either one continuous polyline or a set of disjoint
    line pieces (shape ``(M, 2, 2)``).  Both are measured as the chords
    they really are: every piece is resampled at a fixed step and every
    sample is measured against the other geometry as a point-to-segment
    distance.  The result is the share of ink-length that the other curve
    would hide.  Disjoint pieces are never measured across the gap between
    them, and the length of the measure is the sum of the real piece
    lengths -- not the length of a chain stitched through them.
    """
    pieces = _as_segments(geometry)
    others = _as_segments(other)
    if len(pieces) == 0 or len(others) == 0:
        return 0.0
    starts = pieces[:, 0, :]
    ends = pieces[:, 1, :]
    lengths = np.linalg.norm(ends - starts, axis=1)
    total = float(lengths.sum())
    if total <= 0.0:
        return 0.0
    # one sample grid per piece, so a piece is measured on its own length
    counts = np.maximum(2, np.ceil(lengths / (0.25 * radius)).astype(int))
    offsets = np.concatenate(([0], np.cumsum(counts)[:-1]))
    piece_index = np.repeat(np.arange(len(pieces)), counts)
    span = counts[piece_index] - 1
    fractions = (np.arange(int(counts.sum())) - offsets[piece_index]) / span
    samples = starts[piece_index] + fractions[:, None] * (
        ends[piece_index] - starts[piece_index])
    step_length = lengths[piece_index] / span
    other_starts = others[:, 0, :]
    other_edges = others[:, 1, :] - others[:, 0, :]
    squared = np.einsum("ij,ij->i", other_edges, other_edges)[None, :]
    distance = np.empty(len(samples))
    chunk = 512
    for begin in range(0, len(samples), chunk):
        block = samples[begin:begin + chunk]
        share = np.clip(
            ((block[:, None, :] - other_starts[None, :, :])
             * other_edges[None, :, :]).sum(axis=2)
            / np.maximum(squared, 1e-18), 0.0, 1.0)
        closest = other_starts[None, :, :] + share[:, :, None] * other_edges[None, :, :]
        distance[begin:begin + chunk] = np.sqrt(
            ((block[:, None, :] - closest) ** 2).sum(axis=2)).min(axis=1)
    inside = distance <= radius
    same_piece = piece_index[:-1] == piece_index[1:]
    covered = np.where(same_piece & inside[:-1] & inside[1:], step_length[:-1], 0.0)
    return float(covered.sum() / total)


#: The frame-plane blocks the field must keep clear of: the equation panel
#: in the upper right and the live read-out in the lower right.  Their
#: sizes are the measured ones of the delivered typography.
PANEL_WIDTH = 1.8856
PANEL_HEIGHT = 1.7252
READOUT_WIDTH = 2.8276
READOUT_HEIGHT = 0.5566


def frame_blocks() -> list:
    """The frame-plane rectangles the field must keep clear of.

    The equation panel and the live read-out live in the *frame* plane, in
    the two right-hand corners, so the field has to keep clear of them in
    the delivered projection.  The rectangles are the measured ones of the
    delivered typography, grown by the declared gutter.

    The returned rectangles are in *pixels*, so they can be compared with
    the projected position of a field point directly.
    """
    gutter = FIELD_PANEL_GUTTER_PX / PIXELS_PER_SCENE_UNIT
    blocks = [
        (EQUATION_RIGHT - PANEL_WIDTH - gutter, EQUATION_RIGHT,
         EQUATION_TOP - PANEL_HEIGHT - gutter, EQUATION_TOP),
        (READOUT_RIGHT - READOUT_WIDTH - gutter, READOUT_RIGHT,
         READOUT_BOTTOM, READOUT_BOTTOM + READOUT_HEIGHT + gutter),
    ]
    pixels = []
    for left, right, bottom, top in blocks:
        x0 = (left + FRAME_WIDTH / 2.0) * PIXELS_PER_SCENE_UNIT
        x1 = (right + FRAME_WIDTH / 2.0) * PIXELS_PER_SCENE_UNIT
        y0 = (FRAME_HEIGHT / 2.0 - top) * PIXELS_PER_SCENE_UNIT
        y1 = (FRAME_HEIGHT / 2.0 - bottom) * PIXELS_PER_SCENE_UNIT
        pixels.append((x0, x1, y0, y1))
    return pixels


def density_envelopes(windows: list, axes: ThreeDAxes) -> list:
    """A stationary *envelope* per window that thins the overpainted parts.

    The field is rasterised into a fixed screen grid of a few pixels, and
    every cell records how many *distinct* windows pass through it.  The
    count is then spread over a small neighbourhood, so the measure is the
    local crowding of the field rather than the number of windows that
    happen to touch one cell.

    Each window gets back a function of the flow time that returns the
    thinning factor of that window at that flow time:

    * one where the field is alone,
    * less where the field piles up -- a smooth thinning, so the crowded
      part of the field is *faded*, not deleted, and
    * zero inside the clearance of the foreground markers, so the state
      marker and the equilibrium marker stay separately readable at the
      end of the run.

    The measure is made once, in the delivered projection, and the result
    is stationary for the whole run: the suppression is a property of the
    fixed geometry, not of the clock.
    """
    if not windows:
        return []
    cell = FIELD_DENSITY_CELL_PX
    columns = int(PIXEL_WIDTH / cell) + 2
    rows = int(PIXEL_HEIGHT / cell) + 2
    owners = np.full((rows, columns), -1, dtype=np.int32)
    counts = np.zeros((rows, columns), dtype=np.int32)

    def cell_of(point):
        column = np.clip((point[:, 0] / cell).astype(int), 0, columns - 1)
        row = np.clip((point[:, 1] / cell).astype(int), 0, rows - 1)
        return row, column

    # The projected samples of every window, in delivered pixels.  The
    # *dense* table is used, not the cut anchors: the envelope must not
    # depend on how the window happens to be cut, or the re-cut against the
    # final envelope would change the envelope it was cut against.
    samples: list[np.ndarray] = []
    flows: list[np.ndarray] = []
    for window in windows:
        projected = project_scene_to_pixels(window["dense_scene"])
        flows.append(window["dense"])
        samples.append(projected)

    # rasterise: one vote per (window, cell)
    for index, points in enumerate(samples):
        steps = np.maximum(2, np.ceil(
            np.linalg.norm(np.diff(points, axis=0), axis=1) / cell).astype(int) + 1)
        offsets = np.concatenate(([0], np.cumsum(steps)[:-1]))
        piece_index = np.repeat(np.arange(len(points) - 1), steps)
        span = steps[piece_index] - 1
        fractions = (np.arange(int(steps.sum())) - offsets[piece_index]) / span
        delta = points[piece_index + 1, :] - points[piece_index, :]
        grid = points[piece_index, :] + fractions[:, None] * delta
        rows_of, columns_of = cell_of(grid)
        flat = rows_of * columns + columns_of
        for position in np.unique(flat):
            row, column = divmod(int(position), columns)
            if owners[row, column] != index:
                owners[row, column] = index
                counts[row, column] += 1

    # the local crowding: the count of the neighbourhood
    spread = int(np.ceil(FIELD_DENSITY_RADIUS_PX / cell))
    crowding = np.zeros(counts.shape, dtype=float)
    for shift_row in range(-spread, spread + 1):
        for shift_column in range(-spread, spread + 1):
            crowding += np.roll(np.roll(counts, shift_row, axis=0),
                                shift_column, axis=1)
    crowding /= float((2 * spread + 1) ** 2)

    # The foreground marks: the state marker at the end of the run and the
    # equilibrium marker.  The clearance is measured to the *projected
    # footprint* of each mark -- the rim of the disc the scene draws -- and
    # it also includes the radius of the field stroke, so the *ink* of the
    # field keeps the declared gap and not merely its centre line.
    #
    # The same reserved circle is used everywhere: by the envelope ramp,
    # by the crossings at which the geometry is cut, and by the audit of
    # the emitted chords.  It is a *global* bound -- it does not depend on
    # any one window -- so it is computed once and shared.
    marker_clearances = [
        (centre, radius + FIELD_INK_RADIUS_PX + FIELD_MARKER_CLEARANCE_PX)
        for centre, radius in marker_footprints(axes)
    ]

    envelopes = []
    for index, points in enumerate(samples):
        flow = flows[index]

        # The thinning factor is evaluated once, on the dense table of the
        # window, and is then read by interpolation.  Both terms are
        # *continuous* in the projected position, so the factor does not
        # jump anywhere along a window: the crowding is a bilinear sample
        # of the screen grid, and the clearance of the foreground marks is
        # a smoothstep that reaches zero only inside the declared radius.
        local = bilinear(crowding, points, cell)
        # the crowded part of the field is thinned, never deleted
        factor = np.clip(
            (FIELD_DENSITY_MAX - local) / max(FIELD_DENSITY_MAX, 1e-9),
            0.0, 1.0)
        factor = FIELD_DENSITY_FLOOR + (1.0 - FIELD_DENSITY_FLOOR) * factor
        # The clearance of the foreground marks, as a smooth bump: no
        # ink inside the declared radius, full strength a few pixels
        # further out.  The ramp is what keeps the combined envelope
        # continuous, so the envelope can be quantised honestly.
        #
        # The *crossings* of the clearance are recorded as well: a drawn
        # piece that straddles the clearance circle would have its chord
        # reach closer to the mark than either of its ends, so the
        # geometry is cut there and every piece lies wholly on one side.
        cuts = []
        for centre, radius in marker_clearances:
            distance = np.linalg.norm(points - centre[None, :], axis=1)
            sides = distance >= radius
            boundaries = np.nonzero(sides[:-1] != sides[1:])[0]
            for boundary in boundaries:
                low = float(flow[boundary])
                high = float(flow[boundary + 1])
                for _ in range(60):
                    middle = 0.5 * (low + high)
                    value = float(np.interp(middle, flow, distance))
                    matches_low = bool(value >= radius) == bool(sides[boundary])
                    if matches_low:
                        low = middle
                    else:
                        high = middle
                cuts.append(0.5 * (low + high))
            clearance = smoothstep((distance - radius) / FIELD_MARKER_FADE_PX)
            factor = np.minimum(factor, clearance)
        window = windows[index]
        window["clearance_cuts"] = np.asarray(cuts, dtype=float)

        def envelope(flow_value, flow=flow, factor=factor):
            """The thinning factor of this window at a flow time."""
            return np.interp(np.asarray(flow_value, dtype=float), flow, factor)

        envelopes.append(envelope)
    return envelopes


def marker_footprints(axes: ThreeDAxes) -> list:
    """The projected footprints of the two foreground marks.

    A mark is a ``Circle`` of a given radius, moved to the projected state
    and then seen by the oblique camera, so its drawn footprint is the
    projection of the circle's own points -- *not* of a disc in the model
    plane.  The footprint is therefore built from exactly the points the
    scene draws: a ``Circle`` of the same radius, at the same centre, in
    the same scene orientation, projected through the delivered camera.

    The clearance of the field is measured to this footprint rather than to
    the centre of the mark, because measuring to the centre would let the
    ink run under the rim of the disc.

    The two marks are the state marker at the end of the run (with the
    radius it has there) and the equilibrium disc (with its white halo).
    The returned list holds one ``(centre, radius_px)`` pair per mark; the
    radius is the largest distance from the centre to the projected rim, so
    the footprint is *contained* in the reported circle.
    """
    marks = [
        (state_at(T_END), state_radius_at(T_END)),
        (np.zeros(3), R_EQUILIBRIUM_HALO),
    ]
    footprints = []
    for model, radius in marks:
        centre = np.asarray(axes.c2p(*model), dtype=float)
        # the very points the scene draws: a flat circle of this radius,
        # centred here, in the scene's own plane
        circle = Circle(radius=radius, stroke_width=0.0)
        circle.move_to(centre)
        rim = np.vstack([sub.points for sub in circle.get_family()
                         if len(sub.points)])
        pixels = project_scene_to_pixels(rim)
        middle = project_scene_to_pixels(centre[None, :])[0]
        footprints.append((middle, float(np.linalg.norm(
            pixels - middle[None, :], axis=1).max())))
    return footprints


def bilinear(grid: np.ndarray, position, cell: float) -> np.ndarray:
    """The bilinear sample of a screen grid at a set of pixel positions.

    The grid is indexed by ``floor(pixel / cell)``, so the sample is taken
    between the four cells around each position.  That keeps the sampled
    value *continuous* in the pixel coordinate -- which a nearest-cell
    lookup is not -- so a quantity derived from it does not jump at a cell
    boundary.
    """
    position = np.atleast_2d(np.asarray(position, dtype=float))
    rows, columns = grid.shape
    u = position[:, 0] / cell
    v = position[:, 1] / cell
    column_0 = np.clip(np.floor(u).astype(int), 0, columns - 2)
    row_0 = np.clip(np.floor(v).astype(int), 0, rows - 2)
    column_1 = column_0 + 1
    row_1 = row_0 + 1
    fraction_u = np.clip(u - column_0, 0.0, 1.0)
    fraction_v = np.clip(v - row_0, 0.0, 1.0)
    return ((1.0 - fraction_u) * (1.0 - fraction_v) * grid[row_0, column_0]
            + fraction_u * (1.0 - fraction_v) * grid[row_0, column_1]
            + (1.0 - fraction_u) * fraction_v * grid[row_1, column_0]
            + fraction_u * fraction_v * grid[row_1, column_1])


def segment_clearance(pixels: np.ndarray, footprints: list) -> np.ndarray:
    """The clearance of every drawn segment to the foreground marks.

    A drawn piece is the *chord* of the exact orbit between two cut
    points, so it can reach closer to a mark than the exact curve does.
    The measure is therefore made on the drawn segment itself: for every
    segment, the distance from the mark's projected footprint to that
    segment, minus the radius of the field stroke.  A value at or below
    zero means the ink of that segment would touch the mark.

    The distance is the true point-to-segment distance, so a segment that
    only grazes the mark in its middle is caught, not just one that
    reaches it at an end.

    The returned array holds one clearance per segment, in the same order
    as the segments of the polyline.
    """
    points = np.asarray(pixels, dtype=float)
    if len(points) < 2:
        return np.zeros(0, dtype=float)
    first = points[:-1]
    last = points[1:]
    edge = last - first
    length = np.einsum("ij,ij->i", edge, edge)
    worst = None
    for centre, radius in footprints:
        # the distance from the mark's centre to the segment
        fraction = np.clip(
            ((centre[None, :] - first) * edge).sum(axis=1)
            / np.maximum(length, 1e-18), 0.0, 1.0)
        closest = first + fraction[:, None] * edge
        distance = np.sqrt(((centre[None, :] - closest) ** 2).sum(axis=1))
        # the clearance of the *ink*: the distance to the footprint minus
        # the radius of the field stroke
        clearance = distance - radius - FIELD_INK_RADIUS_PX
        worst = clearance if worst is None else np.minimum(worst, clearance)
    return worst


def trajectory_envelope(windows: list, axes: ThreeDAxes) -> list:
    """A stationary *envelope* per window that protects the selected orbit.

    A window piece that runs *along* the selected trajectory hides it, so
    such a piece loses its ink; a piece that merely crosses the trajectory
    is left alone, because distinct three-dimensional orbits may cross on
    screen.

    The protection is a *continuous* function of the distance from the
    trajectory, not a binary test: the ink falls off smoothly across
    ``FIELD_ORBIT_CLEARANCE_PX`` and is back to full strength
    ``FIELD_ORBIT_FADE_PX`` further out.  A binary test would put the two
    ends of one piece in different envelope levels and break the
    quantisation bound of the drawn envelope.
    """
    if not windows:
        return []
    orbit = project_scene_to_pixels(axes_to_scene(
        axes, state_at(np.linspace(T_START, T_END, 601))))
    orbit_starts = orbit[:-1]
    orbit_edges = orbit[1:] - orbit[:-1]
    orbit_squared = np.einsum("ij,ij->i", orbit_edges, orbit_edges)[None, :]

    envelopes = []
    for window in windows:
        # the *dense* table, not the cut anchors: the protection must not
        # depend on how the window happens to be cut
        projected = project_scene_to_pixels(window["dense_scene"])
        flow = window["dense"]

        # The protection is evaluated once, on the dense table of the
        # window, and is then read by interpolation.
        share = np.clip(
            ((projected[:, None, :] - orbit_starts[None, :, :])
             * orbit_edges[None, :, :]).sum(axis=2)
            / np.maximum(orbit_squared, 1e-18), 0.0, 1.0)
        closest = (orbit_starts[None, :, :]
                   + share[:, :, None] * orbit_edges[None, :, :])
        distance = np.sqrt(
            ((projected[:, None, :] - closest) ** 2).sum(axis=2)).min(axis=1)
        # the smooth protection of the selected path: no ink within the
        # clearance, full strength beyond the fade
        protection = smoothstep(
            (distance - FIELD_ORBIT_CLEARANCE_PX) / FIELD_ORBIT_FADE_PX)
        # a window that runs along the trajectory is thinned by the
        # share of its own samples that touch it
        inside = (distance <= FIELD_INK_RADIUS_PX).astype(float)
        along = np.clip(
            (FIELD_TRAJECTORY_COVER - inside)
            / max(FIELD_TRAJECTORY_COVER, 1e-9), 0.0, 1.0)
        factor = protection * along

        def envelope(flow_value, flow=flow, factor=factor):
            """The protection factor of this window at a flow time."""
            return np.interp(np.asarray(flow_value, dtype=float), flow, factor)

        envelopes.append(envelope)
    return envelopes


def make_streamlines(axes: ThreeDAxes, clock: ValueTracker) -> VGroup:
    """The drawn field: global orbits and local windows, as compound buckets.

    The field is built in three steps:

    1. every window is laid out as an exact orbit segment with its own
       fixed endpoint fade (and, for the global context orbits, the fixed
       level-based inner taper);
    2. the two *stationary* screen-space factors -- the thinning of the
       overpainted parts of the field and the protection of the selected
       trajectory -- are measured once, on the dense table of every window;
    3. the windows are re-cut against the *final* envelope, so every drawn
       piece lies inside one quantisation level of the envelope that the
       drawn styles use.

    The field has two families.  Six *global* orbits run from the inset box
    inward to the fixed positive cutoff and carry the integral-curve
    context of the node.  Five *neighbouring* orbits -- exact transverse
    solutions of the selected trajectory -- are drawn over their whole
    visible part, from the outer clip down to the same fixed cutoff.  There
    is no screen-space coverage pass and no field of short windows: those
    read on screen as disconnected dashes rather than as streamlines.

    The drawn pieces are folded -- across windows -- into at most
    ``FIELD_MAX_OBJECTS`` compound paths sharing one (phase bin, envelope
    level) pair.  Every window carries its own fixed phase, so the bands
    do not pulse in lockstep; the crest of a window still satisfies
    ``u = t + phi + k * period``, so the band always runs in genuine flow
    time.  The bucket styles come from the bin centre's band profile and
    the quantised envelope level:

        ``width = W_FIELD_BASE + W_FIELD_BAND * e * b`` with ``b = B(s, t)``
        ``opacity = min(1, e * (OP_FIELD_BASE + OP_FIELD_BAND * b))``

    and the updater rebuilds neither points nor objects: it computes the
    64 profile values into one preallocated vector, gathers the bucket
    crests into one preallocated vector, and writes one preallocated
    (width, opacity) pair per bucket.  No NumPy array is created on that
    path.  Geometry, cutoffs and tapers are stationary for the whole run.
    """
    windows = build_field(axes)
    # The stationary thinning of the overpainted parts of the field and the
    # protection of the selected trajectory.  Both factors are *smooth* in
    # the projected position -- the crowding is a bilinear sample of the
    # screen grid and the two clearances are smoothsteps -- and both are
    # evaluated on the *dense* table of each window, so they do not depend
    # on how the window is cut.
    density = density_envelopes(windows, axes)
    trajectory = trajectory_envelope(windows, axes)

    # The final envelope of each window: its own endpoint fade, the level
    # taper of the global context orbits, the density thinning and the
    # protection of the selected trajectory.
    final_envelopes = []
    for index, window in enumerate(windows):
        density_factor = density[index]
        trajectory_factor = trajectory[index]
        base = window["fade_envelope_at"]

        def combined(flow, base=base, density_factor=density_factor,
                     trajectory_factor=trajectory_factor):
            """The full stationary envelope of one window."""
            return base(flow) * density_factor(flow) * trajectory_factor(flow)

        final_envelopes.append(combined)

    # The geometry is now re-cut against the *final* envelope, so every
    # piece lies inside one quantisation level of that envelope and the
    # drawn styles match the drawn support.  The drawn chords are audited
    # against the footprints of the foreground marks in the same step.
    footprints = marker_footprints(axes)
    windows = [recut_window(axes, window, final_envelopes[index], footprints)
               for index, window in enumerate(windows)]
    segments = [segment_arrays(window) for window in windows]

    # runs of consecutive pieces that share one (phase bin, envelope level)
    # and carry visible ink.  A run is stored as
    # ``(window, first_piece, last_piece)`` inclusive, and its anchors are
    # the piece ends ``first .. last + 1``.
    runs: dict[tuple[int, int], list[tuple[int, int, int]]] = {}
    for curve_index, seg in enumerate(segments):
        start, current_key = None, None
        for k, level in enumerate(seg["level"]):
            key = None if level == 0 else (int(seg["bin"][k]), int(level))
            if key != current_key:
                if start is not None and current_key is not None:
                    runs.setdefault(current_key, []).append(
                        (curve_index, start, k - 1))
                start = None if key is None else k
                current_key = key
        if start is not None and current_key is not None:
            runs.setdefault(current_key, []).append(
                (curve_index, start, len(seg["level"]) - 1))

    keys = sorted(runs.keys())
    buckets: list[VMobject] = []
    for key in keys:
        bucket = VMobject()
        for curve_index, first, last in runs[key]:
            corners = windows[curve_index]["anchors"][first:last + 2]
            head, tail = corners[:-1], corners[1:]
            path = np.empty((4 * len(head), 3))
            path[0::4] = head
            path[3::4] = tail
            path[1::4] = head + (tail - head) / 3.0
            path[2::4] = head + 2.0 * (tail - head) / 3.0
            bucket.add_subpath(path)
        bucket.set_stroke(
            color=C_FIELD, width=W_FIELD_BASE, opacity=OP_FIELD_BASE)
        buckets.append(bucket)

    field_group = VGroup(*buckets)
    field_group.set_z_index(Z_FIELD)

    # style data, preallocated and reused in place on every frame
    centres = (np.arange(FIELD_PHASE_BINS) + 0.5) * FIELD_PHASE_BIN
    bucket_bins = np.array([key[0] for key in keys], dtype=int)
    bucket_levels = np.array([key[1] for key in keys],
                             dtype=float) * FIELD_ENV_STEP
    profile = np.empty(FIELD_PHASE_BINS)
    widths_vector = np.empty(len(buckets))
    opacities_vector = np.empty(len(buckets))
    crest_vector = np.empty(len(buckets))
    width_buffers = [np.empty(1) for _ in buckets]
    opacity_buffers = [np.empty(1) for _ in buckets]
    single_crest = np.empty(1)

    def profile_values(t_value: float) -> np.ndarray:
        """The 64 bin-centre values of the exact band profile at ``t``."""
        np.subtract(centres, float(t_value), out=profile)
        np.multiply(profile, 2.0 * np.pi / FIELD_BAND_PERIOD, out=profile)
        np.cos(profile, out=profile)
        np.add(profile, 1.0, out=profile)
        np.multiply(profile, 0.5, out=profile)
        return profile

    def style_arrays(index: int, t_value: float) -> tuple:
        """``(width, opacity)`` of one bucket at one model time.

        Both are the *preallocated* one-element buffers of that bucket, so
        the update path writes into them instead of building new arrays.
        """
        np.take(profile_values(float(t_value)), bucket_bins[index:index + 1],
                out=single_crest)
        crest = float(single_crest[0])
        width, opacity = width_buffers[index], opacity_buffers[index]
        width[0] = W_FIELD_BASE + W_FIELD_BAND * bucket_levels[index] * crest
        opacity[0] = min(
            1.0, bucket_levels[index] * (OP_FIELD_BASE + OP_FIELD_BAND * crest))
        return width, opacity

    def update_to(t_value: float) -> None:
        """Restyle every bucket for one model time, without new arrays."""
        np.take(profile_values(float(t_value)), bucket_bins, out=crest_vector)
        np.multiply(bucket_levels, crest_vector, out=widths_vector)
        np.multiply(widths_vector, W_FIELD_BAND, out=widths_vector)
        np.add(widths_vector, W_FIELD_BASE, out=widths_vector)
        np.multiply(crest_vector, OP_FIELD_BAND, out=opacities_vector)
        np.add(opacities_vector, OP_FIELD_BASE, out=opacities_vector)
        np.multiply(opacities_vector, bucket_levels, out=opacities_vector)
        np.minimum(opacities_vector, 1.0, out=opacities_vector)
        for bucket, width, opacity in zip(buckets, widths_vector, opacities_vector):
            bucket.set_stroke(width=float(width), opacity=float(opacity))

    def update(mobject: VGroup) -> VGroup:
        update_to(clock.get_value())
        return mobject

    owners = [-np.ones(len(seg["mid"]), dtype=int) for seg in segments]
    for bucket_index, key in enumerate(keys):
        for curve_index, first, last in runs[key]:
            owners[curve_index][first:last + 1] = bucket_index

    field_group.update_to = update_to
    field_group.add_updater(update)
    update_to(T_START)
    field_group.seeds = tuple(
        tuple(float(value) for value in window["seed"]) for window in windows)
    field_group.windows = windows
    field_group.buckets = buckets
    field_group.bucket_keys = tuple(keys)
    field_group.anchors = [window["anchors"] for window in windows]
    field_group.anchor_u_values = [window["u"] for window in windows]
    field_group.u_values = [seg["mid"] for seg in segments]
    field_group.u_endpoints = [(window["u_outer"], window["u_inner"])
                               for window in windows]
    field_group.envelope_values = [window["envelope"] for window in windows]
    field_group.arc_values = [window["arc"] for window in windows]
    field_group.lengths = [window["total"] for window in windows]
    field_group.segment_bin = [seg["bin"] for seg in segments]
    field_group.segment_level = [seg["level"] for seg in segments]
    field_group.segment_bucket = owners
    field_group.window_envelopes = [window["envelope_at"] for window in windows]
    field_group.profile_values = profile_values
    field_group.style_arrays = style_arrays
    field_group.style_buffers = {
        "profile": profile,
        "crest": crest_vector,
        "widths": widths_vector,
        "opacities": opacities_vector,
        "single_crest": single_crest,
    }
    return field_group


def make_equation_panel() -> VGroup:
    """The equation panel of the upper-right corner.

    The five lines are the three component system equations, then the
    Lyapunov function in vector form, ``V(x) = x^T P x``, and the matrix
    ``P = diag(4, 2, 1)`` on its own row.  The derivative is deliberately
    absent: it is computed and tested internally, but the delivered picture
    states the function itself.  The panel is a plain two-dimensional group in
    *frame* coordinates; the camera registers it as fixed-in-frame, so it
    stays upright in the corner and never takes part in the 3-D projection.
    """
    lines = [MathTex(tex, color=C_AXIS, font_size=EQUATION_FONT_SIZE)
             for tex in EQUATION_TEX]
    panel = VGroup(*lines).arrange(DOWN, aligned_edge=LEFT, buff=EQUATION_BUFF)
    panel.move_to(np.array([
        EQUATION_RIGHT - 0.5 * panel.width,
        EQUATION_TOP - 0.5 * panel.height,
        0.0,
    ]))
    panel.set_z_index(Z_PANEL)
    return panel


GLYPH_CACHE: dict = {}
SLOT_WIDTHS: dict = {}


def math_glyph(char: str, font_size: int) -> MathTex:
    """One cached, colourless math glyph, shared by every read-out slot."""
    key = (char, int(font_size))
    if key not in GLYPH_CACHE:
        GLYPH_CACHE[key] = MathTex(char, font_size=font_size, color=C_AXIS)
    return GLYPH_CACHE[key]


def slot_width(char: str, font_size: int) -> float:
    """The horizontal room one character occupies.

    Digits are measured as a group and share the widest digit's width plus a
    small buffer, so switching a ``1`` for an ``8`` cannot move the row.  A
    blank slot reserves exactly one digit slot.
    """
    key = (char, int(font_size))
    if key not in SLOT_WIDTHS:
        if char.isdigit():
            widths = [math_glyph(digit, font_size).width for digit in "0123456789"]
        elif char == " ":
            widths = [math_glyph(digit, font_size).width for digit in "0123456789"]
        else:
            widths = [math_glyph(char, font_size).width]
        SLOT_WIDTHS[key] = max(widths) + READOUT_DIGIT_BUFF
    return SLOT_WIDTHS[key]


class FixedDecimal(VGroup):
    """A decimal of fixed width, composed from pre-built glyphs.

    Every character that can appear in a slot is a copy of a cached glyph;
    updating the value only toggles opacity on the glyphs that actually
    change, so the moving family keeps stable child identities and no TeX is
    compiled per frame.  The leading integer slots are padded with blank
    slots, which is why a value falling from ``10.0000`` to ``0.0099`` keeps
    its full width.
    """

    def __init__(self, value: float, places: int, integer_digits: int = 1,
                 font_size: int = READOUT_FONT_SIZE):
        super().__init__()
        self.places = int(places)
        self.integer_digits = int(integer_digits)
        self.font_size = int(font_size)
        text = self.text(value)
        self.slots: list[tuple[float, list[MathTex]]] = []
        self.active_chars = text
        cursor = 0.0
        for index, char in enumerate(text):
            variants = "0123456789" if char.isdigit() else (
                "." if char == "." else "0123456789")
            glyphs = []
            for variant in variants:
                glyph = math_glyph(variant, self.font_size).copy()
                glyph.char = variant
                glyph.set_opacity(0.0)
                glyph.align_to(np.array([cursor, 0.0, 0.0]), LEFT)
                glyphs.append(glyph)
                self.add(glyph)
            self.slots.append((cursor, glyphs))
            cursor += slot_width(text[index], self.font_size)
        # baseline: a digit's bottom is the real baseline of the row
        baseline = math_glyph("0", self.font_size).get_bottom()[1]
        for _cursor, glyphs in self.slots:
            for glyph in glyphs:
                glyph.align_to(np.array([0.0, baseline, 0.0]), DOWN)
        self.slot_advance = cursor
        self._apply(text)

    def text(self, value: float) -> str:
        """The fixed-width character sequence for one value."""
        if float(value) < 0.0:
            raise ValueError("the read-out only displays non-negative values")
        whole, _, fraction = f"{abs(float(value)):.{self.places}f}".partition(".")
        body = whole.rjust(self.integer_digits, " ") + "." + fraction
        if len(body) != self.integer_digits + 1 + self.places:
            raise ValueError(f"value {value!r} does not fit its integer slots")
        return body

    def _apply(self, text: str) -> None:
        for char, (cursor, glyphs) in zip(text, self.slots):
            if char == " ":
                for glyph in glyphs:
                    glyph.set_opacity(0.0)
                continue
            for glyph in glyphs:
                glyph.set_opacity(1.0 if glyph.char == char else 0.0)

    def set_value(self, value: float) -> "FixedDecimal":
        text = self.text(value)
        if text != self.active_chars:
            self._apply(text)
            self.active_chars = text
        return self

    def shown(self) -> str:
        """The visible characters of the row (blank slots as spaces)."""
        return self.active_chars



def make_readout(clock: ValueTracker) -> VGroup:
    """The compact live ``x(t)`` / ``V(x(t))`` read-out.

    Two rows in fixed slots, right-aligned under the panel.  The updater feeds
    the shared model clock into the four ``FixedDecimal`` rows; it never
    compiles TeX and never changes a position, so the digits cannot jump.
    """
    states = state_at(T_START)
    values = [
        FixedDecimal(states[0], READOUT_PLACES, integer_digits=1),
        FixedDecimal(states[1], READOUT_PLACES, integer_digits=1),
        FixedDecimal(states[2], READOUT_PLACES, integer_digits=1),
        FixedDecimal(level_at(T_START), READOUT_LEVEL_PLACES, integer_digits=2),
    ]
    label_x = MathTex(r"x(t)=", color=C_AXIS, font_size=READOUT_FONT_SIZE)
    label_v = MathTex(r"V(x(t))=", color=C_AXIS, font_size=READOUT_FONT_SIZE)
    punctuation = {
        char: MathTex(char, color=C_AXIS, font_size=READOUT_FONT_SIZE)
        for char in "(),"
    }
    row_x = VGroup(
        label_x, punctuation["("].copy(),
        values[0], punctuation[","].copy(),
        values[1], punctuation[","].copy(),
        values[2], punctuation[")"].copy(),
    ).arrange(np.array([1.0, 0.0, 0.0]), buff=READOUT_CHAR_BUFF)
    row_v = VGroup(label_v, values[3]).arrange(
        np.array([1.0, 0.0, 0.0]), buff=READOUT_CHAR_BUFF)
    readout = VGroup(row_x, row_v).arrange(
        np.array([0.0, -1.0, 0.0]), aligned_edge=LEFT, buff=READOUT_ROW_BUFF)
    readout.move_to(np.array([
        READOUT_RIGHT - 0.5 * readout.width,
        READOUT_BOTTOM + 0.5 * readout.height,
        0.0,
    ]))
    readout.set_z_index(Z_READOUT)

    def update_to(t_value: float) -> None:
        t = float(np.clip(t_value, T_START, T_END))
        values[0].set_value(state_at(t)[0])
        values[1].set_value(state_at(t)[1])
        values[2].set_value(state_at(t)[2])
        values[3].set_value(level_at(t))

    def update(mobject: VGroup) -> VGroup:
        update_to(clock.get_value())
        return mobject

    readout.update_to = update_to
    readout.add_updater(update)
    update_to(clock.get_value())
    readout.values = values
    readout.rows = (row_x, row_v)
    return readout


def flat_shading(mobject):
    """Switch Manim's automatic 3-D shading off for a whole family.

    The Cairo three-dimensional camera sorts the scene by distance to the
    camera, which would paint the near half of the translucent shell over the
    magenta orbit.  Giving every mobject the same depth key leaves the
    explicit z-index in charge of the painting order.
    """
    for sub in mobject.get_family():
        sub.shade_in_3d = False
    return mobject


def make_history(axes: ThreeDAxes, clock: ValueTracker) -> VGroup:
    """The travelled orbit ``{x(tau) : 0 <= tau <= t}``, never the future.

    The polyline is resampled uniformly in *arc length*, not in model time.  The
    orbit slows down as it approaches the origin, so uniform time samples would
    pile hundreds of overlapping stroke segments onto the last few pixels and
    paint a magenta blob around the endpoint, hiding the very state the video is
    about.  Equal arc-length spacing keeps the stroke density uniform and the
    endpoint a clean thin line into the marker.
    """
    dense_times = np.linspace(T_START, T_END, HISTORY_SAMPLES)
    dense_points = np.array([axes.c2p(*state_at(float(t))) for t in dense_times])
    arc = np.concatenate(([0.0], np.cumsum(
        np.linalg.norm(np.diff(dense_points, axis=0), axis=1))))
    targets = np.linspace(0.0, float(arc[-1]), HISTORY_SAMPLES)
    times = np.interp(targets, arc, dense_times)
    scene_points = np.array([axes.c2p(*state_at(float(t))) for t in times])
    curve = VMobject().set_stroke(color=C_STATE, width=W_HISTORY, opacity=OP_HISTORY)
    history = VGroup(curve)
    history.set_z_index(Z_HISTORY)

    def update_to(t_value: float) -> None:
        t = float(np.clip(t_value, T_START, T_END))
        count = int(np.searchsorted(times, t, side="right"))
        travelled = scene_points[:max(count, 1)]
        endpoint = axes.c2p(*state_at(t))
        curve.set_points_as_corners(np.vstack([travelled, endpoint[None, :]]))

    def update(mobject: VGroup) -> VGroup:
        update_to(clock.get_value())
        return mobject

    history.update_to = update_to
    history.add_updater(update)
    update_to(clock.get_value())
    history.curve = curve
    return history


def state_radius_at(t: float) -> float:
    """Marker radius at model time ``t``: full size, then eased down to the end.

    A constant 0.075-radius marker would cover the equilibrium at the true
    endpoint.  There, the two are 0.070786 apart as a Euclidean 3-D scene
    distance, 0.060237 apart after camera projection in screen-plane scene
    units, i.e. 10.8426 px at 1920 wide.  The radius therefore shrinks over the
    last part of the motion, leaving a small dot next to a smaller, haloed
    equilibrium disc.
    """
    start, end = DOT_SHRINK_START, DOT_SHRINK_END
    if t <= start:
        return R_DOT
    if t >= end:
        return R_DOT_END
    blend = (float(t) - start) / (end - start)
    blend = blend * blend * (3.0 - 2.0 * blend)
    return float(R_DOT + (R_DOT_END - R_DOT) * blend)


def make_state_dot(axes: ThreeDAxes, clock: ValueTracker) -> Circle:
    """The solid state marker, riding the exact solution on the active shell.

    A flat ``Circle`` lying in the world ``x1``-``x2`` plane and moved to the
    projected state through ``axes.c2p`` -- not a camera-facing overlay and not
    a shaded sphere.  The oblique camera therefore sees it as an ellipse,
    slightly wider than its nominal radius: at 1920 wide the moving disc of
    radius ``R_DOT`` spans about 30.7 x 21.7 px and the end disc of radius
    ``R_DOT_END`` about 7.4 x 5.7 px.  A flat disc is used instead of a
    ``Dot3D`` because at that size a shaded sphere composites to an uneven
    blob whose centre is hard to localize, while the disc keeps one exact
    colour and one exact centre.
    """
    dot = Circle(
        radius=R_DOT,
        stroke_width=0.0,
        fill_color=C_STATE,
        fill_opacity=1.0,
    )
    dot.move_to(axes.c2p(*state_at(T_START)))
    dot.set_z_index(Z_STATE)
    dot.radius = R_DOT

    def update_to(t_value: float) -> None:
        t = float(t_value)
        dot.move_to(axes.c2p(*state_at(t)))
        radius = state_radius_at(t)
        if abs(radius - dot.radius) > 1e-12:
            dot.scale(radius / dot.radius, about_point=dot.get_center())
            dot.radius = radius

    def update(mobject: Circle) -> Circle:
        update_to(clock.get_value())
        return mobject

    dot.update_to = update_to
    dot.add_updater(update)
    update_to(clock.get_value())
    return dot


def make_state_glow(axes: ThreeDAxes, clock: ValueTracker) -> VGroup:
    """Two soft magenta discs under the state marker, on the same clock.

    The glow is the 2-D scene's state cue carried into 3-D without adding a
    second geometric claim: the discs lie in the same world plane as the
    marker and are multiples of its radius, so they travel with the exact
    state and shrink with the marker at the endpoint.  Both sit below the
    marker (and below the equilibrium mark) and are far too faint to close the
    white gap that keeps the endpoint distinguishable.
    """
    glow = VGroup()
    discs = []
    for scale, opacity in zip(GLOW_RADIUS_SCALES, GLOW_OPACITIES):
        disc = Circle(
            radius=R_DOT * scale,
            stroke_width=0.0,
            fill_color=C_STATE,
            fill_opacity=float(opacity),
        )
        disc.move_to(axes.c2p(*state_at(T_START)))
        disc.set_z_index(Z_GLOW)
        disc.radius = R_DOT * scale
        glow.add(disc)
        discs.append(disc)

    def update_to(t_value: float) -> None:
        t = float(t_value)
        centre = axes.c2p(*state_at(t))
        radius = state_radius_at(t)
        for disc, scale in zip(discs, GLOW_RADIUS_SCALES):
            disc.move_to(centre)
            target = radius * scale
            if abs(target - disc.radius) > 1e-12:
                disc.scale(target / disc.radius, about_point=disc.get_center())
                disc.radius = target

    def update(mobject: VGroup) -> VGroup:
        update_to(clock.get_value())
        return mobject

    glow.update_to = update_to
    glow.add_updater(update)
    update_to(clock.get_value())
    glow.discs = discs
    return glow


def make_initial_marker(axes: ThreeDAxes) -> Circle:
    """A small camera-facing ring marking the fixed initial state x(0)."""
    ring = Circle(radius=R_INITIAL_RING, color=C_STATE, stroke_width=W_RING, fill_opacity=0.0)
    ring.move_to(axes.c2p(*X0))
    ring.set_z_index(Z_INITIAL)
    return ring


def make_equilibrium(axes: ThreeDAxes) -> VGroup:
    """The equilibrium at the origin: a dark disc on a white halo.

    Both parts are flat ``Circle`` objects placed in the world ``x1``-``x2``
    plane through ``axes.c2p``, so the oblique camera renders them as slightly
    enlarged ellipses rather than true camera-facing discs.  That is deliberate
    and sufficient: a shaded ``Dot3D`` this small composites to mid grey and
    disappears into the three axis strokes that meet at the origin, whereas the
    flat dark disc stays crisp and the white halo underneath separates it from
    those strokes.
    """
    halo = Circle(
        radius=R_EQUILIBRIUM_HALO,
        stroke_width=0.0,
        fill_color=WHITE,
        fill_opacity=1.0,
    )
    halo.move_to(axes.c2p(0.0, 0.0, 0.0))
    halo.set_z_index(Z_EQUILIBRIUM)
    dot = Circle(
        radius=R_EQUILIBRIUM,
        stroke_width=0.0,
        fill_color=C_AXIS,
        fill_opacity=1.0,
    )
    dot.move_to(axes.c2p(0.0, 0.0, 0.0))
    dot.set_z_index(Z_EQUILIBRIUM + 1)
    group = VGroup(halo, dot)
    group.dot = dot
    group.halo = halo
    return group


# --------------------------------------------------------------------------- #
# Camera helpers: used by the layout tests and documented as the delivered view.
# --------------------------------------------------------------------------- #

def reference_camera() -> ThreeDCamera:
    """A camera carrying the delivered orientation, for geometry checks.

    The camera is *cached*: building a ``ThreeDCamera`` allocates a
    background surface, and the field construction projects thousands of
    points, so a fresh camera per call would dominate the build.  The
    delivered orientation never changes, so one camera serves the whole
    scene.
    """
    global _REFERENCE_CAMERA
    if _REFERENCE_CAMERA is None:
        camera = ThreeDCamera()
        camera.frame_center = np.array(CAMERA_FRAME_CENTER, dtype=float)
        camera.set_phi(CAMERA_PHI)
        camera.set_theta(CAMERA_THETA)
        camera.set_zoom(CAMERA_ZOOM)
        camera.reset_rotation_matrix()
        _REFERENCE_CAMERA = camera
    return _REFERENCE_CAMERA


#: the cached delivered camera
_REFERENCE_CAMERA: ThreeDCamera = None


def project_to_camera(points) -> np.ndarray:
    """Screen (x, y) scene coordinates of 3-D points under the delivered view."""
    points = np.atleast_2d(np.asarray(points, dtype=float))
    return reference_camera().project_points(points)[:, :2]


class LyapunovLevelSurface3D(ThreeDScene):
    """A contracting ellipsoidal level surface and the state that rides it."""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        self.set_camera_orientation(
            phi=CAMERA_PHI,
            theta=CAMERA_THETA,
            zoom=CAMERA_ZOOM,
            frame_center=np.array(CAMERA_FRAME_CENTER, dtype=float),
        )

        self.clock = ValueTracker(T_START)
        self.axes = make_axes()
        self.axes.set_z_index(Z_AXES)
        self.shell = make_level_shell(self.axes, self.clock)
        self.field = make_streamlines(self.axes, self.clock)
        self.history = make_history(self.axes, self.clock)
        self.glow = make_state_glow(self.axes, self.clock)
        self.state_dot = make_state_dot(self.axes, self.clock)
        self.equilibrium = make_equilibrium(self.axes)
        self.initial_marker = make_initial_marker(self.axes)
        self.initial_marker.set_z_index(Z_INITIAL)
        labels = make_axis_labels(self.axes)
        for label in labels:
            label.set_z_index(Z_LABEL)
        self.panel = make_equation_panel()
        self.readout = make_readout(self.clock)

        # Manim's automatic 3-D shading is switched off everywhere, so the
        # explicit z-index decides the painting order.
        for mobject in (self.axes, self.shell, self.field, self.history,
                        self.glow, self.state_dot, self.equilibrium,
                        self.initial_marker, self.panel, self.readout, *labels):
            flat_shading(mobject)

        # The complete opening composition is on screen in the very first frame:
        # axes, equilibrium, initial ring, initial shell, the true streamlines,
        # the state on the shell, the equation panel and the live read-out.
        self.add(self.axes, self.shell, self.field, self.equilibrium,
                 self.history, self.glow, self.state_dot)
        self.add_fixed_orientation_mobjects(*labels, self.initial_marker)
        # The shell's shadow and silhouette, the equation panel and the
        # read-out are drawn in the frame plane: the shadow and the
        # silhouette are the outline of the projected ellipsoid, the panel
        # and the read-out are typeset in the corners.  All four are
        # registered as fixed in the frame, so their coordinates are
        # screen coordinates and are not projected a second time.
        self.renderer.camera.add_fixed_in_frame_mobjects(
            self.shell.shadow, self.shell.silhouette)
        self.renderer.camera.add_fixed_in_frame_mobjects(self.panel, self.readout)
        self.add(self.panel, self.readout)
        self.wait(T_ESTABLISH)

        # One shared model clock drives the marker, the history, the shell, the
        # travelling field bands and the read-out.
        self.play(
            self.clock.animate.set_value(T_END),
            run_time=T_RUN,
            rate_func=linear,
        )

        # Freeze every clock-driven object for the final inspection hold.
        for mobject in (self.shell, self.history, self.glow, self.state_dot,
                        self.field, self.readout):
            mobject.clear_updaters()
        self.wait(T_HOLD)
