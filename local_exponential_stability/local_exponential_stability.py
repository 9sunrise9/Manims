#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M11 · Local exponential stability, live coordinates and the 1920×2160 composite.

Model (unchanged, nonautonomous):
    z' = g(r) z + omega(t) J z,
    g(r) = (r^2 - 1) / (1 + r^2),  omega(t) = 1 + 0.35 sin t,
with J = [[0, -1], [1, 0]]. Thus r' = r(r^2-1)/(1+r^2) and the phase advance of
a trial launched at t0 is Theta(t0, tau) = tau + 0.35 (cos t0 - cos(t0 + tau)).
The circle r=1 is a 2pi-periodic orbit: it disproves global attraction while the
shared estimate on B_0.5 stays valid for every t0.

One absolute clock
------------------
The pane runs on ONE absolute clock t. A, C and the r=1 counterexample are
launched at t0 = 0; B is launched later, at t1 = 1.5, from the very same
initial point z* that A starts from. Every point obeys the same
instantaneous field

    f(t, z) = g(r) z + omega(t) J z,   omega(t) = 1 + 0.35 sin t,

at its own absolute time, so at any instant every point sees one and the
same omega(t). The points differ only in how long they have been moving:
their own elapsed time is tau_i = t - t_i.

Frozen field
------------
The background is the single frozen field

    F(z; t) = g(r) z + omega(t) J z

at the global time t. It is one neutral low-contrast continuous family,
recomputed from t, cut only around the text boxes; there is no second
family, no dash pattern and no background grid. The background is the
current direction field, never the history of a trajectory.


Composite contract
------------------
Three films are produced from this file, all on the same elapsed clock:

* ``LocalExponentialStability``        1920×1440 phase plane (model 16×12)  — top
* ``LocalExponentialDistance``         1920×720  r-versus-tau plot         — bottom
* ``LocalExponentialStabilityComposite`` stacks the two into 1920×2160

Both panes use the SAME model width 16 and therefore the SAME 120 px per scene
unit, so the phase plane stays isotropic and nothing is stretched by the stack.
The phase-plane geometry is entirely derived from ``axes`` (scale ``UNIT`` and
frame height), so the earlier 1920×1080 layout is recalled only by the model
size; see README.md for the approved contract.
"""

from __future__ import annotations

import math
import os

import numpy as np
from manim import (
    WHITE,
    Axes,
    Brace,
    Circle,
    Dot,
    LEFT,
    MathTex,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    config,
    linear,
)

_PREVIEW = os.environ.get("LOCAL_ES_PREVIEW", "") not in ("", "0")

# ------------------------------------------------------------------ panes
FRAME_WIDTH = 16.0
TOP_PANE_PIXELS = (1920, 1440)
BOTTOM_PANE_PIXELS = (1920, 720)
TOP_FRAME_HEIGHT = FRAME_WIDTH * TOP_PANE_PIXELS[1] / TOP_PANE_PIXELS[0]  # 12.0
BOTTOM_FRAME_HEIGHT = FRAME_WIDTH * BOTTOM_PANE_PIXELS[1] / BOTTOM_PANE_PIXELS[0]  # 6.0


def _apply_pane_size(pixel_width: int, pixel_height: int) -> None:
    """Fix the pixel size, frame size and frame rate of one composite pane."""
    if _PREVIEW:
        pixel_width, pixel_height = pixel_width // 2, pixel_height // 2
    config.pixel_width, config.pixel_height = pixel_width, pixel_height
    config.frame_rate = 15 if _PREVIEW else 30
    config.frame_width = FRAME_WIDTH
    config.frame_height = FRAME_WIDTH * pixel_height / pixel_width


# Module import happens before any Scene is built, so the module default frame
# is the top pane; every Scene also re-applies its own pane in __init__.
config.frame_width = FRAME_WIDTH
config.frame_height = TOP_FRAME_HEIGHT
config.frame_rate = 15 if _PREVIEW else 30
config.pixel_width, config.pixel_height = TOP_PANE_PIXELS

# ------------------------------------------------------------------ model
C_RADIUS = 0.5
M_CONSTANT = 1.0
LAMBDA = 0.6
OMEGA_BASE = 1.0
OMEGA_MOD = 0.35
TAU_END = 3.5
TAIL_DT = 1.2
# One absolute clock t. A and C are launched at t0 = 0; B is launched later,
# at t1 = 1.5, from the very same initial point z* that A starts from, so the
# two differ only in how long they have been moving.
LAUNCH_A = 0.0
LAUNCH_B = 1.5
LAUNCH_C = 0.0
TRIALS = ((LAUNCH_A, 0.36, 2.45), (LAUNCH_B, 0.36, 2.45), (LAUNCH_C, 0.46, 4.55))
COUNTEREXAMPLE = (1.0, 0.0)
T_STATIC, T_MOTION, T_HOLD = 1.2, 6.0, 1.7
FILM_END = T_STATIC + T_MOTION + T_HOLD
MOTION_RATE = TAU_END / T_MOTION

# ------------------------------------------------------------------ top pane geometry
UNIT = 3.6                     # scene units per model unit (isotropic, 120 px/unit)
PLOT_CENTER = np.zeros(3)
AXIS_MARGIN = 0.28

C_INITIAL = "#718C8A"
C_IMAGE = "#4E8C83"
C_ENVELOPE = "#8C99A6"
C_A = "#D58A38"
C_B = "#5F5F9F"
C_STATE = "#C026A7"
TRIAL_COLORS = (C_A, C_B, C_STATE)
C_AXIS = "#333333"

INITIAL_DASHES = 34
DASH_FRACTION = 0.56
DOT_FRACTION = 0.78
INITIAL_DOT_RADIUS = 0.013
ENVELOPE_DOTS = 36
ENVELOPE_DOT_RADIUS = 0.012
TAIL_SEGMENTS = 26
TAIL_OPACITY_MIN, TAIL_OPACITY_MAX = 0.10, 0.82
STATE_DOT_RADIUS = 0.014
COUNTEREXAMPLE_DOT_RADIUS = 0.044
ORIGIN_DOT_RADIUS = 0.007
W_INITIAL, W_IMAGE, W_TAIL, AXIS_STROKE = 3.1, 3.4, 2.6, 3.4
W_ORBIT = 2.3
Z_ORBIT, Z_IMAGE, Z_INITIAL, Z_ENVELOPE, Z_TRAIL, Z_STATE, Z_AXIS = -1, 1, 2, 3, 4, 5, 0
A_MARKER_RADIUS = 0.026

LABEL_SCALE = 0.58
LABEL_Z = 9
LABEL_RADIAL_GAP = 0.18

# Live coordinate readouts: three decimals, same colour as the marker they name.
READOUT_FONT_SIZE = 18
READOUT_DECIMALS = 3
READOUT_CHARS = "0123456789+−.(), "
# Corner gaps tried in order. The first three are the requested attachment
# distance between a marker and the near edge of its own coordinate box; the
# last two are the bounded local fallbacks used to resolve a clash.
READOUT_GAPS = (0.08, 0.12, 0.16, 0.24, 0.34)
# Preferred sector per readout, so the coincident A/B pair lands on opposite
# sides and the converging cluster staggers across neighbouring sectors.
READOUT_SECTORS = ((1.0, 1.0), (-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0))
READOUT_NEAR_GAPS = 3          # how many gaps count as the requested window
READOUT_OPPOSITE = (1, 2, 3, 0) # sector across the point from each sector
READOUT_CLEARANCE = 0.16    # inflate used for the panel and readout exclusion boxes
# Vertical offset of each glyph's own bottom edge relative to the shared
# baseline, as a fraction of the digit height. Digits and the period rest on
# the baseline; the minus bar and plus sign sit at the math axis and the
# comma hangs below it.
READOUT_BASELINE_OFFSET = {"−": 0.28, ",": -0.22, "+": -0.05, "(": -0.06, ")": -0.06}

EQUATION_FONT_SIZE = 34
Z_PANEL = 8

_UNIT_CIRCLE_POINTS = np.array(Circle(radius=1.0).points, dtype=float)


# ------------------------------------------------------------------ model helpers
def tau_of_s(s: float) -> float:
    if s <= T_STATIC:
        return 0.0
    if s >= T_STATIC + T_MOTION:
        return TAU_END
    return MOTION_RATE * (s - T_STATIC)


def rate(r: float) -> float:
    return (r * r - 1.0) / (1.0 + r * r)


def radial_rate(r: float) -> float:
    return r * rate(r)


def omega(t: float) -> float:
    return OMEGA_BASE + OMEGA_MOD * math.sin(t)


def rhs(state, t0: float = 0.0, tau: float = 0.0) -> np.ndarray:
    x, y = float(state[0]), float(state[1])
    scale = rate(math.hypot(x, y))
    w = omega(t0 + tau)
    return np.array([scale * x - w * y, scale * y + w * x])


def radial_flow(r0: float, tau: float) -> float:
    if r0 == 0.0:
        return 0.0
    h = (r0 - 1.0 / r0) * math.exp(tau)
    root = math.sqrt(h * h + 4.0)
    if h < 0.0:
        return 2.0 / (root - h)
    return 0.5 * (root + h)


def theta_at(t0: float, theta0: float, tau: float) -> float:
    return theta0 + tau + OMEGA_MOD * (math.cos(t0) - math.cos(t0 + tau))


def state_at(t0: float, r0: float, theta0: float, tau: float) -> np.ndarray:
    radius = radial_flow(r0, tau)
    angle = theta_at(t0, theta0, tau)
    return np.array([radius * math.cos(angle), radius * math.sin(angle)])


def trial_elapsed(t0: float, now: float) -> float:
    """How long a trial launched at absolute time t0 has been moving."""
    return max(float(now) - float(t0), 0.0)


def trial_launched(t0: float, now: float) -> bool:
    """True once the absolute clock has reached the trial's launch time."""
    return float(now) >= float(t0) - 1e-12


