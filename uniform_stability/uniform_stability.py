"""Uniform stability for a time-modulated conservative Duffing oscillator.

The model is
    x' = -a(t)y,  y' = a(t)(x + 2x^3),  a(t)=1+0.35 sin(t),
with conserved H(x,y)=(x^2+y^2)/2+x^4/2.  Its exact solution from an axis
initial state (A,0) uses U(t)=t+0.35(1-cos(t)) and Jacobi elliptic functions.
The energy estimate gives a common delta(epsilon) for every start time; the
display keeps epsilon=1 and delta=0.75.

Two experiments share ONE initial state z0=(0.65,0), ONE conserved-energy
orbit H=H0 and ONE elapsed-time clock tau: case A starts at t0=0, case B at
t0=pi.  At tau=0 their markers coincide on the same point of the shared
orbit; on the shared linear clock they separate only because U(t0+tau)-
U(t0) differs, i.e. purely through the start time.  The control separation
at tau=pi/2, pi, 4 is 0.5416723, 1.1007505, 0.8644282; both endpoints stay
nonzero.  One subdued reference orbit carries H=H0; per-case past-only
history trails and live markers are drawn on top of it.

The background streamlines are the exact H>1 Duffing energy contours,
drawn once in the guide's very pale static-flowline colour: because
f(t,z)=a(t) grad-perp H with a(t)>0, they are the true streamline geometry
at every absolute time t and need no traveling band or second field layer.
A full-frame static grid sits below contours, trajectories and axes.

This scene has a user-approved text exception: a fixed upper-left system
panel, one live coordinate label per case, and delta/epsilon ring labels.
There is still no title, prose or time rail, and the labelled markers share
one filled-dot style and one clock.

The upper-left panel prints the time-varying right-hand side together with
a(t) itself; the grid is cut around that panel's real bounds instead of
being covered by a card.  Each case carries a live coordinate-only label,
showing signed two-decimal model coordinates, driven by the same exact
state that places its marker.  The label rides beside its own marker: the
t0=0 case reads upper-right of its dot, the t0=pi case lower-right, so the
two labels stay apart where the two markers coincide at tau=0.

The live labels carry no backing either.  The linework that would run
through them -- the two history trails, the shared reference orbit, the
delta and epsilon rings, the axes, the static grid and the exact energy
contours -- is cut locally at the label bounds: every stroke stops at the
label and resumes after it, and no stroke is hidden as a whole or bridged
across the gap.

The film runs 1.3 seconds static, 16 seconds of linear physical time from
tau=0 to tau=4, and a 1.8 second true final-state hold (19.1 seconds total).
"""


from __future__ import annotations

from functools import lru_cache
from scipy.special import ellipj, ellipk
from types import SimpleNamespace
from typing import NamedTuple

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    UL,
    WHITE,
    Axes,
    Dot,
    Line,
    MathTex,
    Scene,
    ValueTracker,
    VMobject,
    VGroup,
    config,
    linear,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# Export params live in export.py.
film_utils.apply_scene_export(Path(__file__), "UniformStability")


# --------------------------------------------------------------------------- #
# The time-modulated conservative Duffing carrier.
# --------------------------------------------------------------------------- #
Z0 = np.array([0.65, 0.0])
EPSILON = 1.0
DELTA = 0.75
TAU_END = 4.0
DELTA_PROOF = float(np.sqrt((np.sqrt(1.0 + 4.0 * EPSILON**2) - 1.0) / 2.0))
HISTORY_WINDOW = TAU_END

# The two fixed experiment cases: same z0, same orbit, different start times.
T0_FIRST = 0.0
T0_SECOND = float(np.pi)


class ExperimentCase(NamedTuple):
    """One experiment's start time and identity color."""

    t0: float
    color: str


EXPERIMENT_CASES = (
    ExperimentCase(T0_FIRST, film_utils.MAGENTA),
    ExperimentCase(T0_SECOND, film_utils.MAGENTA),
)
C_STATE = EXPERIMENT_CASES[0].color
C_AXIS, C_EPSILON, C_DELTA = film_utils.AXIS_INK, "#D39A24", "#718C8A"

# Film clock: static opening, one linear elapsed-time run, then a frozen end.
STATIC_RUN, MOTION_RUN, HOLD_RUN = 1.3, 16.0, 1.8
MOTION_START = STATIC_RUN
MOTION_END = MOTION_START + MOTION_RUN
FILM_END = MOTION_END + HOLD_RUN
PHYSICAL_TIME_PER_SECOND = TAU_END / MOTION_RUN

# Duffing parameters: U(t) = integral_0^t a(s) ds, a(t)=1+.35 sin(t).
MODULATION_AMPLITUDE = 0.35
FIELD_CURVE_ENERGIES = (1.04, 1.10, 1.20, 1.35, 1.55, 1.80)
# Guide colour for very pale static background flowlines.  Opacity stays
# above the #E4E9EC grid so the exact streamlines remain legible.
FIELD_COLOR = "#C4CDD0"
FIELD_STROKE_WIDTH = 1.4
FIELD_OPACITY = 0.55
GRID_STEP = 0.2  # model units; MODEL_SCALE is shared, so the grid is isotropic
GRID_COLOR = film_utils.STABILITY_GRID
GRID_STROKE = 0.9
ORBIT_SEGMENTS = 180
REFERENCE_STROKE = 1.6
REFERENCE_OPACITY = 0.30
HISTORY_OPACITY_FLOOR, HISTORY_OPACITY_TOP = 0.18, 0.80
STATE_DOT_RADIUS = 0.075
TRAIL_STROKE = 2.4

