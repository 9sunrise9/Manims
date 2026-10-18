#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""局部渐近稳定双初值顺序演示 / Lyapunov asymptotic stability, two initial conditions.

Strict 2-D white 4:3 Manim scene (1440x1080, 30 fps, H.264, no audio, 47 s).

Model (design document §2, "渐近稳定_双初值局部性_设计稿.md"):

    r   = sqrt(u^2 + v^2)                     (auxiliary polar radius)
    r'  = -r^3 (r - 1)(r - 2)                (radial drift)
    th' = 3 r^2 / (1 + r^2)                   (angular velocity)
    u   = r cos(th),  v = r sin(th)
    x1  = 1.25 u + 0.10 v^2/(1 + v^2)        (invertible screen map)
    x2  = 0.74 v

    A = (r, th) = (0.80, pi/2)                ||x_A(0)|| ~ 0.593 < delta = 0.60
    B = (r, th) = (1.35, 1.85)                delta < ||x_B(0)|| ~ 1.041 < eps = 1.30
    eps = 1.30, delta = 0.60                  (Euclidean neighbourhoods)

The axes carry the *screen* state (x1, x2), not the auxiliary (u, v), so the
system is displayed — and the background vector field is plotted — after the
inverse map and the Jacobian of the screen map:

    v   = x2 / 0.74
    u   = (x1 - 0.10 v^2/(1 + v^2)) / 1.25
    r   = sqrt(u^2 + v^2),  a = -r^2 (r-1)(r-2),  w = 3 r^2/(1 + r^2)
    x1' = 1.25 (a u - w v) + 0.20 v/(1 + v^2)^2 (w u + a v)
    x2' = 0.74 (w u + a v)

    d(x1, x2)/d(u, v) = [[1.25, 0.20 v/(1 + v^2)^2], [0, 0.74]]

Those lines are *not* drawn on screen - the picture is the phase portrait
itself - but they are what the axes show.  The background layer behind the
trajectories is a FLOW field, not a quiver plot (ANIMATION_STYLE_GUIDE.md
sections 2, 3.3 and 4.4): streamlines are integrated once with RK4 from
``screen_rhs`` itself, in frame units through the isotropic screen map, and are
then frozen.  A soft band travels along each frozen line with phase
tau(s) - t, where tau(s) = integral ds/|x'|, so every crest runs downstream at
the actual local speed; only strokes are rewritten per frame and no line ever
translates.  ``displayed_rhs`` writes the same system out a second time, with
the inverse map substituted in literally, and ``validate()`` requires the two to
agree to 1e-12 at 1935 points; that is what pins the drawn field to the
intended model.  The layer itself is shared with
``lyapunov_stability_animation.py`` through ``stability_flow_field.py``.

The only overlay is the live state, in the upper-left corner: two lines,
``x_1(t) =`` and ``x_2(t) =``, at a fixed three decimals, written from
``axes.p2c`` of the point the state dot is sitting on.  They enter with A's
initial condition, follow A, are reset to B(0) and switch to B's colour when B
takes over, and freeze at the final value of whichever orbit stops last.  The
panel is a reading of the picture, never a second trajectory or a second clock.

Every drawn trajectory comes from one ``scipy.integrate.solve_ivp`` (DOP853,
rtol=1e-11, atol=1e-13) integration of the ODEs above; nothing is hand drawn.
A and B are replayed strictly one after the other (only one solid state point
ever moves), and the state point and the growing trace are driven by a single
shared parameter, so the point always sits exactly on the trace tip.

Render (run from the repository root; media stays in this topic folder):

    manim render -q h --resolution 1440,1080 --frame_rate 30 \
        --media_dir "stability_defin atone/asymptotic_local" \
        "stability_defin atone/asymptotic_local/lyapunov_asymptotic_local.py" LyapunovAsymptoticLocal

Quick low-resolution smoke render:

    LYAPUNOV_SMOKE=1 manim render -ql \
        --media_dir "stability_defin atone/asymptotic_local" \
        "stability_defin atone/asymptotic_local/lyapunov_asymptotic_local.py" LyapunovAsymptoticLocal

The module-level config already pins the requested format, so a plain
``manim -q h`` also produces 1440x1080 @ 30 fps; only ``LYAPUNOV_SMOKE`` shrinks
the draft for fast iteration.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))

from manim import (
    DEFAULT_FONT_SIZE,
    DOWN,
    LEFT,
    RIGHT,
    WHITE,
    Arrow,
    Axes,
    Circle,
    DashedVMobject,
    DecimalNumber,
    Dot,
    FadeIn,
    FadeOut,
    MathTex,
    ReplacementTransform,
    Scene,
    UR,
    UP,
    ValueTracker,
    VMobject,
    VGroup,
    Write,
    config,
    linear,
)

import stability_flow_field as flow

# --------------------------------------------------------------------------- #
# Output format: 4:3, 1440x1080, 30 fps, mp4 (H.264), no audio.
# --------------------------------------------------------------------------- #
_SMOKE = os.environ.get("LYAPUNOV_SMOKE", "") != ""
TARGET_FRAME_RATE = 30
config.pixel_width, config.pixel_height = (854, 480) if _SMOKE else (1440, 1080)
config.frame_rate = 15 if _SMOKE else TARGET_FRAME_RATE
# config.format is deliberately left at Manim's mp4 default so that
# `--format png` / `-s` (last frame) still work from the command line.

# --------------------------------------------------------------------------- #
# Model parameters (design document §2 / §2.2).
# --------------------------------------------------------------------------- #
EPSILON = 1.30
DELTA = 0.60

A_R0, A_THETA0 = 0.80, math.pi / 2.0
B_R0, B_THETA0 = 1.35, 1.85

# Integration horizons, derived from the model instead of guessed:
#   A is integrated until its auxiliary radius has decayed to A_R_END; that
#   convergence is algebraic (r ~ 1/sqrt(4t)), never exponential, so the
#   horizon is large (a few hundred time units);
#   B is integrated until it has settled on r = 2 and completed B_TURNS further
#   revolutions of that limit cycle.
A_R_END = 0.035
B_SETTLE_R = 2.0 - 1.0e-3
B_TURNS = 1.35

RTOL, ATOL = 1.0e-11, 1.0e-13
DENSE_SAMPLES = 200_001
CURVE_SAMPLES_A = 900
CURVE_SAMPLES_B = 1_600

# Visual clocks: smooth, strictly increasing maps of the animation parameter
# s in [0, 1] onto auxiliary time.
#   A: s -> arc-length fraction 1-(1-s)**A_EASE, i.e. constant drawing speed
#      that eases to a standstill, matching the algebraic decay of r(t);
#   B: s -> t_end*(e**(B_TIME_WARP*s)-1)/(e**B_TIME_WARP-1): auxiliary time is
#      slowed down inside the short radial transient so that the crossing of
#      the eps-ball stays readable, then runs at the natural angular speed.
A_EASE = 1.5
B_TIME_WARP = 2.0

# --------------------------------------------------------------------------- #
# Visual layout.  No system equations are drawn: the picture is the phase
# portrait plus the live state readout, so the plot takes almost the whole
# frame and the readout sits in the upper-left corner over the (empty) corner of
# the plotting window.
# --------------------------------------------------------------------------- #
VIEW_X = (-2.80, 2.80)
# Keep the state-to-screen scale isotropic while matching the reference's broad
# 4:3 margins in both directions.
VIEW_Y = (-2.14, 2.14)
UNIT = 2.10                                      # frame units per state unit
AXES_LENGTH = (
    (VIEW_X[1] - VIEW_X[0]) * UNIT,
    (VIEW_Y[1] - VIEW_Y[0]) * UNIT,
)

# The 4:3 camera frame at 1440x1080 is 14.222 x 10.667 Manim units.
FRAME_W = config.frame_width
FRAME_H = config.frame_width * config.pixel_height / config.pixel_width
PLOT_CENTER = np.array([0.0, 0.0, 0.0])
CLIP_HALF = (0.5 * AXES_LENGTH[0], 0.5 * AXES_LENGTH[1])