def trial_state(t0: float, r0: float, theta0: float, now: float) -> np.ndarray:
    """The trial's state at absolute time `now`, reached from its own elapsed."""
    return state_at(t0, r0, theta0, trial_elapsed(t0, now))


def initial_point(r0: float, theta0: float) -> np.ndarray:
    """The shared launch point z* of a trial: its state at elapsed time zero."""
    return state_at(0.0, r0, theta0, 0.0)

FIELD_PIECE_ARC = 0.25  # max scene-arc length of one painted stroke piece

def image_radius(tau: float) -> float:
    return radial_flow(C_RADIUS, tau)


def envelope_radius(tau: float) -> float:
    return M_CONSTANT * C_RADIUS * math.exp(-LAMBDA * tau)


def counterexample_at(tau: float) -> np.ndarray:
    return state_at(0.0, *COUNTEREXAMPLE, tau)


def to_scene(state) -> np.ndarray:
    """Isotropic model→scene map of the top pane."""
    return PLOT_CENTER + UNIT * np.array([float(state[0]), float(state[1]), 0.0])


def readout_text(state) -> str:
    return f"({state[0]:+.{READOUT_DECIMALS}f},{state[1]:+.{READOUT_DECIMALS}f})".replace("-", "\u2212")


# ------------------------------------------------------------------ frozen vector field
# ONE absolute clock drives the whole pane, so the background is a single
# frozen instantaneous field, evaluated at the global time t:
#
#   F(z; t) = g(r) z + (1 + 0.35 sin t) J z
#
# Every point in the pane — A, B, C and the r=1 counterexample — is moving
# in this very field at this very absolute time; only their own elapsed
# times differ. There is no second family and no per-point phase reset.
#
# The family is drawn as continuous low-contrast strokes: one stroke per
# seed, cut only around the text boxes. There is no dash pattern, and the
# background is the current direction field, never the history of a
# trajectory.
FIELD_COLOR = "#6E8399"         # neutral grey-blue, low contrast on white
# Six seed rings cover the whole model viewport (|z1| <= 2.22, |z2| <= 1.67);
# eight staggered angles per ring give 48 seeds, so the background is a field
# rather than a handful of isolated strokes.
FIELD_RADII = (0.12, 0.35, 0.65, 0.95, 1.30, 1.75)
FIELD_ANGLES_PER_RADIUS = 8
FIELD_SEED_STAGGER = 0.37
FIELD_SIGMA_HALF = 1.4           # auxiliary streamline parameter half-window
FIELD_MAX_ARC = 8.5              # scene units of arc length per frozen segment
FIELD_OMEGA_MAX = OMEGA_BASE + OMEGA_MOD
FIELD_SAMPLES = 121
FIELD_TRIM_SAMPLES = 241         # arc measured finely when the window is trimmed
FIELD_OPACITY_MIN, FIELD_OPACITY_MAX = 0.18, 0.32
FIELD_STROKE = 2.2
FIELD_CLEARANCE = 0.10           # keep-out inflation around every text box
Z_FIELD = -4

# ------------------------------------------------------------------ traveling bands
# Same-hue soft emphasis that travels downstream in frozen-flow time sigma
# (d sigma_c / d t = +1) while the underlying curves deform with the single
# global clock t. Same color #6E8399 and stroke width 2.2 as the field: an
# opacity emphasis on the existing continuous strokes, never a separate
# particle layer, never a white erasure stripe, never dashed geometry.
FIELD_BAND_PERIOD = 0.8          # P: frozen-flow-time interval between crests
FIELD_BAND_HALF = 0.18           # b: half-support of the compact cos^2 profile
FIELD_BAND_EMPHASIS = 0.20       # peak added opacity at a crest center
FIELD_BAND_END_FADE = 0.12       # endpoint fade width for the emphasis factor
FIELD_GOLDEN = (math.sqrt(5.0) - 1.0) / 2.0  # (sqrt(5)-1)/2, seed phase stagger

