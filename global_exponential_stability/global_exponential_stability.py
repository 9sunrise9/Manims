"""M13 · Global exponential stability and real-distance decay.

The physical flow is z' = (-0.3 I + ω(t) J)z with ω(t) = 1 + 0.35 sin t and
exact flow X(t0, τ, z0) = exp(-0.3τ)R(Θ(t0, τ))z0,
Θ(t0, τ) = τ + 0.35(cos t0 − cos(t0 + τ)). Two standalone scenes use the
same model and clock.

Composite contract
------------------
The two scenes are stacked vertically into one 1920×2160 video:

* top    ``GlobalExponentialStability``     1920×1440 (model 16×12)
* bottom ``ExponentialDistanceComparison``  1920×720  (model 16×6)

The model width is fixed at 16 units for both panes, so each pane renders at
120 pixels per model unit: stroke widths and font sizes keep the same physical
size across the two panes and nothing is stretched by the stack.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from manim import (
    WHITE,
    Arc,
    LEFT,
    Axes,
    Brace,
    Dot,
    Line,
    MathTex,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    config,
)
from manim.utils.rate_functions import linear

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ------------------------------------------------------------------ panes
FRAME_WIDTH = film_utils.PANE_FRAME_WIDTH
TOP_PANE_PIXELS = film_utils.TOP_PANE_PIXELS
BOTTOM_PANE_PIXELS = film_utils.BOTTOM_PANE_PIXELS
TOP_FRAME_HEIGHT = FRAME_WIDTH * TOP_PANE_PIXELS[1] / TOP_PANE_PIXELS[0]        # 12.0
BOTTOM_FRAME_HEIGHT = FRAME_WIDTH * BOTTOM_PANE_PIXELS[1] / BOTTOM_PANE_PIXELS[0]  # 6.0
PREVIEW = os.environ.get("GLOBAL_EXPONENTIAL_STABILITY_PREVIEW") == "1"


def _apply_pane_size(pixel_width: int, pixel_height: int) -> None:
    """Fix the pixel and model frame size of one composite pane.

    The camera and the video encoder are both built from ``config`` inside
    ``Scene.__init__``, so each Scene calls this at the top of its own
    ``__init__`` (before ``super().__init__()``) to get its own pane size.
    The model width stays FRAME_WIDTH, so every pane keeps 120 px per unit.
    """
    if PREVIEW:
        pixel_width, pixel_height = pixel_width // 2, pixel_height // 2
        config.frame_rate = 15
    config.pixel_width, config.pixel_height = pixel_width, pixel_height
    config.frame_width = FRAME_WIDTH
    config.frame_height = FRAME_WIDTH * pixel_height / pixel_width


def _pane_viewport(frame_height: float) -> tuple[float, float, float, float]:
    """Readout placement viewport: the frame shrunk by the label margin."""
    half_width, half_height = FRAME_WIDTH / 2, frame_height / 2
    return (-half_width + 0.15, half_width - 0.15, -half_height + 0.15, half_height - 0.15)


config.frame_width = FRAME_WIDTH
config.frame_height = TOP_FRAME_HEIGHT
config.background_color = WHITE
_SCENE_DIR = Path(__file__).resolve().parent
_MEDIA_ROOT = _SCENE_DIR / "media"


def _resolve_run_media_dir(selected: str | Path) -> Path:
    path = Path(selected).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.resolve()
    if path == _MEDIA_ROOT or _SCENE_DIR not in path.parents:
        return _MEDIA_ROOT / f"run-{datetime.now():%Y%m%d-%H%M%S-%f}-{os.getpid()}"
    return path


RUN_MEDIA_DIR = _resolve_run_media_dir(config.media_dir)
config.media_dir = str(RUN_MEDIA_DIR)
config.tex_dir = str(RUN_MEDIA_DIR / "Tex")
config.text_dir = str(RUN_MEDIA_DIR / "texts")
config.log_dir = str(RUN_MEDIA_DIR / "logs")

# ------------------------------------------------------------------ model
DECAY_RATE = 0.3
COMPARISON_M = 1.0
COMPARISON_LAMBDA = 0.15
OMEGA_MEAN, OMEGA_AMPLITUDE = 1.0, 0.35
# Launch-time comparison cases. A and B share the same radius-2 initial
# state and differ only in their absolute start time t0; C is the far
# radius-6 representative at t0 = 0.
INITIAL_RADII = (2.0, 2.0, 6.0)
INITIAL_PHASES = (0.25 + 2.0 * np.pi / 3.0, 0.25 + 2.0 * np.pi / 3.0, 0.25 + 4.0 * np.pi / 3.0)
INITIAL_T0S = (0.0, np.pi, 0.0)
INITIAL_STATES = tuple(np.array([r * np.cos(p), r * np.sin(p)]) for r, p in zip(INITIAL_RADII, INITIAL_PHASES))
FAR_INITIAL_STATE = INITIAL_STATES[-1]
FAR_RADIUS = float(np.linalg.norm(FAR_INITIAL_STATE))
SCALE = 0.55
STATIC_DURATION, MOTION_DURATION, TAU_END = 1.2, 10.0, 6.5
TAU_RATE = TAU_END / MOTION_DURATION
MOTION_START_S = STATIC_DURATION
MOTION_END_S = MOTION_START_S + MOTION_DURATION
HOLD_DURATION = 1.8
TOTAL_DURATION = MOTION_END_S + HOLD_DURATION
HISTORY_TAUS = np.linspace(0.0, TAU_END, 261)

# ------------------------------------------------------------------ visual
# Both scenes get the same visual emphasis: line widths and tips are thicker,
# fonts are larger and the state dot is bigger so the smaller bottom pane
# stays legible.  Emphasized values are derived from the pre-emphasis ones.
EMPHASIS_LINE_SCALE = 1.5
EMPHASIS_FONT_SCALE = 1.3
EMPHASIS_DOT_SCALE = 1.3

AXIS_INSET = 0.28
AXIS_COLOR = film_utils.AXIS_INK
STATE_COLOR = film_utils.MAGENTA
STATE_COLOR_B = "#5F5F9F"
ENVELOPE_COLOR = film_utils.SLATE

AXIS_STROKE_WIDTH = 2.6 * EMPHASIS_LINE_SCALE          # 3.9
AXIS_TIP_LENGTH = 0.18 * EMPHASIS_LINE_SCALE           # 0.27
AXIS_TIP_WIDTH = 0.16 * EMPHASIS_LINE_SCALE            # 0.24
STATE_DOT_RADIUS = round(0.085 * EMPHASIS_DOT_SCALE, 2)  # 0.11
ORIGIN_RADIUS = 0.045 * EMPHASIS_DOT_SCALE
EQUATION_FONT_SIZE = 30 * EMPHASIS_FONT_SCALE          # 39.0
READOUT_FONT_SIZE = 17 * EMPHASIS_FONT_SCALE           # 22.1
READOUT_DECIMALS = 3
READOUT_CLEARANCE = 0.16
READOUT_CHARS = "0123456789+−.(), "
READOUT_LEADER_LENGTH = 0.11 * EMPHASIS_LINE_SCALE
# Vertical offset of each glyph's own bottom edge relative to the shared
# baseline, as a fraction of the digit height. Digits and the period rest on
# the baseline; the minus bar and plus sign sit at the math axis and the
# comma hangs below the baseline.
READOUT_BASELINE_OFFSET = {"−": 0.28, ",": -0.22, "+": -0.05, "(": -0.06, ")": -0.06}

# Bottom-pane only: its own axes/curve/dot geometry, emphasised the same way.
PLOT_AXIS_STROKE = 2.0 * EMPHASIS_LINE_SCALE           # 3.0
PLOT_TIP_LENGTH = 0.14 * EMPHASIS_LINE_SCALE           # 0.21
PLOT_TIP_WIDTH = 0.12 * EMPHASIS_LINE_SCALE            # 0.18
PLOT_CURVE_STROKE = 3.0 * EMPHASIS_LINE_SCALE          # 4.5
PLOT_DOT_RADIUS = 0.075 * EMPHASIS_DOT_SCALE           # 0.0975
LABEL_FONT_SIZE = round(21 * EMPHASIS_FONT_SCALE)      # 27
NORM_LABEL_FONT_SIZE = 36
FORMULA_FONT_SIZE = 34
# The plot keeps the vertical share of the frame it had in the 16×9 pane, and
# its vertical scale spans exactly 0…FAR_RADIUS so the axis maximum equals the
# initial norm; the axes overhang that data box so no tip is covered.
PLOT_SPAN_FRACTION = 7.1 / 9.0
PLOT_HALF_WIDTH = 6.9
# Apex clearance must exceed the arrow tip length plus the marker radius, or
# the first/last marker covers the arrowhead.
PLOT_AXIS_OVERHANG = PLOT_TIP_LENGTH + PLOT_DOT_RADIUS + 0.02
HISTORY_STROKE = 2.2 * EMPHASIS_LINE_SCALE             # 3.3
ENVELOPE_STROKE = 2.1 * EMPHASIS_LINE_SCALE            # 3.15
LEADER_STROKE = 1.0 * EMPHASIS_LINE_SCALE              # 1.5
GRID_STEP, GRID_COLOR, GRID_STROKE_WIDTH = 0.4, "#E4E9EC", 0.9
# A line can be cut by at most the panel, three readouts and three leaders, so
# it needs at most eight visible runs; ten pre-allocated pieces leave a margin
# and _update_grid raises instead of silently dropping the surplus.
GRID_MAX_RUNS = 10
# A leader is one thin drawn stroke: it hides only the short interval around
# its crossing point, never its (much larger) axis-aligned bounding box.
LEADER_KEEPOUT_CLEARANCE = 0.035


def omega(t: float) -> float:
    return OMEGA_MEAN + OMEGA_AMPLITUDE * np.sin(t)


def theta(t0: float, tau: float) -> float:
    """Closed-form ∫[t0, t0+tau] ω(s) ds of the modulated carrier."""
    return tau + OMEGA_AMPLITUDE * (np.cos(t0) - np.cos(t0 + tau))


def rotation(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s], [s, c]])


def state_at(t0: float, tau: float, z0) -> np.ndarray:
    """Exact flow X(t0, tau, z0) = exp(-0.3 tau) R(Theta(t0, tau)) z0."""
    return np.exp(-DECAY_RATE * tau) * (rotation(theta(t0, tau)) @ np.asarray(z0, dtype=float))


def analytic_state(tau: float, z0) -> np.ndarray:
    """The t0 = 0 case of the exact flow."""
    return state_at(0.0, tau, z0)


def comparison_bound(z0, tau: float) -> float:
    return float(COMPARISON_M * np.linalg.norm(np.asarray(z0, dtype=float)) * np.exp(-COMPARISON_LAMBDA * float(tau)))


def envelope_radius(r0: float, tau: float) -> float:
    return float(COMPARISON_M * float(r0) * np.exp(-COMPARISON_LAMBDA * float(tau)))


def actual_distance(tau: float, z0=FAR_INITIAL_STATE) -> float:
    return float(np.linalg.norm(analytic_state(tau, z0)))


def to_scene(z, origin=(0.0, 0.0, 0.0)) -> np.ndarray:
    z = np.asarray(z, dtype=float)
    return np.array([origin[0] + SCALE * z[0], origin[1] + SCALE * z[1], 0.0])


def history_model_points(z0, tau: float, t0: float = 0.0) -> np.ndarray:
    tau = float(np.clip(tau, 0.0, TAU_END))
    count = int(np.searchsorted(HISTORY_TAUS, tau + 1e-12, side="right"))
    points = np.array([state_at(t0, t, z0) for t in HISTORY_TAUS[:count]])
    endpoint = state_at(t0, tau, z0)
    if not len(points):
        return endpoint.reshape(1, 2)
    if not np.allclose(points[-1], endpoint, rtol=0.0, atol=1e-12):
        points = np.vstack((points, endpoint))
    return points


_flow_helper = None


def _load_flow_helper():
    global _flow_helper
    if _flow_helper is None:
        shared = _SCENE_DIR.parent / "stability_definition" / "_shared"
        sys.path.insert(0, str(shared))
        import stability_flow_field

        _flow_helper = stability_flow_field
    return _flow_helper


def __getattr__(name: str):
    if name == "flow":
        return _load_flow_helper()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _panel(frame_height: float = TOP_FRAME_HEIGHT) -> tuple[VGroup, tuple[float, float, float, float]]:
    flow = _load_flow_helper()
    rows = VGroup(
        MathTex(r"\dot z_1=-0.3z_1-(1+0.35\sin t)z_2", font_size=EQUATION_FONT_SIZE, color=AXIS_COLOR),
        MathTex(r"\dot z_2=(1+0.35\sin t)z_1-0.3z_2", font_size=EQUATION_FONT_SIZE, color=AXIS_COLOR),
    ).arrange(np.array([0.0, -1.0, 0.0]), aligned_edge=LEFT, buff=0.15)
    brace = Brace(rows, LEFT, color=AXIS_COLOR, buff=0.10)
    panel = VGroup(brace, rows).move_to(
        [-7.50, frame_height / 2 - 0.50, 0.0], aligned_edge=np.array([-1.0, 1.0, 0.0])
    )
    return panel, flow.box(panel, inflate=READOUT_CLEARANCE)


def _axes(center: tuple[float, float], half_width: float, half_height: float) -> Axes:
    x_extent, y_extent = (half_width - AXIS_INSET) / SCALE, (half_height - AXIS_INSET) / SCALE
    axes = Axes(
        x_range=[-x_extent, x_extent, 1.0], y_range=[-y_extent, y_extent, 1.0],
        x_length=2 * x_extent * SCALE, y_length=2 * y_extent * SCALE, tips=False,
        axis_config={"color": AXIS_COLOR, "stroke_width": AXIS_STROKE_WIDTH,
                     "include_numbers": False, "include_ticks": False},
    ).move_to([center[0], center[1], 0.0])
    for axis in (axes.x_axis, axes.y_axis):
        axis.add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH)
        axis.add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH, at_start=True)
    axes.set_z_index(0)
    return axes


def _grid_line(start, end) -> VGroup:
    """One lattice line: fixed full endpoints plus its visible-run pieces.

    ``start``/``end`` never change, so the lattice positions are static; the
    pre-allocated pieces only carry the currently visible sub-segments that
    :func:`_update_grid` writes into them. Before the first update piece 0
    shows the whole line, i.e. the plain full-extent lattice.
    """
    line = VGroup(*[Line(start, end, color=GRID_COLOR, stroke_width=GRID_STROKE_WIDTH)
                    for _ in range(GRID_MAX_RUNS)])
    line.start, line.end = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    for index, piece in enumerate(line):
        piece.set_stroke(opacity=1.0 if index == 0 else 0.0)
    return line


def _grid(frame_height: float = TOP_FRAME_HEIGHT) -> VGroup:
    """Model-unit lattice spanning the full frame, including the axis margins.

    Lines sit on multiples of GRID_STEP model units on the shared SCALE
    mapping (isotropic with the axes), each line runs to the frame edge, and
    the sub-step margin at the frame boundary is the accepted quantisation
    margin. A lattice position never moves; only the visible sub-segments of
    its line change, so a text keep-out cuts a gap under itself instead of
    deleting a whole row or column. GRID_STEP is 0.4 model units, the
    user-directed relaxation of the 0.2 house spacing; see the scene README
    section 8.1.
    """
    half_width, half_height = FRAME_WIDTH / 2, frame_height / 2
    step = GRID_STEP * SCALE
    columns = int(np.floor(half_width / step + 1e-9))
    rows = int(np.floor(half_height / step + 1e-9))
    grid = VGroup(
        *[_grid_line([i * step, -half_height, 0], [i * step, half_height, 0])
          for i in range(-columns, columns + 1)],
        *[_grid_line([-half_width, j * step, 0], [half_width, j * step, 0])
          for j in range(-rows, rows + 1)],
    )
    grid.set_z_index(-2)
    return grid


def _readout_templates() -> tuple[dict[str, VMobject], float, float]:
    glyphs = {}
    for char in READOUT_CHARS:
        text = Text(char, font_size=READOUT_FONT_SIZE, font="Menlo", color=STATE_COLOR)
        if text.submobjects:
            glyphs[char] = text.submobjects[0].copy()
        else:
            dummy = VMobject()
            dummy.width = 0.0
            dummy.height = 0.0
            glyphs[char] = dummy
    wlist = [getattr(g, 'width', 0.0) for g in glyphs.values()]
    advance = (max(wlist) if wlist else 0.1) + 0.008
    hlist = [getattr(g, 'height', 0.0) for g in glyphs.values()]
    height = max(hlist) if hlist else 0.18
    return glyphs, advance, height


def _new_readout(z0, axes: Axes, panel_box, templates, viewport=None, color=STATE_COLOR) -> tuple[Dot, VMobject, VGroup, Line]:
    dot = Dot(axes.c2p(*z0), radius=STATE_DOT_RADIUS, color=color, fill_opacity=1.0, stroke_width=0.0)
    history = VMobject(color=color, stroke_width=HISTORY_STROKE, fill_opacity=0.0)
    glyphs, advance, height = templates
    slots = VGroup(*[VMobject() for _ in range(16)])
    slots.glyphs, slots.advance, slots.height_box = glyphs, advance, height
    slots.width_box = 16 * advance
    slots.panel_box, slots.axes, slots.z0 = panel_box, axes, np.asarray(z0, dtype=float)
    slots.number_text = ""
    # Carry per-item colour on the slots object so _place_readout can apply it
    # to every glyph on every frame.
    slots.color = color
    leader = Line([0, 0, 0], [0, 0, 0], color=color, stroke_width=LEADER_STROKE)
    _place_readout(slots, dot.get_center(), np.asarray(z0, dtype=float), leader, viewport=viewport)
    return dot, history, slots, leader


def _place_readout(slots: VGroup, point: np.ndarray, state: np.ndarray, leader: Line,
                   occupied=(), points=(), viewport=None, curves=(), radii=()) -> tuple:
    """Place one horizontal label against all current-frame obstacles."""
    flow = _load_flow_helper()
    if viewport is None:
        viewport = _pane_viewport(TOP_FRAME_HEIGHT)
    text = f"({state[0]:+.{READOUT_DECIMALS}f},{state[1]:+.{READOUT_DECIMALS}f})".replace("-", "\u2212")
    text = text.ljust(16)
    slots.number_text = text.rstrip()
    width, height = slots.width_box, slots.height_box
    xmin, xmax, ymin, ymax = viewport
    origin = slots.axes.c2p(0, 0)
    forbidden = [slots.panel_box, *occupied]
    forbidden.extend((p[0], p[1], .12, .12) for p in points)
    forbidden.extend([
        (origin[0], origin[1], slots.axes.x_length / 2, .10),
        (origin[0], origin[1], .10, slots.axes.y_length / 2),
    ])
    ranked = []
    for distance in (.20, .48, .80, 1.15, 1.55, 2.40, 3.20):
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            x = point[0] + distance if sx > 0 else point[0] - distance - width
            y = point[1] + distance if sy > 0 else point[1] - distance - height
            # Near a viewport edge, a dot-relative corner can straddle an
            # axis even when there is ample room in that quadrant. Move the
            # candidate, never the state, just past the corresponding axis.
            x = max(x, origin[0] + .22) if sx > 0 else min(x, origin[0] - width - .22)
            y = max(y, origin[1] + .22) if sy > 0 else min(y, origin[1] - height - .22)
            if x < xmin or x + width > xmax or y < ymin or y + height > ymax:
                continue
            cx, cy = x + width / 2, y + height / 2
            label_box = (cx, cy, width / 2 + .12, height / 2 + .12)
            # Overlapping another readout is the one collision that must never
            # happen, so count it on its own and rank it first.
            hits = 0
            for ox, oy, ohx, ohy in occupied:
                if abs(cx - ox) < label_box[2] + ohx and abs(cy - oy) < label_box[3] + ohy:
                    hits += 1
            area = 0.0
            for fx, fy, fhx, fhy in forbidden:
                ox = max(0.0, min(x + width + .08, fx + fhx) - max(x - .08, fx - fhx))
                oy = max(0.0, min(y + height + .08, fy + fhy) - max(y - .08, fy - fhy))
                area += ox * oy
            other = 0
            if any(np.any(_chords_hit_box(curve[:-1], curve[1:], label_box))
                   for curve in curves if len(curve) > 1):
                other += 1
            relative = np.abs(np.array([cx, cy]) - origin[:2])
            half = np.array([label_box[2], label_box[3]])
            nearest = np.linalg.norm(np.maximum(relative - half, 0))
            farthest = np.linalg.norm(relative + half)
            if any(nearest <= radius <= farthest for radius in radii):
                other += 1
            end = np.array([np.clip(point[0], x, x + width), np.clip(point[1], y, y + height)])
            travel = end - point[:2]
            for fx, fy, fhx, fhy in occupied:
                enter, leave = 0.0, 1.0
                for coordinate, low, high in ((0, fx - fhx, fx + fhx), (1, fy - fhy, fy + fhy)):
                    if abs(travel[coordinate]) < 1e-12:
                        if not low <= point[coordinate] <= high:
                            enter, leave = 1.0, 0.0
                            break
                    else:
                        a = (low - point[coordinate]) / travel[coordinate]
                        b = (high - point[coordinate]) / travel[coordinate]
                        enter, leave = max(enter, min(a, b)), min(leave, max(a, b))
                if enter <= leave:
                    other += 1
            ranked.append((hits, other, area, np.hypot(cx - point[0], cy - point[1]), x, y))
    _, _, _, _, x, y = min(ranked)
    reference = slots.glyphs["0"].height
    for i, char in enumerate(text):
        slots[i].become(slots.glyphs[char])
        slots[i].set_color(slots.color)
        # One shared baseline: a glyph centred in its own box floats the period
        # to mid height, where it reads as a multiplication dot.
        offset = READOUT_BASELINE_OFFSET.get(char, 0.0) * reference
        slots[i].move_to([x + (i + .5) * slots.advance, y + offset + slots[i].height / 2, 0.0])
    box = flow.box(slots, inflate=.08)
    slots.placed_box = box
    end = np.array([np.clip(point[0], x, x + width), np.clip(point[1], y, y + height), 0.0])
    direction = end - point
    length = np.linalg.norm(direction)
    if length >= READOUT_LEADER_LENGTH:
        leader.put_start_and_end_on(point + direction * STATE_DOT_RADIUS / length, end)
        leader.set_stroke(color=slots.color, width=LEADER_STROKE, opacity=.60)
    else:
        leader.set_stroke(opacity=0.0)
    return box


def _chords_hit_box(starts, ends, box):
    """Closed chord/rectangle intersection, including outside-endpoint crossings."""
    starts, ends = np.asarray(starts)[:, :2], np.asarray(ends)[:, :2]
    cx, cy, hx, hy = box
    low, high = np.array([cx - hx, cy - hy]), np.array([cx + hx, cy + hy])
    delta = ends - starts
    enter, leave = np.zeros(len(starts)), np.ones(len(starts))
    possible = np.ones(len(starts), dtype=bool)
    for coordinate in range(2):
        parallel = np.abs(delta[:, coordinate]) < 1e-12
        possible &= ~parallel | ((starts[:, coordinate] >= low[coordinate]) & (starts[:, coordinate] <= high[coordinate]))
        safe = np.where(parallel, 1.0, delta[:, coordinate])
        a = (low[coordinate] - starts[:, coordinate]) / safe
        b = (high[coordinate] - starts[:, coordinate]) / safe
        enter = np.maximum(enter, np.where(parallel, -np.inf, np.minimum(a, b)))
        leave = np.minimum(leave, np.where(parallel, np.inf, np.maximum(a, b)))
    return possible & (enter <= leave)


def _visible_runs(start, end, boxes, leaders) -> list[tuple[float, float]]:
    """Ordered runs of one lattice line left visible after the local cuts.

    ``start``/``end`` are the line's fixed frame-edge endpoints. A box is a
    keep-out ``(cx, cy, hx, hy)``; a leader is a drawn segment
    ``(p0, p1)`` in scene coordinates.

    A text box blocks only the stretch of the line that runs under it: a
    vertical line keeps its segments above and below the box and a horizontal
    line keeps the segments to its left and right. A leader is one thin
    stroke, so it blocks only a short interval around the point where it
    crosses the line -- using the leader's axis-aligned bounding box would
    cut far more than the stroke covers, which is exactly the defect this
    replaces. Only the coordinate across the line decides whether it is
    touched at all, which is why the cuts stay local in both directions.
    A keep-out that lies beyond the line's own extent cuts nothing: clipped
    to the line it is empty, so it is dropped and the line stays fully
    drawn instead of growing a run past the frame.
    """
    vertical = abs(start[0] - end[0]) < 1e-9
    # A line is fixed in the ``across`` coordinate and parameterised by
    # ``along``; a box (cx, cy, hx, hy) keeps that layout: its coordinate and
    # its half-width share one index, offset by 2.
    across, along = (0, 1) if vertical else (1, 0)
    fixed = float(start[across])
    low, high = float(start[along]), float(end[along])
    blocked = []
    for box in boxes:
        if abs(fixed - float(box[across])) <= float(box[across + 2]):
            blocked.append((float(box[along]) - float(box[along + 2]),
                            float(box[along]) + float(box[along + 2])))
    for p0, p1 in leaders:
        start_across, end_across = float(p0[across]), float(p1[across])
        if not (min(start_across, end_across) - LEADER_KEEPOUT_CLEARANCE
                <= fixed
                <= max(start_across, end_across) + LEADER_KEEPOUT_CLEARANCE):
            continue
        travel = end_across - start_across
        if abs(travel) < 1e-12:
            # The leader runs parallel to the line: the whole stroke overlaps.
            first, second = sorted((float(p0[along]), float(p1[along])))
        else:
            t = np.clip((fixed - start_across) / travel, 0.0, 1.0)
            first = second = float(p0[along]) + t * (float(p1[along]) - float(p0[along]))
        blocked.append((first - LEADER_KEEPOUT_CLEARANCE,
                        second + LEADER_KEEPOUT_CLEARANCE))
    blocked.sort()
    runs, cursor = [], low
    for run_low, run_high in blocked:
        run_low, run_high = max(run_low, low), min(run_high, high)
        if run_high <= run_low:
            # The keep-out lies outside the line's own extent, so clipping it
            # to the line leaves nothing to cut. Keeping the inverted
            # interval would stretch the run past the frame edge.
            continue
        if run_high <= cursor:
            continue
        if run_low > cursor:
            runs.append((cursor, run_low))
        cursor = run_high
    if cursor < high:
        runs.append((cursor, high))
    return runs


def _update_grid(grid: VGroup, boxes, leaders=()) -> None:
    """Write each lattice line's visible runs into its pre-allocated pieces.

    The runs are a pure function of the current positions, so the cut cannot
    flicker, and the lattice endpoints never move: only which sub-segments
    are drawn changes. Leaders whose stroke opacity is 0 are invisible and
    therefore cut nothing.
    """
    drawn = [np.array([leader.get_start()[:2], leader.get_end()[:2]])
             for leader in leaders if leader.get_stroke_opacity() > 0]
    for line in grid:
        runs = _visible_runs(line.start, line.end, boxes, drawn)
        if len(runs) > GRID_MAX_RUNS:
            # An unhandled surplus would be dropped silently by zip below.
            raise RuntimeError(
                f"grid line at x={line.start[0]:.3f}, y={line.start[1]:.3f} "
                f"needs {len(runs)} visible runs but only "
                f"GRID_MAX_RUNS={GRID_MAX_RUNS} pieces exist: the keep-outs "
                f"are not local or the cap is too low"
            )
        vertical = abs(line.start[0] - line.end[0]) < 1e-9
        fixed = line.start[0] if vertical else line.start[1]
        for piece, (low, high) in zip(line, runs):
            piece.set_points_as_corners([[fixed, low, 0.0], [fixed, high, 0.0]] if vertical
                                        else [[low, fixed, 0.0], [high, fixed, 0.0]])
            piece.set_stroke(opacity=1.0)
        for piece in line[len(runs):]:
            piece.set_stroke(opacity=0.0)


def _sync_history(history: VMobject, z0, axes: Axes, tau: float, t0: float = 0.0) -> None:
    points = np.array([axes.c2p(*z) for z in history_model_points(z0, tau, t0)])
    history.set_points_as_corners(points if len(points) > 1 else np.vstack((points[0], points[0])))
    history.set_stroke(opacity=1.0 if len(points) > 1 else 0.0)


def _circle(r0: float) -> VGroup:
    group = VGroup()
    cycle = 2 * np.pi / 16
    for i in range(16):
        start = i * cycle
        group.add(Arc(radius=r0 * SCALE, start_angle=start, angle=.24, arc_center=np.zeros(3),
                      color=ENVELOPE_COLOR, stroke_width=ENVELOPE_STROKE, fill_opacity=0.0))
        group.add(Arc(radius=r0 * SCALE, start_angle=start + .36, angle=.075, arc_center=np.zeros(3),
                      color=ENVELOPE_COLOR, stroke_width=ENVELOPE_STROKE, fill_opacity=0.0))
    group.model_radius, group.current_radius = float(r0), float(r0 * SCALE)
    return group


def _scale_circle(group: VGroup, radius: float, origin: np.ndarray) -> None:
    target = max(0.0, float(radius)) * SCALE
    factor = target / group.current_radius
    if abs(factor - 1.0) > 1e-12:
        group.scale(factor, about_point=origin)
    group.current_radius = target

def _video(scene: Scene, clock: ValueTracker) -> None:
    scene.wait(STATIC_DURATION)
    scene.play(clock.animate.set_value(TAU_END), run_time=MOTION_DURATION, rate_func=linear)
    scene.wait(HOLD_DURATION)


class GlobalExponentialStability(Scene):
    """Three launch-time cases, a common comparison family, and the modulated spiral.

    Composite top pane: 1920×1440 pixels, model frame 16×12.
    """

    PANE_PIXELS = TOP_PANE_PIXELS

    def __init__(self, *args, **kwargs) -> None:
        _apply_pane_size(*self.PANE_PIXELS)
        super().__init__(*args, **kwargs)

    def construct(self) -> None:
        _apply_pane_size(*self.PANE_PIXELS)
        half_width = FRAME_WIDTH / 2
        half_height = config.frame_height / 2

        axes = _axes((0.0, 0.0), half_width - 0.28, half_height - 0.28)
        panel, panel_box = _panel(config.frame_height)
        templates = _readout_templates()
        viewport = _pane_viewport(config.frame_height)

        items = [_new_readout(z0, axes, panel_box, templates, viewport=viewport, color=c)
                 for z0, c in zip(INITIAL_STATES, (STATE_COLOR, STATE_COLOR_B, STATE_COLOR))]
        dots, histories, readouts, leaders = map(list, zip(*items))
        grid = _grid(config.frame_height)
        circles = VGroup(*[_circle(r0) for r0 in INITIAL_RADII])
        clock = ValueTracker(0.0)
        # The updater owner includes the grid at its lowest z-index, so Cairo
        # redraws the local keep-out cuts and live text in the same pass.
        dynamic = VGroup(grid, *histories, *dots, *readouts, *leaders, circles)

        def sync(_mob=None):
            tau = float(clock.get_value())
            states = [state_at(t0, tau, z0) for t0, z0 in zip(INITIAL_T0S, INITIAL_STATES)]
            points = [axes.c2p(*state) for state in states]
            curves = [np.array([axes.c2p(*z) for z in history_model_points(z0, tau, t0)])
                      for t0, z0 in zip(INITIAL_T0S, INITIAL_STATES)]
            radii = [SCALE * envelope_radius(r0, tau) for r0 in INITIAL_RADII]
            occupied = []
            for i, (t0, state) in enumerate(zip(INITIAL_T0S, states)):
                dots[i].move_to(points[i])
                _sync_history(histories[i], INITIAL_STATES[i], axes, tau, t0)
                occupied.append(_place_readout(readouts[i], points[i], state, leaders[i],
                                               occupied, points, viewport=viewport,
                                               curves=curves, radii=radii))
                _scale_circle(circles[i], envelope_radius(INITIAL_RADII[i], tau), axes.c2p(0, 0))
            _update_grid(grid, [panel_box, *occupied], leaders)

        dynamic.add_updater(sync)
        origin = Dot(axes.c2p(0, 0), radius=ORIGIN_RADIUS, color=AXIS_COLOR, fill_opacity=1.0, stroke_width=0.0)
        self.add(dynamic, axes, origin, panel, clock)
        sync()
        _video(self, clock)


class ExponentialDistanceComparison(Scene):
    """Standalone plot of the true distance for the representative initial state.

    Composite bottom pane: 1920×720 pixels, model frame 16×6. Only the τ and
    ||z|| axis labels, the true distance curve, the moving state dot and the
    norm formula in the upper right of the plot area; no baseline, comparison
    or heading.
    """

    PANE_PIXELS = BOTTOM_PANE_PIXELS

    def __init__(self, *args, **kwargs) -> None:
        _apply_pane_size(*self.PANE_PIXELS)
        super().__init__(*args, **kwargs)

    def construct(self) -> None:
        _apply_pane_size(*self.PANE_PIXELS)
        clock = ValueTracker(0.0)
        plot_x0, plot_x1 = -PLOT_HALF_WIDTH, PLOT_HALF_WIDTH
        # Vertical span keeps the share of the frame it had in the 16×9 pane.
        plot_span = config.frame_height * PLOT_SPAN_FRACTION
        plot_y0, plot_y1 = -plot_span / 2, plot_span / 2

        # Axes overhang the data box so neither arrow tip is covered by the
        # curve's first marker nor by the final one.
        axis_y_top = plot_y1 + PLOT_AXIS_OVERHANG
        axis_x_right = plot_x1 + PLOT_AXIS_OVERHANG
        graph_axes = VGroup(
            Line([plot_x0, plot_y0, 0], [axis_x_right, plot_y0, 0], color=AXIS_COLOR, stroke_width=PLOT_AXIS_STROKE),
            Line([plot_x0, plot_y0, 0], [plot_x0, axis_y_top, 0], color=AXIS_COLOR, stroke_width=PLOT_AXIS_STROKE),
        )
        graph_axes[0].add_tip(tip_length=PLOT_TIP_LENGTH, tip_width=PLOT_TIP_WIDTH)
        graph_axes[1].add_tip(tip_length=PLOT_TIP_LENGTH, tip_width=PLOT_TIP_WIDTH)
        tau_label = MathTex(r"\tau", font_size=LABEL_FONT_SIZE, color=AXIS_COLOR).move_to(
            [axis_x_right + .22, plot_y0 - .22, 0]
        )
        norm_label = MathTex(r"\|z\|", font_size=NORM_LABEL_FONT_SIZE, color=AXIS_COLOR)
        # Anchor to the tip's base rectangle, not its apex: the label sits
        # wholly left of the tip's left flank with its top edge level with the
        # tip base, so the 36 pt serif cannot touch the arrowhead.
        norm_label.move_to([
            -PLOT_HALF_WIDTH - PLOT_TIP_WIDTH / 2 - .10 - norm_label.width / 2,
            plot_y1 + PLOT_AXIS_OVERHANG - PLOT_TIP_LENGTH - norm_label.height / 2,
            0.0,
        ])
        # Norm formula in the upper right of the plot area; the descent occupies
        # the upper left and runs down to the lower right, so this stays clear.
        formula_label = MathTex(r"\|z(\tau)\| = 6e^{-0.3\tau}", font_size=FORMULA_FONT_SIZE, color=AXIS_COLOR)
        formula_label.move_to([plot_x1 - formula_label.width / 2 - .25,
                               plot_y1 - formula_label.height / 2 - .30, 0.0])

        def plot_point(tau: float, distance: float) -> np.ndarray:
            return np.array([plot_x0 + (plot_x1 - plot_x0) * tau / TAU_END,
                             plot_y0 + (plot_y1 - plot_y0) * distance / FAR_RADIUS, 0.0])

        distance_history = VMobject(color=STATE_COLOR, stroke_width=PLOT_CURVE_STROKE, fill_opacity=0.0)
        distance_dot = Dot(plot_point(0.0, actual_distance(0.0)), radius=PLOT_DOT_RADIUS,
                           color=STATE_COLOR, fill_opacity=1.0, stroke_width=0.0)

        def sync(_mob=None):
            tau = float(clock.get_value())
            times = HISTORY_TAUS[HISTORY_TAUS <= tau + 1e-12]
            if not len(times) or times[-1] < tau - 1e-12:
                times = np.append(times, tau)
            pts = np.array([plot_point(t, actual_distance(t)) for t in times])
            distance_history.set_points_as_corners(pts if len(pts) > 1 else np.vstack((pts[0], pts[0])))
            distance_history.set_stroke(opacity=1.0 if len(pts) > 1 else 0.0)
            distance_dot.move_to(plot_point(tau, actual_distance(tau)))

        descent = VGroup(distance_history, distance_dot)
        descent.add_updater(sync)
        sync()
        self.add(graph_axes, tau_label, norm_label, formula_label, descent, clock)
        _video(self, clock)