Z_GRID = -2.5
Z_FIELD = -1.0
Z_RING = 1.0
Z_TRAJECTORY = 2.0
Z_STATE = 3.0
Z_TEXT = 4.0

MODEL_SCALE = 3.3
AXIS_MARGIN = 0.2
FRAME_HALF_WIDTH = config.frame_width / 2.0
FRAME_HALF_HEIGHT = config.frame_height / 2.0
X_HALF_RANGE = (FRAME_HALF_WIDTH - AXIS_MARGIN) / MODEL_SCALE
Y_HALF_RANGE = (FRAME_HALF_HEIGHT - AXIS_MARGIN) / MODEL_SCALE
AXIS_STROKE_WIDTH = 3.0
AXIS_TIP_LENGTH = 0.24
AXIS_TIP_WIDTH = 0.18


# User-approved text exception for this scene: fixed upper-left system panel,
# per-case live coordinate labels, and delta/epsilon ring labels only.
EQUATION_FONT_SIZE = 26
EQUATION_CORNER_BUFF = 0.55
EQUATION_LINE_GAP = 0.14
SYSTEM_EQUATIONS_TEX = (
    r"\dot x=-a(t)y",
    r"\dot y=a(t)(x+2x^3)",
    r"a(t)=1+0.35\sin t",
)
BOUNDARY_LABEL_FONT_SIZE = 28
BOUNDARY_LABEL_GAP = 0.30
TEXT_CLEARANCE = 0.14
DELTA_LABEL_ANGLE = float(np.deg2rad(160.0))
EPSILON_LABEL_ANGLE = float(np.deg2rad(215.0))

# One fixed-width coordinate readout per case: a signed 2-decimal (x, y)
# pair with no identity prefix.  Glyphs are precompiled; changed slots are
# replaced at anchors captured from this template, so no frame compiles or
# reflows TeX.
READOUT_FONT_SIZE = 24
READOUT_DECIMALS = 2
READOUT_GLYPHS = "0123456789+−"
# U+2212 is the readout's negative sign.  Compile it through the text-font
# minus so the default LaTeX engine (utf8 inputenc, T1) accepts the glyph.
READOUT_GLYPH_TEX = {"−": r"\text{\textminus}"}
# Bottom-edge offsets in digit heights: digits sit on the baseline, the plus
# bar is nudged to math-axis height, and the bare minus bar is lifted there.
READOUT_BASELINE_OFFSET = {"+": -0.05, "−": 0.28}
LABEL_TAIL = ("(", "+", "0", ".", "0", "0", ",", "+", "0", ".", "0", "0", ")")
LABEL_FIELD_ARGS = ((1, 2, 4, 5), (7, 8, 10, 11))
# One clearance between the marker edge and the nearest label edge.
LABEL_DOT_GAP = 0.12


# --------------------------------------------------------------------------- #
# The model: exact Jacobi flow on one conserved-energy orbit.
# --------------------------------------------------------------------------- #
def rhs(t: float, z: np.ndarray) -> np.ndarray:
    """Duffing vector field at the shared absolute physical time t."""
    x, y = np.asarray(z, dtype=float)
    scale = 1.0 + MODULATION_AMPLITUDE * np.sin(float(t))
    return scale * np.array([-y, x + 2.0 * x**3])


def energy(z: np.ndarray) -> float:
    """Conserved energy H = (x^2+y^2)/2 + x^4/2."""
    x, y = np.asarray(z, dtype=float)
    return 0.5 * (x*x + y*y) + 0.5*x**4


def u_clock(t: float) -> float:
    """Integrated positive modulation U(t) = integral_0^t (1+.35 sin s) ds."""
    t = float(t)
    return t + MODULATION_AMPLITUDE * (1.0 - np.cos(t))


def phase_of(t0: float, tau: float) -> float:
    """Autonomous orbit phase advanced between t0 and t0+tau: U(t0+tau)-U(t0)."""
    return u_clock(float(t0) + float(tau)) - u_clock(float(t0))


def orbit_state(v: float, amplitude: float) -> np.ndarray:
    """Position at autonomous phase v on the orbit started from (amplitude, 0)."""
    amplitude = float(amplitude)
    omega = float(np.sqrt(1.0 + 2.0 * amplitude**2))
    parameter = amplitude**2 / omega**2
    sn, cn, dn, _ = ellipj(omega * float(v), parameter)
    return np.array([amplitude * cn, amplitude * omega * sn * dn])


def state_at(t0: float, tau: float, amplitude: float) -> np.ndarray:
    """Exact solution from (amplitude, 0) after elapsed tau from start t0."""
    return orbit_state(phase_of(t0, tau), amplitude)


