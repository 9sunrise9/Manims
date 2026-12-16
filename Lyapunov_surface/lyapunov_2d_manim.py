"""
2-D Lyapunov direct method, phase-plane animation (Slidev replacement asset)
============================================================================

Animated counterpart of the level-set sketch that sits in the left column of
Lecture2_3.pdf p.46:

* ONE gold **solid** dynamic boundary of the unscaled ``V(x) = x1^2 + x2^2``.
  Its level is ``V_edge(t) = (sqrt(V(x(t))) + 0.22)^2``: the state marker sits
  inside the boundary with fixed radial clearance, while V itself has no added
  constant or scaling factor; the curve has one faint broad glow underneath;
* one shared WHITE base on both sides of the boundary: the interior and the
  exterior start from the same canvas, and the only difference is a
  translucent, low-saturation shadow wash (#A29E96 at 0.22 opacity, about 9%
  darker than white) over the exterior of the moving boundary. The wash is an
  annulus reaching beyond every frame corner, so it reads as a shadow rather
  than a ring, and it is painted behind the cool-grey streamlines so they keep
  contrast;
* a **flowing background field** of the ACTUAL system
  ``f(x1, x2) = (-alpha*x1 - omega*x2, omega*x1 - alpha*x2)`` -- deliberately not
  ``-grad V``: the field shows the real motion, which here runs around the
  origin rather than straight at it.  It is drawn as **streamlines integrated
  from ``f``** with RK4 -- no arrows, no particles -- whose geometry is frozen
  the moment it is built and kept clear of the panel, the equilibrium and the
  trajectory.  A soft brightness band travels downstream on that geometry;
  its phase is ``tau(s)-t`` for the precomputed local travel-time coordinate,
  so every crest moves at the local speed ``|f|`` and no line translates;
* a **solid** magenta ``#C026A7`` state point riding the exact solution of a
  stable focus, wrapped in 2-3 restrained translucent soft glow disks whose size
  and opacity vary smoothly with the exact field speed;
* the whole past is kept as one low-opacity magenta prefix, and on top of it a
  gradient **tail** covers the last ``TAIL_WINDOW = 2.0`` units of SYSTEM time:
  bright and thick at the state, thin and almost transparent at the far end of
  the window, with the spatial length shrinking as the state slows;
* THREE dynamic numerical rows in the upper left -- ``x1(t)``, ``x2(t)`` and
  ``V(x(t))`` -- all off the same clock;
* the dynamic boundary is the ONLY Lyapunov contour: no fixed reference levels,
  value labels, crossing triggers or highlight pulses remain;

Why the tail is a window in system time, not in video time
-----------------------------------------------------------
The window is a fixed ``TAIL_WINDOW = 2.0`` of ODE system time.  Along the
orbit ``|f(x)| = OMEGA_S * |x|`` with ``OMEGA_S = sqrt(alpha^2 + omega^2)``, so

    arc(a -> b) = (OMEGA_S * R0 / alpha) * (exp(-alpha*a) - exp(-alpha*b)),

which is the integral of the exact speed: the same 2 units of system time are
several times longer at the start than near the equilibrium.  The tail therefore
shortens on its own, with no hand-tuned length curve.

Stable topology, so nothing flickers
------------------------------------
The tail is always exactly ``N_TAIL_SEGMENTS`` line segments.  Segment ``k``
spans the fixed pair of system times ``t - TAIL_WINDOW*(1 - k/N)`` and
``t - TAIL_WINDOW*(1 - (k+1)/N)`` (clipped at 0), so its endpoints are
exact states and consecutive segments share an endpoint exactly.  Stroke width
and opacity are functions of the segment AGE only -- never of the clock -- so the
gradient is smooth and cannot jump between frames.  The same holds for the glow:
its radius and opacity are smooth functions of the exact speed.

The background field is frozen geometry with one smooth degree of freedom
---------------------------------------------------------------------
Each streamline is integrated from ``f`` with RK4 once, split into pieces of
roughly ``FIELD_ARC_MIN..FIELD_ARC_MAX`` of arc length, and never touched again:
the pieces keep their endpoints for the whole video, so nothing about the
geometry can flicker, jump or translate.  At each vertex the cumulative
travel-time coordinate is precomputed with trapezoidal integration of
``d tau = ds / |f(x)|``; it is interpolated at piece centers each frame.  The
band phase is ``(tau(s) - t - phase_line) / FIELD_BAND_TRAVEL_TIME``, so each
crest follows ``tau(s) = t + phase_line + k*period`` and therefore has local
arc speed ``ds/dt = |f(x)|``.  Golden-stride phase offsets keep lines out of
sync.  The cosine-power profile is smooth, and each finite line is smoothly
faded over ``FIELD_FADE`` of arc length at both drawn ends.

Everything dynamic is driven by ONE ValueTracker holding system time t -- the
state, the tail, the readout and the band of the background field alike.

Usage
-----
    manim --format mp4 lyapunov_2d_manim.py Lyapunov2D

    LYAPUNOV_PREVIEW=1 manim -p lyapunov_2d_manim.py Lyapunov2D

The default render produces the 1440x1080 @ 30 fps delivery spec (30 s: 28.5 s
of linear motion plus a 1.5 s frozen final frame).  The preview environment
variable selects a cheap 720x540 @ 15 fps render.
"""


from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manim import *

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ---------------------------------------------------------------------------
# Render settings -- the deliverable spec, not a CLI guess
# ---------------------------------------------------------------------------
PREVIEW = film_utils.preview_enabled("LYAPUNOV_PREVIEW")
if PREVIEW:
    config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P720_540_15
else:
    config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P1440_1080_30
config.background_color = WHITE
# crisp, small H.264: the thin gold contour must not ring on the white background
config.video_encoder_options = dict(film_utils.H264_SLOW)
# Pin the visible scene width; the camera derives the height from the 4:3 pixel
# aspect.  This makes one scene unit a fixed 1440/11.8 = 122.0 px at delivery
# resolution, independently of any CLI quality flag.
config.frame_width = 11.8

# ---------------------------------------------------------------------------
# Model parameters -- single source of truth for the analytic demo
#     x1' = -alpha*x1 - omega*x2 ,  x2' = omega*x1 - alpha*x2
#     x(t) = r0*exp(-alpha*t) * [cos(omega*t + phi0), sin(omega*t + phi0)]
#     V(x) = x1^2 + x2^2 = |x|^2 ,  Vdot = -2*alpha*V < 0  (x != 0)
#
# The displayed Lyapunov function remains V=x1^2+x2^2.  The dynamic boundary
# uses V_edge(t)=(sqrt(V(x(t))) + BOUNDARY_CLEARANCE)^2, so its radius exceeds
# the state radius by a fixed clearance without changing V itself.
# ---------------------------------------------------------------------------
ALPHA = 0.14  # radial contraction rate
OMEGA = 0.85  # angular rate, counter-clockwise
R0 = 2.70  # |x(0)| -- the opening state radius
PHI0 = -np.pi / 4  # initial phase -> right/lower quadrant
T_END = 21.5  # system time reached at the end of the motion

#: the arrow is painted just under the solid marker, so its first R_DOT of
#: shaft is covered by the dot and the disc never reads as crossed by a line
Z_LOCAL_ARROW = 7.5
LOCAL_ARROW_LENGTH = 0.34
LOCAL_ARROW_OPACITY = 0.72
LOCAL_ARROW_STROKE_WIDTH = 2.8
BOUNDARY_CLEARANCE = 0.22






