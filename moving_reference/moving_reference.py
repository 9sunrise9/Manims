r'''M07 — the course's moving reference solution \bar{y}(t) becomes the zero equilibrium x^*=0.

Notation follows the course exactly:
    \dot{y}=g(t,y),   \bar{y} a solution,   x=y-\bar{y}(t),
    \dot{x}=g(t,x+\bar{y}(t))-\dot{\bar{y}}(t)\triangleq\bar{g}(t,x),
    \bar{g}(t,0)=0.
There is no z, no \bar{x}, and no Chinese text in any frame.

Composition follows the 2026-11-01 unified frame rules: no bottom rail, a low-contrast
full-viewport lattice on both grid identities, axes with native tips reaching the frame edges
at one isotropic unit size, and no ending blank. Text areas get a carved quiet zone: the
lattice and the ghost axes are clipped around each visible text bounding box instead of being
covered by an opaque white plate, so no white rectangle ever masks grid lines, motion curves
or the moving physical frame.
'''

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, DecimalNumber, Dot, Line, MathTex,
    Scene, ValueTracker, VGroup, config, linear,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

WHITE_PAGE = film_utils.PAPER
PREVIEW = film_utils.preview_enabled("MOVING_REFERENCE_PREVIEW")
config.pixel_width, config.pixel_height, config.frame_rate = (
    film_utils.P960_720_30 if PREVIEW else film_utils.P1440_1080_30
)
config.background_color = WHITE_PAGE
config.frame_width, config.frame_height = film_utils.FRAME_WIDE_4_3
if Path(config.media_dir).resolve() == Path("media").resolve():
    config.media_dir = str(Path(__file__).parent / "media")
FRAME_WIDTH, FRAME_HEIGHT = film_utils.FRAME_WIDE_4_3

C_AXIS, C_REFERENCE, C_STATE, C_GRID = (
    film_utils.AXIS_INK, "#70877B", film_utils.MAGENTA, film_utils.SLATE
)
C_NEW_GRID = "#A15B4A"
A_COEF = 0.3
T0 = 0.0
X0 = np.array([0.6, 0.2])
ORIGIN_SAFE = np.zeros(3)
RATE = 8.0 / 13.0
T_STAR = 24.0 / 13.0
PRE_MOTION_START_S, PRE_MOTION_END_S = 2.0, 5.0
MORPH_START_S, MORPH_END_S = 5.0, 9.0
MOTION_START_S, MOTION_END_S = 9.0, 19.0
PREHISTORY_FADE_START_S = 4.6
PREHISTORY_SEGMENTS = POSTHISTORY_SEGMENTS = 72
HOLD_S, TOTAL_S = 1.5, 20.5
CHART_CENTER = np.zeros(3)
SCALE = 3.30
AXIS_FRAME_MARGIN_X, AXIS_FRAME_MARGIN_Y = 0.62, 0.62
NEW_AXIS_HALF_X = (FRAME_WIDTH / 2.0 - AXIS_FRAME_MARGIN_X) / SCALE
NEW_AXIS_HALF_Y = (FRAME_HEIGHT / 2.0 - AXIS_FRAME_MARGIN_Y) / SCALE
OLD_AXIS_HALF_X, OLD_AXIS_HALF_Y = NEW_AXIS_HALF_X, NEW_AXIS_HALF_Y
NEW_CHART_SIDE_X, NEW_CHART_SIDE_Y = 2.0 * NEW_AXIS_HALF_X * SCALE, 2.0 * NEW_AXIS_HALF_Y * SCALE
OLD_CHART_SIDE_X, OLD_CHART_SIDE_Y = NEW_CHART_SIDE_X, NEW_CHART_SIDE_Y
LATTICE_HALF_X = math.ceil((FRAME_WIDTH / (2.0 * SCALE) + 1.0 + 0.5) / 0.5) * 0.5
LATTICE_HALF_Y = math.ceil((FRAME_HEIGHT / (2.0 * SCALE) + 1.0 + 0.5) / 0.5) * 0.5
AXIS_TIP_WIDTH, AXIS_TIP_HEIGHT = 0.24, 0.18
AXIS_LABEL_SIZE, LABEL_BUFF = 40, 0.12
OLD_LABEL_BUFF = 0.22
NEW_LABEL_DIRECTIONS = (RIGHT, UP)
NEW_LABEL_BUFFS = (LABEL_BUFF, LABEL_BUFF)
OLD_LABEL_DIRECTIONS = (UP, LEFT)
OLD_LABEL_BUFFS = (OLD_LABEL_BUFF, OLD_LABEL_BUFF)
REFERENCE_DOT_RADIUS, STATE_DOT_RADIUS, REFERENCE_RING_RADIUS = 0.038, 0.018, 0.054
GRID_STEP, GRID_STROKE, GRID_OPACITY = 0.5, 1.4, 0.32
GRID_FLOOR_MAX = 0.16
GRID_FLOOR_ETA = 0.025
GRID_RUN_SLOTS = 7
GHOST_AXIS_RUN_SLOTS = 11
QUIET_PAD = 0.10
OLD_AXES_OPACITY = 0.22
GHOST_FADE_START_S, GHOST_FADE_END_S = 17.0, math.inf
OLD_AXIS_STROKE = 2.8
TRACK_WIDTH = (1.7, 2.6)
DEGENERATE_EPS = 1e-6
READOUT_FONT_SIZE, READOUT_DECIMALS = 34, 3
READOUT_LEFT, READOUT_TOP = -FRAME_WIDTH / 2.0 + 0.38, FRAME_HEIGHT / 2.0 - 0.34
READOUT_ROW_BUFF, READOUT_DUMMY = 0.14, 0.0
Z_GRID, Z_OLD_AXES, Z_NEW_AXES = 0, 0.5, 1
Z_OLD_LABEL, Z_NEW_LABEL = 1.2, 1.3
Z_TRACK, Z_FORMULA = 2, 2.2
Z_STATE_DOT, Z_REFERENCE_DOT, Z_READOUT = 3, 4, 6
Z_LABEL = 7
FORMULA_FONT_SIZE, FORMULA_LEFT, FORMULA_TOP = 26, READOUT_LEFT, 2.85
FORMULA_MAX_RIGHT = -1.65
POINT_LABEL_SIZE, POINT_LABEL_BUFF = 36, 0.20
POINT_LABEL_MAX_PUSH = 1.6
FRAME_LABEL_MARGIN = 0.14
PRE_STATE_LABEL_DIRECTION = np.array([math.sqrt(0.5), math.sqrt(0.5)])
PRE_REFERENCE_LABEL_DIRECTION = np.array([0.0, 1.0])
POST_STATE_LABEL_DIRECTION = np.array([-math.sqrt(0.5), math.sqrt(0.5)])
STAR_LABEL_LOW_LEFT = np.array([0.15, 1.00])
READOUT_TEX_PRE = (r"y(t)=(", r"\bar{y}(t)=(")
READOUT_TEX_MORPH = (r"w_\eta(y(t_*))=(", r"w_\eta(\bar{y}(t_*))=(")
READOUT_TEX_POST = r"x(t)=("
READOUT_TEX_POST_STAR = r"x^*=(0,0)"
FORMULA_TEX = (
    (r"\dot{y}=g(t,y)", r"\dot{\bar{y}}=g(t,\bar{y})"),
    (r"t=t_*", r"w_\eta=y-\eta\bar{y}(t_*)"),
    (r"x=y-\bar{y}(t)",
     r"\dot{x}=g(t,x+\bar{y}(t))-\dot{\bar{y}}(t)\triangleq\bar{g}(t,x)",
     r"\dot{\bar{y}}(t)=g(t,\bar{y}(t))",
     r"\bar{g}(t,0)=g(t,\bar{y}(t))-\dot{\bar{y}}(t)=0"),
    (r"\bar{y}(t)\mapsto x^*=0",),
)