def global_time_at_video(video_s: float) -> float:
    """One elapsed-time clock, linear only during the motion interval."""
    return float(np.clip(video_s - MOTION_START, 0.0, MOTION_RUN) * PHYSICAL_TIME_PER_SECOND)


def elapsed_tau(t: float) -> float:
    """The one shared elapsed time; both cases always read the same value."""
    return float(np.clip(float(t), 0.0, TAU_END))


def video_second_of(tau: float) -> float:
    """Video second at which the linear elapsed-time clock reaches tau."""
    return MOTION_START + float(tau) / PHYSICAL_TIME_PER_SECOND


def history_span(tau: float) -> tuple[float, float]:
    """Causal elapsed-time window of a drawn history: at most TAU_END long."""
    end = elapsed_tau(tau)
    return max(0.0, end - HISTORY_WINDOW), end


# --------------------------------------------------------------------------- #
# Approved text elements: system panel, boundary labels, live readouts.
# --------------------------------------------------------------------------- #
def build_equations() -> VGroup:
    """Fixed upper-left system panel; no title, prose or opaque backing."""
    lines = VGroup(
        *[
            MathTex(tex, font_size=EQUATION_FONT_SIZE, color=C_AXIS)
            for tex in SYSTEM_EQUATIONS_TEX
        ]
    )
    lines.arrange(DOWN, aligned_edge=LEFT, buff=EQUATION_LINE_GAP)
    lines.to_corner(UL, buff=EQUATION_CORNER_BUFF)
    lines.set_z_index(Z_TEXT)
    return lines


def build_boundary_label(
    tex: str, color: str, center, radius: float, angle: float
) -> MathTex:
    """Identify one boundary ring from just outside its actual radius."""
    direction = np.array([np.cos(angle), np.sin(angle), 0.0])
    label = MathTex(tex, font_size=BOUNDARY_LABEL_FONT_SIZE, color=color)
    label.move_to(center + (radius + BOUNDARY_LABEL_GAP) * direction)
    label.set_z_index(Z_TEXT)
    return label


def format_coordinate(value: float) -> str:
    """Signed fixed-point coordinate using U+2212 and no negative zero."""
    rounded = round(float(value), READOUT_DECIMALS)
    if rounded == 0.0:
        rounded = 0.0
    return f"{rounded:+.{READOUT_DECIMALS}f}".replace("-", "−")


@lru_cache(maxsize=None)
def glyph_pool(color: str) -> dict[str, MathTex]:
    """Every variable glyph compiled once per identity colour."""
    return {
        char: MathTex(
            READOUT_GLYPH_TEX.get(char, char),
            font_size=READOUT_FONT_SIZE,
            color=color,
        ).set_z_index(Z_TEXT)
        for char in READOUT_GLYPHS
    }


def place_slot(slot: SimpleNamespace, baseline_anchor) -> None:
    """Place one dynamic glyph on its field's shared digit baseline.

    The field's fixed ``0`` anchor gives the baseline row and the digit-height
    reference; each character adds its own bottom-edge offset, so digits sit on
    the baseline while the narrow sign glyphs sit at math-axis height.
    """
    baseline = float(baseline_anchor.get_bottom()[1])
    offset = READOUT_BASELINE_OFFSET.get(slot.char, 0.0) * float(baseline_anchor.height)
    center = np.asarray(slot.anchor.get_center())
    slot.mob.move_to(
        np.array([center[0], baseline + offset + 0.5 * slot.mob.height, center[2]])
    )


def build_coordinate_label(color: str) -> tuple[MathTex, SimpleNamespace]:
    """Fixed slots for a signed 2-decimal (x, y) pair; no identity prefix."""
    label = MathTex(
        *LABEL_TAIL,
        arg_separator="",
        font_size=READOUT_FONT_SIZE,
        color=color,
    )
    pool = glyph_pool(color)
    fields = []
    for indexes in LABEL_FIELD_ARGS:
        slots = []
        for index in indexes:
            anchor = label.submobjects[index]
            char = LABEL_TAIL[index]
            anchor.set_opacity(0.0)
            glyph = pool[char].copy()
            label.add(glyph)
            slots.append(SimpleNamespace(mob=glyph, char=char, anchor=anchor))
        fields.append(slots)
    # The opening glyphs are visible too: align them now, because the first
    # refresh skips every slot whose initial character already matches.
    for slots in fields:
        baseline_anchor = slots[1].anchor
        for slot in slots:
            place_slot(slot, baseline_anchor)
    label.set_z_index(Z_TEXT)
    return label, SimpleNamespace(fields=fields, last=None, pool=pool)


def set_readout(readout: SimpleNamespace, x: float, y: float) -> None:
    """Replace only changed glyphs at fixed anchors; no TeX per frame."""
    texts = (format_coordinate(x), format_coordinate(y))
    if texts == readout.last:
        return
    readout.last = texts
    for text, slots in zip(texts, readout.fields):
        baseline_anchor = slots[1].anchor
        for char, slot in zip((text[0], text[1], text[3], text[4]), slots):
            if char == slot.char:
                continue
            slot.char = char
            slot.mob.become(readout.pool[char])
            slot.mob.set_z_index(Z_TEXT)
            place_slot(slot, baseline_anchor)