#: |f(x)| = OMEGA_S |x| on every orbit (A^T A = (alpha^2 + omega^2) I), so the
#: exact arc length of the spiral is available in closed form
OMEGA_S = float(np.hypot(ALPHA, OMEGA))

# ---------------------------------------------------------------------------
# Style.  Manim turns stroke_width into px as  width * pixel_width / 1080, so at
# 1440x1080 one unit of stroke_width is 1.333 px and one scene unit is 122.0 px.
# ---------------------------------------------------------------------------
C_AXIS = film_utils.AXIS_INK
C_STATE = film_utils.MAGENTA  # the state, its history and its gradient tail
C_CURVE = "#D39A24"  # the active Lyapunov level curve
C_FIELD = film_utils.SLATE  # slate grey-blue: background flow, neither gold nor magenta
C_SHADE = "#A29E96"  # the exterior shadow only: a muted warm-neutral grey
C_TEXT = "#2B2B2B"

W_AXIS = 2.5  # 3.3 px -- the axes stay lighter than the curve
W_CURVE = 4.2  # 5.6 px -- the crisp gold curve
W_CURVE_GLOW = 18.0  # 24 px, painted UNDER the curve at OP_CURVE_GLOW
OP_CURVE_GLOW = 0.16  # one very faint broad halo, nothing more

W_HISTORY = 2.4  # 3.2 px -- the whole past, kept faint
OP_HISTORY = 0.22
W_TAIL_NEAR = 5.6  # 7.5 px at the state end of the gradient window
W_TAIL_FAR = 1.7  # 2.3 px at the far end of the window
OP_TAIL_NEAR = 1.0
OP_TAIL_FAR = 0.12
#: exponent of the age profile; < 1 keeps the near half of the window clearly
#: thicker and brighter instead of fading immediately
TAIL_GRADIENT_GAMMA = 0.85

R_DOT = 0.107  # 26 px diameter at 122 px per scene unit
W_DOT_RIM = 1.6  # 2.1 px magenta rim, so the solid marker keeps a defined edge
R_ORIGIN = 0.033  # 8 px equilibrium marker

#: soft glow around the state: concentric translucent disks of the state colour.
#: Radii grow and opacity falls outwards, which stacks into a radial falloff
#: without a shader; every layer stays far below opaque so nothing reads neon.
GLOW_RADII = (1.00, 1.95, 3.15)  # x R_DOT
GLOW_OPACITIES = (0.30, 0.15, 0.075)
GLOW_RADIUS_GAIN = 0.30  # widest glow at the opening speed, tightest at the end
GLOW_OPACITY_GAIN = 0.25
GLOW_OPACITY_FLOOR = 0.75  # opacity multiplier at zero speed

FONT_AXIS = 48  # 36 px tall glyphs -- the axis names have to read from the back row
FONT_READOUT = 38  # the live rows
#: The exterior wash is the only departure from the shared white base, so it is
#: tuned by saturation and translucency alone: C_SHADE is a warm-neutral grey
#: (channel spread 12/255, i.e. achromatic for practical purposes) and the
#: opacity stays low enough that white reads through it.  At 0.22 the composite
#: on white is about (234,234,232): roughly 9% darker than the interior base,
#: which reads as a shadow on a classroom screen without ever becoming a fill.
SHADE_OPACITY = 0.22

#: Axes draws its arrow tip this far past the end of each range
AXIS_TIP_WIDTH = 0.16

# ---------------------------------------------------------------------------
#
# The layer is a FLOW field, not a quiver plot.  Its streamlines are integrated
# once, with RK4 on f itself, from the seeds below, and are never touched again.
# Precomputed tau(s)=integral ds/|f| makes the traveling profile's phase
# tau(s)-t, so every crest moves downstream at local |f|; line geometry never
# translates.  Bands carry distinct fixed phase offsets and fade smoothly at
# both drawn ends of each finite line.
# ---------------------------------------------------------------------------
#: the faint line that is always there, and the extra ink a band crest adds
OP_FIELD_BASE = 0.13
OP_FIELD_BAND = 0.26  # a crest reads 0.39, well inside the subdued budget
W_FIELD_BASE = 1.4  # 1.9 px at delivery resolution
W_FIELD_BAND = 1.3  # a crest draws 3.6 px: a soft band, not a hard stripe

FIELD_BAND_TRAVEL_TIME = 1.0  # system-time units between crests on each line
FIELD_BAND_GAMMA = 1.0
#: arc length over which a line fades in and out at each of its drawn ends
FIELD_FADE = 0.60

#: The seeds: one quadrant of a symmetric grid, each point nudged by a
#: deterministic irrational-stride jitter and mirrored into all four quadrants.
FIELD_SEED_HALF_X = 4.55
FIELD_SEED_HALF_Y = 3.60
FIELD_SEED_CELL_X = 2.60
FIELD_SEED_CELL_Y = 1.55
#: how far a seed may wander, so the pattern never reads as a lattice
FIELD_JITTER = 0.26
#: an irrational stride: deterministic, and never repeating over the grid
FIELD_GOLDEN = 0.6180339887498949
#: Every drawn point -- and every seed -- stays outside these: the live numbers,
#: the equilibrium and its glow, and the drawn trajectory.  A streamline that
#: would break one of them is cut there, which keeps the cut fixed in space.
FIELD_CLEAR_PANEL = 0.25  # keep the flow off the live numbers
FIELD_CLEAR_ORIGIN = 1.35  # and off the equilibrium marker, its glow and the knot
FIELD_CLEAR_ORBIT = 0.42  # and off the trajectory itself
FIELD_CLEAR_NEIGHBOUR = 0.60  # and keep the seeds from doubling up
#: and inside this box, which FIELD_FADE leaves clear inside the frame
FIELD_CLIP_HALF_X = 5.25
FIELD_CLIP_HALF_Y = 3.80

#: The integration itself: RK4 on f, one step per arc-length target.  The target
#: arc length follows the chord error a drawn piece may carry, so the tightest
#: turns are sampled finely and the straight far field coarsely.
FIELD_SAGITTA = 0.004  # scene units, half a pixel at delivery resolution
FIELD_ARC_MIN = 0.10
FIELD_ARC_MAX = 0.18
FIELD_TAU_MIN = 1.0e-4  # guards on the system-time step, never reached here
FIELD_TAU_MAX = 0.5
FIELD_MAX_STEPS = 4000  # a runaway guard; no streamline comes near it

# ---------------------------------------------------------------------------
# Painting order.  The background vector field sits below everything that moves;
# every other element keeps the z-index the rest of the file already uses.
# ---------------------------------------------------------------------------
Z_FIELD = -1


# ---------------------------------------------------------------------------
# The live panel, anchored by the upper-left corner of its first row in the
# free corner above the opening contour.  What it reads at t = 0, when
# x(0) = r0*[cos(phi0), sin(phi0)] = [1.9092, -1.9092]:
#
#     x_1(t)= 1.9092
#     x_2(t)=-1.9092
#     V(x(t))=7.2900
#
# READOUT_ANCHOR puts the panel inside the 11.8 x 8.85 unit frame with a margin
# of 0.35 units on the left and 0.33 units on top.
# ---------------------------------------------------------------------------
READOUT_ANCHOR = np.array([-5.55, 4.10, 0.0])
READOUT_ROW_GAP = 0.14
DIGIT_BUFF = 0.035