# Base opacity never vanishes between crests (0.18..0.32), so bands never
# turn into dashes; crest emphasis tops out at 0.18 + 0.14 + 0.20 = 0.52.


def _band_frac(x: float) -> float:
    return x - math.floor(x)


def _band_phi(index: int) -> float:
    return FIELD_BAND_PERIOD * _band_frac(index * FIELD_GOLDEN)

def _band_profile(d) -> np.ndarray:
    """Compact profile K(d): cos^2 in |d|<b, 1 at d=0, half-max at |d|=b,
    exactly 0 for |d|>=b. The periodic wrap happens inside the zero region,
    so there is no wrap flash or moving endpoint teleport."""
    d = np.asarray(d, dtype=float)
    k = np.zeros_like(d)
    mask = np.abs(d) < FIELD_BAND_HALF
    k[mask] = np.cos(math.pi * d[mask] / (2.0 * FIELD_BAND_HALF)) ** 2
    return k


def _band_phase(sigma, t, phi) -> np.ndarray:
    """Wrapped phase distance d_i(sigma, t) in [-P/2, P/2)."""
    return (np.mod(sigma - t - phi + 0.5 * FIELD_BAND_PERIOD,
                   FIELD_BAND_PERIOD)
            - 0.5 * FIELD_BAND_PERIOD)


def _smoothstep(u) -> np.ndarray:
    """S(u) = v^2(3-2v), v = clip(u, 0, 1)."""
    u = np.asarray(u, dtype=float)
    v = np.clip(u, 0.0, 1.0)
    return v * v * (3.0 - 2.0 * v)


def _band_end_fade(sigma, a, c) -> np.ndarray:
    """E_i(sigma): fades the added emphasis only at the genuine window
    endpoints [a, c]; equals 1 deep inside the window."""
    return (_smoothstep((sigma - a) / FIELD_BAND_END_FADE)
            * _smoothstep((c - sigma) / FIELD_BAND_END_FADE))


def _band_opacity(sigma, a, c, t, phi) -> np.ndarray:
    """alpha_i(sigma, t) = base gradient + emphasis.

    base = 0.18 + 0.14 (sigma - a) / (c - a), emphasis =
    0.20 E_i(sigma) K(d_i(sigma, t)). Hence 0.18 <= alpha <= 0.52.
    """
    base = (FIELD_OPACITY_MIN
            + (FIELD_OPACITY_MAX - FIELD_OPACITY_MIN) * (sigma - a) / (c - a))
    emphasis = (FIELD_BAND_EMPHASIS
                * _band_end_fade(sigma, a, c)
                * _band_profile(_band_phase(sigma, t, phi)))
    return base + emphasis


def _base_opacity(sigmas, a, c) -> np.ndarray:
    """Base opacity gradient 0.18 -> 0.32 across the seed window, unchanged."""
    return (FIELD_OPACITY_MIN
            + (FIELD_OPACITY_MAX - FIELD_OPACITY_MIN) * (sigmas - a) / (c - a))


def _band_emphasis(sigmas, a, c, t, phi) -> np.ndarray:
    """Emphasis part only: 0.20 E_i(sigma) K(d_i(sigma, t)), zero outside
    the support (the wrap lands inside the zero region)."""
    return FIELD_BAND_EMPHASIS * _band_end_fade(sigmas, a, c) * _band_profile(
        _band_phase(sigmas, t, phi))
def _band_pieces_for_run(points, sigmas, sigma_lo, sigma_hi, now, phi):
    """One short chord stroke per crest window, each painted with scalar
    opacity equal to the emphasis at its center sigma.

    Painting per-chord scalar opacity makes the emphasis travel along sigma
    in the rendered pixels. A per-vertex opacity array would be collapsed by
    Cairo into a linear gradient along the stroke's bounding-box diagonal,
    so it could not follow a curved streamline. Clipping removes visibility
    only and never resets phase.
    """
    pieces = []
    P = FIELD_BAND_PERIOD
    b = FIELD_BAND_HALF
    lo_run, hi_run = float(sigmas[0]), float(sigmas[-1])
    k_lo = int(math.floor((lo_run - b - now - phi) / P)) - 1
    k_hi = int(math.ceil((hi_run + b - now - phi) / P)) + 1
    for k in range(k_lo, k_hi + 1):
        crest = now + phi + k * P
        wlo = max(lo_run, crest - b)
        whi = min(hi_run, crest + b)
        if whi - wlo <= 1e-9:
            continue
        sel = (sigmas >= wlo) & (sigmas <= whi)
        count = int(sel.sum())
        if count < 2:
            continue
        v = points[sel]
        sg = sigmas[sel]
        # Each chord is a separate scalar-opacity stroke, so the emphasis
        # travels along sigma instead of being smeared across a bbox diagonal.
        for j in range(len(v) - 1):
            sc = 0.5 * (sg[j] + sg[j + 1])
            e = (FIELD_BAND_EMPHASIS
                 * _band_end_fade(sc, sigma_lo, sigma_hi)
                 * _band_profile(_band_phase(sc, now, phi)))
            alpha = float(np.clip(e, 0.0, 1.0))
            stroke = VMobject()
            stroke.set_points_as_corners([v[j], v[j + 1]])
            stroke.set_stroke(color=FIELD_COLOR, width=FIELD_STROKE,
                              opacity=alpha)
            stroke.set_z_index(Z_FIELD)
            pieces.append(stroke)
    return pieces
def frozen_curve(radius, theta, w, sigma_lo, sigma_hi, samples=FIELD_SAMPLES):
    """Exact frozen streamline X(sigma) of the field with angular speed w.

    X(sigma) = rho(radius, sigma) (cos(theta + w sigma), sin(theta + w sigma)),
    where rho is the radial flow of dr/dsigma = r g(r). Then
    dX/dsigma = g(|X|) X + w J X holds exactly, so the curve is an integral
    curve of the field and not an animation of one.
    """
    sigmas = np.linspace(sigma_lo, sigma_hi, samples + 1)
    points = np.empty((samples + 1, 2))
    for index, sigma in enumerate(sigmas):
        rho = radial_flow(radius, sigma)
        angle = theta + w * sigma
        points[index] = (rho * math.cos(angle), rho * math.sin(angle))
    return points, sigmas


def frozen_field_curve(radius, theta, now, sigma_lo, sigma_hi, samples=FIELD_SAMPLES):
    """The frozen streamline of the single field at the absolute time `now`."""
    return frozen_curve(radius, theta, omega(now), sigma_lo, sigma_hi, samples)


def _frozen_arc(radius, theta, w, half, samples=61):
    """Scene-unit arc length of a frozen segment with the given half-window."""
    points, _ = frozen_curve(radius, theta, w, -half, half, samples)
    return float(UNIT * np.sum(np.linalg.norm(np.diff(points, axis=0), axis=1)))