# --------------------------------------------------------------------------- #
# Ink clipping: the live labels stay unbacked, so the linework that would run
# through them is cut locally instead of being covered by a card.
# --------------------------------------------------------------------------- #
def label_blocker_boxes(labels) -> list[tuple[float, float, float, float]]:
    """Axis-aligned boxes around the visible bounds of each live label.

    The clearance is the one the grid already uses around the equation panel,
    so the ink stops just before the glyphs instead of touching them.
    """
    return [
        (
            float(label.get_left()[0]) - TEXT_CLEARANCE,
            float(label.get_bottom()[1]) - TEXT_CLEARANCE,
            float(label.get_right()[0]) + TEXT_CLEARANCE,
            float(label.get_top()[1]) + TEXT_CLEARANCE,
        )
        for label in labels
    ]


def _segment_hits_box(p, q, box) -> bool:
    """Cheap rejection: do the segment's own bounds meet the box?"""
    x0, y0, x1, y1 = box
    if max(p[0], q[0]) < x0 or min(p[0], q[0]) > x1:
        return False
    if max(p[1], q[1]) < y0 or min(p[1], q[1]) > y1:
        return False
    return True


def _segment_inside_span(p, q, box):
    """The t-interval of the segment p->q that lies inside an axis-aligned box.

    ``None`` means the segment misses the box altogether.
    """
    x0, y0, x1, y1 = box
    dx, dy = q[0] - p[0], q[1] - p[1]
    t_enter, t_exit = 0.0, 1.0
    for edge, direction in (
        (p[0] - x0, -dx),
        (x1 - p[0], dx),
        (p[1] - y0, -dy),
        (y1 - p[1], dy),
    ):
        if direction == 0.0:
            if edge < 0.0:
                return None
            continue
        ratio = edge / direction
        if direction < 0.0:
            if ratio > t_exit:
                return None
            t_enter = max(t_enter, ratio)
        else:
            if ratio < t_enter:
                return None
            t_exit = min(t_exit, ratio)
    return (t_enter, t_exit)


def _outside_spans(p, q, boxes):
    """The t-intervals of the segment p->q that lie outside every box.

    ``None`` means the whole segment survives: it misses every box.
    """
    inside = []
    for box in boxes:
        if not _segment_hits_box(p, q, box):
            continue
        span = _segment_inside_span(p, q, box)
        if span is not None and span[1] - span[0] > 1e-12:
            inside.append(span)
    if not inside:
        return None
    inside.sort()
    merged: list[list[float]] = []
    for start, stop in inside:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], stop)
        else:
            merged.append([start, stop])
    spans, cursor = [], 0.0
    for start, stop in merged:
        if start > cursor:
            spans.append((cursor, start))
        cursor = max(cursor, stop)
    if cursor < 1.0:
        spans.append((cursor, 1.0))
    return spans


def cut_polyline(points, boxes) -> list[np.ndarray] | None:
    """Cut a polyline around the boxes; ``None`` when it misses every one.

    The surviving pieces keep the polyline's order and stay joined wherever
    the polyline itself is joined, so a stroke stops at a box and resumes
    after it instead of being bridged across it.
    """
    pts = np.asarray(points, dtype=float)
    if len(pts) < 2:
        return []
    if not boxes:
        return None
    pieces: list[np.ndarray] = []
    current: list[np.ndarray] | None = None
    open_end = False
    cut = False
    for p, q in zip(pts[:-1], pts[1:]):
        spans = _outside_spans(p, q, boxes)
        if spans is None:
            if current is not None and open_end:
                current.append(q)
            else:
                if current is not None:
                    pieces.append(np.array(current))
                current = [p, q]
            open_end = True
            continue
        cut = True
        for index, (start, stop) in enumerate(spans):
            head = p + start * (q - p)
            tail = p + stop * (q - p)
            if index == 0 and start <= 1e-12 and current is not None and open_end:
                current.append(tail)
            else:
                if current is not None:
                    pieces.append(np.array(current))
                current = [head, tail]
        open_end = bool(spans) and spans[-1][1] >= 1.0 - 1e-12
    if current is not None:
        pieces.append(np.array(current))
    return pieces if cut else None