# --------------------------------------------------------------------------- #
# Background flow layer (guide section 4.4, in this scene's own units).  The
# streamlines, travel coordinate tau(s) = integral ds/|x'|, and travelling band
# live in stability_flow_field.py; only the numbers below belong to this scene.
# FIELD_PERIOD is auxiliary model time.  A single shared model-time tracker
# advances at FIELD_RATE auxiliary units per video second, drives the field,
# and maps explicitly to the A and B video intervals so their warped orbit
# clocks remain legible without independent trackers.
FIELD_PERIOD = 0.80           # auxiliary time between crests on one line
FIELD_RATE = 0.10             # auxiliary time per video second
#: Seed spacing is uniform and includes the plot axes; an extra half-cell row
#: reaches the paper edges.  The grid is mirrored into all four quadrants.
FIELD_CELL = (0.42, 0.42)
FIELD_MIRROR = True
FIELD_JITTER = 0.24
#: One crest is a cosine of phase (tau - t - phase_0)/period with dtau/ds =
#: 1/|x'|, so its spatial full width at half maximum is period*|x'|/2 frame
#: units -- a width that grows with the local frame speed, solved from the
#: budget below by ``stability_flow_field.band_fwhm``.  ``period/|x'|`` is not a
#: width and is never compared with one.
#: a crest must never be thinner than this, or it would alias instead of read
FIELD_MIN_BAND_WIDTH = 0.05
#: ... and never wider than this, or a crest would be stretched over so much of
#: the line it rides that the band would stop reading as travelling ink.  This
#: is a separate legibility rule, not part of the anti-aliasing floor.  Both
#: ends gate the crest only: outside the window the streamline is still drawn,
#: carrying its base stroke and no band.
FIELD_MAX_BAND_WIDTH = 6.4
#: below this |x'| (screen-state units per auxiliary time -- the magnitude of
#: ``screen_rhs``, the field the axes draw) the field carries no readable
#: direction, so no ink is drawn there either; the predicate and validate()'s
#: counter-clockwise check read this same threshold in this same unit
FIELD_DIRECTION_MIN_SPEED = 0.45
FIELD_ORIGIN_CLEARANCE = 1.35  # below this radius, field direction is unreadable
FIELD_ORBIT_CLEARANCE = 0.08    # background may pass behind the bold foreground traces
FIELD_LABEL_CLEARANCE = 0.12   # ... and off the live numbers and the labels

# The state panel is deliberately small and fixed in the upper-left corner.
READOUT_TEXT_COLOR = "#2B2B2B"
READOUT_TAGS = (r"x_1(t)=", r"x_2(t)=")
READOUT_DECIMALS = 3
READOUT_ROW_BUFF = 0.18
READOUT_SCALE = 0.76
READOUT_CORNER_BUFF = 0.30

A_COLOR = "#C026A7"           # the orbit that starts inside delta
B_COLOR = "#D58A38"           # the orbit that starts outside it
AXIS_COLOR = "#333333"
EPS_COLOR = "#D39A24"
DELTA_COLOR = "#C026A7"
AXIS_STROKE = 3.4
EPS_STROKE = 3.2
DELTA_STROKE = 3.2
TRACE_STROKE = 4.2
LABEL_SCALE = 0.72
HISTORY_OPACITY = 0.52
ORIGIN_DOT_RADIUS = 0.050
STATE_DOT_RADIUS = 0.090
INIT_MARKER_RADIUS = 0.071
MARKER_STROKE = 3.2
LABEL_OUTSET = 0.16
OP_EPS_FILL = 0.72
OP_DELTA_FILL = 0.30

Z_AXES, Z_TRACE, Z_DOT, Z_PANEL = 1.0, 2.0, 3.0, 4.0


# --------------------------------------------------------------------------- #
# Timeline (design document §4), one entry per play/wait of construct().
# Durations are written as literals on purpose: Manim derives its frame count
# from np.arange(0, run_time, 1 / fps), so a duration that is only *numerically*
# equal to an integer number of frames (e.g. the 1.9 - 0.6 subtraction) silently
# drops one frame.  validate() enforces the exact-frame property.
# --------------------------------------------------------------------------- #
T_AXES_HOLD = 1.0        # 0.0 -> 1.0    axes + origin, present in frame one
T_EPS_IN = 0.6           # 1.0 -> 1.6    blue eps-neighbourhood fades in
T_EPS_HOLD = 0.6         # 1.6 -> 2.2
T_DELTA_IN = 0.6         # 2.2 -> 2.8    green delta-neighbourhood fades in
T_DELTA_HOLD = 1.3       # 2.8 -> 4.1
T_A_IN = 0.9             # 4.1 -> 5.0    initial condition A
T_A_HOLD = 0.3           # 5.0 -> 5.3
T_A_DOT = 0.7            # 5.3 -> 6.0    A's moving point appears
T_A_MOVE = 17.0          # 6.0 -> 23.0   A moves
T_A_RELEASE = 1.2        # 23.0 -> 24.2  moving point leaves, trace becomes history
T_A_SETTLE = 2.8         # 24.2 -> 27.0  history only, nothing moves
T_B_IN = 0.9             # 27.0 -> 27.9  initial condition B
T_B_DOT = 1.1            # 27.9 -> 29.0  B's moving point appears
T_B_MOVE = 14.1          # 29.0 -> 43.1  B moves
T_B_FADE = 0.9           # 43.1 -> 44.0  point dissolves, trace finishes the cycle
T_END_HOLD = 3.0         # 44.0 -> 47.0  still frame

# (name, seconds) — used for the frame-budget check and the report.
SEGMENTS = (
    ("axes hold", T_AXES_HOLD),
    ("eps appear", T_EPS_IN),
    ("eps hold", T_EPS_HOLD),
    ("delta appear", T_DELTA_IN),
    ("delta hold", T_DELTA_HOLD),
    ("A appears", T_A_IN),
    ("A marker hold", T_A_HOLD),
    ("A point appears", T_A_DOT),
    ("A moves", T_A_MOVE),
    ("A release", T_A_RELEASE),
    ("history hold", T_A_SETTLE),
    ("B appears", T_B_IN),
    ("B point appears", T_B_DOT),
    ("B moves", T_B_MOVE),
    ("B point dissolves", T_B_FADE),
    ("end hold", T_END_HOLD),
)

T_B_MOVE_TOTAL = T_B_MOVE + T_B_FADE            # 15.0 s of B motion
TOTAL_RUNTIME = sum(seconds for _, seconds in SEGMENTS)

# Absolute boundaries of the two moving segments (design document §4).
T0_A_MOVE = T_AXES_HOLD + T_EPS_IN + T_EPS_HOLD + T_DELTA_IN + T_DELTA_HOLD + T_A_IN + T_A_HOLD + T_A_DOT
T0_A_RELEASE_END = T0_A_MOVE + T_A_MOVE + T_A_RELEASE
T0_B_MOVE = T0_A_RELEASE_END + T_A_SETTLE + T_B_IN + T_B_DOT
T0_B_END = T0_B_MOVE + T_B_MOVE_TOTAL
T0_END = T0_B_END + T_END_HOLD


# --------------------------------------------------------------------------- #
# Model right-hand sides and the invertible screen map.
# --------------------------------------------------------------------------- #
def polar_rhs(_t: float, y: np.ndarray) -> np.ndarray:
    """r' = -r^3(r-1)(r-2), th' = 3r^2/(1+r^2)."""
    r = y[0]
    return np.array([-r**3 * (r - 1.0) * (r - 2.0), 3.0 * r * r / (1.0 + r * r)])


def cartesian_rhs(_t: float, y: np.ndarray) -> np.ndarray:
    """u' = a(r)u - w(r)v, v' = w(r)u + a(r)v, a = -r^2(r-1)(r-2), w = 3r^2/(1+r^2)."""
    u, v = y
    _r, a, w = aux_coeffs(u, v)
    return np.array([a * u - w * v, w * u + a * v])


def aux_coeffs(u: float, v: float) -> tuple[float, float, float]:
    """(r, a, w) from the auxiliary radius; the only place a and w are defined."""
    r = np.hypot(u, v)                                # scalar- and array-safe
    return r, -r * r * (r - 1.0) * (r - 2.0), 3.0 * r * r / (1.0 + r * r)