def _trimmed_sigma_half(radius, theta):
    """Largest half-window whose arc length stays inside the scene budget.

    The arc is measured with FIELD_TRIM_SAMPLES chords, finer than the drawn
    polyline, so the budget really holds for the geometry that is painted:
    a polyline length only grows when it is refined.
    """
    if (_frozen_arc(radius, theta, FIELD_OMEGA_MAX, FIELD_SIGMA_HALF,
                    samples=FIELD_TRIM_SAMPLES) <= FIELD_MAX_ARC):
        return FIELD_SIGMA_HALF
    low, high = 0.0, FIELD_SIGMA_HALF
    for _ in range(28):
        middle = 0.5 * (low + high)
        if (_frozen_arc(radius, theta, FIELD_OMEGA_MAX, middle,
                        samples=FIELD_TRIM_SAMPLES) <= FIELD_MAX_ARC):
            low = middle
        else:
            high = middle
    return low


def _field_seeds():
    """The fixed seeds: six rings, eight staggered angles each.

    The angular step is one eighth of a full turn, so the rings are evenly
    sampled; the per-ring stagger keeps two rings from sharing an angle,
    so the seeds never line up into radial spokes. The sigma window is
    trimmed once, at the largest possible angular speed, so the arc budget
    holds for every absolute time while the window itself never changes.
    """
    step = 2.0 * math.pi / FIELD_ANGLES_PER_RADIUS
    seeds = []
    for index, radius in enumerate(FIELD_RADII):
        for slot in range(FIELD_ANGLES_PER_RADIUS):
            theta = (slot + 0.5 + FIELD_SEED_STAGGER * index) * step
            half = _trimmed_sigma_half(radius, theta)
            seeds.append((radius, theta, -half, half))
    return tuple(seeds)


FIELD_SEEDS = _field_seeds()


# Per-seed band phase phi_i = P * frac(i * (sqrt(5)-1)/2), fixed once so the
# staggered crests keep their identity as the field deforms.
FIELD_PHI = tuple(_band_phi(i) for i in range(len(FIELD_SEEDS)))


def _subtract_interval(intervals, cut_low: float, cut_high: float):
    remaining = []
    for low, high in intervals:
        if cut_high <= low or cut_low >= high:
            remaining.append((low, high))
            continue
        if low < cut_low:
            remaining.append((low, cut_low))
        if cut_high < high:
            remaining.append((cut_high, high))
    return remaining


def _merge_intervals(intervals):
    merged = []
    for low, high in sorted(intervals):
        if merged and low <= merged[-1][1] + 1e-12:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def _chord_box_parameters(starts, ends, box):
    """Liang-Barsky entry/leave parameters of many chords against one box."""
    cx, cy, hx, hy = box
    delta = ends - starts
    enter = np.zeros(len(starts))
    leave = np.ones(len(starts))
    possible = np.ones(len(starts), dtype=bool)
    for axis, (low, high) in enumerate(((cx - hx, cx + hx), (cy - hy, cy + hy))):
        step = delta[:, axis]
        origin = starts[:, axis]
        parallel = np.abs(step) < 1e-12
        possible &= ~parallel | ((origin >= low) & (origin <= high))
        safe = np.where(parallel, 1.0, step)
        first = (low - origin) / safe
        second = (high - origin) / safe
        enter = np.maximum(enter, np.where(parallel, -np.inf, np.minimum(first, second)))
        leave = np.minimum(leave, np.where(parallel, np.inf, np.maximum(first, second)))
    return possible & (enter <= leave), enter, leave


def visible_curve_runs(points, boxes):
    """Parameter ranges of a polyline that survive the text keep-out boxes.

    `points` holds scene coordinates; the returned ranges are fractional
    vertex indices, so a cut never reconnects across a removed part.
    """
    count = len(points) - 1
    visible = [(0.0, float(count))]
    starts, ends = points[:-1], points[1:]
    for box in boxes:
        hit, enter, leave = _chord_box_parameters(starts, ends, box)
        inside = [(index + float(enter[index]), index + float(leave[index]))
                  for index in np.nonzero(hit)[0]]
        for low, high in _merge_intervals(inside):
            visible = _subtract_interval(visible, low, high)
    return [(low, high) for low, high in visible if high - low > 1e-9]


def _point_at(points, index):
    """Point at a fractional vertex index of a polyline."""
    position = min(max(float(index), 0.0), len(points) - 1.0)
    base = min(int(math.floor(position)), len(points) - 2)
    weight = position - base
    return points[base] + weight * (points[base + 1] - points[base])


def _polyline_slice(points, low, high):
    """Vertices and their fractional indices between two fractional indices."""
    indices = [float(low)]
    indices.extend(float(index)
                   for index in range(int(math.floor(low)) + 1, int(math.ceil(high))))
    indices.append(float(high))
    return np.array([_point_at(points, index) for index in indices]), indices