#: (label, decimal places, signed) for every row of the panel.  The two state
#: rows reserve a sign slot so their digits never shift; the V row is positive
#: for the whole video (r(t) > 0), so a reserved slot there would only make the
#: panel wider.
READOUT_ROWS = (
    (r"x_1(t)=", 4, True),
    (r"x_2(t)=", 4, True),
    (r"V(x(t))=", 4, False),
)

# ---------------------------------------------------------------------------
# The gradient tail.  TAIL_WINDOW is a fixed window of SYSTEM time, so the
# spatial length is the integral of the exact speed and shrinks as the state
# slows; N_TAIL_SEGMENTS is fixed, so the topology never changes.
# ---------------------------------------------------------------------------
TAIL_WINDOW = 2.0  # system-time units behind the state
N_TAIL_SEGMENTS = 56  # ~9 px per segment at the longest, far from the origin

#: the age of every tail segment: 1 at the far end of the window, 0 at the state
TAIL_AGES = np.linspace(1.0, 0.0, N_TAIL_SEGMENTS)

#: samples per drawn history polyline
HISTORY_SAMPLES = 257

# ---------------------------------------------------------------------------
# Layout.  Manim maps scene units isotropically, so the contour stays circular
# in the 4:3 frame.  The ranges are symmetric on purpose: an Axes is centred on
# the midpoint of its ranges, so asymmetric ranges would silently displace the
# origin and break the concentricity of the contour and the spiral.
# ---------------------------------------------------------------------------
ORIGIN = np.array([0.0, 0.0, 0.0])
X_RANGE = (-4.90, 4.90)
Y_RANGE = (-3.75, 3.75)

# ---------------------------------------------------------------------------
# Video timeline [s].  No opening act: frame 0 already shows the full opening
# composition, the motion runs over the first 28.5 s, the last 1.5 s are frozen.
# ---------------------------------------------------------------------------
S_MOVE = 28.5  # t: 0 -> T_END, linear
S_HOLD = 1.5  # frozen final frame for classroom discussion


# ---------------------------------------------------------------------------
# Analytic helpers
# ---------------------------------------------------------------------------
def radius_at(t):
    """|x(t)| -- the state radius; the drawn boundary adds BOUNDARY_CLEARANCE."""
    return R0 * np.exp(-ALPHA * np.asarray(t, dtype=float))


def state_at(t: float) -> np.ndarray:
    """Closed-form state x(t), in scene coordinates."""
    radius, angle = radius_at(t), OMEGA * float(t) + PHI0
    return ORIGIN + radius * np.array([np.cos(angle), np.sin(angle), 0.0])


def speed_at(t: float) -> float:
    """|f(x(t))| = OMEGA_S |x(t)| -- the exact speed along the orbit."""
    return OMEGA_S * radius_at(t)


def v_at(t) -> float:
    """V(x(t)) = x1^2 + x2^2 = r(t)^2 -- the unscaled quadratic the panel prints.

    Vdot = -2*alpha*V for exactly this V, and it stays strictly positive for
    every t <= T_END because the state only approaches the equilibrium.
    """
    radius = radius_at(t)
    return radius * radius


def boundary_v_at(t: float) -> float:
    """V_edge(t) = (sqrt(V(x(t))) + clearance)^2."""
    return (np.sqrt(v_at(t)) + BOUNDARY_CLEARANCE) ** 2


def boundary_radius_at(t) -> float:
    """Solve V(x)=V_edge(t) for the radius of the dynamic boundary."""
    return np.sqrt(boundary_v_at(t))


def system_time_at(elapsed: float) -> float:
    """System time shown at `elapsed` video seconds: linear, then frozen."""
    if elapsed >= S_MOVE:
        return T_END
    return T_END * float(elapsed) / S_MOVE


def trail_length_at(t: float) -> float:
    """Arc length of the spiral from the initial state to system time t.

    |f(x)| = OMEGA_S |x(t)| along the orbit, hence
    arc(t) = (OMEGA_S R0 / alpha) * (1 - exp(-alpha t)) exactly.
    """
    return (OMEGA_S * R0 / ALPHA) * (1.0 - np.exp(-ALPHA * float(t)))


# ---------------------------------------------------------------------------
# Soft glow: a smooth, bounded function of the exact field speed
# ---------------------------------------------------------------------------
def glow_strength(t: float) -> float:
    """Glow intensity in [0, 1]: the exact speed relative to the opening speed.

    It is exactly 1 at t = 0 and exp(-alpha t) later on, so the glow shrinks
    smoothly and never jumps; only the amplitude changes, never the hue.
    """
    return min(1.0, max(0.0, speed_at(t) / (OMEGA_S * R0)))


def glow_radius_factor(t: float) -> float:
    """Radius multiplier of every glow disk, between 1 and 1 + GLOW_RADIUS_GAIN."""
    return 1.0 + GLOW_RADIUS_GAIN * glow_strength(t)


def glow_opacity_factor(t: float) -> float:
    """Opacity multiplier of every glow disk, from 0.75 up to 1.25."""
    return GLOW_OPACITY_FLOOR + (1.0 + GLOW_OPACITY_GAIN - GLOW_OPACITY_FLOOR) * glow_strength(t)


# ---------------------------------------------------------------------------
# The trajectory: a low-opacity prefix over the whole past, and the gradient
# tail over the last TAIL_WINDOW units of system time
# ---------------------------------------------------------------------------
def history_points(t: float) -> np.ndarray:
    """Exact samples of the past {x(tau) : 0 <= tau <= t}, oldest first."""
    times = np.linspace(0.0, max(float(t), 0.0), HISTORY_SAMPLES)
    return np.array([state_at(float(tau)) for tau in times])


def tail_time_bounds(t: float) -> tuple[float, float]:
    """(start, end) of the gradient window, in system time."""
    end = float(t)
    return max(0.0, end - TAIL_WINDOW), end


def tail_segment_times(t: float) -> np.ndarray:
    """The N_TAIL_SEGMENTS + 1 exact system times behind the state.

    The grid is a fixed fraction of TAIL_WINDOW, so the window slides without
    ever re-partitioning itself; times before the initial state are clipped to
    zero, which leaves the far segments shorter, never differently placed.
    """
    ages = np.linspace(1.0, 0.0, N_TAIL_SEGMENTS + 1)
    return np.clip(float(t) - TAIL_WINDOW * ages, 0.0, None)


def tail_segment_points(t: float) -> list[np.ndarray]:
    """One exact 2-point block per tail segment, shared end to end."""
    times = tail_segment_times(t)
    points = [state_at(float(tau)) for tau in times]
    return [np.array([points[k], points[k + 1]]) for k in range(N_TAIL_SEGMENTS)]


def tail_widths() -> np.ndarray:
    """Stroke width of every tail segment, thickest at the state end."""
    return W_TAIL_NEAR + (W_TAIL_FAR - W_TAIL_NEAR) * TAIL_AGES**TAIL_GRADIENT_GAMMA


def tail_opacities() -> np.ndarray:
    """Opacity of every tail segment, brightest at the state end."""
    return OP_TAIL_NEAR + (OP_TAIL_FAR - OP_TAIL_NEAR) * TAIL_AGES**TAIL_GRADIENT_GAMMA