def to_screen(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """(u, v) -> (x1, x2), globally invertible; x2 = 0.74 v."""
    u = np.asarray(u, dtype=float)
    v = np.asarray(v, dtype=float)
    x1 = 1.25 * u + 0.10 * v * v / (1.0 + v * v)
    return np.stack([x1, 0.74 * v], axis=-1)


# --------------------------------------------------------------------------- #
# The same system written in the plotted variables.
#
# to_screen is Phi(u, v) = (1.25 u + 0.10 v^2/(1+v^2), 0.74 v), so
#     d/dv [0.10 v^2/(1+v^2)] = 0.10 * 2v/(1+v^2)^2 = 0.20 v/(1+v^2)^2
# and the chain rule gives x' = J(u, v) u' with J = [[1.25, 0.20 v/(1+v^2)^2],
# [0, 0.74]] — i.e. the drift of the auxiliary system carried through the
# screen map.  It is this system, not the auxiliary one, that the axes show, so
# it is what the arrow field is sampled from and what displayed_rhs() below
# re-derives independently.
# --------------------------------------------------------------------------- #
def from_screen(x1: np.ndarray, x2: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inverse of to_screen: v = x2/0.74, u = (x1 - 0.10 v^2/(1+v^2))/1.25."""
    v = x2 / 0.74
    u = (x1 - 0.10 * v * v / (1.0 + v * v)) / 1.25
    return u, v


def screen_jacobian(v: np.ndarray) -> np.ndarray:
    """J = d(x1, x2)/d(u, v); row 1 = (1.25, 0.20 v/(1+v^2)^2), row 2 = (0, 0.74)."""
    v = np.asarray(v, dtype=float)
    j = np.zeros(v.shape + (2, 2))
    j[..., 0, 0] = 1.25
    j[..., 0, 1] = 0.20 * v / (1.0 + v * v) ** 2
    j[..., 1, 1] = 0.74
    return j


def screen_rhs(_t: float, x: np.ndarray) -> np.ndarray:
    """x' = J(u, v) @ (u', v') with (u, v) = from_screen(x1, x2)."""
    x = np.asarray(x, dtype=float)
    u, v = from_screen(x[..., 0], x[..., 1])
    _r, a, w = aux_coeffs(u, v)
    aux = np.stack([a * u - w * v, w * u + a * v], axis=-1)
    return np.einsum("...ij,...j->...i", screen_jacobian(v), aux)


def displayed_rhs(_t: float, x: np.ndarray) -> np.ndarray:
    """The same system written out a second time, with the map substituted in.

    This is the literal reading of the x_1' / x_2' equations above, with
    v = x_2/0.74, u = (x_1 - 0.10 v^2/(1+v^2))/1.25 and r = sqrt(u^2+v^2)
    expanded inline — no helper, no Jacobian.

    Deliberately *not* built from screen_jacobian/aux_coeffs: validate() compares
    it against screen_rhs so that a slip in one of those helpers cannot hide
    behind the other.  It is the check that keeps the drawn arrow field and the
    drawn orbits pinned to the system the design document states.
    """
    x = np.asarray(x, dtype=float)
    x1, x2 = x[..., 0], x[..., 1]
    v = x2 / 0.74
    u = (x1 - 0.10 * v * v / (1.0 + v * v)) / 1.25
    r = np.sqrt(u * u + v * v)
    a = -r * r * (r - 1.0) * (r - 2.0)
    w = 3.0 * r * r / (1.0 + r * r)
    return np.stack(
        [
            1.25 * (a * u - w * v) + 0.20 * v / (1.0 + v * v) ** 2 * (w * u + a * v),
            0.74 * (w * u + a * v),
        ],
        axis=-1,
    )


def numeric_jacobian(_t: float, x: np.ndarray, h: float = 1.0e-5) -> np.ndarray:
    """Central-difference Jacobian d(x1, x2)/d(u, v), evaluated at from_screen(x).

    Differentiates the *forward* map to_screen directly, so the finite
    difference is taken with respect to (u, v) — going through the inverse map
    would rescale the step and silently bias every column.
    """
    u0, v0 = (float(c) for c in from_screen(float(x[0]), float(x[1])))
    base = np.array([u0, v0])
    j = np.zeros((2, 2))
    for col in range(2):
        step = np.zeros(2)
        step[col] = h
        hi = to_screen(base[0] + step[0], base[1] + step[1])
        lo = to_screen(base[0] - step[0], base[1] - step[1])
        j[:, col] = (hi - lo) / (2.0 * h)
    return j


# --------------------------------------------------------------------------- #
# The background layer: streamlines of the transformed screen field.
#
# Every drawn vertex is an RK4 step of ``screen_rhs`` itself, taken from a seed
# and then frozen; the soft band that travels along it rides tau(s) =
# integral ds/|x'|, so a crest runs downstream at the local speed while the line
# stays exactly where it was.  The shared implementation, its style tokens and
# the closed-orbit rule live in stability_flow_field.py; what belongs to this
# scene is the field it is handed, the plot it may draw inside, and what has to
# stay readable.
# --------------------------------------------------------------------------- #
def symmetric_samples(lo: float, hi: float, step: float) -> np.ndarray:
    """Pitch-``step`` grid centred on 0 and contained in [lo, hi]."""
    count = int(math.floor((hi - lo) / step + 1.0e-9))
    half = count // 2
    grid = np.arange(-half, half + 1) * step
    if grid[0] < lo - 1.0e-12 or grid[-1] > hi + 1.0e-12:  # pragma: no cover
        raise ValueError("field grid does not fit inside the visible state range")
    return grid


def field_rhs():
    """The drawn field is the *transformed* screen system, in state units."""
    return lambda x: screen_rhs(0.0, x)


def build_axes() -> Axes:
    """The plot: one isotropic, tick-free pair of axes, in frame zero."""
    axes = Axes(
        x_range=[VIEW_X[0], VIEW_X[1], 1.0],
        y_range=[VIEW_Y[0], VIEW_Y[1], 1.0],
        x_length=AXES_LENGTH[0],
        y_length=AXES_LENGTH[1],
        axis_config={
            "color": AXIS_COLOR,
            "stroke_width": AXIS_STROKE,
            "include_ticks": False,
            "include_numbers": False,
        },
        tips=False,
    )
    return axes.move_to(PLOT_CENTER)


def drawn_trajectories(axes: Axes | None = None) -> list[np.ndarray]:
    """Both orbits in frame coordinates -- the two curves the field must avoid."""
    axes = build_axes() if axes is None else axes
    return [
        np.array([axes.c2p(float(x), float(y)) for x, y in TRAJ_A.xy[::4]]),
        np.array([axes.c2p(float(x), float(y)) for x, y in TRAJ_B.xy[::6]]),
    ]


def field_min_frame_speed() -> float:
    """The frame speed below which one crest would be thinner than the budget.

    A crest's spatial half-maximum width is ``FIELD_PERIOD * |x'| / 2`` frame
    units, so keeping it at least ``FIELD_MIN_BAND_WIDTH`` wide is exactly
    ``|x'| >= 2 * FIELD_MIN_BAND_WIDTH / FIELD_PERIOD``.  It is a *floor*: the
    drift r' = -r^2(r-1)(r-2) vanishes on both nullclines and near the
    equilibrium, and it is precisely there that a crest would narrow below a
    pixel and strobe instead of read.  This is a drawing budget, not a claim
    about the field, which is unchanged everywhere else.
    """
    return flow.min_band_speed(FIELD_PERIOD, FIELD_MIN_BAND_WIDTH)


def field_max_frame_speed() -> float:
    """The separate high-speed cutoff: a crest wider than the legibility budget.

    The auxiliary drift grows like r^3, so the far corners of this window run two
    orders of magnitude faster than the limit cycle.  Those points are cut for a
    different reason than the thin ones: at this speed a crest is stretched over
    more than half of the plotted width and the layer thickens into a flat tint
    instead of carrying bands.  Keeping the two bounds separate is the point --
    the anti-aliasing floor is the one that must never be applied to fast
    corners, and this cap is not a substitute for it.
    """
    return flow.max_band_speed(FIELD_PERIOD, FIELD_MAX_BAND_WIDTH)




def field_blank_radius() -> float:
    """Equilibrium disc intentionally exempted from paper-coverage requirements."""
    return FIELD_ORIGIN_CLEARANCE


def scene_may_draw(axes: Axes, keep_out=(), f=None):
    """Keep geometry in the plot and enforce direction readability in state units."""
    boxes = [flow.box(mob, FIELD_LABEL_CLEARANCE) for mob in keep_out]
    polylines = [(traj, FIELD_ORBIT_CLEARANCE) for traj in drawn_trajectories(axes)]
    inside = flow.drawable(
        CLIP_HALF,
        boxes=boxes,
        discs=[(0.0, 0.0, FIELD_ORIGIN_CLEARANCE)],
        polylines=polylines,
    )
    f = flow.frame_rhs(axes, field_rhs()) if f is None else f

    def may_draw(point) -> bool:
        if not bool(inside(point)):
            return False
        state = np.asarray(axes.p2c(point), dtype=float)
        return float(np.linalg.norm(field_rhs()(state))) >= FIELD_DIRECTION_MIN_SPEED

    return may_draw


def flow_field_group(axes: Axes, keep_out=()):
    """Build dense frozen field lines; width limits gate bands, not line coverage."""
    f = flow.frame_rhs(axes, field_rhs())
    return flow.field_group(
        f, CLIP_HALF, FIELD_CELL, scene_may_draw(axes, keep_out, f=f),
        period=FIELD_PERIOD, jitter=FIELD_JITTER, mirror=FIELD_MIRROR,
        band_widths=(FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH),
    )


def paper_sample(axes: Axes, n_x: int = 181, n_y: int = 141) -> np.ndarray:
    """Even sampling of every plotting-paper region outside deliberate keepouts."""
    clear = flow.drawable(
        CLIP_HALF,
        discs=[(0.0, 0.0, FIELD_ORIGIN_CLEARANCE)],
        polylines=[(traj, FIELD_ORBIT_CLEARANCE) for traj in drawn_trajectories(axes)],
    )
    return np.array([
        [x, y, 0.0]
        for y in np.linspace(-CLIP_HALF[1], CLIP_HALF[1], n_y)
        for x in np.linspace(-CLIP_HALF[0], CLIP_HALF[0], n_x)
        if clear(np.array([x, y, 0.0]))
    ])



def check_flow_field(axes: Axes, group, keep_out=()) -> dict:
    """Re-derive the drawn layer from the mobjects; fail the render if it lies."""
    f = flow.frame_rhs(axes, field_rhs())
    members = group.family_members_with_points()
    lines = list(group.field_lines_data)
    starts = np.array([member.get_start() for member in members])
    ends = np.array([member.get_end() for member in members])
    chords = ends - starts
    lengths = np.linalg.norm(chords, axis=1)
    values = np.array([f(0.5 * (start + end)) for start, end in zip(starts, ends)])
    alignment = np.sum(chords * values, axis=1) / np.where(lengths > 0.0, lengths, 1.0) / np.maximum(
        np.linalg.norm(values, axis=1), 1.0e-12
    )
    boxes = [flow.box(mob, FIELD_LABEL_CLEARANCE) for mob in keep_out]
    in_a_box = [
        int(np.sum(
            (np.abs(line.points[:, 0] - box[0]) <= box[2])
            & (np.abs(line.points[:, 1] - box[1]) <= box[3])
        ))
        for line in lines for box in boxes
    ]
    gaps = [flow.polyline_distance(line.points, traj) for line in lines
            for traj in drawn_trajectories(axes)]
    radii = [np.linalg.norm(line.points[:, :2], axis=1) for line in lines]
    drawn = np.concatenate([line.points for line in lines])
    checks = {
        "the layer draws lines, not arrows or particles": all(
            isinstance(member, flow.FlowPiece) for member in members
        ),
        "no line carries any fill": all(
            float(member.get_fill_opacity()) == 0.0 for member in members
        ),
        "every drawn piece runs downstream along screen_rhs": bool(alignment.min() > 0.9),
        "every drawn point is inside the plot": bool(
            np.all(np.abs(drawn[:, :2]) <= np.array(CLIP_HALF) + 1.0e-9)
        ),
        "the layer keeps off the equilibrium": bool(
            min(float(radius.min()) for radius in radii) >= FIELD_ORIGIN_CLEARANCE
        ),
        "the layer keeps off both drawn orbits": bool(
            float(np.min(np.concatenate(gaps))) >= FIELD_ORBIT_CLEARANCE
        ),
        "the layer keeps off the live numbers and the labels": not any(in_a_box),
        "no drawn point runs below the readable direction speed": all(
            float(np.linalg.norm(field_rhs()(np.asarray(axes.p2c(point), dtype=float))))
            >= FIELD_DIRECTION_MIN_SPEED
            for line in lines for point in line.points
        ),
        "no spiral of this system is drawn as a closed orbit": not any(
            line.closed for line in lines
        ),
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise ValueError("background flow validation failed: " + "; ".join(failed))
    state_speeds = [float(np.linalg.norm(field_rhs()(np.asarray(axes.p2c(point), dtype=float))))
                    for line in lines for point in line.points]
    frame_speeds = [float(np.linalg.norm(f(point))) for line in lines for point in line.points]
    band_widths = [
        flow.band_fwhm(line.period, max(
            float(np.linalg.norm(f(line.points[index]))),
            float(np.linalg.norm(f(line.points[index + 1]))),
        ))
        for line in lines
        for index, allowed in enumerate(flow.band_gate(
            line, FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH
        ))
        if allowed
    ]
    coverage = flow.coverage_report(
        paper_sample(axes), lines, reach=1.5 * max(FIELD_CELL),
        blank_radius=FIELD_ORIGIN_CLEARANCE,
    )
    if coverage["within reach"] < 0.92:
        raise ValueError("background flow does not cover enough of the plotting paper")
    return {
        "seeds": len(group.field_seeds),
        "streamlines": len(lines),
        "closed (must be 0)": sum(1 for line in lines if line.closed),
        "pieces": len(members),
        "arc length [frame]": (round(min(line.length for line in lines), 3),
                               round(max(line.length for line in lines), 3)),
        "crests per line": (round(min(line.travel_span / line.period for line in lines), 2),
                            round(max(line.travel_span / line.period for line in lines), 2)),
        "crest width guard [frame]": (FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH),
        "crest width drawn [frame]": (
            round(min(band_widths), 4), round(max(band_widths), 3)
        ) if band_widths else None,
        "frame speed guard [frame/aux]": (
            round(field_min_frame_speed(), 4), round(field_max_frame_speed(), 2)
        ),
        "frame speed drawn [frame/aux]": (
            round(min(frame_speeds), 4), round(max(frame_speeds), 3)
        ),
        "state speed guard [state/aux]": FIELD_DIRECTION_MIN_SPEED,
        "min drawn |x'| [state/aux]": round(min(state_speeds), 4),
        "paper within reach": coverage["within reach"],
        "paper holes beyond equilibrium disc": coverage["holes beyond the blank disc"],
        "worst tangent deviation": round(float(1.0 - alignment.min()), 6),
        "min gap to a drawn orbit": round(float(np.min(np.concatenate(gaps))), 4),
        "min radius": round(min(float(radius.min()) for radius in radii), 4),
    }


# --------------------------------------------------------------------------- #
# Numerics.
# --------------------------------------------------------------------------- #
def integrate_polar(r0: float, theta0: float, t_end: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Dense solve_ivp integration of (r, th); returns (t_grid, r, th)."""
    sol = solve_ivp(
        polar_rhs,
        (0.0, t_end),
        [r0, theta0],
        method="DOP853",
        rtol=RTOL,
        atol=ATOL,
        dense_output=True,
    )
    if not sol.success:  # pragma: no cover - a failure here is fatal
        raise RuntimeError(f"solve_ivp failed: {sol.message}")
    t_grid = np.linspace(0.0, t_end, DENSE_SAMPLES)
    r, theta = sol.sol(t_grid)
    return t_grid, np.asarray(r, float), np.asarray(theta, float)


def cartesian_deviation(traj: Trajectory, samples: int = 20_001) -> float:
    """Max |x_polar - x_cartesian| between two independent integrations."""
    sol = solve_ivp(
        cartesian_rhs,
        (0.0, traj.t_end),
        [traj.r0 * math.cos(traj.theta0), traj.r0 * math.sin(traj.theta0)],
        method="DOP853",
        rtol=RTOL,
        atol=ATOL,
        dense_output=True,
    )
    if not sol.success:  # pragma: no cover
        raise RuntimeError(f"solve_ivp failed: {sol.message}")
    t_grid = np.linspace(0.0, traj.t_end, samples)
    u, v = sol.sol(t_grid)
    x_cart = to_screen(np.asarray(u, float), np.asarray(v, float))
    x_polar_at = np.stack(
        [np.interp(t_grid, traj.t_grid, traj.xy_dense[:, k]) for k in range(2)],
        axis=-1,
    )
    return float(np.max(np.linalg.norm(x_polar_at - x_cart, axis=1)))


def first_passage_time(r0: float, theta0: float, target: float, rising: bool) -> float:
    """Auxiliary time at which r(t) first satisfies (<= or >=) ``target``."""
    probe = solve_ivp(
        polar_rhs,
        (0.0, 1.0e5),
        [r0, theta0],
        method="DOP853",
        rtol=RTOL,
        atol=ATOL,
        dense_output=True,
    )
    if not probe.success:  # pragma: no cover
        raise RuntimeError(f"solve_ivp failed: {probe.message}")
    grid = np.linspace(0.0, 1.0e5, 100_001)
    r = np.asarray(probe.sol(grid)[0], float)
    hit = np.nonzero(r >= target if rising else r <= target)[0]
    if hit.size == 0:  # pragma: no cover
        raise RuntimeError(f"r never reached {target}")
    return float(grid[int(hit[0])])


def arc_lengths(xy: np.ndarray) -> np.ndarray:
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    return np.concatenate(([0.0], np.cumsum(seg)))


class Trajectory:
    """One pre-integrated model orbit with its screen-clock reparametrisation."""

    def __init__(self, r0: float, theta0: float, t_end: float, samples: int, warp):
        self.r0, self.theta0, self.t_end = r0, theta0, t_end
        self.t_grid, self.r, self.theta = integrate_polar(r0, theta0, t_end)
        self.xy_dense = to_screen(self.r * np.cos(self.theta), self.r * np.sin(self.theta))
        self.norm = np.linalg.norm(self.xy_dense, axis=1)
        self.arc_length = arc_lengths(self.xy_dense)
        self.arc = self.arc_length / self.arc_length[-1]
        self.s_grid = np.linspace(0.0, 1.0, samples)
        self.tau = warp(self.s_grid, self)                 # auxiliary time at each s
        self.xy = np.stack(
            [np.interp(self.tau, self.t_grid, self.xy_dense[:, k]) for k in range(2)],
            axis=-1,
        )
        self.turns = float((self.theta[-1] - theta0) / (2.0 * math.pi))

    def s_at(self, tau: float) -> float:
        """Inverse visual clock: animation parameter shown at auxiliary time."""
        return float(np.interp(tau, self.tau, self.s_grid))

    def t_at(self, norm: float) -> float:
        """Auxiliary time at which ||x|| first reaches ``norm``."""
        return float(self.t_grid[int(np.nonzero(self.norm >= norm)[0][0])])


def warp_a(s: np.ndarray, traj: Trajectory) -> np.ndarray:
    """A: uniform drawing speed that eases to rest at the equilibrium."""
    return np.interp(1.0 - (1.0 - s) ** A_EASE, traj.arc, traj.t_grid)


def warp_b(s: np.ndarray, traj: Trajectory) -> np.ndarray:
    """B: slow inside the radial transient, natural angular speed afterwards."""
    k = B_TIME_WARP
    return traj.t_end * (np.exp(k * s) - 1.0) / (math.exp(k) - 1.0)


A_T_END = first_passage_time(A_R0, A_THETA0, A_R_END, rising=False)
B_T_APPROACH = first_passage_time(B_R0, B_THETA0, B_SETTLE_R, rising=True)
B_PERIOD = 2.0 * math.pi / (3.0 * B_SETTLE_R**2 / (1.0 + B_SETTLE_R**2))
B_T_END = B_T_APPROACH + B_TURNS * B_PERIOD

TRAJ_A = Trajectory(A_R0, A_THETA0, A_T_END, CURVE_SAMPLES_A, warp_a)
TRAJ_B = Trajectory(B_R0, B_THETA0, B_T_END, CURVE_SAMPLES_B, warp_b)


# --------------------------------------------------------------------------- #
# Validation: every claim the animation makes is checked before a frame is
# drawn, so a wrong parameter set fails the render instead of the lecture.
# --------------------------------------------------------------------------- #
# Representative *screen* points: on the drawn geometry (both eps/delta balls,
# both initial conditions, the limit cycle) and off it, over the whole view.
CHECK_POINTS = np.array(
    [
        (0.00, 0.00),                                        # equilibrium
        (0.50, 0.00), (-0.50, 0.00), (0.00, 0.50), (0.00, -0.50),
        (EPSILON / math.sqrt(2.0), EPSILON / math.sqrt(2.0)),    # eps ball
        (DELTA / math.sqrt(2.0), -DELTA / math.sqrt(2.0)),      # delta ball
        (TRAJ_A.xy[0, 0], TRAJ_A.xy[0, 1]),                      # A(0)
        (TRAJ_B.xy[0, 0], TRAJ_B.xy[0, 1]),                      # B(0)
        (1.00, 1.00), (-1.00, 1.00), (1.00, -1.00),
        (1.50, 0.50), (-1.50, 0.50), (1.20, -0.90),
        (2.00, 1.48), (-2.50, 0.00), (0.00, 2.00), (-2.00, -1.48),
    ]
)
# Auxiliary radii probed for radial drift: below, on and above the nullclines.
CHECK_RADII = (0.5, 0.8, 1.0, 1.35, 1.9, 2.0, 2.5)


def radial_rate(x: np.ndarray) -> float:
    """(u u' + v v') / r^2 recovered from the *plotted* field via J^-1.

    The Euclidean screen inner product mixes radial and angular parts, so the
    radial drift is read back the only way that stays valid under the map:
    undo the Jacobian, then take the auxiliary radial component.  For the model
    this is exactly a(r) = -r^2 (r - 1)(r - 2): negative for r < 1, positive on
    1 < r < 2, negative for r > 2, and zero on the two nullclines.
    """
    x = np.asarray(x, dtype=float)
    u, v = from_screen(float(x[0]), float(x[1]))
    r = math.hypot(float(u), float(v))
    if r == 0.0:
        return 0.0
    aux = np.linalg.solve(screen_jacobian(float(v)), screen_rhs(0.0, x))
    return float((u * aux[0] + v * aux[1]) / (r * r))


def expected_radial(r: float) -> float:
    return -r * r * (r - 1.0) * (r - 2.0)


def validate() -> dict:
    a, b = TRAJ_A, TRAJ_B
    a0, a_max = float(a.norm[0]), float(a.norm.max())
    b0, b_max = float(b.norm[0]), float(b.norm.max())
    dev_a, dev_b = cartesian_deviation(a), cartesian_deviation(b)
    b_tail = b.r[int(0.5 * b.r.size):]
    a_delta_exit_t = a.t_at(DELTA)
    b_eps_exit_t = b.t_at(EPSILON)

    # --- the drawn system, and the same system as sampled for the arrows -----
    grid_axis = np.linspace(-2.5, 2.5, 31)
    grid_points = np.array([(x, y) for y in grid_axis for x in grid_axis])
    orbit_indices = np.linspace(0, CURVE_SAMPLES_A - 1, 257, dtype=int)
    orbit_a_points = a.xy[orbit_indices]
    orbit_indices = np.linspace(0, CURVE_SAMPLES_B - 1, 257, dtype=int)
    orbit_b_points = b.xy[orbit_indices]
    near_origin_axis = np.linspace(-0.02, 0.02, 21)
    near_origin_points = np.array(
        [(x, y) for y in near_origin_axis for x in near_origin_axis]
    )
    xs = np.concatenate(
        [CHECK_POINTS, grid_points, near_origin_points, orbit_a_points, orbit_b_points]
    )
    formula_points = xs
    shown = displayed_rhs(0.0, formula_points)  # the written-out system, literal
    true = screen_rhs(0.0, formula_points)      # J(u, v) @ (u', v')
    dev_shown = float(np.max(np.linalg.norm(shown - true, axis=1)))
    xs = CHECK_POINTS

    # The inverse map has to be exact, not approximate.
    u_chk, v_chk = from_screen(xs[:, 0], xs[:, 1])
    dev_inverse = float(
        np.max(np.linalg.norm(to_screen(u_chk, v_chk) - xs, axis=1))
    )

    # Analytic Jacobian against a central difference of to_screen, and the
    # transformed field against both ways of applying that Jacobian.
    dev_jac_form = 0.0
    dev_jac_field = 0.0
    for pt in xs:
        j_num = numeric_jacobian(0.0, pt)
        u_p, v_p = (float(c) for c in from_screen(float(pt[0]), float(pt[1])))
        j_ana = screen_jacobian(v_p)
        dev_jac_form = max(dev_jac_form, float(np.max(np.abs(j_ana - j_num))))
        _r, a_c, w_c = aux_coeffs(u_p, v_p)
        aux = np.array([a_c * u_p - w_c * v_p, w_c * u_p + a_c * v_p])
        dev_jac_field = max(
            dev_jac_field,
            float(np.max(np.abs(j_num @ aux - screen_rhs(0.0, pt)))),
        )

    # Direction behaviour of the *plotted* field: counter-clockwise everywhere
    # the field carries a readable direction, zero exactly at the equilibrium,
    # radial drift with the two nullclines.  Below FIELD_DIRECTION_MIN_SPEED the
    # field is inside the equilibrium's own keep-out and no ink is drawn there,
    # so its angular rate is not a claim this picture makes.
    gx = symmetric_samples(*VIEW_X, 0.2)
    gy = symmetric_samples(*VIEW_Y, 0.2)
    f_pts = np.array([[x, y] for y in gy for x in gx])
    f_vec = screen_rhs(0.0, f_pts)
    f_mag = np.linalg.norm(f_vec, axis=1)
    f_cross = f_pts[:, 0] * f_vec[:, 1] - f_pts[:, 1] * f_vec[:, 0]
    readable = f_mag > FIELD_DIRECTION_MIN_SPEED
    origin_norm = float(np.linalg.norm(screen_rhs(0.0, np.zeros(2))))
    radial = {r: radial_rate(to_screen(np.array([r]), np.array([0.0]))[0])
              for r in CHECK_RADII}
    radial_dev = max(abs(radial[r] - expected_radial(r)) for r in CHECK_RADII)
    radial_signs = [
        radial[0.5] < 0.0, radial[0.8] < 0.0, radial[1.35] > 0.0,
        radial[1.9] > 0.0, radial[2.5] < 0.0,
    ]
    nullclines = abs(radial[1.0]) < 1.0e-9 and abs(radial[2.0]) < 1.0e-9

    # The background layer is built here as well, so validate() and the scene
    # consume exactly the same geometry: same seeds, same cuts, same numbers.
    field_axes = build_axes()
    field_group = flow_field_group(field_axes)
    field_lines = list(field_group.field_lines_data)
    f_frame = flow.frame_rhs(field_axes, field_rhs())
    field_worst = 1.0
    for line in field_lines:
        for index in range(len(line.points) - 1):
            chord = line.points[index + 1] - line.points[index]
            length = float(np.linalg.norm(chord))
            if length <= 0.0:
                continue
            value = f_frame(0.5 * (line.points[index] + line.points[index + 1]))
            speed = float(np.linalg.norm(value))
            if speed <= 0.0:
                continue
            field_worst = min(field_worst, float(np.dot(chord / length, value / speed)))
    field_gap = min(
        (float(flow.polyline_distance(line.points, traj).min())
         for line in field_lines for traj in drawn_trajectories(field_axes)),
        default=0.0,
    )
    # A band exists only on pieces that pass the independent width window.
    # Streamlines outside it keep their subdued base stroke and still cover paper.
    field_widths = [
        flow.band_fwhm(
            line.period,
            max(float(np.linalg.norm(f_frame(line.points[index]))),
                float(np.linalg.norm(f_frame(line.points[index + 1])))),
        )
        for line in field_lines
        for index, allowed in enumerate(flow.band_gate(
            line, FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH
        ))
        if allowed
    ]
    field_state_speeds = [
        float(np.linalg.norm(field_rhs()(np.asarray(field_axes.p2c(point), dtype=float))))
        for line in field_lines for point in line.points
    ]
    field_frame_speeds = [
        float(np.linalg.norm(f_frame(point)))
        for line in field_lines for point in line.points
    ]
    paper_coverage = flow.coverage_report(
        paper_sample(field_axes), field_lines, reach=1.5 * max(FIELD_CELL),
        blank_radius=FIELD_ORIGIN_CLEARANCE,
    )

    checks = {
        "||x_A(0)|| < delta": a0 < DELTA,
        "A leaves the delta-ball": a_max > DELTA,
        "A never leaves the eps-ball": a_max < EPSILON,
        "A converges to the origin": float(np.linalg.norm(a.xy[-1])) < 0.06,
        "r_A strictly decreasing": bool(np.all(np.diff(a.r) < 0.0)),
        "delta < ||x_B(0)|| < eps": DELTA < b0 < EPSILON,
        "B crosses the eps-ball": b_max > EPSILON,
        "B settles on r = 2": float(np.max(np.abs(b_tail - 2.0))) < 1.0e-2,
        "B bounded, no divergence": b_max < 2.6,
        "eps > delta > 0": EPSILON > DELTA > 0.0,
        "polar and (u,v) integrations agree": max(dev_a, dev_b) < 1.0e-8,
        "two segments, strictly sequential": T0_A_MOVE < T0_A_RELEASE_END < T0_B_MOVE < T0_B_END,
        "A's moving point is gone before B appears": T0_A_RELEASE_END <= T0_B_MOVE,
        "only one moving point per segment": T_A_MOVE > 0.0 and T_B_MOVE > 0.0,
        "runtime is exactly 47 s": abs(TOTAL_RUNTIME - 47.0) < 1e-9 and abs(T0_END - 47.0) < 1e-9,
        "end hold >= 2 s": T_END_HOLD >= 2.0,
        "every segment is an exact number of frames": all(
            seconds == round(seconds * TARGET_FRAME_RATE) / TARGET_FRAME_RATE
            for _, seconds in SEGMENTS
        ),
        "written-out system == transformed field": dev_shown < 1.0e-12,
        "inverse screen map is exact": dev_inverse < 1.0e-12,
        "closed-form Jacobian == numeric Jacobian": dev_jac_form < 1.0e-9,
        "J @ aux rhs == screen rhs": dev_jac_field < 1.0e-9,
        "field is exactly zero at the origin": origin_norm == 0.0,
        "the origin carries no field ink": bool(
            min(float(np.linalg.norm(line.points[:, :2], axis=1).min())
                for line in field_lines) >= FIELD_ORIGIN_CLEARANCE
        ) if field_lines else False,
        "the drawn layer is non-empty": len(field_lines) > 0,
        "every drawn piece follows the transformed field": field_worst > 0.9,
        "no spiral is drawn as a closed orbit": not any(line.closed for line in field_lines),
        "every drawn point is inside the plot": bool(
            np.all(np.abs(np.concatenate([line.points for line in field_lines])[:, :2])
                   <= np.array(CLIP_HALF) + 1.0e-9)
        ) if field_lines else False,
        "the whole free plotting paper is reached": (
            paper_coverage["within reach"] >= 0.92
            and paper_coverage["holes beyond the blank disc"] == 0
        ),
        "no drawn crest is thinner than the drawing budget": bool(field_widths)
        and min(field_widths) >= FIELD_MIN_BAND_WIDTH,
        "no drawn crest is wider than the legibility budget": bool(field_widths)
        and max(field_widths) <= FIELD_MAX_BAND_WIDTH,
        "no drawn point runs below the readable direction speed": all(
            float(np.linalg.norm(field_rhs()(np.asarray(field_axes.p2c(point), dtype=float))))
            >= FIELD_DIRECTION_MIN_SPEED
            for line in field_lines for point in line.points
        ) if field_lines else False,
        "field rotates counter-clockwise where it is drawn": float(f_cross[readable].min()) > 0.0,
        "radial drift matches -r^2(r-1)(r-2)": radial_dev < 1.0e-9,
        "radial drift inward/outward by regime": all(radial_signs),
        "r = 1 and r = 2 are nullclines": nullclines,
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise ValueError("model validation failed: " + "; ".join(failed))

    return {
        "horizons": {
            "A t_end (r <= %.3f)" % A_R_END: A_T_END,
            "B approach t_end (r >= %.4f)" % B_SETTLE_R: B_T_APPROACH,
            "B t_end (settled + %.2f turns)" % B_TURNS: B_T_END,
            "limit cycle period": B_PERIOD,
        },
        "A": {
            "||x_A(0)||": a0,
            "delta exit t (aux)": a_delta_exit_t,
            "delta exit s (animation)": a.s_at(a_delta_exit_t),
            "max ||x_A||": a_max,
            "max ||x_A|| t (aux)": float(a.t_grid[int(a.norm.argmax())]),
            "final r_A": float(a.r[-1]),
            "final ||x_A||": float(np.linalg.norm(a.xy[-1])),
            "turns": a.turns,
            "arc length (state units)": float(a.arc_length[-1]),
            "polar vs (u,v) dev": dev_a,
        },
        "B": {
            "||x_B(0)||": b0,
            "eps exit t (aux)": b_eps_exit_t,
            "eps exit s (animation)": b.s_at(b_eps_exit_t),
            "eps exit s * B window (s)": b.s_at(b_eps_exit_t) * T_B_MOVE_TOTAL,
            "max ||x_B||": b_max,
            "final r_B": float(b.r[-1]),
            "max |r_B - 2| (2nd half)": float(np.max(np.abs(b_tail - 2.0))),
            "turns": b.turns,
            "arc length (state units)": float(b.arc_length[-1]),
            "polar vs (u,v) dev": dev_b,
        },
        "timeline": {
            "A moves [s]": (T0_A_MOVE, T0_A_MOVE + T_A_MOVE),
            "B moves [s]": (T0_B_MOVE, T0_B_END),
            "end hold [s]": (T0_B_END, T0_END),
            "total runtime (s)": TOTAL_RUNTIME,
            "end hold (s)": T_END_HOLD,
            "frames @ %d fps" % TARGET_FRAME_RATE: TOTAL_RUNTIME * TARGET_FRAME_RATE,
        },
        "system drawn on the axes": {
            "check points": len(formula_points),
            "written-out vs field dev": dev_shown,
            "inverse map dev": dev_inverse,
            "Jacobian (closed vs numeric)": dev_jac_form,
            "J @ aux vs field dev": dev_jac_field,
            "|x'| at origin": origin_norm,
            "radial rate r=0.5/0.8": (radial[0.5], radial[0.8]),
            "radial rate r=1.0 (nullcline)": radial[1.0],
            "radial rate r=1.35/1.9": (radial[1.35], radial[1.9]),
            "radial rate r=2.0 (nullcline)": radial[2.0],
            "radial rate r=2.5": radial[2.5],
            "radial vs -r^2(r-1)(r-2)": radial_dev,
            "min x1 x2' - x2 x1' (CCW, drawn)": float(f_cross[readable].min()),
            "min |x'| on that grid": round(float(f_mag[readable].min()), 4),
        },
        "background flow": {
            "seeds": len(field_group.field_seeds),
            "streamlines": len(field_lines),
            "pieces": len(field_group.family_members_with_points()),
            "closed (must be 0)": sum(1 for line in field_lines if line.closed),
            "arc length [frame]": (
                round(min((line.length for line in field_lines), default=0.0), 3),
                round(max((line.length for line in field_lines), default=0.0), 3),
            ),
            "worst tangent deviation": round(1.0 - field_worst, 6),
            "min gap to a drawn orbit": round(field_gap, 4),
            "band period [aux]": FIELD_PERIOD,
            "band clock [aux per s]": FIELD_RATE,
            "crest width guard [frame]": (FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH),
            "crest width drawn [frame]": (
                round(min(field_widths), 4), round(max(field_widths), 3)
            ),
            "frame speed guard [frame/aux]": (
                round(field_min_frame_speed(), 4), round(field_max_frame_speed(), 2)
            ),
            "frame speed drawn [frame/aux]": (
                round(min(field_frame_speeds), 4), round(max(field_frame_speeds), 3)
            ),
            "state speed guard [state/aux]": FIELD_DIRECTION_MIN_SPEED,
            "min drawn |x'| [state/aux]": round(min(field_state_speeds), 4),
            "paper within reach": paper_coverage["within reach"],
            "paper holes beyond equilibrium disc": paper_coverage["holes beyond the blank disc"],
            "|x'| range on a 0.2 grid": (
                round(float(f_mag.min()), 4), round(float(f_mag.max()), 4)
            ),
        },
    }


def print_report(report: dict) -> None:
    print("\n[lyapunov_asymptotic_local] model validation")
    for group, values in report.items():
        print(f"  {group}:")
        for name, value in values.items():
            print(f"    {name:<28} {value}")


# --------------------------------------------------------------------------- #
# Scene.
# --------------------------------------------------------------------------- #
class LyapunovAsymptoticLocal(Scene):
    """47 s, 4:3, white: eps/delta neighbourhoods and two sequential orbits."""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        print_report(validate())

        unit = UNIT                                         # frame units per state unit
        up_right = np.array([math.sqrt(0.5), math.sqrt(0.5), 0.0])
        down_right = np.array([math.sqrt(0.5), -math.sqrt(0.5), 0.0])
        half = math.sqrt(0.5)

        axes = build_axes()
        axis_arrows = VGroup(
            Arrow(axes.x_axis.get_start(), axes.x_axis.get_end(), buff=0, color=AXIS_COLOR,
                  stroke_width=AXIS_STROKE, tip_length=0.14, max_tip_length_to_length_ratio=0.02),
            Arrow(axes.y_axis.get_start(), axes.y_axis.get_end(), buff=0, color=AXIS_COLOR,
                  stroke_width=AXIS_STROKE, tip_length=0.14, max_tip_length_to_length_ratio=0.02),
        ).set_z_index(Z_AXES)
        axes.set_z_index(Z_AXES)

        # The live state readout is the only overlay: it sits in the upper-left
        # corner, over the empty corner of the plotting window (the orbit never
        # reaches that corner).  to_corner() would use the wrong frame height
        # here, so it is anchored on the real frame.
        readout = self.build_readout(A_COLOR)
        readout.scale(READOUT_SCALE)
        readout.move_to(
            np.array([
                -FRAME_W * 0.5 + READOUT_CORNER_BUFF + readout.width * 0.5,
                FRAME_H * 0.5 - READOUT_CORNER_BUFF - readout.height * 0.5,
                0.0,
            ])
        )
        px_per_unit = config.pixel_width / config.frame_width
        digit_px = readout[0][1].height * READOUT_SCALE * px_per_unit
        print_report({
            "live state readout (1440x1080)": {
                "scale": READOUT_SCALE,
                "digit height px": round(digit_px, 2),
                "block (w x h)": (round(readout.width, 3), round(readout.height, 3)),
                "block centre": tuple(round(float(c), 3) for c in readout.get_center()),
            }
        })
        self.check_in_frame("readout", readout)

        # Static geometric labels keep a small clear margin.  The subdued field
        # remains beneath the bold live readout for full-paper texture.
        x1_label = MathTex("x_1", color=AXIS_COLOR).scale(LABEL_SCALE)
        x1_label.next_to(axes.x_axis.get_end(), RIGHT, buff=0.06)
        x2_label = MathTex("x_2", color=AXIS_COLOR).scale(LABEL_SCALE)
        x2_label.next_to(axes.y_axis.get_end(), UP, buff=0.06)
        plot_origin = axes.c2p(0.0, 0.0)
        origin_dot = Dot(plot_origin, radius=ORIGIN_DOT_RADIUS, color=AXIS_COLOR)

        eps_label = MathTex(r"\varepsilon", color=EPS_COLOR).scale(LABEL_SCALE)
        eps_label.move_to(axes.c2p(EPSILON * half, EPSILON * half) + LABEL_OUTSET * up_right)
        delta_label = MathTex(r"\delta", color=DELTA_COLOR).scale(LABEL_SCALE)
        delta_label.move_to(axes.c2p(DELTA * half, -DELTA * half) + LABEL_OUTSET * down_right)

        a_marker = Circle(
            radius=INIT_MARKER_RADIUS, stroke_color=A_COLOR, stroke_width=MARKER_STROKE,
            fill_opacity=0.0
        ).move_to(axes.c2p(*TRAJ_A.xy[0]))
        a_label = MathTex("x_A(0)", color=A_COLOR).scale(LABEL_SCALE).next_to(
            a_marker, UR, buff=0.12)
        b_marker = Circle(
            radius=INIT_MARKER_RADIUS, stroke_color=B_COLOR, stroke_width=MARKER_STROKE,
            fill_opacity=0.0
        ).move_to(axes.c2p(*TRAJ_B.xy[0]))
        b_label = MathTex("x_B(0)", color=B_COLOR).scale(LABEL_SCALE).next_to(
            b_marker, UR, buff=0.12)
        for mob in (readout, x1_label, x2_label, eps_label, delta_label, a_label, b_label,
                    a_marker, b_marker):
            mob.set_z_index(Z_PANEL)
        origin_dot.set_z_index(Z_AXES)

        # 0.0 - 1.0 s: reference frame, the background layer and the equilibrium
        # are all in frame one.  The layer is added first and sits at z = -1, so
        # every later mobject (axes, balls, traces, points, markers) is over it.
        keep_out = (x1_label, x2_label, eps_label, delta_label, a_label, b_label)
        field = flow_field_group(axes, keep_out=keep_out)
        print_report({"background flow (drawn)": check_flow_field(axes, field, keep_out)})
        self.add(field, axes, axis_arrows, x1_label, x2_label, origin_dot)

        # One shared model-time clock drives both the field and the explicitly
        # mapped video-time intervals used by each trajectory.
        model_time = ValueTracker(0.0)
        field.add_updater(flow.field_updater(model_time))

        def advance(*animations, seconds: float, rate_func=linear) -> None:
            """Advance every clock-driven scene object on the shared timeline."""
            end = flow.model_time_at_video_second(
                model_time.get_value() / FIELD_RATE + seconds, FIELD_RATE
            )
            self.play(*animations, model_time.animate.set_value(end),
                      run_time=seconds, rate_func=rate_func)

        advance(seconds=T_AXES_HOLD)

        # 1.0 - 2.2 s: the eps-neighbourhood (Euclidean ball of radius eps).
        eps_ball = Circle(
            radius=EPSILON * unit,
            stroke_color=EPS_COLOR,
            stroke_width=EPS_STROKE,
            fill_color=WHITE,
            fill_opacity=OP_EPS_FILL,
        ).move_to(plot_origin).set_z_index(Z_AXES)
        advance(FadeIn(eps_ball), Write(eps_label), seconds=T_EPS_IN)
        advance(seconds=T_EPS_HOLD)

        # 2.2 - 4.1 s: the delta-neighbourhood, the safe initial-value set.
        # Only the dashed ring is visible on the circumference.
        delta_ball = Circle(
            radius=DELTA * unit,
            stroke_color=DELTA_COLOR,
            stroke_width=DELTA_STROKE,
            stroke_opacity=0.0,
            fill_color="#AFC9C3",
            fill_opacity=OP_DELTA_FILL,
        ).move_to(plot_origin).set_z_index(Z_AXES)
        delta_ring = DashedVMobject(
            Circle(radius=DELTA * unit, stroke_color=DELTA_COLOR, stroke_width=DELTA_STROKE),
            num_dashes=54,
            dashed_ratio=0.62,
        ).move_to(plot_origin).set_z_index(Z_AXES)
        advance(FadeIn(delta_ball), FadeIn(delta_ring), Write(delta_label), seconds=T_DELTA_IN)
        advance(seconds=T_DELTA_HOLD)

        # ---------------------------------------------------------------- A --
        # 4.1 - 6.0 s: the single initial condition A, inside the delta-ball.
        # The readout enters with it, already carrying A(0), so the panel never
        # shows a state before the orbit that state belongs to exists.
        self.set_readout(axes, axes.c2p(*TRAJ_A.xy[0]), A_COLOR)
        advance(FadeIn(a_marker), Write(a_label), FadeIn(readout), seconds=T_A_IN)
        advance(seconds=T_A_HOLD)

        a_full, a_trace, a_dot = self.build_orbit(axes, TRAJ_A, A_COLOR)
        # Re-adding the readout puts it after the trace in scene order, which is
        # what keeps it in the moving family: Scene.get_moving_mobjects returns
        # everything from the first updater-carrying mobject onwards and renders
        # the rest from a one-off snapshot, so a panel in front of the trace
        # would freeze at its first value.
        self.add(a_trace, readout)
        advance(FadeIn(a_dot), seconds=T_A_DOT)

        # 6.0 - 23.0 s: A alone in motion.
        self.drive(axes, a_full, a_trace, a_dot, model_time,
                   video_start=T0_A_MOVE, video_duration=T_A_MOVE)
        advance(seconds=T_A_MOVE)
        self.freeze(a_trace, a_dot)
        self.verify_readout(axes, "A", a_dot.get_center(), TRAJ_A.xy[0])

        # 23.0 - 27.0 s: the moving point leaves, A survives only as history.
        a_history = a_trace.copy().set_stroke(opacity=HISTORY_OPACITY)
        advance(
            FadeOut(a_dot),
            ReplacementTransform(a_trace, a_history),
            seconds=T_A_RELEASE,
        )
        advance(seconds=T_A_SETTLE)

        # ---------------------------------------------------------------- B --
        # 27.0 - 29.0 s: initial condition B, outside delta, inside eps.
        advance(FadeIn(b_marker), Write(b_label), seconds=T_B_IN)

        b_full, b_trace, b_dot = self.build_orbit(axes, TRAJ_B, B_COLOR)
        # B takes the panel over: the values are reset to B(0) and the digits
        # change to B's colour, at the moment B's own point is created.  Same
        # ordering rule as for A, so the readout survives B's trace too.
        self.set_readout(axes, b_dot.get_center(), B_COLOR)
        self.add(b_trace, readout)
        advance(FadeIn(b_dot), seconds=T_B_DOT)

        # 29.0 - 44.0 s: B alone in motion.  The last 0.9 s dissolves the point
        # while the trace keeps growing onto the r = 2 limit cycle; the clock is
        # piecewise linear so the speed does not change at the junction.
        self.drive(axes, b_full, b_trace, b_dot, model_time,
                   video_start=T0_B_MOVE, video_duration=T_B_MOVE_TOTAL)
        advance(seconds=T_B_MOVE)
        self.verify_readout(axes, "B", b_dot.get_center(), TRAJ_B.xy[0])
        advance(FadeOut(b_dot), seconds=T_B_FADE)
        self.freeze(b_trace, b_dot)
        self.verify_readout(axes, "B end", b_trace.get_end(), TRAJ_B.xy[0])

        # 44.0 - 47.0 s: still frame; the shared model-time clock is frozen.
        self.wait(T_END_HOLD)
        print_report({"background flow (frozen state)": {
            "band clock [model]": round(model_time.get_value(), 4),
            "clocked seconds": round(model_time.get_value() / FIELD_RATE, 3),
            "runtime (s)": TOTAL_RUNTIME,
        }})

    # ------------------------------------------------------------------ #
    def build_orbit(self, axes: Axes, traj: Trajectory, color: str) -> tuple[VMobject, VMobject, Dot]:
        """Immutable full curve, empty partial curve, and the state point.

        ``partial`` is added to the scene before ``dot`` so the point stays on
        top; the updater lives on ``partial`` because Manim treats everything
        from the first updater-carrying mobject onwards as "moving" and
        snapshots everything before it once per play.
        """
        full = VMobject(color=color, stroke_width=TRACE_STROKE).set_z_index(Z_TRACE)
        full.set_points_as_corners([axes.c2p(x, y) for x, y in traj.xy])
        start = full.get_start()
        partial = VMobject(color=color, stroke_width=TRACE_STROKE).set_z_index(Z_TRACE)
        partial.set_points_as_corners([start, start])
        dot = Dot(start, radius=STATE_DOT_RADIUS, color=color).set_z_index(Z_DOT)
        return full, partial, dot

    def drive(self, axes: Axes, full: VMobject, partial: VMobject, dot: Dot,
              model_time: ValueTracker, *, video_start: float,
              video_duration: float) -> None:
        """Map shared model time to one explicit video interval and drive one trace."""
        rest = full.get_start()

        def advance(mob: VMobject) -> None:
            fraction = flow.video_fraction_from_model_time(
                model_time.get_value(), rate=FIELD_RATE,
                video_start=video_start, video_duration=video_duration,
            )
            mob.pointwise_become_partial(full, 0.0, fraction)
            dot.move_to(mob.get_end() if mob.get_num_points() >= 4 else rest)
            self.set_readout(axes, dot.get_center())

        partial.add_updater(advance)

    def freeze(self, partial: VMobject, dot: Dot) -> None:
        partial.clear_updaters()
        dot.clear_updaters()

    def build_readout(self, color: str) -> VGroup:
        """Two fixed-width state lines, the only overlay on the picture."""
        self.state_numbers = VGroup(*(
            DecimalNumber(
                0.0,
                num_decimal_places=READOUT_DECIMALS,
                include_sign=True,
                color=color,
                font_size=DEFAULT_FONT_SIZE,
            )
            for _ in READOUT_TAGS
        ))
        rows = VGroup(*(
            VGroup(MathTex(tag, color=READOUT_TEXT_COLOR), number)
            .arrange(RIGHT, buff=READOUT_ROW_BUFF, aligned_edge=DOWN)
            for tag, number in zip(READOUT_TAGS, self.state_numbers)
        ))
        return rows.arrange(DOWN, aligned_edge=LEFT, buff=READOUT_ROW_BUFF)

    def set_readout(self, axes: Axes, point: np.ndarray, color: str | None = None) -> None:
        """Write the state behind a drawn screen point into the panel.

        The numbers are ``axes.p2c`` of the point itself - the very point the
        state dot is drawn at - so the panel is a reading of the picture and
        not a second trajectory, a second clock or a second integration.
        """
        x1, x2 = axes.p2c(point)
        self.state_numbers[0].set_value(float(x1))
        self.state_numbers[1].set_value(float(x2))
        if color is not None:
            self.state_numbers.set_color(color)

    def check_in_frame(self, name: str, *mobs: VMobject) -> None:
        """Fail the render if any of these is not wholly inside the picture."""
        half_w, half_h = self.camera.frame_width * 0.5, self.camera.frame_height * 0.5
        for mob in mobs:
            c = mob.get_center()
            if abs(c[0]) + mob.width * 0.5 > half_w or abs(c[1]) + mob.height * 0.5 > half_h:
                raise ValueError(
                    f"{name} leaves the frame: left {mob.get_left()[0]:.3f}, "
                    f"right {mob.get_right()[0]:.3f}, bottom {mob.get_bottom()[1]:.3f}, "
                    f"top {mob.get_top()[1]:.3f} vs frame {2 * half_w:.3f} x {2 * half_h:.3f}"
                )
        print_report({f"{name} (frame units)": {
            "frame": (round(2 * half_w, 4), round(2 * half_h, 4)),
            "box left/right": (round(mobs[0].get_left()[0], 3), round(mobs[0].get_right()[0], 3)),
            "box bottom/top": (round(mobs[0].get_bottom()[1], 3), round(mobs[0].get_top()[1], 3)),
            "width": tuple(round(m.width, 4) for m in mobs),
            "height": tuple(round(m.height, 4) for m in mobs),
        }})

    def verify_readout(self, axes: Axes, tag: str, point: np.ndarray, initial: np.ndarray) -> None:
        """Fail the render if the panel and the drawn point disagree.

        Called with the state point while it is still on screen and with the
        trace tip after it has dissolved - Manim restores a removed mobject to
        its pre-animation geometry when it cleans a ``FadeOut`` up, so after
        the last point has faded the panel has to be matched against the curve
        that is actually left on the picture.  It catches the three ways this
        panel can go wrong silently: an updater that never ran (the digits would
        still read their initial value), a wrong axis map, and a panel left in
        the static layer while the point moved on.
        """
        drawn = np.asarray(axes.p2c(point), dtype=float)
        shown = np.array([float(number.number) for number in self.state_numbers])
        if not np.allclose(shown, drawn, rtol=0.0, atol=1.0e-9):
            raise ValueError(f"{tag}: readout {shown} does not match drawn state {drawn}")
        if np.allclose(shown, initial, rtol=0.0, atol=1.0e-9):
            raise ValueError(f"{tag}: readout never left its initial value {initial}")
        print_report({f"readout after {tag}": {
            "drawn (x1, x2)": tuple(float(v) for v in drawn),
            "initial (x1, x2)": tuple(float(v) for v in initial),
            "shown, 3 decimals": tuple(round(float(v), READOUT_DECIMALS) for v in shown),
        }})