def _signed_arc(points):
    """Arc length along a polyline, zero at the middle vertex (the seed)."""
    steps = np.linalg.norm(np.diff(points, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(steps)))
    return cumulative - cumulative[len(points) // 2]


def _field_pieces(points, sigma_lo, sigma_hi, boxes, now, phi):
    """Visible pieces of one frozen streamline, clipped around the text boxes.

    Every visible run is painted as one continuous stroke: there is no dash
    pattern, so the only thing that can split a streamline is a keep-out box.
    Each piece carries the base opacity gradient on its own stroke plus the
    traveling same-hue emphasis band on child strokes (composite at each
    vertex equals base + emphasis). Clipping removes visibility only and
    never resets phase.
    """
    count = len(points) - 1
    span = sigma_hi - sigma_lo
    arc = _signed_arc(points)
    order = np.arange(len(points))
    pieces = []
    for low, high in visible_curve_runs(points, boxes):
        run_low = float(np.interp(low, order, arc))
        run_high = float(np.interp(high, order, arc))
        if run_high - run_low <= 1e-6:
            continue
        index_low = float(np.interp(run_low, arc, order))
        index_high = float(np.interp(run_high, arc, order))
        vertices, indices = _polyline_slice(points, index_low, index_high)
        sigmas = sigma_lo + np.array(indices) * span / count
        base_opacity = (FIELD_OPACITY_MIN
                        + (FIELD_OPACITY_MAX - FIELD_OPACITY_MIN)
                        * (sigmas - sigma_lo) / span)
        base_rendered = base_opacity.copy()
        pieces.append((vertices, sigmas, base_opacity, base_rendered))
    return pieces


def _text_box(mobject, clearance: float = FIELD_CLEARANCE):
    """Axis-aligned keep-out box around a text mobject."""
    return (mobject.get_center()[0], mobject.get_center()[1],
            mobject.width / 2 + clearance, mobject.height / 2 + clearance)


def _rect_radial_span(x: float, y: float, width: float, height: float,
                      origin: np.ndarray) -> tuple[float, float]:
    """Exact nearest/farthest distance from the origin to a rectangle."""
    ox, oy = float(origin[0]), float(origin[1])
    near_x = min(max(ox, x), x + width)
    near_y = min(max(oy, y), y + height)
    nearest = math.hypot(near_x - ox, near_y - oy)
    corners = ((x, y), (x + width, y), (x, y + height), (x + width, y + height))
    farthest = max(math.hypot(cx - ox, cy - oy) for cx, cy in corners)
    return nearest, farthest


def build_field() -> VGroup:
    """The single frozen field family, painted behind every principal curve."""
    family = VGroup().set_z_index(Z_FIELD)
    field = VGroup(family).set_z_index(Z_FIELD)
    field.family = family
    return field


def update_field(field: VGroup, now: float, boxes) -> None:
    """Rebuild the one frozen family at the current absolute time."""
    family = field.family
    if family.submobjects:
        family.remove(*family.submobjects)
    w = omega(now)
    for seed_index, (radius, theta, sigma_lo, sigma_hi) in enumerate(FIELD_SEEDS):
        points, _ = frozen_curve(radius, theta, w, sigma_lo, sigma_hi)
        model = np.column_stack((points, np.zeros(len(points))))
        scene_points = PLOT_CENTER + UNIT * model
        for vertices, sigmas, base_opacity, base_rendered in _field_pieces(
                scene_points, sigma_lo, sigma_hi, boxes, now,
                FIELD_PHI[seed_index]):
            piece = VMobject()
            piece.set_points_as_corners(vertices)
            piece.set_stroke(color=FIELD_COLOR, width=FIELD_STROKE,
                             opacity=base_opacity)
            piece.set_z_index(Z_FIELD)
            for band in _band_pieces_for_run(
                    vertices, sigmas, sigma_lo, sigma_hi,
                    now, FIELD_PHI[seed_index]):
                piece.add(band)
            family.add(piece)


# ------------------------------------------------------------------ static layers
def build_axes() -> Axes:
    frame_half_width = FRAME_WIDTH / 2
    frame_half_height = TOP_FRAME_HEIGHT / 2
    x_half = (frame_half_width - AXIS_MARGIN) / UNIT
    y_half = (frame_half_height - AXIS_MARGIN) / UNIT
    axes = Axes(
        x_range=[-x_half, x_half, 1.0],
        y_range=[-y_half, y_half, 1.0],
        x_length=2 * x_half * UNIT,
        y_length=2 * y_half * UNIT,
        tips=False,
        axis_config={"color": C_AXIS, "stroke_width": AXIS_STROKE,
                     "include_ticks": False, "include_numbers": False},
    ).move_to(PLOT_CENTER)
    for axis in axes.axes:
        axis.add_tip(tip_length=0.28, tip_width=0.24)
        axis.set_z_index(Z_AXIS)
    axes.set_z_index(Z_AXIS)
    return axes


def _dash_dot_ring() -> VGroup:
    parts = VGroup()
    period = 2 * math.pi / INITIAL_DASHES
    for index in range(INITIAL_DASHES):
        start = index * period
        parts.add(
            VMobject(stroke_color=C_INITIAL, stroke_width=W_INITIAL).set_points_as_corners(
                [to_scene([C_RADIUS * math.cos(start + q * period * DASH_FRACTION / 16),
                           C_RADIUS * math.sin(start + q * period * DASH_FRACTION / 16)])
                 for q in range(17)]
            )
        )
        angle = start + DOT_FRACTION * period
        parts.add(Dot(to_scene([C_RADIUS * math.cos(angle), C_RADIUS * math.sin(angle)]),
                      radius=INITIAL_DOT_RADIUS, color=C_INITIAL))
    return parts.set_z_index(Z_INITIAL)


def _tail_opacity(index: int) -> float:
    weight = (index / max(TAIL_SEGMENTS - 1, 1)) ** 1.1
    return TAIL_OPACITY_MIN + (TAIL_OPACITY_MAX - TAIL_OPACITY_MIN) * weight


# ------------------------------------------------------------------ equation panel
def build_equation_panel() -> tuple[VGroup, tuple[float, float, float, float]]:
    """Upper-left two-row brace system plus the expanded g(r), no shorthand left.

    The brace wraps exactly the two differential equations; the definition of
    the shorthand they use sits just below the brace, so `g(r)` in the system
    is never an unexplained symbol.
    """
    rows = VGroup(
        MathTex(r"\dot z_1=g(r)z_1-(1+0.35\sin t)z_2", font_size=EQUATION_FONT_SIZE,
                color=C_AXIS),
        MathTex(r"\dot z_2=(1+0.35\sin t)z_1+g(r)z_2", font_size=EQUATION_FONT_SIZE,
                color=C_AXIS),
    ).arrange(np.array([0.0, -1.0, 0.0]), aligned_edge=LEFT, buff=0.15)
    brace = Brace(rows, LEFT, color=C_AXIS, buff=0.10)
    definition = MathTex(r"g(r)=\frac{z_1^2+z_2^2-1}{1+z_1^2+z_2^2},\quad r=\|z\|",
                         font_size=EQUATION_FONT_SIZE, color=C_AXIS)
    definition.next_to(rows, np.array([0.0, -1.0, 0.0]), aligned_edge=LEFT, buff=0.18)
    panel = VGroup(brace, rows, definition)
    half_width, half_height = FRAME_WIDTH / 2, TOP_FRAME_HEIGHT / 2
    panel.shift(np.array([
        -half_width + 0.30 - panel.get_left()[0],
        half_height - 0.30 - panel.get_top()[1],
        0.0,
    ]))
    panel.set_z_index(Z_PANEL)
    panel.system_rows, panel.definition = rows, definition
    return panel, (panel.get_center()[0], panel.get_center()[1],
                   panel.width / 2 + READOUT_CLEARANCE,
                   panel.height / 2 + READOUT_CLEARANCE)


# ------------------------------------------------------------------ readouts
def _readout_templates() -> tuple[dict[str, VMobject], float, float]:
    glyphs = {}
    for char in READOUT_CHARS:
        text = Text(char, font_size=READOUT_FONT_SIZE, font="Menlo", color=C_STATE)
        glyphs[char] = text.submobjects[0].copy() if text.submobjects else VMobject()
    advance = max(getattr(g, "width", 0.0) for g in glyphs.values()) + 0.008
    height = max(getattr(g, "height", 0.0) for g in glyphs.values())
    return glyphs, advance, height


def _place_readout(slots: VGroup, point: np.ndarray, state, occupied=(), obstacles=(),
                   markers=(), own_marker=-1, viewport=None, contour_weights=(),
                   sector=0) -> tuple:
    """Place one horizontal (z1,z2) label against every current-frame obstacle.

    The box is attached to its own true point by the nearest corner: there is
    no leader and no arrow. Candidates differ only in which sector they use
    and how far that corner sits from the point, so a readout never drifts
    away from the state it names.
    """
    text = readout_text(state).ljust(16)
    slots.number_text = text.rstrip()
    width, height = slots.width_box, slots.height_box
    xmin, xmax, ymin, ymax = viewport
    origin = slots.origin
    half_x, half_y = width / 2, height / 2
    candidates = []
    for gap_index, gap in enumerate(READOUT_GAPS):
        for sector_index, (sx, sy) in enumerate(READOUT_SECTORS):
            x = point[0] + gap if sx > 0 else point[0] - gap - width
            y = point[1] + gap if sy > 0 else point[1] - gap - height
            cx, cy = x + half_x, y + half_y
            outside = int(x < xmin or x + width > xmax or y < ymin or y + height > ymax)
            # Overlapping any other text — a readout already placed, a contour
            # label or the equation panel — is the one collision that must
            # never happen, so it is counted on its own and ranked first.
            hits = 0
            for ox, oy, ohx, ohy in (*occupied, *obstacles, slots.panel_box):
                if abs(cx - ox) < half_x + ohx + 0.02 and abs(cy - oy) < half_y + ohy + 0.02:
                    hits += 1
            # A state marker must stay visible next to its own coordinate box.
            markers_hit = 0
            for index, (mx, my, mr) in enumerate(markers):
                if index == own_marker:
                    continue
                near_x = min(max(mx, x), x + width)
                near_y = min(max(my, y), y + height)
                if math.hypot(mx - near_x, my - near_y) < mr:
                    markers_hit += 1
            # A box whose rectangle encloses a contour radius prints a circle
            # through its digits. Exact nearest/farthest radii are used, so a
            # box that merely touches a circle at its corner is clean. Bright
            # principal curves through the digits are ranked above mild grid
            # crossings so neither a nor a strike can win over a clean box.
            nearest, farthest = _rect_radial_span(x, y, width, height, origin)
            severe = mild = 0
            for radius, weight in contour_weights:
                if nearest < radius < farthest:
                    if weight:
                        severe += weight
                    else:
                        mild += weight
            axis_hits = int(y < origin[1] < y + height) + int(x < origin[0] < x + width)
            candidates.append((hits + markers_hit, outside,
                               severe,
                               0 if gap_index < READOUT_NEAR_GAPS else 1,
                               0 if sector_index == sector else 1,
                               mild,
                               axis_hits, gap_index, x, y, gap))
    # Text on text and a hidden marker outrank everything else; a bright
    # principal curve through the digits comes next, then the requested
    # attachment window, so a readout only leaves it when no nearby candidate
    # is free of a collision.
    _, _, _, _, _, _, _, gap_index, x, y, gap = min(candidates)

    reference = slots.glyphs["0"].height
    for i, char in enumerate(text):
        slots[i].become(slots.glyphs[char])
        slots[i].set_color(slots.color)
        # One shared baseline: a glyph centred in its own box floats the period
        # to mid height, where it reads as a multiplication dot.
        offset = READOUT_BASELINE_OFFSET.get(char, 0.0) * reference
        slots[i].move_to([x + (i + .5) * slots.advance, y + offset + slots[i].height / 2, 0.0])
        slots[i].set_opacity(1.0 if char != " " else 0.0)
    box = (x + half_x, y + half_y, half_x + .08, half_y + .08)
    slots.placed_box = box
    slots.placed_corner = (x, y)
    slots.placed_candidates = tuple(candidates)
    slots.placed_gap = gap
    slots.placed_sector = READOUT_SECTORS.index(
        (1.0 if x >= point[0] else -1.0, 1.0 if y >= point[1] else -1.0))
    return box


def build_readouts(static, dynamic, clock: ValueTracker, panel_box, viewport,
                   contour_labels) -> VGroup:
    """One live coordinate pair per phase state, each in that state's own colour.

    Every box is attached to its own true point by a near corner, so nothing
    has to point at it: the corner is already the anchor. A point that has
    not been launched yet has no readout at all: its glyphs stay invisible
    and it reserves no space.
    """
    glyphs, advance, height = _readout_templates()
    group = VGroup()
    anchors = (
        (dynamic.states[0], dynamic.marker_radius[0]),
        (dynamic.states[1], dynamic.marker_radius[1]),
        (dynamic.states[2], dynamic.marker_radius[2]),
        (dynamic.counterexample_state, dynamic.marker_radius[3]),
    )
    for owner, radius in anchors:
        slots = VGroup(*[VMobject() for _ in range(16)])
        slots.glyphs, slots.advance, slots.height_box = glyphs, advance, height
        slots.width_box, slots.marker_radius = 16 * advance, radius
        slots.color = owner.get_color()
        slots.panel_box, slots.origin = panel_box, static.axes.c2p(0, 0)
        slots.number_text = ""
        slots.visible = False
        slots.placed_box = None
        slots.placed_corner = None
        slots.set_z_index(LABEL_Z)
        group.add(slots)
    group.anchors = anchors
    group.visible_slots = ()

    def update(_group) -> None:
        now = clock.get_value()
        # A trial that has not been launched yet is not in the pane: no
        # marker, no history and no readout before its launch time.
        active = [(index, trial_state(t0, r0, theta0, now))
                  for index, (t0, r0, theta0) in enumerate(TRIALS)
                  if trial_launched(t0, now)]
        active.append((len(TRIALS), counterexample_at(now)))
        # Existing contour labels count as obstacles so a readout never lands
        # on one; they are placed first and never move out of the way.
        obstacles = [(label.get_center()[0], label.get_center()[1],
                      label.width / 2 + 0.06, label.height / 2 + 0.06)
             for label in contour_labels]
        contour_weights = ((image_radius(now) * UNIT, True),
                           (envelope_radius(now) * UNIT, False),
                           (C_RADIUS * UNIT, False),
                           (UNIT, True))
        occupied = []
        markers = []
        sectors = []
        visible = []
        for position, (index, state) in enumerate(active):
            sector = index
            for earlier, (_, other) in enumerate(active[:position]):
                if np.allclose(state, other, atol=1e-12):
                    # Coincident anchors: the second box goes to the sector
                    # across the shared point from the first one.
                    sector = READOUT_OPPOSITE[sectors[earlier]]
                    break
            slots = group[index]
            occupied.append(_place_readout(
                slots, static.axes.c2p(*state[:2]), state, occupied,
                obstacles=obstacles, markers=markers, own_marker=index,
                viewport=viewport, contour_weights=contour_weights,
                sector=sector))
            sectors.append(slots.placed_sector)
            slots.visible = True
            visible.append(slots)
        for index, slots in enumerate(group):
            if any(index == active_index for active_index, _ in active):
                continue
            # Not launched yet: the slot stays empty and reserves nothing.
            for glyph in slots:
                glyph.set_opacity(0.0)
            slots.visible = False
            slots.placed_box = None
            slots.placed_corner = None
            slots.number_text = ""
        group.occupied_boxes = tuple(occupied)
        group.visible_slots = tuple(visible)

    group.add_updater(update)
    update(group)
    return group


# ------------------------------------------------------------------ dynamic layers
def build_layers(tau: ValueTracker):
    axes = build_axes()
    exact_orbit = VMobject(stroke_color=C_STATE, stroke_width=W_ORBIT)
    angles = np.linspace(0.0, 2.0 * math.pi, 257)
    exact_orbit.set_points_as_corners([axes.c2p(math.cos(a), math.sin(a)) for a in angles])
    exact_orbit.set_z_index(Z_ORBIT)
    origin = Dot(axes.c2p(0.0, 0.0), radius=ORIGIN_DOT_RADIUS,
                 color=C_AXIS).set_z_index(Z_AXIS + 1)
    initial_ring = _dash_dot_ring()
    image_ring = VMobject(stroke_color=C_IMAGE, stroke_width=W_IMAGE).set_z_index(Z_IMAGE)
    image_ring.set_points(_UNIT_CIRCLE_POINTS)
    envelope_dots = VGroup(*[
        Dot(axes.c2p(0.0, 0.0), radius=ENVELOPE_DOT_RADIUS, color=C_ENVELOPE)
        for _ in range(ENVELOPE_DOTS)
    ]).set_z_index(Z_ENVELOPE)

    trails = VGroup()
    states = VGroup()
    marker_radius = []
    for index, color in enumerate(TRIAL_COLORS):
        segments = VGroup()
        for seg_index in range(TAIL_SEGMENTS):
            segment = VMobject(stroke_color=color, stroke_width=W_TAIL)
            segment.set_stroke(opacity=_tail_opacity(seg_index))
            segment.set_points_as_corners([PLOT_CENTER, PLOT_CENTER])
            segments.add(segment.set_z_index(Z_TRAIL))
        trails.add(segments)
        if index == 0:
            # A is drawn as an open ring, the marker it has always had.
            marker = VMobject(stroke_color=color, stroke_width=W_TAIL)
            marker.set_points(_UNIT_CIRCLE_POINTS * A_MARKER_RADIUS + axes.c2p(0.0, 0.0))
            marker_radius.append(A_MARKER_RADIUS)
        else:
            marker = Dot(axes.c2p(0.0, 0.0), radius=STATE_DOT_RADIUS, color=color)
            marker_radius.append(STATE_DOT_RADIUS)
        marker.base_fill_opacity = marker.get_fill_opacity()
        marker.base_stroke_opacity = marker.get_stroke_opacity()
        states.add(marker.set_z_index(Z_STATE))
    counterexample_trail = VGroup()
    for index in range(TAIL_SEGMENTS):
        segment = VMobject(stroke_color=C_STATE, stroke_width=W_TAIL)
        segment.set_stroke(opacity=_tail_opacity(index))
        segment.set_points_as_corners([PLOT_CENTER, PLOT_CENTER])
        counterexample_trail.add(segment.set_z_index(Z_TRAIL))
    counterexample_state = Dot(axes.c2p(*counterexample_at(0.0)), radius=COUNTEREXAMPLE_DOT_RADIUS,
                               color=C_STATE).set_z_index(Z_STATE)
    marker_radius.append(COUNTEREXAMPLE_DOT_RADIUS)
    dynamic = VGroup(image_ring, envelope_dots, trails, states, counterexample_trail,
                     counterexample_state)
    dynamic.image_ring = image_ring
    dynamic.envelope_dots = envelope_dots
    dynamic.trails = trails
    dynamic.states = states
    dynamic.counterexample_trail = counterexample_trail
    dynamic.counterexample_state = counterexample_state
    dynamic.marker_radius = tuple(marker_radius)

    def update(group) -> None:
        now = tau.get_value()
        image_ring.set_points(_UNIT_CIRCLE_POINTS * (image_radius(now) * UNIT) + axes.c2p(0, 0))
        radius = envelope_radius(now) * UNIT
        for index, dot in enumerate(envelope_dots):
            angle = 2.0 * math.pi * index / ENVELOPE_DOTS
            dot.move_to(axes.c2p(0.0, 0.0) + radius * np.array([math.cos(angle), math.sin(angle), 0.0]))
        # Each point has its own elapsed time: it is the global clock minus
        # its own launch time, so a point launched later owns a shorter tail
        # and a shorter history than the points that started earlier.
        for (t0, r0, theta0), segments, dot in zip(TRIALS, trails, states):
            elapsed = trial_elapsed(t0, now)
            window = min(elapsed, TAIL_DT)
            start = elapsed - window
            step = window / TAIL_SEGMENTS
            for index, segment in enumerate(segments):
                if window <= 0.0:
                    segment.set_stroke(opacity=0.0)
                    continue
                segment.set_stroke(opacity=_tail_opacity(index))
                segment.set_points_as_corners([
                    axes.c2p(*state_at(t0, r0, theta0, start + index * step)),
                    axes.c2p(*state_at(t0, r0, theta0, start + (index + 1) * step)),
                ])
            # A point that has not been launched yet is not in the pane at
            # all: no marker and no history, before its launch time.
            if trial_launched(t0, now):
                dot.set_fill(opacity=dot.base_fill_opacity)
                dot.set_stroke(opacity=dot.base_stroke_opacity)
                dot.move_to(axes.c2p(*state_at(t0, r0, theta0, elapsed)))
            else:
                dot.set_fill(opacity=0.0)
                dot.set_stroke(opacity=0.0)
                dot.move_to(axes.c2p(*state_at(t0, r0, theta0, 0.0)))
        # The counterexample is launched at t0 = 0, so it owns the launch-0
        # clock and its tail is the full trailing window.
        window = min(now, TAIL_DT)
        start = now - window
        step = window / TAIL_SEGMENTS
        for index, segment in enumerate(counterexample_trail):
            if window <= 0.0:
                segment.set_stroke(opacity=0.0)
                continue
            segment.set_stroke(opacity=_tail_opacity(index))
            segment.set_points_as_corners([
                axes.c2p(*counterexample_at(start + index * step)),
                axes.c2p(*counterexample_at(start + (index + 1) * step)),
            ])
        counterexample_state.move_to(axes.c2p(*counterexample_at(now)))

    dynamic.add_updater(update)
    update(dynamic)
    static = VGroup(exact_orbit, axes, origin, initial_ring)
    static.axes = axes
    static.exact_orbit = exact_orbit
    static.origin = origin
    static.initial_ring = initial_ring
    return static, dynamic


# ------------------------------------------------------------------ contour labels
def build_labels(static, dynamic, tau: ValueTracker) -> VGroup:
    """Color-matched contour labels that follow the geometry they name."""
    axes = static.axes
    frame_half_width = FRAME_WIDTH / 2
    frame_half_height = TOP_FRAME_HEIGHT / 2
    x_label = MathTex(r"z_1", color=C_AXIS).scale(LABEL_SCALE)
    x_label.move_to(axes.x_axis.get_end() + np.array([-0.56, 0.16, 0.0]))
    y_label = MathTex(r"z_2", color=C_AXIS).scale(LABEL_SCALE)
    y_label.move_to(axes.y_axis.get_end() + np.array([0.16, -0.56, 0.0]))
    for label in (x_label, y_label):
        if label.get_left()[0] < -frame_half_width + 0.08 or label.get_right()[0] > frame_half_width - 0.08:
            raise ValueError("Phase axis label exceeds frame clearance")
        if label.get_bottom()[1] < -frame_half_height + 0.08 or label.get_top()[1] > frame_half_height - 0.08:
            raise ValueError("Phase axis label exceeds frame clearance")
    if x_label.get_right()[0] > axes.x_axis.get_end()[0] - 0.12 or y_label.get_top()[1] > axes.y_axis.get_end()[1] - 0.12:
        raise ValueError("Phase axis label overlaps an arrow tip")
    initial_label = MathTex(r"\partial B_{0.5}", color=C_INITIAL).scale(LABEL_SCALE)
    image_label = MathTex(r"\Phi_\tau(\partial B_{0.5})", color=C_IMAGE).scale(LABEL_SCALE)
    envelope_label = MathTex(r"0.5e^{-0.6\tau}", color=C_ENVELOPE).scale(LABEL_SCALE)
    orbit_label = MathTex(r"r=1", color=C_STATE).scale(LABEL_SCALE)
    labels = VGroup(x_label, y_label, initial_label, image_label, envelope_label, orbit_label)
    for label in labels:
        label.set_z_index(LABEL_Z)

    def update(_group) -> None:
        # Keep each contour label in its own outward quadrant, compensating
        # both coordinates for the full rendered box dimensions. The radial
        # gap is a model distance, so it is scaled with the isotropic map.
        gap = LABEL_RADIAL_GAP * UNIT
        initial_angle = 2.42
        initial_label.move_to(axes.c2p(C_RADIUS * math.cos(initial_angle),
                                       C_RADIUS * math.sin(initial_angle))
                              + np.array([-gap - initial_label.width / 2,
                                          gap + initial_label.height / 2, 0.0]))
        image_r = image_radius(tau.get_value())
        image_angle = 0.72
        image_label.move_to(axes.c2p(image_r * math.cos(image_angle),
                                     image_r * math.sin(image_angle))
                            + np.array([gap + image_label.width / 2,
                                        gap + image_label.height / 2, 0.0]))
        envelope_r = envelope_radius(tau.get_value())
        # Keep the whole glyph box outside the fixed initial r=0.5 ring even
        # when the shrinking envelope has moved inside it: anchor the label on
        # the larger of the two radii so it never collapses toward the origin.
        envelope_anchor_r = max(envelope_r, C_RADIUS)
        envelope_angle = -2.50
        envelope_label.move_to(axes.c2p(envelope_anchor_r * math.cos(envelope_angle),
                                        envelope_anchor_r * math.sin(envelope_angle))
                               + np.array([-gap - envelope_label.width / 2,
                                           -gap - envelope_label.height / 2, 0.0]))
        orbit_label.move_to(axes.c2p(0.72, 0.82))

    labels.add_updater(update)
    update(labels)
    labels.axis_labels = VGroup(x_label, y_label)
    labels.initial_boundary = initial_label
    labels.image_boundary = image_label
    labels.comparison_envelope = envelope_label
    labels.invariant_orbit = orbit_label
    return labels


def pane_viewport(frame_height: float) -> tuple[float, float, float, float]:
    """Readout placement viewport: the frame shrunk by the label margin."""
    half_width, half_height = FRAME_WIDTH / 2, frame_height / 2
    return (-half_width + 0.15, half_width - 0.15, -half_height + 0.15, half_height - 0.15)


def _play_clock(scene: Scene, tau: ValueTracker) -> None:
    scene.wait(T_STATIC)
    scene.play(tau.animate.set_value(TAU_END), run_time=T_MOTION, rate_func=linear)
    scene.wait(T_HOLD)


def keepout_boxes(labels, panel, readouts):
    """Every text box the frozen field must avoid in the current frame.

    A readout of a point that has not been launched yet is invisible, so it
    reserves no space and must not cut a hole in the background.
    """
    return (*labels, panel, *readouts.visible_slots)


def build_film(tau: ValueTracker):
    """Build one 1920×1440 phase-plane pane in the model frame active now.

    The field keep-out is owned by the readout group, whose updater list is
    [place the live readouts, re-cut the frozen field]. `Scene.update_mobjects`
    walks the top-level mobjects in the order they were added — dynamic,
    labels, readouts — so in every frame the contour labels and the readouts
    have already moved when the field is cut, and the field is always clear of
    the boxes the viewer actually sees.
    """
    static, dynamic = build_layers(tau)
    field = build_field()
    labels = build_labels(static, dynamic, tau)
    panel, panel_box = build_equation_panel()
    readouts = build_readouts(static, dynamic, tau, panel_box,
                              pane_viewport(TOP_FRAME_HEIGHT), labels)

    def cut_field(_mob) -> None:
        update_field(field, tau.get_value(),
                     tuple(_text_box(box) for box in keepout_boxes(labels, panel, readouts)))

    readouts.add_updater(cut_field)
    cut_field(readouts)
    return static, dynamic, labels, panel, readouts, field


class LocalExponentialStability(Scene):
    """Phase-plane film: local estimate, the r=1 counterexample, live coordinates.

    Composite top pane: 1920×1440 pixels, model frame 16×12, isotropic.
    """

    PANE_PIXELS = TOP_PANE_PIXELS

    def __init__(self, *args, **kwargs) -> None:
        _apply_pane_size(*self.PANE_PIXELS)
        super().__init__(*args, **kwargs)

    def construct(self) -> None:
        _apply_pane_size(*self.PANE_PIXELS)
        self.camera.background_color = WHITE
        tau = ValueTracker(0.0)
        static, dynamic, labels, panel, readouts, field = build_film(tau)
        # Order matters: the frozen field is added first so it is painted
        # behind every principal curve, then the dynamic layer, the contour
        # labels, the panel and the readouts. The field keep-out is the
        # readout group's last updater, so it always runs last in the frame.
        self.add(tau, field, static, dynamic, labels, panel, readouts)
        _play_clock(self, tau)


# ------------------------------------------------------------------ composite contract
# The 1920×2160 composite is the row-wise stack of the two native renders:
#
#   top    local_exponential_stability.mp4  1920×1440, model 16×12
#   bottom local_exponential_distance.mp4   1920×720,  model 16×6
#
# Both panes are drawn at 120 px per scene unit, so `vstack` only concatenates
# rows: no axis, trace, glyph or dot is rescaled, and the model clock is the
# same 8.9 s film in each. The stack is done by ffmpeg (see README §5) rather
# than inside one Manim frame, which would need a 16×18 model frame and a
# second, stretched model→scene mapping for the bottom pane.
COMPOSITE_PIXELS = (1920, TOP_PANE_PIXELS[1] + BOTTOM_PANE_PIXELS[1])