def corners_to_cubic(points: np.ndarray) -> np.ndarray:
    """A polyline as the cubic control points of the path through it.

    Every anchor is a corner and the two handles of a segment sit on it, so
    the path is the polyline itself: the same layout that
    :meth:`VMobject.set_points_as_corners` produces.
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


def drawn_polyline(mob: VMobject) -> np.ndarray:
    """The vertices of the single polyline a VMobject draws."""
    points = np.asarray(mob.points, dtype=float)
    if len(points) < 4:
        return points
    return np.vstack([points[0::4], points[3::4][-1][None, :]])


def drawn_polylines(mob: VMobject) -> list[np.ndarray]:
    """The polylines a VMobject draws, one array per subpath."""
    points = np.asarray(mob.points, dtype=float)
    if len(points) < 4:
        return []
    anchors, ends = points[0::4], points[3::4]
    pieces, current = [], [anchors[0]]
    for index in range(len(anchors) - 1):
        if np.allclose(ends[index], anchors[index + 1]):
            current.append(anchors[index + 1])
        else:
            pieces.append(np.array(current + [ends[index]]))
            current = [anchors[index + 1]]
    pieces.append(np.array(current + [ends[-1]]))
    return pieces


def segment_enters_box(a, b, box, tolerance: float = 1e-9) -> bool:
    """True when the segment a->b passes through the interior of the box.

    A zero-length edge carries no ink and counts as nothing.  The box is
    shrunk by ``tolerance`` first, so a stroke that ends exactly on the box
    boundary does not count as entering it.
    """
    if np.linalg.norm(np.asarray(b, dtype=float) - np.asarray(a, dtype=float)) <= tolerance:
        return False
    x0, y0, x1, y1 = box
    inner = (x0 + tolerance, y0 + tolerance, x1 - tolerance, y1 - tolerance)
    if inner[0] >= inner[2] or inner[1] >= inner[3]:
        return False
    span = _segment_inside_span(a, b, inner)
    return span is not None and span[1] - span[0] > tolerance


class CutStroke:
    """One drawn stroke together with the polyline it is cut from.

    Cutting replaces the stroke's points with the surviving pieces, each one
    its own subpath, so the ink stops at a label box and resumes after it.
    The stroke keeps its own colour, width and opacity: no row, ring or
    trail is hidden as a whole and no connector is drawn across the gap.
    """

    def __init__(self, mob: VMobject, points) -> None:
        self.mob = mob
        self.points = np.asarray(points, dtype=float)
        self.drawn_whole = True
        self.draw([self.points])

    def set_points(self, points) -> None:
        """Replace the model polyline that this stroke is cut from."""
        self.points = np.asarray(points, dtype=float)
        self.drawn_whole = False

    def draw(self, pieces) -> None:
        """Draw the given pieces, each one its own subpath of the stroke."""
        mob = self.mob
        mob.clear_points()
        for piece in pieces:
            mob.add_subpath(corners_to_cubic(piece))

    def cut(self, boxes) -> None:
        """Cut the stroke around every box, in place."""
        pieces = cut_polyline(self.points, boxes)
        if pieces is None:
            if self.drawn_whole:
                return
            pieces = [self.points]
            self.drawn_whole = True
        else:
            self.drawn_whole = False
            if not pieces:
                # The whole stroke lies inside a box: keep a zero-length path
                # so the stroke still owns a valid geometry but draws no ink.
                pieces = [np.repeat(self.points.mean(axis=0)[None, :], 2, axis=0)]
        self.draw(pieces)


# --------------------------------------------------------------------------- #
# The one shared H=H0 orbit: geometry sampled once, reused by every element.
# --------------------------------------------------------------------------- #
def build_orbit(axes: Axes, amplitude: float) -> SimpleNamespace:
    """Sample the closed H=energy([amplitude,0]) orbit once, in frame points."""
    omega = float(np.sqrt(1.0 + 2.0 * amplitude**2))
    parameter = amplitude**2 / omega**2
    period = 4.0 * float(ellipk(parameter)) / omega
    phases = np.linspace(0.0, period, ORBIT_SEGMENTS + 1)
    points = np.array([axes.c2p(*orbit_state(float(v), amplitude)) for v in phases])
    return SimpleNamespace(amplitude=float(amplitude), period=period, phases=phases, points=points)


def orbit_point_at(orbit: SimpleNamespace, v: float) -> np.ndarray:
    """One mapping from autonomous phase to the shared sampled orbit (wraps)."""
    grid = (float(v) % orbit.period) / orbit.period * ORBIT_SEGMENTS
    index = min(int(grid), ORBIT_SEGMENTS - 1)
    blend = grid - float(index)
    return orbit.points[index] + blend * (orbit.points[index + 1] - orbit.points[index])


def build_reference_orbit(orbit: SimpleNamespace) -> VMobject:
    """The subdued full H=H0 reference orbit: one curve, drawn once, static."""
    curve = VMobject(stroke_color=C_AXIS, stroke_width=REFERENCE_STROKE)
    curve.set_points_as_corners([*orbit.points])
    curve.set_stroke(opacity=REFERENCE_OPACITY)
    curve.set_z_index(Z_TRAJECTORY)
    return curve


# --------------------------------------------------------------------------- #
# Static background layers: full-frame grid and H>1 contours.
# --------------------------------------------------------------------------- #
def build_grid(axes: Axes, blockers=()) -> VGroup:
    """Full-frame static grid: model-unit lines flush with all four edges.

    Lines are cut around each blocker's actual bounding box plus clearance;
    the approved text region therefore stays clear without a backing card.
    """
    x_half = FRAME_HALF_WIDTH / MODEL_SCALE
    y_half = FRAME_HALF_HEIGHT / MODEL_SCALE
    columns = int(np.floor(x_half / GRID_STEP + 1e-9))
    rows = int(np.floor(y_half / GRID_STEP + 1e-9))
    boxes = [
        (
            mob.get_left()[0] - TEXT_CLEARANCE,
            mob.get_bottom()[1] - TEXT_CLEARANCE,
            mob.get_right()[0] + TEXT_CLEARANCE,
            mob.get_top()[1] + TEXT_CLEARANCE,
        )
        for mob in blockers
    ]

    def free_spans(lo: float, hi: float, blocked) -> list[tuple[float, float]]:
        spans, cursor = [], lo
        for start, stop in sorted(blocked):
            start, stop = max(start, lo), min(stop, hi)
            if stop <= cursor:
                continue
            if start > cursor:
                spans.append((cursor, start))
            cursor = max(cursor, stop)
        if cursor < hi:
            spans.append((cursor, hi))
        return [span for span in spans if span[1] - span[0] > 1e-6]

    grid = VGroup()
    for k in range(-columns, columns + 1):
        x = float(axes.c2p(k * GRID_STEP, 0.0)[0])
        blocked = [
            (bottom, top) for left, bottom, right, top in boxes if left <= x <= right
        ]
        for low, high in free_spans(-FRAME_HALF_HEIGHT, FRAME_HALF_HEIGHT, blocked):
            grid.add(Line((x, low, 0.0), (x, high, 0.0)))
    for k in range(-rows, rows + 1):
        y = float(axes.c2p(0.0, k * GRID_STEP)[1])
        blocked = [
            (left, right) for left, bottom, right, top in boxes if bottom <= y <= top
        ]
        for low, high in free_spans(-FRAME_HALF_WIDTH, FRAME_HALF_WIDTH, blocked):
            grid.add(Line((low, y, 0.0), (high, y, 0.0)))
    return grid.set_color(GRID_COLOR).set_stroke(width=GRID_STROKE).set_z_index(Z_GRID)


def field_energy_points(energy_value: float, unit: float) -> np.ndarray:
    """Closed sampled points of one exact noncircular H-level, H>1."""
    amplitude = float(np.sqrt((np.sqrt(1.0 + 8.0 * energy_value) - 1.0) / 2.0))
    omega = float(np.sqrt(1.0 + 2.0 * amplitude**2))
    parameter = amplitude**2 / omega**2
    period = 4.0 * float(ellipk(parameter)) / omega
    autonomous_time = np.linspace(0.0, period, 241)
    sn, cn, dn, _ = ellipj(omega * autonomous_time, parameter)
    x = amplitude * cn
    y = amplitude * omega * sn * dn
    return np.column_stack((x, y, np.zeros_like(x))) * float(unit)


def build_field_group(unit: float) -> VGroup:
    """Static exact Duffing energy contours; their energies exceed epsilon.

    They are the true streamline geometry of f(t,z)=a(t)(-H_y,H_x) at every
    absolute time, so they are drawn once, pale, and never animated.
    """
    group = VGroup()
    for energy_value in FIELD_CURVE_ENERGIES:
        points = field_energy_points(energy_value, unit)
        curve = VMobject(stroke_color=FIELD_COLOR, stroke_width=FIELD_STROKE_WIDTH)
        curve.set_points_as_corners([*points])  # first == last: the level is closed
        curve.set_stroke(opacity=FIELD_OPACITY)
        group.add(curve)
    group.set_z_index(Z_FIELD)
    return group


def ring_tokens(center, radius, tokens, color, width, opacity=1.0) -> VGroup:
    """Lay ``(length, gap)`` tokens along a circle by arc length, one Line each."""
    segments = VGroup()
    circumference = 2.0 * np.pi * radius
    period = sum(length + gap for length, gap in tokens)
    for start in np.arange(0.0, circumference, period):
        offset = 0.0
        for length, gap in tokens:
            a, b = start + offset, start + offset + length
            offset += length + gap
            if b > circumference:
                break
            segments.add(
                Line(
                    center + radius * np.array([np.cos(a / radius), np.sin(a / radius), 0.0]),
                    center + radius * np.array([np.cos(b / radius), np.sin(b / radius), 0.0]),
                    color=color,
                    stroke_width=width,
                ).set_stroke(opacity=opacity)
            )
    return segments


# --------------------------------------------------------------------------- #
# One experiment case: its causal history, live marker and readout.
# --------------------------------------------------------------------------- #
def build_case(
    orbit: SimpleNamespace,
    axes: Axes,
    t0: float,
    color: str,
) -> SimpleNamespace:
    """Sample one case's traversal, live marker and live coordinate label."""
    elapsed_samples = np.linspace(0.0, TAU_END, ORBIT_SEGMENTS + 1)
    path = [orbit_point_at(orbit, phase_of(t0, float(tau))) for tau in elapsed_samples]
    segments = VGroup(
        *[
            Line(path[i], path[i + 1], color=color, stroke_width=TRAIL_STROKE)
            .set_stroke(opacity=0.0)
            for i in range(ORBIT_SEGMENTS)
        ]
    )
    tip = VMobject(stroke_color=color, stroke_width=TRAIL_STROKE)
    tip.set_points_as_corners([path[0], path[0]])
    tip.set_stroke(opacity=0.0)
    center_point = axes.c2p(float(Z0[0]), float(Z0[1]))
    # Both cases use the shared state colour and one filled-dot style.
    dot = Dot(center_point, radius=STATE_DOT_RADIUS, color=color)
    label, readout = build_coordinate_label(color)
    label_anchor = label.submobjects[0]
    # Every drawn piece of this case's history is cut around the live labels.
    segment_strokes = [
        CutStroke(segments[i], [path[i], path[i + 1]]) for i in range(ORBIT_SEGMENTS)
    ]
    tip_stroke = CutStroke(tip, [path[0], path[0]])
    return SimpleNamespace(
        t0=float(t0), color=color, amplitude=orbit.amplitude, path=path,
        elapsed_samples=elapsed_samples,
        mid_times=0.5 * (elapsed_samples[:-1] + elapsed_samples[1:]),
        segments=segments, tip=tip, dot=dot, shown=0,
        segment_strokes=segment_strokes, tip_stroke=tip_stroke,
        label=label, label_anchor=label_anchor, readout=readout,
    )