def tail_length_at(t: float) -> float:
    """Spatial length of the gradient window: the integral of the exact speed."""
    start, end = tail_time_bounds(t)
    return trail_length_at(end) - trail_length_at(start)


# ---------------------------------------------------------------------------
# The background field, and the trajectory it has to stay out of the way of.
# Only the band's brightness depends on the clock; the field's geometry and the
# orbit are both constants of the model.
# ---------------------------------------------------------------------------
def field_at(point) -> np.ndarray:
    """The system itself, f(x) = A x -- NOT -grad V.

    -grad V would be radial and would point straight at the equilibrium, which
    is exactly what this linear focus does NOT do: omega dominates alpha, so the
    flow runs around the origin while it shrinks.  Integrating the real f is
    what makes the streamlines and the drawn trajectory agree.
    """
    x_1, x_2 = float(point[0]), float(point[1])
    return np.array(
        [
            -ALPHA * x_1 - OMEGA * x_2,
            OMEGA * x_1 - ALPHA * x_2,
            0.0,
        ]
    )


#: the whole spiral, sampled once: a constant of the model, not a per-frame thing
ORBIT = np.array([state_at(float(t)) for t in np.linspace(0.0, T_END, HISTORY_SAMPLES)])


def distance_to_orbit(point) -> float:
    """Shortest distance from a point to the drawn trajectory.

    Measured against the drawn *segments*, not only their vertices, so the
    number is the true gap and not a sampling artefact.
    """
    offset = np.asarray(point, dtype=float) - ORBIT[:-1]
    direction = ORBIT[1:] - ORBIT[:-1]
    squared = np.sum(direction**2, axis=1)
    along = np.clip(
        np.sum(offset * direction, axis=1) / np.where(squared > 0, squared, 1.0), 0.0, 1.0
    )
    return float(np.min(np.linalg.norm(offset - along[:, None] * direction, axis=1)))


def _field_jitter(step: int) -> np.ndarray:
    """Two deterministic offsets in [-1, 1), one irrational stride apart."""
    first = (step * FIELD_GOLDEN) % 1.0
    second = (step * FIELD_GOLDEN + FIELD_GOLDEN) % 1.0
    return np.array([2.0 * first - 1.0, 2.0 * second - 1.0])


def field_panel_box(panel) -> tuple[float, float, float, float]:
    """(left, right, bottom, top) of the live panel: the one thing never to cross."""
    points = np.array(panel.get_all_points())
    return (
        float(points[:, 0].min()),
        float(points[:, 0].max()),
        float(points[:, 1].min()),
        float(points[:, 1].max()),
    )


def field_seed_bases(panel) -> np.ndarray:
    """Where the streamlines start: a sparse, balanced, fixed set of seeds.

    One quadrant of a symmetric grid, each point nudged by an irrational-stride
    jitter and then mirrored into all four quadrants, so the pattern is
    non-mechanical yet symmetric about both axes.  A point that would crowd the
    panel, the equilibrium or the trajectory is dropped rather than moved, so the
    clutter can never creep onto what the audience has to read.  The result is a
    pure function of the panel: the same seeds in every render, every frame.
    """
    left, right, bottom, top = field_panel_box(panel)
    # cell centres, half a cell off the axes: no seed is centred on a line
    grid_x = np.arange(0.0, FIELD_SEED_HALF_X, FIELD_SEED_CELL_X) + 0.5 * FIELD_SEED_CELL_X
    grid_y = np.arange(0.0, FIELD_SEED_HALF_Y, FIELD_SEED_CELL_Y) + 0.5 * FIELD_SEED_CELL_Y
    bases: list[np.ndarray] = []
    for index_x, centre_x in enumerate(grid_x):
        for index_y, centre_y in enumerate(grid_y):
            offset = FIELD_JITTER * _field_jitter(index_x * grid_y.size + index_y)
            for mirror_x, mirror_y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                base = np.array(
                    [
                        mirror_x * (centre_x + offset[0]),
                        mirror_y * (centre_y + offset[1]),
                        0.0,
                    ]
                )
                if left - FIELD_CLEAR_PANEL < base[0] < right + FIELD_CLEAR_PANEL and (
                    bottom - FIELD_CLEAR_PANEL < base[1] < top + FIELD_CLEAR_PANEL
                ):
                    continue  # on the live numbers
                if float(np.hypot(base[0], base[1])) <= FIELD_CLEAR_ORIGIN:
                    continue  # on the equilibrium marker
                if distance_to_orbit(base) <= FIELD_CLEAR_ORBIT:
                    continue  # on the trajectory
                if any(
                    float(np.linalg.norm(base[:2] - kept[:2])) <= FIELD_CLEAR_NEIGHBOUR
                    for kept in bases
                ):
                    continue  # crowding a seed that is already there
                bases.append(base)
    return np.array(bases)