def skew_apply(vec: np.ndarray) -> np.ndarray:
    x, y = float(vec[0]), float(vec[1])
    return np.array([-y, x])


def reference_point(t: float) -> np.ndarray:
    return np.array([math.cos(t), math.sin(t)])


def reference_velocity(t: float) -> np.ndarray:
    return np.array([-math.sin(t), math.cos(t)])


def reference_field(t: float, y: np.ndarray) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    return -A_COEF * y + skew_apply(y) + A_COEF * reference_point(t)


def bar_g(t: float, x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return reference_field(t, x + reference_point(t)) - reference_velocity(t)


def rotation(tau: float) -> np.ndarray:
    c, s = math.cos(tau), math.sin(tau)
    return np.array([[c, -s], [s, c]])


def x_flow(tau: float, x0: np.ndarray = X0) -> np.ndarray:
    return math.exp(-A_COEF * tau) * (rotation(tau) @ np.asarray(x0, dtype=float))


def state_at(t: float) -> np.ndarray:
    return reference_point(t) + x_flow(t - T0)


def x_at(t: float) -> np.ndarray:
    return state_at(t) - reference_point(t)


def selected_of_s(s: float) -> float:
    return float(np.clip((s - MORPH_START_S) / (MORPH_END_S - MORPH_START_S), 0.0, 1.0))


def tau_of_s(s: float) -> float:
    if s <= PRE_MOTION_START_S:
        return 0.0
    if s < PRE_MOTION_END_S:
        return RATE * (s - PRE_MOTION_START_S)
    if s < MORPH_END_S:
        return T_STAR
    return min(8.0, T_STAR + RATE * (s - MOTION_START_S))


def shift_of_s(s: float) -> np.ndarray:
    eta = selected_of_s(s)
    if s < MORPH_END_S:
        return eta * reference_point(T_STAR)
    return reference_point(tau_of_s(s))


def grid_handover_of_s(s: float) -> float:
    """Old→new grid handover share across the 5–9 s morph.

    Both identities receive a shared smoothstep visibility floor in `grid_alphas_of_s`. Their
    opacities are exactly old/new `GRID_OPACITY/0` at eta=0 and `0/GRID_OPACITY` at eta=1.
    Their total is `GRID_OPACITY + floor`, so it varies through the morph and returns to
    `GRID_OPACITY` at both endpoints.
    """
    return selected_of_s(s)


def grid_floor_of_eta(eta: float) -> float:
    """Shared visibility floor for both grid identities.

    Smoothstep ramp over `eta in [0, GRID_FLOOR_ETA]` and `[1-GRID_FLOOR_ETA, 1]`:
    `F = GRID_FLOOR_MAX * S(r)` with `r = clip(min(eta/e, (1-eta)/e), 0, 1)` and the
    smoothstep `S(r) = 3r^2 - 2r^3`. The floor is 0 exactly at the morph endpoints and
    `GRID_FLOOR_MAX` in the inner 95% of the morph, so both identities stay legible while
    the paper translates and the exact endpoint opacities are preserved.
    """
    r = float(np.clip(min(eta / GRID_FLOOR_ETA, (1.0 - eta) / GRID_FLOOR_ETA), 0.0, 1.0))
    return GRID_FLOOR_MAX * (3.0 * r * r - 2.0 * r * r * r)


def grid_alphas_of_s(s: float) -> tuple[float, float]:
    """(old, new) grid opacities: a shared floor plus the complementary linear split."""
    eta = selected_of_s(s)
    floor = grid_floor_of_eta(eta)
    span = GRID_OPACITY - floor
    return floor + span * (1.0 - eta), floor + span * eta


def physical_to_screen(point: np.ndarray, s: float) -> np.ndarray:
    return screen_embedding(np.asarray(point, dtype=float) - shift_of_s(s))


def screen_embedding(point: np.ndarray) -> np.ndarray:
    point = np.asarray(point, dtype=float)
    return np.array([SCALE * point[0], SCALE * point[1], 0.0]) + CHART_CENTER


def ghost_alpha_factor(s: float) -> float:
    if s <= GHOST_FADE_START_S:
        return 1.0
    if s >= GHOST_FADE_END_S:
        return 0.0
    return 1.0 - (s - GHOST_FADE_START_S) / (GHOST_FADE_END_S - GHOST_FADE_START_S)


def history_times(start: float, end: float, count: int = PREHISTORY_SEGMENTS) -> np.ndarray:
    return np.linspace(start, end, count + 1)


def integrate_rk4(field, x0, t0: float, t1: float, steps: int = 4000) -> np.ndarray:
    h = (t1 - t0) / steps
    x, t = np.array(x0, dtype=float), float(t0)
    for _ in range(steps):
        k1 = field(t, x)
        k2 = field(t + 0.5 * h, x + 0.5 * h * k1)
        k3 = field(t + 0.5 * h, x + 0.5 * h * k2)
        k4 = field(t + h, x + h * k3)
        x += (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        t += h
    return x


def lattice_line_segments(half_x: float, half_y: float, step: float) -> list[np.ndarray]:
    lines = []
    for value in np.arange(-math.floor(half_x / step) * step, half_x + step * 0.5, step):
        if abs(value) <= half_x:
            lines.append(np.array([[value, -half_y], [value, half_y]], dtype=float))
    for value in np.arange(-math.floor(half_y / step) * step, half_y + step * 0.5, step):
        if abs(value) <= half_y:
            lines.append(np.array([[-half_x, value], [half_x, value]], dtype=float))
    return lines


GRID_SEGMENTS = tuple(lattice_line_segments(LATTICE_HALF_X, LATTICE_HALF_Y, GRID_STEP))


def prewarm_numeric_glyphs() -> None:
    film_utils.prewarm_numeric_glyphs("0123456789+-.()", MathTex)


def _build_readout_row(variable_tex: str, color: str, values: np.ndarray):
    variable = MathTex(variable_tex, font_size=READOUT_FONT_SIZE, color=color)
    template = MathTex(variable_tex, "+0.000", ",", "+0.000", ")", font_size=READOUT_FONT_SIZE)
    first = DecimalNumber(READOUT_DUMMY, num_decimal_places=READOUT_DECIMALS, color=color,
                          font_size=READOUT_FONT_SIZE, group_with_commas=False, include_sign=True)
    second = DecimalNumber(READOUT_DUMMY, num_decimal_places=READOUT_DECIMALS, color=color,
                           font_size=READOUT_FONT_SIZE, group_with_commas=False, include_sign=True)
    comma, close = MathTex(",", font_size=READOUT_FONT_SIZE, color=color), MathTex(")", font_size=READOUT_FONT_SIZE, color=color)
    baseline = variable.get_center()[1]
    cursor = variable.get_right()[0] + 0.08
    first.move_to([cursor + template[1].width / 2, baseline, 0])
    cursor += template[1].width + 0.04
    comma.move_to([cursor + template[2].width / 2, baseline, 0])
    cursor += template[2].width + 0.04
    second.move_to([cursor + template[3].width / 2, baseline, 0])
    cursor += template[3].width + 0.04
    close.move_to([cursor + template[4].width / 2, baseline, 0])
    first.set_value(float(values[0]))
    second.set_value(float(values[1]))
    return VGroup(variable, first, comma, second, close), (first, second)


def _place_readout_block(rows: VGroup) -> VGroup:
    block = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=READOUT_ROW_BUFF)
    block.set_z_index(Z_READOUT)
    block.shift([READOUT_LEFT - block.get_left()[0], READOUT_TOP - block.get_top()[1], 0])
    return block


def build_readout():
    pre_row_state, pre_state = _build_readout_row(READOUT_TEX_PRE[0], C_STATE, state_at(T0))
    pre_row_reference, pre_reference = _build_readout_row(READOUT_TEX_PRE[1], C_REFERENCE, reference_point(T0))
    pre_block = _place_readout_block(VGroup(pre_row_state, pre_row_reference))
    morph_row_state, morph_state = _build_readout_row(READOUT_TEX_MORPH[0], C_STATE, state_at(T_STAR))
    morph_row_reference, morph_reference = _build_readout_row(
        READOUT_TEX_MORPH[1], C_REFERENCE, reference_point(T_STAR))
    morph_block = _place_readout_block(VGroup(morph_row_state, morph_row_reference))
    post_row_state, post_state = _build_readout_row(READOUT_TEX_POST, C_STATE, x_at(T_STAR))
    post_star = MathTex(READOUT_TEX_POST_STAR, font_size=READOUT_FONT_SIZE, color=C_REFERENCE).set_z_index(Z_READOUT)
    post_block = _place_readout_block(VGroup(post_row_state, post_star))
    readout = VGroup(pre_block, morph_block, post_block)
    readout.z_index = Z_READOUT
    return (readout, pre_block, morph_block, post_block, pre_state, pre_reference,
            morph_state, morph_reference, post_state, post_star)


def update_readout(numbers, values: np.ndarray) -> None:
    for number, value in zip(numbers, values):
        center, color = number.get_center().copy(), number.get_color()
        number.set_value(float(value))
        number.set_color(color)
        number.set_z_index(Z_READOUT)
        number.move_to(center)


def build_formula_stage(stage: int) -> VGroup:
    lines = VGroup(*[MathTex(tex, font_size=FORMULA_FONT_SIZE, color=C_AXIS) for tex in FORMULA_TEX[stage]])
    lines.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    lines.move_to([FORMULA_LEFT, FORMULA_TOP, 0], aligned_edge=np.array([-1.0, 1.0, 0.0]))
    max_width = min(5.24, FORMULA_MAX_RIGHT - FORMULA_LEFT)
    if lines.width > max_width:
        lines.set_width(max_width, about_edge=LEFT)
    lines.set_z_index(Z_FORMULA)
    return lines


def build_new_axes() -> Axes:
    axes = Axes(x_range=[-NEW_AXIS_HALF_X, NEW_AXIS_HALF_X, 1], y_range=[-NEW_AXIS_HALF_Y, NEW_AXIS_HALF_Y, 1],
                x_length=NEW_CHART_SIDE_X, y_length=NEW_CHART_SIDE_Y, tips=True,
                axis_config={"color": C_AXIS, "stroke_width": 3.0, "include_numbers": False,
                             "include_ticks": False, "tip_width": AXIS_TIP_WIDTH, "tip_height": AXIS_TIP_HEIGHT})
    for axis in (axes.x_axis, axes.y_axis):
        axis.add_tip(tip_length=AXIS_TIP_HEIGHT, tip_width=AXIS_TIP_WIDTH, at_start=True)
    axes.shift(CHART_CENTER - axes.c2p(0.0, 0.0))
    axes.set_z_index(Z_NEW_AXES)
    return axes


def build_old_axes() -> Axes:
    axes = Axes(x_range=[-OLD_AXIS_HALF_X, OLD_AXIS_HALF_X, 1], y_range=[-OLD_AXIS_HALF_Y, OLD_AXIS_HALF_Y, 1],
                x_length=OLD_CHART_SIDE_X, y_length=OLD_CHART_SIDE_Y, tips=True,
                axis_config={"color": C_AXIS, "stroke_width": OLD_AXIS_STROKE, "include_numbers": False,
                             "include_ticks": False, "tip_width": AXIS_TIP_WIDTH, "tip_height": AXIS_TIP_HEIGHT})
    for axis in (axes.x_axis, axes.y_axis):
        axis.add_tip(tip_length=AXIS_TIP_HEIGHT, tip_width=AXIS_TIP_WIDTH, at_start=True)
    axes.set_z_index(Z_OLD_AXES)
    # the shafts are drawn as clipped runs instead, so that the moving physical frame is
    # carved around the live text boxes rather than masked by a white plate
    axes.x_axis.set_stroke(opacity=0.0)
    axes.y_axis.set_stroke(opacity=0.0)
    return axes

def build_axis_labels(axes: Axes, tex_pair: tuple[str, str], z_index: float,
                      directions: tuple[np.ndarray, np.ndarray],
                      buffs: tuple[float, float]) -> VGroup:
    labels = VGroup(MathTex(tex_pair[0], font_size=AXIS_LABEL_SIZE, color=C_AXIS),
                    MathTex(tex_pair[1], font_size=AXIS_LABEL_SIZE, color=C_AXIS))
    for label, endpoint, direction, buff in zip(
            labels, (axes.x_axis.get_end(), axes.y_axis.get_end()), directions, buffs):
        label.next_to(endpoint, direction, buff=buff)
    labels.set_z_index(z_index)
    return labels


def build_grid_pool(color: str = C_GRID) -> VGroup:
    return VGroup(*[
        VGroup(*[
            Line(screen_embedding(segment[0]), screen_embedding(segment[1]), color=color,
                 stroke_width=GRID_STROKE, stroke_opacity=0.0)
            for _ in range(GRID_RUN_SLOTS)
        ]).set_z_index(Z_GRID)
        for segment in GRID_SEGMENTS
    ])


def build_axis_run_pool(count: int) -> VGroup:
    pool = VGroup(*[
        Line(ORIGIN_SAFE, ORIGIN_SAFE + np.array([DEGENERATE_EPS, 0, 0]), color=C_AXIS,
             stroke_width=OLD_AXIS_STROKE, stroke_opacity=0.0)
        for _ in range(count)
    ])
    pool.set_z_index(Z_OLD_AXES)
    return pool


def build_track(count: int, color: str) -> VGroup:
    segments = VGroup(*[Line(ORIGIN_SAFE, ORIGIN_SAFE + np.array([DEGENERATE_EPS, 0, 0])) for _ in range(count)])
    for segment in segments:
        segment.set_stroke(color=color, width=TRACK_WIDTH[0], opacity=0.0)
    segments.set_z_index(Z_TRACK)
    return segments


def _set_segment(segment: Line, start: np.ndarray, end: np.ndarray) -> None:
    if float(np.linalg.norm(end - start)) < DEGENERATE_EPS:
        end = start + np.array([DEGENERATE_EPS, 0, 0])
    segment.put_start_and_end_on(start, end)


def _place_history(segments: VGroup, times: np.ndarray, point_at, opacity: float) -> None:
    points = [point_at(float(q)) for q in times]
    for index, (segment, start, end) in enumerate(zip(segments, points[:-1], points[1:])):
        _set_segment(segment, start, end)
        age = (index + 1) / max(1, len(segments))
        segment.set_stroke(width=TRACK_WIDTH[0] + (TRACK_WIDTH[1] - TRACK_WIDTH[0]) * (1.0 - age),
                           opacity=opacity * (1.0 - age * 0.72))


def _hide_history(segments: VGroup) -> None:
    for segment in segments:
        _set_segment(segment, ORIGIN_SAFE, ORIGIN_SAFE)
        segment.set_stroke(opacity=0.0)


def box_of(mob) -> np.ndarray:
    return np.array([mob.get_left()[0], mob.get_bottom()[1], mob.get_right()[0], mob.get_top()[1]])


def quiet_bounds(mob) -> np.ndarray:
    box = box_of(mob)
    return np.array([box[0] - QUIET_PAD, box[1] - QUIET_PAD, box[2] + QUIET_PAD, box[3] + QUIET_PAD])


def boxes_overlap(first: np.ndarray, second: np.ndarray) -> bool:
    return not (first[2] <= second[0] or second[2] <= first[0]
                or first[3] <= second[1] or second[3] <= first[1])


def half_extents(box: np.ndarray) -> tuple[float, float]:
    return (float(box[2]) - float(box[0])) / 2.0, (float(box[3]) - float(box[1])) / 2.0


def shaft_cut_detaches_tip(tip, axis_start: np.ndarray, axis_end: np.ndarray, boxes) -> bool:
    """True when a keepout box cuts the shaft away at an arrow's base.

    The endpoint arrow is drawn on the axis line and its own keepout always carves the
    shaft from the base outwards, so the arrow is joined to the shaft exactly when no
    other keepout removes the base point itself. A keepout that only cuts the shaft
    further inwards leaves the run next to the arrow intact, and plain overlap does not
    count either: the ghost's own axis label always overlaps its arrow.
    """
    tip_box = box_of(tip)
    start = np.asarray(axis_start, dtype=float)[:2]
    end = np.asarray(axis_end, dtype=float)[:2]
    span = end - start
    dim = 0 if abs(float(span[0])) >= abs(float(span[1])) else 1
    perp = 1 - dim
    shaft_low, shaft_high = sorted((float(start[dim]), float(end[dim])))
    perp_c = float(end[perp])
    positive = float(end[dim]) >= float(start[dim])
    base_c = float(tip_box[dim]) if positive else float(tip_box[dim + 2])
    for box in boxes:
        if not (float(box[perp]) <= perp_c <= float(box[perp + 2])):
            continue
        cut_low = max(float(box[dim]), shaft_low)
        cut_high = min(float(box[dim + 2]), shaft_high)
        if cut_high <= shaft_low + DEGENERATE_EPS or cut_low >= shaft_high - DEGENERATE_EPS:
            continue
        if cut_low < base_c - DEGENERATE_EPS and cut_high > base_c + DEGENERATE_EPS:
            return True
    return False


def grid_runs(start: np.ndarray, end: np.ndarray, quiet_boxes) -> list[tuple[np.ndarray, np.ndarray]]:
    """Screen runs of an axis-aligned line outside every quiet box."""
    vertical = abs(float(start[0]) - float(end[0])) < DEGENERATE_EPS
    fixed_axis, run_axis = (0, 1) if vertical else (1, 0)
    fixed_across = float(start[0] if vertical else start[1])
    low, high = sorted((float(start[run_axis]), float(end[run_axis])))
    cuts = []
    for box in quiet_boxes:
        if not (box[fixed_axis] <= fixed_across <= box[fixed_axis + 2]):
            continue
        cut_low, cut_high = box[run_axis], box[run_axis + 2]
        if cut_high > low and cut_low < high:
            cuts.append((max(cut_low, low), min(cut_high, high)))
    runs = []
    cursor = low
    for cut_low, cut_high in sorted(cuts):
        if cut_low > cursor + DEGENERATE_EPS:
            runs.append((cursor, cut_low))
        cursor = max(cursor, cut_high)
    if cursor < high - DEGENERATE_EPS:
        runs.append((cursor, high))
    if vertical:
        return [(np.array([start[0], run_low, 0.0]), np.array([start[0], run_high, 0.0]))
                for run_low, run_high in runs]
    return [(np.array([run_low, start[1], 0.0]), np.array([run_high, start[1], 0.0]))
            for run_low, run_high in runs]


def place_runs(pool: VGroup, start: np.ndarray, end: np.ndarray, alpha: float, quiet_boxes) -> None:
    runs = grid_runs(start, end, quiet_boxes)
    if len(runs) > len(pool):
        raise RuntimeError(f"run pool too small: {len(runs)} runs for {len(pool)} slots")
    for index, segment in enumerate(pool):
        if index < len(runs):
            _set_segment(segment, runs[index][0], runs[index][1])
            segment.set_stroke(opacity=alpha)
        else:
            _set_segment(segment, ORIGIN_SAFE, ORIGIN_SAFE)
            segment.set_stroke(opacity=0.0)


def place_grid(pool: VGroup, shift: np.ndarray, alpha: float, quiet_boxes) -> None:
    for slots, source in zip(pool, GRID_SEGMENTS):
        place_runs(slots, screen_embedding(source[0] - shift), screen_embedding(source[1] - shift),
                   alpha, quiet_boxes)


def grid_run_counts(shift: np.ndarray, quiet_boxes) -> list[int]:
    return [len(grid_runs(screen_embedding(source[0] - shift), screen_embedding(source[1] - shift), quiet_boxes))
            for source in GRID_SEGMENTS]


def push_out_of_boxes(center: np.ndarray, half: tuple[float, float], direction: np.ndarray,
                      keepouts) -> float:
    """Smallest shift along `direction` that clears every keepout box."""
    shift = 0.0
    for box in keepouts:
        reach_x = half[0] + (float(box[2]) - float(box[0])) / 2.0
        reach_y = half[1] + (float(box[3]) - float(box[1])) / 2.0
        box_x = (float(box[0]) + float(box[2])) / 2.0
        box_y = (float(box[1]) + float(box[3])) / 2.0
        if not (abs(center[0] - box_x) < reach_x and abs(center[1] - box_y) < reach_y):
            continue
        exits = []
        if abs(direction[0]) > 1e-9:
            for sign in (1.0, -1.0):
                exits.append((box_x + sign * reach_x - center[0]) / direction[0])
        if abs(direction[1]) > 1e-9:
            for sign in (1.0, -1.0):
                exits.append((box_y + sign * reach_y - center[1]) / direction[1])
        if exits:
            positive = [value for value in exits if value >= 0.0]
            if positive:
                shift = max(shift, min(positive) + 1e-6)
    return shift


def place_point_label(label: MathTex, point: np.ndarray, direction: np.ndarray, keepouts) -> np.ndarray:
    """Place a point label next to its point along a fixed phase direction.

    The direction is fixed per phase (never recomputed from the instantaneous point), so the
    label cannot teleport when the point crosses an axis. The offset is then pushed along that
    same direction until the label's box clears every live text box, and the result is clamped
    inside the frame.
    """
    half = half_extents(box_of(label))
    direction = np.asarray(direction, dtype=float)
    norm = float(np.linalg.norm(direction))
    direction = direction / norm if norm > 1e-9 else np.array([math.sqrt(0.5), math.sqrt(0.5)])
    distance = POINT_LABEL_BUFF + half[0] * abs(direction[0]) + half[1] * abs(direction[1])
    center = np.asarray(point[:2], dtype=float) + direction * distance
    shift = min(push_out_of_boxes(center, half, direction, keepouts), POINT_LABEL_MAX_PUSH)
    center = center + direction * shift
    center[0] = float(np.clip(center[0], -FRAME_WIDTH / 2.0 + FRAME_LABEL_MARGIN + half[0],
                              FRAME_WIDTH / 2.0 - FRAME_LABEL_MARGIN - half[0]))
    center[1] = float(np.clip(center[1], -FRAME_HEIGHT / 2.0 + FRAME_LABEL_MARGIN + half[1],
                              FRAME_HEIGHT / 2.0 - FRAME_LABEL_MARGIN - half[1]))
    label.move_to([center[0], center[1], 0.0])
    return center


def _set_axis_label_opacity(labels: VGroup, alpha: float) -> None:
    for label in labels:
        label.set_fill(opacity=alpha)
        label.set_stroke(opacity=alpha)


def _place_axis_labels(labels: VGroup, axes: Axes, directions: tuple[np.ndarray, np.ndarray],
                       buffs: tuple[float, float]) -> None:
    for label, endpoint, direction, buff in zip(
            labels, (axes.x_axis.get_end(), axes.y_axis.get_end()), directions, buffs):
        label.next_to(endpoint, direction, buff=buff)


@dataclass
class Rig:
    new_axes: Axes
    old_axes: Axes
    new_axis_labels: VGroup
    old_axis_labels: VGroup
    old_x_runs: VGroup
    old_y_runs: VGroup
    old_grid: VGroup
    new_grid: VGroup
    pre_state_history: VGroup
    pre_reference_history: VGroup
    post_state_history: VGroup
    connection: Line
    reference_dot: Dot
    reference_ring: Dot
    state_dot: Dot
    state_label_pre: MathTex
    state_label_post: MathTex
    reference_label_pre: MathTex
    reference_label_post: MathTex
    readout: VGroup
    readout_pre: VGroup
    readout_morph: VGroup
    readout_post: VGroup
    readout_pre_state: tuple[DecimalNumber, DecimalNumber]
    readout_pre_reference: tuple[DecimalNumber, DecimalNumber]
    readout_morph_state: tuple[DecimalNumber, DecimalNumber]
    readout_morph_reference: tuple[DecimalNumber, DecimalNumber]
    readout_post_state: tuple[DecimalNumber, DecimalNumber]
    readout_post_star: MathTex
    formulas: tuple[VGroup, ...]
    dynamic: VGroup


def build_rig() -> Rig:
    prewarm_numeric_glyphs()
    new_axes = build_new_axes()
    old_axes = build_old_axes()
    new_axis_labels = build_axis_labels(new_axes, (r"x_1", r"x_2"), Z_NEW_LABEL,
                                        NEW_LABEL_DIRECTIONS, NEW_LABEL_BUFFS)
    old_axis_labels = build_axis_labels(old_axes, (r"y_1", r"y_2"), Z_OLD_LABEL,
                                        OLD_LABEL_DIRECTIONS, OLD_LABEL_BUFFS)
    (readout, readout_pre, readout_morph, readout_post, pre_state, pre_reference,
     morph_state, morph_reference, post_state, post_star) = build_readout()
    formulas = tuple(build_formula_stage(stage) for stage in range(len(FORMULA_TEX)))
    pre_state_history = build_track(PREHISTORY_SEGMENTS, C_STATE)
    pre_reference_history = build_track(PREHISTORY_SEGMENTS, C_REFERENCE)
    post_state_history = build_track(POSTHISTORY_SEGMENTS, C_STATE)
    connection = Line(ORIGIN_SAFE, ORIGIN_SAFE + np.array([DEGENERATE_EPS, 0, 0]),
                      color=C_GRID, stroke_width=1.4).set_z_index(2.8)
    reference_dot = Dot(ORIGIN_SAFE, radius=REFERENCE_DOT_RADIUS, color=C_REFERENCE,
                        fill_opacity=1.0).set_z_index(Z_REFERENCE_DOT)
    reference_ring = Dot(ORIGIN_SAFE, radius=REFERENCE_RING_RADIUS, color=C_REFERENCE,
                         fill_opacity=0.0).set_stroke(color=C_REFERENCE, width=1.2, opacity=0.75).set_z_index(3.9)
    state_dot = Dot(ORIGIN_SAFE, radius=STATE_DOT_RADIUS, color=C_STATE, fill_opacity=1.0).set_z_index(Z_STATE_DOT)
    state_label_pre = MathTex(r"y(t)", font_size=POINT_LABEL_SIZE, color=C_STATE).set_z_index(Z_LABEL)
    state_label_post = MathTex(r"x(t)", font_size=POINT_LABEL_SIZE, color=C_STATE).set_z_index(Z_LABEL)
    reference_label_pre = MathTex(r"\bar{y}(t)", font_size=POINT_LABEL_SIZE, color=C_REFERENCE).set_z_index(Z_LABEL)
    reference_label_post = MathTex(r"x^*=0", font_size=POINT_LABEL_SIZE, color=C_REFERENCE).set_z_index(Z_LABEL)
    old_grid = build_grid_pool(C_GRID)
    new_grid = build_grid_pool(C_NEW_GRID)
    old_x_runs = build_axis_run_pool(GHOST_AXIS_RUN_SLOTS)
    old_y_runs = build_axis_run_pool(GHOST_AXIS_RUN_SLOTS)
    dynamic = VGroup(
        old_grid, new_grid, old_x_runs, old_y_runs, old_axes, old_axis_labels,
        new_axes, new_axis_labels,
        *formulas,
        pre_state_history, pre_reference_history, post_state_history, connection,
        reference_ring, reference_dot, state_dot, state_label_pre, state_label_post,
        reference_label_pre, reference_label_post, readout,
    )
    rig = Rig(new_axes, old_axes, new_axis_labels, old_axis_labels, old_x_runs, old_y_runs,
              old_grid, new_grid,
              pre_state_history, pre_reference_history, post_state_history, connection,
              reference_dot, reference_ring, state_dot,
              state_label_pre, state_label_post, reference_label_pre, reference_label_post,
              readout, readout_pre, readout_morph, readout_post,
              pre_state, pre_reference, morph_state, morph_reference, post_state, post_star,
              formulas, dynamic)
    update_rig(rig, 0.0)
    return rig


def update_rig(rig: Rig, video_s: float) -> None:
    s = float(video_s)
    tau, eta = tau_of_s(s), selected_of_s(s)
    bar_y, y = reference_point(tau), state_at(tau)
    shift = shift_of_s(s)
    old_origin = screen_embedding(-shift)

    rig.old_axes.shift(old_origin - rig.old_axes.c2p(0.0, 0.0))
    _place_axis_labels(rig.old_axis_labels, rig.old_axes, OLD_LABEL_DIRECTIONS, OLD_LABEL_BUFFS)
    _place_axis_labels(rig.new_axis_labels, rig.new_axes, NEW_LABEL_DIRECTIONS, NEW_LABEL_BUFFS)

    split = min(1.0, eta / 0.35)
    old_alpha = (1.0 - (1.0 - OLD_AXES_OPACITY) * split) * ghost_alpha_factor(s)

    # Per README contract: old physical axes keep -a(s) ghost translation and ≈0.22 ghost
    # through the 19–20.5 hold. Do not blanket-zero the whole ghost. Targeted collision
    # fixes only for specific overlapping y2 label/tip at hold (see ghost loop below).

    rig.old_axes.set_opacity(old_alpha)
    # set_opacity is family-wide and would re-enable the base shaft strokes that build_old_axes
    # hid. Only the clipped run pools may draw the old shafts, so re-hide the base strokes
    # without touching the tips (family=False).
    rig.old_axes.x_axis.set_stroke(opacity=0.0, family=False)
    rig.old_axes.y_axis.set_stroke(opacity=0.0, family=False)
    rig.new_axes.set_opacity(split)
    # Semantic contract: during 5-9 s the chart/readouts are w_eta = y - eta*ybar(t*), so the
    # fixed new-coordinate labels x1/x2 must stay invisible until the morph completes (eta=1).
    label_split = float(np.clip((s - MORPH_END_S) / 0.4, 0.0, 1.0))
    _set_axis_label_opacity(rig.new_axis_labels, label_split)
    readout_phase = 0 if s < MORPH_START_S else 1 if s < MORPH_END_S else 2
    stage = 0 if s < MORPH_START_S else 1 if s < MORPH_END_S else 2 if s < MOTION_END_S else 3
    readout_block = (rig.readout_pre, rig.readout_morph, rig.readout_post)[readout_phase]
    panel_boxes = [quiet_bounds(readout_block), quiet_bounds(rig.formulas[stage])]

    frame_left, frame_right = -FRAME_WIDTH / 2.0, FRAME_WIDTH / 2.0
    frame_bottom, frame_top = -FRAME_HEIGHT / 2.0, FRAME_HEIGHT / 2.0
    margin = 0.08
    caption_margin = 0.07
    def inside_frame(box: np.ndarray) -> bool:
        return (box[0] >= frame_left + margin and box[2] <= frame_right - margin
                and box[1] >= frame_bottom + margin and box[3] <= frame_top - margin)

    new_label_boxes = [quiet_bounds(label) for label in rig.new_axis_labels]
    old_label_boxes = [quiet_bounds(label) for label in rig.old_axis_labels]
    # Per-axis positive tip boxes, indexed like the (axis, label) loop below. Start tips are
    # gated independently from their raw geometry, so no padded start-tip box is needed.
    old_tip_boxes = [quiet_bounds(axis.get_tip())
                     for axis in (rig.old_axes.x_axis, rig.old_axes.y_axis)]

    reference_screen = screen_embedding(bar_y - shift)
    state_screen = screen_embedding(y - shift)
    rig.reference_dot.move_to(reference_screen)
    rig.reference_ring.move_to(reference_screen)
    rig.state_dot.move_to(state_screen)
    _set_segment(rig.connection, reference_screen, state_screen)

    physical_alpha = float(np.clip(1.0 - (s - MORPH_START_S) / 0.6, 0.0, 1.0))
    post_alpha = float(np.clip((s - MORPH_END_S) / 0.4, 0.0, 1.0))
    # Restore fine connector per approved M07 contract (visible pre-morph and physical phases; endpoints track markers).
    # Opacity follows physical presence; label placement will avoid it for F5.
    conn_alpha = 0.0
    if s < MORPH_START_S:
        conn_alpha = physical_alpha * 0.6   # faint but visible during physical motion
    elif s < MORPH_END_S:
        conn_alpha = 0.15                   # low during morph (reference moving to center)
    else:
        conn_alpha = 0.0                    # post-morph: state is x, reference is exact zero; no connecting vector needed
    rig.connection.set_stroke(opacity=conn_alpha)

    # Connector keepout for pre bar_y label (place on non-intersecting side, F5). Connector itself stays visible.
    point_keepouts = list(panel_boxes) + list(new_label_boxes)
    if physical_alpha > 0.05:
        cs = np.asarray(reference_screen[:2], dtype=float)
        ce = np.asarray(state_screen[:2], dtype=float)
        mid = (cs + ce) * 0.5
        d = ce - cs
        ln = float(np.linalg.norm(d)) + 1e-9
        d = d / ln
        p = np.array([-d[1], d[0]])
        pad = 0.10
        hl = ln * 0.5 + pad
        hw = 0.05 + pad
        cbox = np.array([
            min((mid + d*hl + p*hw)[0], (mid + d*hl - p*hw)[0], (mid - d*hl + p*hw)[0], (mid - d*hl - p*hw)[0]) - 0.02,
            min((mid + d*hl + p*hw)[1], (mid + d*hl - p*hw)[1], (mid - d*hl + p*hw)[1], (mid - d*hl - p*hw)[1]) - 0.02,
            max((mid + d*hl + p*hw)[0], (mid + d*hl - p*hw)[0], (mid - d*hl + p*hw)[0], (mid - d*hl - p*hw)[0]) + 0.02,
            max((mid + d*hl + p*hw)[1], (mid + d*hl - p*hw)[1], (mid - d*hl + p*hw)[1], (mid - d*hl - p*hw)[1]) + 0.02,
        ])
        point_keepouts.append(cbox)
    point_keepouts.extend(box for box, label in zip(old_label_boxes, rig.old_axis_labels)
                          if label.get_fill_opacity() > DEGENERATE_EPS and inside_frame(box))
    point_keepouts.extend(quiet_bounds(axis.get_tip()) for axis in (rig.new_axes.x_axis, rig.new_axes.y_axis))
    point_keepouts.extend((np.array([-FRAME_WIDTH / 2.0, -0.08, FRAME_WIDTH / 2.0, 0.08]),
                           np.array([-0.08, -FRAME_HEIGHT / 2.0, 0.08, FRAME_HEIGHT / 2.0])))
    place_point_label(rig.state_label_pre, state_screen, PRE_STATE_LABEL_DIRECTION, point_keepouts)
    point_keepouts.append(quiet_bounds(rig.state_label_pre))
    place_point_label(rig.reference_label_pre, reference_screen,
                      np.array([-math.sqrt(0.5), math.sqrt(0.5)]), point_keepouts)
    rig.state_label_pre.set_fill(opacity=physical_alpha)
    rig.state_label_pre.set_stroke(opacity=physical_alpha)
    rig.reference_label_pre.set_fill(opacity=physical_alpha)
    rig.reference_label_pre.set_stroke(opacity=physical_alpha)
    star_center = np.array([STAR_LABEL_LOW_LEFT[0] + rig.reference_label_post.width / 2.0,
                             STAR_LABEL_LOW_LEFT[1] + rig.reference_label_post.height / 2.0])
    rig.reference_label_post.move_to([star_center[0], star_center[1], 0.0])
    rig.reference_label_post.set_fill(opacity=post_alpha)
    rig.reference_label_post.set_stroke(opacity=post_alpha)


    # the ghost frame: its tips and labels are hidden whenever they would sit inside a live
    # text box, and its shafts are carved around the same boxes
    star_box = quiet_bounds(rig.reference_label_post)
    place_point_label(rig.state_label_post, state_screen, POST_STATE_LABEL_DIRECTION,
                      point_keepouts + [star_box])
    if boxes_overlap(quiet_bounds(rig.state_label_post), star_box):
        post_center = rig.state_label_post.get_center().copy()
        rig.state_label_post.move_to(post_center + np.array([0.0, -0.5, 0.0]))
    rig.state_label_post.set_fill(opacity=post_alpha)
    rig.state_label_post.set_stroke(opacity=post_alpha)
    # Live text that the shaft carve respects. A keepout that cuts the shaft at an arrow
    # base would leave that arrow detached from the ghost frame, so the arrow is hidden.
    live_text_boxes = [quiet_bounds(label) for label in
                       (rig.state_label_pre, rig.reference_label_pre,
                        rig.state_label_post, rig.reference_label_post)
                       if label.get_fill_opacity() > DEGENERATE_EPS]
    live_text_boxes.extend(quiet_bounds(label) for label in rig.new_axis_labels
                           if label.get_fill_opacity() > DEGENERATE_EPS)
    hold_extra_boxes = []
    if s >= MOTION_END_S:
        star_extra = quiet_bounds(rig.reference_label_post)
        star_extra[0] -= 0.10
        star_extra[1] -= 0.10
        star_extra[2] += 0.10
        star_extra[3] += 0.10
        hold_extra_boxes.append(star_extra)
        x2s = rig.new_axes.y_axis.get_start()
        x2e = rig.new_axes.y_axis.get_end()
        hold_extra_boxes.append(np.array([
            min(float(x2s[0]), float(x2e[0])) - 0.10, min(float(x2s[1]), float(x2e[1])) - 0.10,
            max(float(x2s[0]), float(x2e[0])) + 0.10, max(float(x2s[1]), float(x2e[1])) + 0.10]))
    ghost_label_boxes = []
    for index, (axis, label) in enumerate(zip((rig.old_axes.x_axis, rig.old_axes.y_axis),
                                              rig.old_axis_labels)):
        tip = axis.get_tip()
        start_tip = axis.start_tip
        label_box = old_label_boxes[index]
        tip_box = old_tip_boxes[index]          # this axis's positive tip only
        raw_label_box = box_of(rig.old_axis_labels[index])
        raw_tip_box = box_of(tip)
        raw_start_tip_box = box_of(start_tip)
        label_hidden = not inside_frame(raw_label_box)
        tip_hidden = not inside_frame(raw_tip_box)
        start_tip_hidden = not inside_frame(raw_start_tip_box)
        tip_alpha = 0.0 if tip_hidden else old_alpha
        start_tip_alpha = 0.0 if start_tip_hidden else old_alpha
        label_alpha = 0.0 if label_hidden else old_alpha
        # Bisection avoidance without moving the glyph: the old y2 label can cross the fixed
        # new y-axis during the morph, so fade only that label out as its box approaches the
        # axis and back in once clear. Position stays natural (no teleport).
        if index == 1 and split > DEGENERATE_EPS:
            if raw_label_box[0] <= 0.0 <= raw_label_box[2]:
                label_alpha = 0.0
            else:
                gap = min(abs(float(raw_label_box[0])), abs(float(raw_label_box[2])))
                label_alpha *= float(np.clip(gap / QUIET_PAD, 0.0, 1.0))
        tip.set_fill(opacity=tip_alpha)
        tip.set_stroke(opacity=tip_alpha)
        label.set_fill(opacity=label_alpha)
        label.set_stroke(opacity=label_alpha)

        # Targeted F1 at hold: preserve positive y2-tip clearance, while checking the
        # negative endpoint independently so a clear start tip remains visible.
        if s >= MOTION_END_S and index == 1:
            star_b = quiet_bounds(rig.reference_label_post)
            collides = boxes_overlap(label_box, star_b) or boxes_overlap(tip_box, star_b)
            x2s = rig.new_axes.y_axis.get_start()
            x2e = rig.new_axes.y_axis.get_end()
            x2x = float(x2s[0])
            x2y0 = min(float(x2s[1]), float(x2e[1]))
            x2y1 = max(float(x2s[1]), float(x2e[1]))
            if (label_box[0] <= x2x <= label_box[2]) and not (label_box[3] < x2y0 or label_box[1] > x2y1):
                collides = True
            if (tip_box[0] <= x2x <= tip_box[2]) and not (tip_box[3] < x2y0 or tip_box[1] > x2y1):
                collides = True
            if collides:
                label_alpha = 0.0
                tip_alpha = 0.0
                label.set_fill(opacity=0.0)
                label.set_stroke(opacity=0.0)
                tip.set_fill(opacity=0.0)
                tip.set_stroke(opacity=0.0)

        if s >= MOTION_END_S and index == 0:
            label_alpha = 0.0 if label_hidden else old_alpha
            tip_alpha = 0.0 if tip_hidden else old_alpha
            label.set_fill(opacity=label_alpha)
            label.set_stroke(opacity=label_alpha)
            tip.set_fill(opacity=tip_alpha)
            tip.set_stroke(opacity=tip_alpha)

        start_tip_alpha = 0.0 if start_tip_hidden else old_alpha
        if any(boxes_overlap(raw_start_tip_box, panel) for panel in panel_boxes):
            start_tip_alpha = 0.0
        start_tip.set_fill(opacity=start_tip_alpha)
        start_tip.set_stroke(opacity=start_tip_alpha)

        if any(boxes_overlap(tip_box, panel) for panel in panel_boxes):
            tip_alpha = 0.0
            tip.set_fill(opacity=0.0)
            tip.set_stroke(opacity=0.0)
        if any(boxes_overlap(label_box, panel) for panel in panel_boxes):
            label_alpha = 0.0
            label.set_fill(opacity=0.0)
            label.set_stroke(opacity=0.0)

        # The arrow has to stay joined to its carved shaft: a live text keepout that cuts
        # the shaft at the arrow base would leave the arrow floating detached from the
        # ghost frame. The tip's own keepout is excluded, and plain overlap does not
        # count (the ghost's own axis label always overlaps its arrow).
        tip_keepouts = list(panel_boxes) + live_text_boxes + hold_extra_boxes + list(ghost_label_boxes)
        if label_alpha > DEGENERATE_EPS:
            tip_keepouts.append(label_box)
        if tip_alpha > DEGENERATE_EPS and shaft_cut_detaches_tip(
                tip, axis.get_start(), axis.get_end(), tip_keepouts):
            tip_alpha = 0.0
            tip.set_fill(opacity=0.0)
            tip.set_stroke(opacity=0.0)
        if start_tip_alpha > DEGENERATE_EPS and shaft_cut_detaches_tip(
                start_tip, axis.get_start(), axis.get_end(), tip_keepouts):
            start_tip_alpha = 0.0
            start_tip.set_fill(opacity=0.0)
            start_tip.set_stroke(opacity=0.0)
        if label_alpha > DEGENERATE_EPS:
            ghost_label_boxes.append(label_box)
        if tip_alpha > DEGENERATE_EPS:
            ghost_label_boxes.append(box_of(tip))
        if start_tip_alpha > DEGENERATE_EPS:
            ghost_label_boxes.append(box_of(start_tip))

    text_boxes = list(panel_boxes) + ghost_label_boxes
    text_boxes.extend(quiet_bounds(label) for label in rig.new_axis_labels
                      if label.get_fill_opacity() > DEGENERATE_EPS)
    text_boxes.extend(quiet_bounds(label) for label in
                      (rig.state_label_pre, rig.reference_label_pre,
                       rig.state_label_post, rig.reference_label_post)
                      if label.get_fill_opacity() > DEGENERATE_EPS)
    shaft_text = list(text_boxes)
    if split > 0.02:
        text_boxes.extend(box_of(tip) for axis in (rig.new_axes.x_axis, rig.new_axes.y_axis)
                          for tip in axis.get_tips())

    # Two identities, one shared profile: a smoothly ramped visibility floor plus the
    # complementary linear split, so both lattices stay legible across the whole morph while
    # the exact endpoint opacities (old-only at 5 s, new-only at 9 s) are preserved.
    old_grid_alpha, new_grid_alpha = grid_alphas_of_s(s)
    place_grid(rig.old_grid, shift, old_grid_alpha, text_boxes)
    place_grid(rig.new_grid, np.zeros(2), new_grid_alpha, text_boxes)

    if s >= MOTION_END_S:
        shaft_text.extend(hold_extra_boxes)

    place_runs(rig.old_x_runs, rig.old_axes.x_axis.get_start(), rig.old_axes.x_axis.get_end(),
               old_alpha, shaft_text)
    place_runs(rig.old_y_runs, rig.old_axes.y_axis.get_start(), rig.old_axes.y_axis.get_end(),
               old_alpha, shaft_text)

    if s < MORPH_START_S:
        times = history_times(0.0, tau)
        fade = min(1.0, max(0.0, (PRE_MOTION_END_S - s) / (PRE_MOTION_END_S - PREHISTORY_FADE_START_S)))
        _place_history(rig.pre_state_history, times, lambda q: screen_embedding(state_at(q)), 0.26 * fade)
        _place_history(rig.pre_reference_history, times, lambda q: screen_embedding(reference_point(q)), 0.12 * fade)
        _hide_history(rig.post_state_history)
    elif s < MORPH_END_S:
        for history in (rig.pre_state_history, rig.pre_reference_history, rig.post_state_history):
            _hide_history(history)
    else:
        _hide_history(rig.pre_state_history)
        _hide_history(rig.pre_reference_history)
        if tau - T_STAR > DEGENERATE_EPS:
            _place_history(rig.post_state_history, history_times(T_STAR, tau),
                           lambda q: screen_embedding(x_at(q)), 0.24)
        else:
            _hide_history(rig.post_state_history)
    if readout_phase == 0:
        update_readout(rig.readout_pre_state, y)
        update_readout(rig.readout_pre_reference, bar_y)
    elif readout_phase == 1:
        bar_star = reference_point(T_STAR)
        update_readout(rig.readout_morph_state, state_at(T_STAR) - eta * bar_star)
        update_readout(rig.readout_morph_reference, (1.0 - eta) * bar_star)
    else:
        update_readout(rig.readout_post_state, x_at(tau))
    for index, formula in enumerate(rig.formulas):
        formula.set_opacity(1.0 if index == stage else 0.0)

    # ensure the active readout block is visible
    for blk, phase_idx in ((rig.readout_pre, 0), (rig.readout_morph, 1), (rig.readout_post, 2)):
        blk.set_opacity(1.0 if phase_idx == readout_phase else 0.0)

class MovingReference(Scene):
    def construct(self) -> None:
        prewarm_numeric_glyphs()
        rig = build_rig()
        self.rig = rig
        video_s = ValueTracker(0.0)
        rig.dynamic.add_updater(lambda _mob, dt: update_rig(rig, video_s.get_value()))
        self.add(rig.dynamic, video_s)
        self.wait(PRE_MOTION_START_S)
        video_s.set_value(PRE_MOTION_START_S)
        update_rig(rig, video_s.get_value())
        self.play(video_s.animate.set_value(PRE_MOTION_END_S), run_time=PRE_MOTION_END_S - PRE_MOTION_START_S, rate_func=linear)
        self.play(video_s.animate.set_value(MORPH_END_S), run_time=MORPH_END_S - MORPH_START_S, rate_func=linear)
        self.play(video_s.animate.set_value(MOTION_END_S), run_time=MOTION_END_S - MOTION_START_S, rate_func=linear)
        self.wait(HOLD_S)