def update_case(view: SimpleNamespace, axes: Axes, t: float) -> None:
    """Show the causal past-only history and true live state on the shared clock."""
    elapsed = elapsed_tau(t)
    full = min(ORBIT_SEGMENTS, int(elapsed / TAU_END * ORBIT_SEGMENTS))
    for i in range(full):
        age = elapsed - view.mid_times[i]
        fade = 1.0 - age / HISTORY_WINDOW
        view.segments[i].set_stroke(
            opacity=HISTORY_OPACITY_FLOOR
            + (HISTORY_OPACITY_TOP - HISTORY_OPACITY_FLOOR) * max(0.0, fade)
        )
    for i in range(full, view.shown):
        view.segments[i].set_stroke(opacity=0.0)
    view.shown = full

    state = state_at(view.t0, elapsed, view.amplitude)
    live = axes.c2p(*state)
    # The tip's own geometry is the model the cut stroke is cut from; the
    # drawn points are rebuilt when the ink is cut around the live labels.
    view.tip_stroke.set_points([view.path[full], live])
    interval_age = elapsed - view.elapsed_samples[full]
    if np.linalg.norm(live - view.path[full]) < 1e-9:
        view.tip.set_stroke(opacity=0.0)
    else:
        tip_fade = 1.0 - 0.5 * interval_age / HISTORY_WINDOW
        view.tip.set_stroke(
            opacity=HISTORY_OPACITY_FLOOR
            + (HISTORY_OPACITY_TOP - HISTORY_OPACITY_FLOOR) * max(0.0, tip_fade)
        )
    view.dot.move_to(live)
    set_readout(view.readout, float(state[0]), float(state[1]))
    # The label rides beside its own marker: the t0=0 case reads upper-right
    # of its dot, the t0=pi case lower-right, so the two labels stay apart
    # where the two markers coincide.  Edge adjacency uses the real dot and
    # label bounds; the whole label moves as one rigid group, which keeps
    # the fixed glyph slots in place.
    left = float(view.dot.get_right()[0]) + LABEL_DOT_GAP
    if view.t0 == T0_FIRST:
        bottom = float(view.dot.get_top()[1]) + LABEL_DOT_GAP
    else:
        bottom = float(view.dot.get_bottom()[1]) - LABEL_DOT_GAP - float(view.label.height)
    view.label.shift(
        np.array([
            left - float(view.label.get_left()[0]),
            bottom - float(view.label.get_bottom()[1]),
            0.0,
        ])
    )