# ---------------------------------------------------------------------------
# Streamlines: the integral curves of f, integrated once with RK4 and then
# frozen.  Every step is taken on f itself -- never on a hand-drawn spiral and
# never on -grad V -- so what the picture shows is where the states of this
# system actually go.
# ---------------------------------------------------------------------------
def _field_rk4(point: np.ndarray, tau_step: float) -> np.ndarray:
    """One classical RK4 step of dx/dtau = f(x)."""
    k1 = field_at(point)
    k2 = field_at(point + 0.5 * tau_step * k1)
    k3 = field_at(point + 0.5 * tau_step * k2)
    k4 = field_at(point + tau_step * k3)
    return point + (tau_step / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def _field_may_be_drawn(point: np.ndarray, box: tuple) -> bool:
    """Whether this point may be drawn: inside the frame, clear of what matters.

    Every rule is a property of the plane alone, so the point where a streamline
    gets cut is fixed too: nothing about the cut can move from frame to frame.
    """
    x_1, x_2 = float(point[0]), float(point[1])
    if not (-FIELD_CLIP_HALF_X < x_1 < FIELD_CLIP_HALF_X):
        return False
    if not (-FIELD_CLIP_HALF_Y < x_2 < FIELD_CLIP_HALF_Y):
        return False
    if float(np.hypot(x_1, x_2)) <= FIELD_CLEAR_ORIGIN:
        return False
    left, right, bottom, top = box
    if left - FIELD_CLEAR_PANEL < x_1 < right + FIELD_CLEAR_PANEL and (
        bottom - FIELD_CLEAR_PANEL < x_2 < top + FIELD_CLEAR_PANEL
    ):
        return False
    return distance_to_orbit(point) > FIELD_CLEAR_ORBIT


def _field_branch(seed: np.ndarray, direction: float, box: tuple) -> list[np.ndarray]:
    """One arm of a streamline: downstream (+1) or upstream (-1) of the seed.

    The system-time step is chosen so that one step covers the arc length that
    keeps the chord error of the drawn polyline at FIELD_SAGITTA, clamped to
    FIELD_ARC_MIN..FIELD_ARC_MAX: so the tight inner turns are sampled finely,
    the open outer field coarsely, and the drawn pieces stay the same length
    whatever the seed is.
    """
    current = np.asarray(seed, dtype=float)
    points = [current]
    for _ in range(FIELD_MAX_STEPS):
        speed = float(np.linalg.norm(field_at(current)))
        if speed <= 0.0:
            break
        radius = float(np.hypot(current[0], current[1]))
        target = float(
            np.clip(
                np.sqrt(8.0 * radius * FIELD_SAGITTA), FIELD_ARC_MIN, FIELD_ARC_MAX
            )
        )
        tau_step = direction * float(np.clip(target / speed, FIELD_TAU_MIN, FIELD_TAU_MAX))
        following = _field_rk4(current, tau_step)
        if not _field_may_be_drawn(following, box):
            break
        points.append(following)
        current = following
    return points


@dataclass(frozen=True, eq=False)
class Streamline:
    """One frozen integral curve with smooth local-speed travel coordinates."""

    seed: np.ndarray
    points: np.ndarray
    arc: np.ndarray
    travel_time: np.ndarray
    inverse_speed: np.ndarray
    phase: float

    @property
    def length(self) -> float:
        return float(self.arc[-1])

    @property
    def travel_span(self) -> float:
        return float(self.travel_time[-1])

    @property
    def middles(self) -> np.ndarray:
        return 0.5 * (self.arc[:-1] + self.arc[1:])


def field_streamlines(panel) -> tuple[Streamline, ...]:
    """Integrate fixed lines from f once; precompute local travel-time coordinates."""
    box = field_panel_box(panel)
    lines: list[Streamline] = []
    for seed in field_seed_bases(panel):
        downstream = _field_branch(seed, +1.0, box)
        upstream = _field_branch(seed, -1.0, box)
        points = np.array(list(reversed(upstream)) + downstream[1:])
        if len(points) < 3:
            continue
        arc = np.concatenate(
            [[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        )
        speeds = np.linalg.norm(np.asarray([field_at(point) for point in points]), axis=1)
        inverse_speed = 1.0 / speeds
        delta_tau = 0.5 * np.diff(arc) * (inverse_speed[:-1] + inverse_speed[1:])
        travel_time = np.concatenate(([0.0], np.cumsum(delta_tau)))
        lines.append(
            Streamline(
                seed=np.asarray(seed, dtype=float),
                points=points,
                arc=arc,
                travel_time=travel_time,
                inverse_speed=inverse_speed,
                phase=FIELD_GOLDEN * len(lines) * FIELD_BAND_TRAVEL_TIME,
            )
        )
    return tuple(lines)


# The profile uses precomputed tau(s)=integral ds/|f|, so each crest travels at
# the actual local speed of the system without moving the fixed line geometry.
def field_phase_offset(line: Streamline) -> float:
    """This line's system-time phase offset, distinct for every line."""
    return float(line.phase)


def field_travel_times(line: Streamline, arc_lengths) -> np.ndarray:
    """Evaluate smooth tau(s), integrating linearly varying 1/|f| per segment."""
    arc = np.clip(np.asarray(arc_lengths, dtype=float), 0.0, line.length)
    index = np.clip(np.searchsorted(line.arc, arc, side="right") - 1, 0, len(line.arc) - 2)
    segment = line.arc[index + 1] - line.arc[index]
    fraction = (arc - line.arc[index]) / segment
    inverse_start = line.inverse_speed[index]
    inverse_delta = line.inverse_speed[index + 1] - inverse_start
    return line.travel_time[index] + segment * (
        inverse_start * fraction + 0.5 * inverse_delta * fraction * fraction
    )


def field_travel_time(line: Streamline, arc_length: float) -> float:
    """Evaluate precomputed tau(s)=integral ds/|f| along the fixed polyline."""
    return float(field_travel_times(line, float(arc_length)))


def field_crest_arc_length(line: Streamline, t_value: float, label: int = 0) -> float:
    """Invert smooth tau(s)=t+phase+k*period to locate one moving crest."""
    target = (
        float(t_value)
        + field_phase_offset(line)
        + int(label) * FIELD_BAND_TRAVEL_TIME
    )
    target = float(np.clip(target, line.travel_time[0], line.travel_time[-1]))
    index = int(
        np.clip(np.searchsorted(line.travel_time, target, side="right") - 1, 0, len(line.arc) - 2)
    )
    segment = float(line.arc[index + 1] - line.arc[index])
    delta_tau = target - float(line.travel_time[index])
    inverse_start = float(line.inverse_speed[index])
    inverse_delta = float(line.inverse_speed[index + 1] - inverse_start)
    average_inverse_speed = delta_tau / segment
    if abs(inverse_delta) <= 1.0e-12 * inverse_start:
        fraction = average_inverse_speed / inverse_start
    else:
        fraction = (
            2.0 * average_inverse_speed
            / (inverse_start + np.sqrt(
                inverse_start * inverse_start + 2.0 * inverse_delta * average_inverse_speed
            ))
        )
    return float(line.arc[index] + segment * np.clip(fraction, 0.0, 1.0))


def field_band_crest(line: Streamline, arc_lengths, t_value: float) -> np.ndarray:
    """Soft periodic brightness profile moving at the actual local flow speed."""
    tau = field_travel_times(line, arc_lengths)
    phase = (tau - float(t_value) - field_phase_offset(line)) / FIELD_BAND_TRAVEL_TIME
    return ((1.0 + np.cos(2.0 * np.pi * phase)) / 2.0) ** FIELD_BAND_GAMMA


def field_endpoint_envelope(arc_lengths, length: float) -> np.ndarray:
    """0 at both drawn ends of a line, 1 well inside, C1 everywhere.

    A smoothstep over FIELD_FADE of arc length, so a line that had to be cut
    short tapers away instead of stopping dead -- and, being a function of the
    arc length alone, it cannot flicker either.
    """
    arc = np.asarray(arc_lengths, dtype=float)
    ramp = np.clip(np.minimum(arc, float(length) - arc) / FIELD_FADE, 0.0, 1.0)
    return ramp * ramp * (3.0 - 2.0 * ramp)


def field_width_at(line: Streamline, arc_length: float, t_value: float) -> float:
    """Stroke width of the line at one arc length: the crest draws it thicker."""
    crest = float(field_band_crest(line, [arc_length], t_value)[0])
    envelope = float(field_endpoint_envelope([arc_length], line.length)[0])
    return float(W_FIELD_BASE + W_FIELD_BAND * crest * envelope)


def field_opacity_at(line: Streamline, arc_length: float, t_value: float) -> float:
    """Stroke opacity of the line at one arc length: crest on a faded-out base."""
    crest = float(field_band_crest(line, [arc_length], t_value)[0])
    envelope = float(field_endpoint_envelope([arc_length], line.length)[0])
    return float(min(1.0, envelope * (OP_FIELD_BASE + OP_FIELD_BAND * crest)))


def field_stroke_arrays(line: Streamline, t_value: float) -> tuple[np.ndarray, np.ndarray]:
    """Per-frame stroke state on the fixed streamline pieces."""
    middles = line.middles
    crest = field_band_crest(line, middles, t_value)
    envelope = field_endpoint_envelope(middles, line.length)
    widths = W_FIELD_BASE + W_FIELD_BAND * crest * envelope
    opacities = np.minimum(1.0, envelope * (OP_FIELD_BASE + OP_FIELD_BAND * crest))
    return widths, opacities


def field_points_at(line: Streamline, arc_lengths) -> np.ndarray:
    """Points on the frozen polyline at the given arc lengths (clipped to it)."""
    arc = np.clip(np.atleast_1d(np.asarray(arc_lengths, dtype=float)), 0.0, line.length)
    index = np.clip(np.searchsorted(line.arc, arc, side="right") - 1, 0, len(line.arc) - 2)
    span = line.arc[index + 1] - line.arc[index]
    blend = (arc - line.arc[index]) / np.where(span > 0.0, span, 1.0)
    return line.points[index] + blend[:, None] * (line.points[index + 1] - line.points[index])


def field_point_at(line: Streamline, arc_length: float) -> np.ndarray:
    """The point on the frozen polyline at one arc length."""
    return field_points_at(line, float(arc_length))[0]


def field_tangent_at(line: Streamline, arc_length: float) -> np.ndarray:
    """The unit tangent of the line there -- the direction f points at that point."""
    first = field_point_at(line, float(arc_length) - 0.5)
    second = field_point_at(line, float(arc_length) + 0.5)
    direction = second - first
    return direction / float(np.linalg.norm(direction))


class FieldPiece(Line):
    """One fixed piece of a streamline.

    Its endpoints are written once and never touched again; only the stroke of
    this piece is re-written per frame, by `advance_field`.  Keeping the pieces
    as Line objects with their own points is what makes "no arrow, no particle"
    and "the geometry never moves" true by construction rather than by promise.
    """

    def __init__(self, line: Streamline, index: int):
        super().__init__(
            np.asarray(line.points[index], dtype=float),
            np.asarray(line.points[index + 1], dtype=float),
            color=C_FIELD,
            stroke_width=W_FIELD_BASE,
        )
        self.line = line
        self.index = int(index)
        self.arc_mid = float(0.5 * (line.arc[index] + line.arc[index + 1]))
        self.set_fill(opacity=0.0)


def _field_lines_of(group) -> list:
    """[(line, its pieces)] for a built field group, found once and cached.

    The group is built once and never rebuilt, so the walk happens once; asking
    for the pieces of the group rather than of a private list keeps the walk
    working when the caller wraps the field in a group of its own.
    """
    cached = getattr(group, "field_lines", None)
    if cached is None:
        table: dict = {}
        for member in group.family_members_with_points():
            if isinstance(member, FieldPiece):
                table.setdefault(id(member.line), (member.line, []))[1].append(member)
        cached = list(table.values())
        group.field_lines = cached
    return cached


def advance_field(group, t_value: float) -> None:
    """Carry the band to system time t, writing only strokes onto fixed pieces."""
    for line, pieces in _field_lines_of(group):
        widths, opacities = field_stroke_arrays(line, float(t_value))
        for piece, width, opacity in zip(pieces, widths, opacities):
            piece.set_stroke(width=float(width), opacity=float(opacity))


def field_updater(tracker: ValueTracker):
    """The one updater the scene installs: read system time, push the band."""

    def update(mobject: Mobject) -> None:
        advance_field(mobject, tracker.get_value())

    return update


def readout_values(t: float) -> np.ndarray:
    """The three numbers the panel shows at system time t, in row order.

    All three come from the same clock as everything else, and the last one is
    the very V whose level set is drawn, so the panel cannot disagree with the
    picture.
    """
    state = state_at(t)
    return np.array([state[0], state[1], v_at(t)])


def readout_text(t: float) -> list[str]:
    """The exact characters of every panel row, at system time t."""
    return [
        f"{label}{number:.{places}f}"
        for (label, places, _), number in zip(READOUT_ROWS, readout_values(float(t)))
    ]


# ---------------------------------------------------------------------------
# The live rows use precompiled math glyphs, so no frame runs LaTeX.
# ---------------------------------------------------------------------------
#: the ten digits, the decimal point and the minus sign, compiled once per process
GLYPH_CACHE: dict[str, MathTex] = {}
#: horizontal slot of each character, measured once from the compiled glyphs
SLOT_WIDTHS: dict[str, float] = {}

#: the minus sign, and the blank it doubles as: a signed row keeps one sign slot
#: in front of its digits, shows the minus when the value is negative and leaves
#: the slot empty otherwise, so the digits never move when the sign flips
MINUS = "-"


def math_glyph(char: str) -> MathTex:
    """One LaTeX glyph, compiled the first time it is asked for and cached.

    Manim's DecimalNumber compiles a *new* MathTex for every numeric string it
    is given, so a row whose value changes every frame would run LaTeX (and
    dvisvgm) 855 times.  Composing the number out of pre-compiled glyph copies
    keeps the readout in the math font while the render stays free of LaTeX
    after the first frame.
    """
    if char not in GLYPH_CACHE:
        GLYPH_CACHE[char] = MathTex(char, font_size=FONT_READOUT, color=C_TEXT)
    return GLYPH_CACHE[char]


#: characters that share one horizontal slot: the digits, and the decimal point
SLOT_GROUPS = ("0123456789", ".")


def slot_width(char: str) -> float:
    """The horizontal slot one character takes, measured from the glyphs.

    Every digit gets the same slot -- the widest digit plus DIGIT_BUFF, which
    at FONT_READOUT comes to TeX's 0.5 em digit advance -- and so does the
    decimal point.  A narrow "1" then keeps its place on the grid instead of
    pulling the digits behind it sideways, and the row keeps its width for as
    long as it keeps its shape.
    """
    if not SLOT_WIDTHS:  # the groups are measured together, so compile them all
        for group in SLOT_GROUPS:
            for member in group:
                math_glyph(member)
            widest = max(GLYPH_CACHE[member].width for member in group)
            for member in group:
                SLOT_WIDTHS[member] = widest + DIGIT_BUFF
    if char not in SLOT_WIDTHS:
        SLOT_WIDTHS[char] = math_glyph(char).width + DIGIT_BUFF
    return SLOT_WIDTHS[char]


#: an empty slot: the glyph grid keeps the room, nothing is drawn in it
PAD = " "

#: TeX sits the math axis -- and therefore the minus sign -- at about 0.25 em,
#: which for these digits is a bit over a third of their height above the
#: baseline.  Aligning the minus to the digit bottom instead would drop it.
MINUS_AXIS_FRACTION = 0.37


def integer_digits_of(value: float) -> int:
    """How many whole-part slots a value needs, at least one.

    The panel passes the widest value its row ever reaches, so this budget is
    fixed for the whole video and a number that later loses a whole digit --
    say one falling below 10.0 in a row sized for two -- still renders in the
    same place.
    """
    return max(1, len(f"{abs(value):.0f}"))


class MathValue(VGroup):
    """A fixed-width decimal in the LaTeX math font, composed from glyphs.

    Every possible character is compiled once and installed before animation
    starts.  Updates only toggle glyph opacity; the moving family therefore
    keeps stable child identities while the number changes.

    A signed value reserves one slot in front of its digits for the minus sign,
    and `integer_digits` reserves that many slots for the whole part, so the
    width of the row never depends on the value it happens to be showing.
    """

    def __init__(
        self,
        value: float,
        num_decimal_places: int,
        integer_digits: int = 1,
        signed: bool = False,
    ):
        super().__init__()
        self.num_decimal_places = num_decimal_places
        self.integer_digits = integer_digits
        self.signed = signed
        initial = self.text(value)
        self.digit_count = len(initial)
        self.glyph_slots: list[dict[str, MathTex]] = []
        self.digit = None
        cursor = 0.0

        for index, current_char in enumerate(initial):
            variants = self.slot_variants(current_char, index == 0)
            slot = {}
            for char in variants:
                glyph = math_glyph(char).copy()
                glyph.char = char
                glyph.active = False
                glyph.align_to([cursor, 0.0, 0.0], LEFT)
                slot[char] = glyph
                self.add(glyph)
            # an empty padded slot still takes one digit slot of room
            cursor += slot_width(variants[0] if variants else "0")
            self.glyph_slots.append(slot)
            if self.digit is None and current_char.isdigit():
                self.digit = slot[current_char]

        if self.digit is None:
            raise ValueError("MathValue requires at least one digit")
        baseline = self.digit.get_bottom()[1]
        axis = baseline + MINUS_AXIS_FRACTION * self.digit.height
        for slot in self.glyph_slots:
            for glyph in slot.values():
                if glyph.char == MINUS:
                    glyph.shift(UP * (axis - glyph.get_center()[1]))
                else:
                    glyph.align_to([0.0, baseline, 0.0], DOWN)

        # an invisible fixed box, so the row keeps one width for the whole video
        self.slot_box = Rectangle(
            width=cursor - DIGIT_BUFF,
            height=self.digit.height,
            stroke_width=0,
        )
        self.slot_box.set_stroke(opacity=0.0).set_fill(opacity=0.0)
        self.slot_box.move_to(
            [(cursor - DIGIT_BUFF) / 2, baseline + self.digit.height / 2, 0.0]
        )
        self.add(self.slot_box)
        self.set_value(value)

    @staticmethod
    def slot_variants(char: str, leading: bool) -> str:
        """The glyphs that may appear in the slot a character occupies.

        A digit slot holds all ten digits and the decimal point slot holds the
        point.  A blank is either the sign slot of a signed row -- the single
        minus glyph, invisible while the value is non-negative -- or room
        reserved for a whole-part digit this value does not use, which stays
        empty so nothing is ever drawn in it.
        """
        if char.isdigit():
            return "0123456789"
        if char == ".":
            return "."
        return MINUS if leading and char == PAD else ""

    def text(self, value: float) -> str:
        """The fixed-width character sequence displayed for this value.

        The sign slot is present in every value of a signed row and the whole
        part always occupies `integer_digits` slots, so a value that loses a
        whole digit on the way down -- one falling below 10.0 in a row sized for
        two -- still renders in exactly the same place, with an empty slot in
        front of it.
        """
        if value < 0.0 and not self.signed:
            raise ValueError(f"an unsigned row cannot show the negative value {value!r}")
        whole, _, fraction = f"{abs(value):.{self.num_decimal_places}f}".partition(".")
        body = whole.rjust(self.integer_digits, PAD) + "." + fraction
        return (MINUS if value < 0.0 else PAD) + body if self.signed else body

    def set_value(self, value: float) -> MathValue:
        chars = self.text(value)
        if len(chars) != self.digit_count:
            raise ValueError(f"MathValue changed width: {chars!r}")
        self.digit = None
        for char, slot in zip(chars, self.glyph_slots):
            if char != PAD and char not in slot:
                raise ValueError(f"Unsupported glyph {char!r}")
            for variant, glyph in slot.items():
                glyph.active = variant == char
                glyph.set_opacity(1.0 if glyph.active else 0.0)
                if glyph.active and self.digit is None and char.isdigit():
                    self.digit = glyph
        return self

    def align_digits_to(self, height: float) -> MathValue:
        """Put the digits on the line at `height`, measured by a digit's ink."""
        return self.shift(UP * (height - self.digit.get_center()[1]))


# ---------------------------------------------------------------------------



class Lyapunov2D(Scene):
    """A shrinking Lyapunov boundary, strictly outside the state, and its trail."""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        tracker = ValueTracker(0.0)
        readout = self._readout(tracker)

        # One background layer under everything.  Its geometry is integrated
        # from f once and frozen; the only thing that moves on it is the band,
        # which rides the very same system-time tracker as the state.
        field = self._vector_field(readout)
        field.add_updater(field_updater(tracker))
        # The exterior shadow shades the viewport outside the live boundary;
        # the interior keeps the same white base.  Its z-index is below the
        # fixed flow lines, preserving their contrast.
        self.add(always_redraw(lambda: self._shade_mobject(tracker.get_value())))
        self.add(field)

        # The axes are furniture and are visible from frame 0; everything that
        # moves hangs off the single system-time tracker below them.
        self.add(self._plane())
        self.add(always_redraw(lambda: self._history_mobject(tracker.get_value())))
        self.add(always_redraw(lambda: self._tail_mobject(tracker.get_value())))
        self.add(always_redraw(lambda: self._surface_mobject(tracker.get_value())))
        self.add(always_redraw(lambda: self._glow_mobject(tracker.get_value())))
        self.add(always_redraw(lambda: self._dot_mobject(tracker.get_value())))
        self.add(always_redraw(lambda: self._local_descent_arrow_for_time(tracker.get_value())))
        self.add(readout)

        self.play(
            tracker.animate.set_value(T_END),
            run_time=S_MOVE,
            rate_func=linear,  # video second s shows system time system_time_at(s)
        )
        self.wait(S_HOLD)


    @staticmethod
    def _shade_mobject(t_value: float) -> Annulus:
        """Shadow-tint the entire viewport exterior of the current boundary."""
        outer_radius = float(np.hypot(
            config.frame_width / 2.0,
            config.frame_width * config.pixel_height / config.pixel_width / 2.0,
        )) + 0.1
        shade = Annulus(
            inner_radius=boundary_radius_at(t_value),
            outer_radius=outer_radius,
            stroke_width=0.0,
            fill_color=C_SHADE,
            fill_opacity=SHADE_OPACITY,
        )
        shade.set_stroke(opacity=0.0)
        shade.set_z_index(Z_FIELD - 1)
        return shade


    @staticmethod
    def _local_descent_arrow(t_value: float) -> Arrow:
        """A permanently visible short arrow from the state point along f.

        It starts exactly at x(t) -- no tangential or normal offset -- so it
        reads as the motion direction of the marker itself.  The solid marker
        is painted above it (Z_LOCAL_ARROW sits under the dot), so the first
        R_DOT of shaft is covered and the disc keeps its clean edge.
        """
        point = state_at(t_value)
        direction = field_at(point)
        direction = direction / np.linalg.norm(direction)
        arrow = Arrow(
            point,
            point + LOCAL_ARROW_LENGTH * direction,
            color=C_FIELD,
            stroke_width=LOCAL_ARROW_STROKE_WIDTH,
            max_tip_length_to_length_ratio=0.28,
        )
        arrow.set_stroke(width=LOCAL_ARROW_STROKE_WIDTH, opacity=LOCAL_ARROW_OPACITY)
        arrow.set_fill(opacity=LOCAL_ARROW_OPACITY)
        arrow.set_z_index(Z_LOCAL_ARROW)
        return arrow

    @staticmethod
    def _local_descent_arrow_for_time(t_value: float) -> Arrow:
        return Lyapunov2D._local_descent_arrow(t_value)

    # -- the background layer -----------------------------------------------
    @staticmethod
    def _vector_field(panel: VGroup) -> VGroup:
        """The background flow field: the streamlines of the real system f.

        The streamlines are integrated from f once, here, and their pieces are
        never moved again -- the flow of a linear system is a property of the
        plane, not of the clock.  What `advance_field` does per frame is walk
        these same pieces and re-stroke them under the travelling band.  `panel`
        decides where the flow may not be drawn.
        """
        pieces = VGroup()
        for line in field_streamlines(panel):
            for index in range(len(line.points) - 1):
                pieces.add(FieldPiece(line, index))
        pieces.set_z_index(Z_FIELD)
        # the opening frame has to show the band where t = 0 puts it, not a
        # uniformly opaque layer the first updater would then have to undo
        advance_field(pieces, 0.0)
        return pieces

    # -- static furniture ---------------------------------------------------
    @staticmethod
    def _plane() -> VGroup:
        """x1/x2 axes with arrow tips, their labels and the equilibrium marker."""
        axes = Axes(
            x_range=[X_RANGE[0], X_RANGE[1], 1],
            y_range=[Y_RANGE[0], Y_RANGE[1], 1],
            x_length=X_RANGE[1] - X_RANGE[0],
            y_length=Y_RANGE[1] - Y_RANGE[0],
            axis_config={
                "include_tip": True,
                "include_ticks": False,
                "color": C_AXIS,
                "stroke_width": W_AXIS,
                "tip_width": AXIS_TIP_WIDTH,
                "tip_height": 0.12,
            },
        ).set_stroke(color=C_AXIS, width=W_AXIS)
        x_name = Lyapunov2D._axis_name(r"x_1", ORIGIN + np.array([X_RANGE[1], 0.0, 0.0]), RIGHT)
        y_name = Lyapunov2D._axis_name(r"x_2", ORIGIN + np.array([0.0, Y_RANGE[1], 0.0]), UP)
        equilibrium = Dot(ORIGIN, radius=R_ORIGIN, color=C_AXIS)
        plane = VGroup(axes, x_name, y_name, equilibrium)
        plane.set_z_index(1)
        return plane

    @staticmethod
    def _axis_name(tex: str, tip: np.ndarray, direction) -> MathTex:
        return MathTex(tex, font_size=FONT_AXIS, color=C_AXIS).next_to(tip, direction, buff=0.12)

    # -- the dynamic boundary V(x) = V_edge(t) ------------------------------
    @staticmethod
    def _surface_mobject(t_value: float) -> VGroup:
        """The gold dynamic boundary and its one faint broad glow, without labels.

        Returns (glow, curve). The boundary radius is sqrt(V_edge(t)) =
        ||x(t)|| + BOUNDARY_CLEARANCE, where V_edge(t) =
        (sqrt(V(x(t))) + BOUNDARY_CLEARANCE)^2 and V(x)=x1^2+x2^2 is unchanged.
        No additive C is used in V; the state is strictly inside the boundary.
        The glow is the same circle stroked 4x wider at OP_CURVE_GLOW and painted
        underneath.
        """
        radius = boundary_radius_at(t_value)
        glow = Circle(
            radius=radius, stroke_color=C_CURVE, stroke_width=W_CURVE_GLOW, fill_opacity=0.0
        )
        glow.set_stroke(opacity=OP_CURVE_GLOW).move_to(ORIGIN)
        glow.set_z_index(4)
        contour = Circle(
            radius=radius, stroke_color=C_CURVE, stroke_width=W_CURVE, fill_opacity=0.0
        )
        contour.move_to(ORIGIN)
        contour.set_z_index(5)
        return VGroup(glow, contour)

    # -- the state and its soft glow ----------------------------------------
    @staticmethod
    def _dot_mobject(t_value: float) -> Dot:
        """Solid state marker, strictly inside the dynamic boundary."""
        dot = Dot(state_at(t_value), radius=R_DOT, color=C_STATE, fill_opacity=1.0)
        dot.set_stroke(color=C_STATE, width=W_DOT_RIM)
        dot.set_z_index(8)
        return dot

    @staticmethod
    def _glow_mobject(t_value: float) -> VGroup:
        """The 2-3 soft glow disks under the state marker.

        Concentric translucent disks of the state colour stack into a radial
        falloff; both radius and opacity follow glow_strength(t), a smooth
        function of the exact field speed, so the halo breathes with the motion
        instead of flickering.
        """
        state = state_at(t_value)
        radius_factor, opacity_factor = glow_radius_factor(t_value), glow_opacity_factor(t_value)
        layers = []
        for radius, opacity in zip(GLOW_RADII, GLOW_OPACITIES):
            layer = Circle(
                radius=R_DOT * radius * radius_factor,
                stroke_opacity=0.0,
                fill_color=C_STATE,
                fill_opacity=float(opacity * opacity_factor),
            ).move_to(state)
            layer.set_z_index(7)
            layers.append(layer)
        return VGroup(*layers)

    # -- the trajectory -----------------------------------------------------
    @staticmethod
    def _history_mobject(t_value: float) -> VGroup:
        """The whole past {x(tau) : 0 <= tau <= t} as one faint solid polyline."""
        line = VMobject().set_points_as_corners(history_points(t_value))
        line.set_stroke(color=C_STATE, width=W_HISTORY, opacity=OP_HISTORY)
        line.set_z_index(2)
        return VGroup(line)

    @staticmethod
    def _tail_mobject(t_value: float) -> VGroup:
        """The gradient tail over the last TAIL_WINDOW units of system time.

        Always exactly N_TAIL_SEGMENTS segments, each spanning two exact states
        shared with its neighbours, each stroked with the width and opacity of
        its age: thick and bright at the state, thin and almost transparent at
        the far end of the window.
        """
        blocks = tail_segment_points(t_value)
        segments = []
        for block, width, opacity in zip(blocks, tail_widths(), tail_opacities()):
            segment = VMobject().set_points_as_corners(block).set_stroke(
                color=C_STATE, width=float(width), opacity=float(opacity)
            )
            segment.set_z_index(3)
            segments.append(segment)
        return VGroup(*segments)

    # -- the three live rows ------------------------------------------------
    @staticmethod
    def _readout(tracker: ValueTracker) -> VGroup:
        """The live panel: x1(t), x2(t) and V(x(t)) -- no level row.

        Three rows stacked from READOUT_ANCHOR, each one fixed LaTeX label plus a
        MathValue off the same system-time tracker, so the numbers cannot drift
        from the picture.  The layout is computed once -- every MathValue keeps
        one width for the whole video -- and the updater only feeds values in.
        """
        rows, labels, values = VGroup(), [], []
        widest = np.abs(np.array([readout_values(float(t)) for t in np.linspace(0.0, T_END, 401)]))
        for (label_tex, places, signed), start in zip(READOUT_ROWS, widest.max(axis=0)):
            label = MathTex(label_tex, font_size=FONT_READOUT, color=C_TEXT)
            value = MathValue(
                float(start), places, integer_digits=integer_digits_of(float(start)), signed=signed
            )
            rows.add(VGroup(label, value))
            labels.append(label)
            values.append(value)

        left, top = READOUT_ANCHOR[0], READOUT_ANCHOR[1]
        for label, value in zip(labels, values):
            height = max(label.height, value.height)
            centre = [left + READOUT_ROW_GAP / 2, top - height / 2, 0.0]
            label.move_to(centre, aligned_edge=LEFT)
            value.align_to([left + label.width + READOUT_ROW_GAP, centre[1], 0.0], LEFT)
            value.align_digits_to(label.get_center()[1])
            top -= height + READOUT_ROW_GAP

        def update(_mobject: Mobject) -> None:
            for value, number in zip(values, readout_values(tracker.get_value())):
                value.set_value(float(number))

        rows.add_updater(update)
        update(rows)
        return rows