class UniformStability(Scene):
    """Two start times, one shared z0, one conserved-energy orbit, one clock."""

    def construct(self) -> None:
        self.build()
        self.wait(STATIC_RUN)
        self.play(
            self.tracker.animate.set_value(global_time_at_video(MOTION_END)),
            run_time=MOTION_RUN,
            rate_func=linear,
        )
        self.wait(HOLD_RUN)

    def build(self) -> None:
        """Add every mobject in its opening state; all dynamics read elapsed tau."""
        self.camera.background_color = WHITE
        axes = self.axes = Axes(
            x_range=[-X_HALF_RANGE, X_HALF_RANGE, 1.0],
            y_range=[-Y_HALF_RANGE, Y_HALF_RANGE, 1.0],
            x_length=2.0 * (FRAME_HALF_WIDTH - AXIS_MARGIN),
            y_length=2.0 * (FRAME_HALF_HEIGHT - AXIS_MARGIN),
            tips=True,
            axis_config={
                "color": C_AXIS,
                "stroke_width": AXIS_STROKE_WIDTH,
                "include_ticks": False,
                "tip_height": AXIS_TIP_LENGTH,
                "tip_width": AXIS_TIP_WIDTH,
            },
        )
        # Add matching tips to negative axis ends (start), fully inside frame.
        for axis in (axes.x_axis, axes.y_axis):
            axis.add_tip(
                at_start=True,
                tip_length=AXIS_TIP_LENGTH,
                tip_width=AXIS_TIP_WIDTH,
            )
            axis.start_tip.set_color(C_AXIS)
        unit = axes.x_axis.unit_size
        center = axes.c2p(0.0, 0.0)

        self.tracker = ValueTracker(0.0)

        # Approved fixed text panel; the grid is cut around its real bounds.
        self.equations = build_equations()
        # Full-frame static grid: below all ink.
        self.grid = build_grid(axes, [self.equations])
        # Static exact Duffing energy contours with H > epsilon.
        self.field = build_field_group(unit)
        # Fixed boundaries: thin dashed epsilon, dash-dot delta, never filled.
        self.epsilon = ring_tokens(center, EPSILON * unit, ((0.16, 0.10),), C_EPSILON, 1.8, 0.85)
        self.delta = ring_tokens(
            center, DELTA * unit, ((0.20, 0.08), (0.04, 0.08)), C_DELTA, 2.0, 0.95
        )
        self.epsilon.set_z_index(Z_RING)
        self.delta.set_z_index(Z_RING)
        self.epsilon_label = build_boundary_label(
            r"\varepsilon=1", C_EPSILON, center, EPSILON * unit, EPSILON_LABEL_ANGLE
        )
        self.delta_label = build_boundary_label(
            r"\delta=0.75", C_DELTA, center, DELTA * unit, DELTA_LABEL_ANGLE
        )
        # One shared H=H0 orbit and its subdued reference curve.
        self.orbit = build_orbit(axes, float(Z0[0]))
        self.reference = build_reference_orbit(self.orbit)

        # The two experiment cases: same z0, start times 0 and pi.
        self.cases = [
            build_case(self.orbit, axes, case.t0, case.color)
            for case in EXPERIMENT_CASES
        ]

        # The live labels are unbacked, so every stroke that could run through
        # them is cut around their bounds instead of being covered by a card.
        self.grid_strokes = [CutStroke(line, drawn_polyline(line)) for line in self.grid]
        self.field_strokes = [
            CutStroke(curve, drawn_polyline(curve)) for curve in self.field
        ]
        self.epsilon_strokes = [
            CutStroke(token, drawn_polyline(token)) for token in self.epsilon
        ]
        self.delta_strokes = [
            CutStroke(token, drawn_polyline(token)) for token in self.delta
        ]
        self.reference_stroke = CutStroke(
            self.reference, drawn_polyline(self.reference)
        )
        # The axis strokes are drawn by their own cut strokes: the axis
        # objects keep the geometry the chart maps model numbers through, so
        # only their stroke is handed over.
        self.axis_ink = VGroup()
        self.axis_strokes = []
        for axis in (axes.x_axis, axes.y_axis):
            axis.set_stroke(opacity=0, family=False)
            ink = VMobject(stroke_color=C_AXIS, stroke_width=AXIS_STROKE_WIDTH)
            self.axis_ink.add(ink)
            self.axis_strokes.append(CutStroke(ink, drawn_polyline(axis)))
        self.cut_strokes: list[CutStroke] = [
            *self.grid_strokes,
            *self.field_strokes,
            *self.epsilon_strokes,
            *self.delta_strokes,
            self.reference_stroke,
            *self.axis_strokes,
            *[stroke for view in self.cases for stroke in view.segment_strokes],
            *[view.tip_stroke for view in self.cases],
        ]
        # Cairo redraws a mobject family each frame only when the container
        # (or an ancestor) carries an updater: see Scene.get_moving_mobjects.
        # update_dynamic rewrites these groups' stroke points every frame via
        # cut(), so grid, field and axis_ink must be moving roots here, not
        # static cache roots that keep painting opening-frame pixels.  The
        # updater itself is a no-op signal; the geometry work stays in the
        # single update_dynamic owner.
        self.grid.add_updater(lambda _mob: None)
        self.field.add_updater(lambda _mob: None)
        self.axis_ink.add_updater(lambda _mob: None)
        self.origin = Dot(center, radius=0.055, color=C_AXIS)
        self.origin.set_z_index(Z_TRAJECTORY)
        self.dynamic = VGroup()
        for view in self.cases:
            view.segments.set_z_index(Z_TRAJECTORY)
            view.tip.set_z_index(Z_TRAJECTORY)
            view.dot.set_z_index(Z_STATE)
            view.label.set_z_index(Z_TEXT)
            self.dynamic.add(
                view.segments, view.tip, view.dot, view.label
            )

        def update_dynamic(_mob: VGroup, dt: float = 0.0) -> None:
            t = float(self.tracker.get_value())
            for view in self.cases:
                update_case(view, axes, t)
            # Both labels are placed now, so the ink can be cut around them.
            boxes = label_blocker_boxes([view.label for view in self.cases])
            for stroke in self.cut_strokes:
                stroke.cut(boxes)

        self.dynamic.add_updater(update_dynamic)
        update_dynamic(self.dynamic)
        self.add(
            self.grid,
            self.field,
            self.axis_ink,
            self.axes,
            self.epsilon,
            self.delta,
            self.epsilon_label,
            self.delta_label,
            self.reference,
            self.dynamic,
            self.equations,
            self.origin,
        )
