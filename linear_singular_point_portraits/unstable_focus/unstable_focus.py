"""Unstable-focus phase portrait:  ẋ = A x  on the window [-3, 3]², animated.

A = [[-1, 2], [-4, 3]],  λ = 1 ± 2i.  Seven unit-circle seeds
θ_k = 2π(k+1/2)/7.  The motion is clockwise and outward: on the
positive x₁ axis ẋ = (-1, -4), so the Euclidean angular rate is negative.

Video: 1440×1440, 30 fps, 15.0 s (450 frames).
    0.0–0.5    static slice at t = t_min
    0.5–14.0   linear model time t_min → t_max
    14.0–14.4  phase points fade (FadeOut, linear)
    14.4–15.0  hold on the still-portrait state

Presentation follows the lesson identity (M02): white ground, low-contrast
full-frame grid, #333333 axes with native triangular tips, MathTex labels,
#AAB7BD unit direction field, and #C026A7 orbits/phase points.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import *
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ---------------------------------------------------------------------------
# Delivery format and portrait geometry
# ---------------------------------------------------------------------------
config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P1440_1440_30
config.background_color = WHITE
config.frame_width = 11.8
config.frame_height = 11.8

A = np.array([[-1.0, 2.0], [-4.0, 3.0]], dtype=float)
WINDOW = 3.0
N_TRAJ = 7
GRID_STEP = 0.5
ARROW_LEN = 0.22
ORIGIN_STOP = 2e-3
SOURCE_RADIUS = 0.10
ARROW_RADIUS = 1.85
ARROW_SPAN = 0.28
ARROW_MARGIN = 0.05

# Lesson identity colours (M02).
AXIS_COLOR = film_utils.AXIS_INK
FIELD_COLOR = film_utils.PHASE_FIELD
TRAJ_COLOR = film_utils.MAGENTA
GRID_COLOR = film_utils.PHASE_GRID

# Model → scene mapping: 1 model unit = 1.75 scene units.  The frame is
# 11.8 units square, so the data window [-3, 3]² spans 10.5 units and the
# background grid/axes reach the frame edges.
MODEL_SCALE = 1.75
FRAME_HALF = config.frame_width / 2.0
DATA_HALF = WINDOW * MODEL_SCALE
AXIS_HALF = 3.25
AXIS_SW = 3.6
AXIS_TIP_LEN = 0.21
AXIS_TIP_WIDTH = 0.26
AXIS_FONT = 56
TICK_FONT = 36
TICK_LEN = 0.13
TICK_PAD = 0.08
GRID_SW = 1.1
GRID_CLEARANCE = 0.12
FIELD_SW = 1.8
TRAJ_SW = 4.6
PHASE_DOT_R = 0.11
ORIGIN_DOT_R = 0.05
AXIS_NAME_GAP = 0.24
AXIS_NAME_EDGE_MARGIN = 0.30

Z_GRID = 0
Z_FIELD = 1
Z_TRAJ = 2
Z_TRACK_ARROW = 3
Z_AXES = 4
Z_PHASE = 5
Z_ORIGIN = 6

T_MIN = -2.86
T_MAX = 1.40

STILL_FROM = 0.5
MOTION_SECONDS = 13.5
FADE_SECONDS = 0.4
TOTAL_SECONDS = 15.0

# ---------------------------------------------------------------------------
# Exact linear flow and event times
# ---------------------------------------------------------------------------
_EIGVAL, _EIGVEC = np.linalg.eig(A)
_EIGVEC_INV = np.linalg.inv(_EIGVEC)


def flow(t: float, x0: np.ndarray) -> np.ndarray:
    """Exact e^{At} x0 for the real 2×2 system."""
    return np.real(_EIGVEC @ (np.exp(_EIGVAL * t) * (_EIGVEC_INV @ x0)))


def initial_conditions() -> np.ndarray:
    theta = 2.0 * np.pi * (np.arange(N_TRAJ) + 0.5) / N_TRAJ
    return np.column_stack([np.cos(theta), np.sin(theta)])


def _radius(t: float, x0: np.ndarray) -> float:
    z = flow(t, x0)
    return float(np.hypot(z[0], z[1]))


def _window_excess(t: float, x0: np.ndarray) -> float:
    z = flow(t, x0)
    return float(max(abs(z[0]), abs(z[1])) - WINDOW)


def _orbit_data(x0: np.ndarray, samples: int = 1600) -> dict:
    t_core = brentq(lambda t: _radius(t, x0) - ORIGIN_STOP, -10.0, -3.0)
    t_src = brentq(lambda t: _radius(t, x0) - SOURCE_RADIUS, -4.0, -1.0)
    t_exit = brentq(lambda t: _window_excess(t, x0), 0.05, 2.0)

    t = np.linspace(t_core, t_exit, samples)
    xy = np.array([flow(ti, x0) for ti in t])
    if abs(max(abs(xy[-1, 0]), abs(xy[-1, 1])) - WINDOW) > 1e-9:
        raise RuntimeError("orbit does not end on the window edge")

    r = np.hypot(xy[:, 0], xy[:, 1])
    idx = int(np.clip(np.argmin(np.abs(r - ARROW_RADIUS)), 1, len(t) - 3))
    acc = 0.0
    j = idx
    while j < len(t) - 1 and acc < ARROW_SPAN:
        acc += float(np.hypot(xy[j + 1, 0] - xy[j, 0], xy[j + 1, 1] - xy[j, 1]))
        j += 1
    arrow = None
    if acc >= 0.08 and max(
        abs(xy[idx, 0]), abs(xy[idx, 1]), abs(xy[j, 0]), abs(xy[j, 1])
    ) <= WINDOW - ARROW_MARGIN:
        arrow = (xy[idx], xy[j], float(t[j]))
    return {"t": t, "xy": xy, "t_src": t_src, "t_exit": t_exit, "arrow": arrow}


ORBIT_INITS = initial_conditions()
ORBITS = [_orbit_data(x0) for x0 in ORBIT_INITS]


def to_scene(z) -> np.ndarray:
    return np.array([float(z[0]) * MODEL_SCALE, float(z[1]) * MODEL_SCALE, 0.0])


# ---------------------------------------------------------------------------
# Still background
# ---------------------------------------------------------------------------
def _segment_spans(lo: float, hi: float, blocked: list[tuple[float, float]]):
    spans = []
    cursor = lo
    for start, stop in sorted(blocked):
        if stop <= cursor:
            continue
        if start > cursor:
            spans.append((cursor, start))
        cursor = max(cursor, stop)
    if cursor < hi:
        spans.append((cursor, hi))
    return spans


def _build_grid(blockers: list[Mobject]) -> VGroup:
    """Low-contrast 0.5-model-unit grid over the whole frame, cut around labels."""
    rects = [
        (
            m.get_left()[0] - GRID_CLEARANCE,
            m.get_bottom()[1] - GRID_CLEARANCE,
            m.get_right()[0] + GRID_CLEARANCE,
            m.get_top()[1] + GRID_CLEARANCE,
        )
        for m in blockers
    ]
    lines = VGroup()
    limit = FRAME_HALF + 0.02

    k = int(np.ceil(-FRAME_HALF / (GRID_STEP * MODEL_SCALE)))
    while k * GRID_STEP * MODEL_SCALE <= limit:
        x = k * GRID_STEP * MODEL_SCALE
        if k != 0:
            blocked = [
                (bottom, top)
                for left, bottom, right, top in rects
                if left <= x <= right
            ]
            for y0, y1 in _segment_spans(-limit, limit, blocked):
                if y1 - y0 > 1e-6:
                    lines.add(Line((x, y0, 0.0), (x, y1, 0.0)))
        k += 1

    k = int(np.ceil(-FRAME_HALF / (GRID_STEP * MODEL_SCALE)))
    while k * GRID_STEP * MODEL_SCALE <= limit:
        y = k * GRID_STEP * MODEL_SCALE
        if k != 0:
            blocked = [
                (left, right)
                for left, bottom, right, top in rects
                if bottom <= y <= top
            ]
            for x0, x1 in _segment_spans(-limit, limit, blocked):
                if x1 - x0 > 1e-6:
                    lines.add(Line((x0, y, 0.0), (x1, y, 0.0)))
        k += 1

    lines.set_stroke(color=GRID_COLOR, width=GRID_SW)
    lines.set_z_index(Z_GRID)
    return lines


def _build_field() -> VGroup:
    arrows = VGroup()
    for gx in np.arange(-WINDOW, WINDOW + 1e-9, GRID_STEP):
        for gy in np.arange(-WINDOW, WINDOW + 1e-9, GRID_STEP):
            z = np.array([gx, gy], dtype=float)
            v = A @ z
            mag = float(np.hypot(v[0], v[1]))
            if mag < 1e-12:
                continue
            start = to_scene(z)
            direction = v / mag
            end = start + ARROW_LEN * MODEL_SCALE * np.array(
                [direction[0], direction[1], 0.0]
            )
            arrows.add(
                Arrow(
                    start,
                    end,
                    buff=0,
                    color=FIELD_COLOR,
                    stroke_width=FIELD_SW,
                    max_stroke_width_to_length_ratio=10,
                    max_tip_length_to_length_ratio=0.35,
                )
            )
    arrows.set_z_index(Z_FIELD)
    return arrows


def _tick_value_label(value: int, z_axis: str) -> MathTex:
    label = MathTex(r"%d" % value, font_size=TICK_FONT, color=AXIS_COLOR)
    if z_axis == "x":
        label.move_to(
            [
                value * MODEL_SCALE,
                -(TICK_LEN + TICK_PAD) - label.height / 2.0,
                0.0,
            ]
        )
    else:
        label.move_to(
            [
                -(TICK_LEN + TICK_PAD) - label.width / 2.0,
                value * MODEL_SCALE,
                0.0,
            ]
        )
    return label


def _build_axes() -> tuple[VGroup, VGroup]:
    group = VGroup()
    for vertical in (False, True):
        end = np.array([0.0, AXIS_HALF * MODEL_SCALE, 0.0])
        if not vertical:
            end = np.array([AXIS_HALF * MODEL_SCALE, 0.0, 0.0])
        line = Line(-end, end, color=AXIS_COLOR, stroke_width=AXIS_SW)
        line.add_tip(tip_length=AXIS_TIP_LEN, tip_width=AXIS_TIP_WIDTH, at_start=True)
        line.add_tip(tip_length=AXIS_TIP_LEN, tip_width=AXIS_TIP_WIDTH, at_start=False)
        group.add(line)

    for value in (-3, -2, -1, 1, 2, 3):
        x = value * MODEL_SCALE
        group.add(
            Line(
                (x, 0.0, 0.0),
                (x, -TICK_LEN, 0.0),
                color=AXIS_COLOR,
                stroke_width=AXIS_SW,
            )
        )
        group.add(
            Line(
                (0.0, x, 0.0),
                (-TICK_LEN, x, 0.0),
                color=AXIS_COLOR,
                stroke_width=AXIS_SW,
            )
        )

    labels = VGroup()
    for value in (-3, -2, -1, 1, 2, 3):
        labels.add(_tick_value_label(value, "x"))
        labels.add(_tick_value_label(value, "y"))

    x1 = MathTex(r"x_1", font_size=AXIS_FONT, color=AXIS_COLOR)
    x1.move_to(
        [
            FRAME_HALF - AXIS_NAME_EDGE_MARGIN - x1.width / 2.0,
            AXIS_NAME_GAP + x1.height / 2.0,
            0.0,
        ]
    )
    x2 = MathTex(r"x_2", font_size=AXIS_FONT, color=AXIS_COLOR)
    x2.move_to(
        [
            -0.96,
            FRAME_HALF - AXIS_NAME_EDGE_MARGIN - x2.height / 2.0,
            0.0,
        ]
    )
    labels.add(x1, x2)

    group.set_z_index(Z_AXES)
    labels.set_z_index(Z_AXES)
    return group, labels


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------
class UnstableFocus(Scene):
    def construct(self) -> None:
        eig = np.sort_complex(np.linalg.eigvals(A))
        if not np.allclose(eig, [1 - 2j, 1 + 2j], atol=1e-10):
            raise RuntimeError("unexpected eigenvalues: %s" % eig)

        axes_lines, labels = _build_axes()
        grid = _build_grid(list(labels))

        self.add(grid)
        self.add(_build_field())
        self.add(axes_lines, labels)

        tracks = VGroup()
        for orbit in ORBITS:
            mob = VMobject()
            mob.set_stroke(TRAJ_COLOR, width=TRAJ_SW)
            mob.set_fill(opacity=0)
            mob.set_z_index(Z_TRAJ)
            tracks.add(mob)

        arrows = VGroup()
        for orbit in ORBITS:
            if orbit["arrow"] is None:
                arrows.add(VGroup())
                continue
            p0, p1, _ = orbit["arrow"]
            p0s, p1s = to_scene(p0)[:2], to_scene(p1)[:2]
            u = (p1s - p0s) / np.hypot(*(p1s - p0s))
            perp = np.array([-u[1], u[0]])
            head_len = 0.085 * MODEL_SCALE
            head_half = 0.040 * MODEL_SCALE
            base = p1s - head_len * u
            shaft = Line(
                [p0s[0], p0s[1], 0],
                [base[0], base[1], 0],
                color=TRAJ_COLOR,
                stroke_width=TRAJ_SW,
                cap_style=CapStyleType.BUTT,
            )
            head = Polygon(
                [p1s[0], p1s[1], 0],
                [base[0] + head_half * perp[0], base[1] + head_half * perp[1], 0],
                [base[0] - head_half * perp[0], base[1] - head_half * perp[1], 0],
                color=TRAJ_COLOR,
                stroke_width=0,
                fill_opacity=1,
            )
            arrow = VGroup(shaft, head).set_z_index(Z_TRACK_ARROW).set_opacity(0)
            arrows.add(arrow)

        dots = VGroup()
        for _ in ORBITS:
            dot = Dot(
                radius=PHASE_DOT_R,
                color=TRAJ_COLOR,
                fill_opacity=1,
                stroke_width=0,
            )
            dot.set_z_index(Z_PHASE).set_opacity(0)
            dots.add(dot)

        self.add(tracks, arrows, dots)
        self.add(
            Dot([0, 0, 0], radius=ORIGIN_DOT_R, color=AXIS_COLOR, stroke_width=0)
            .set_z_index(Z_ORIGIN)
        )

        tracker = ValueTracker(T_MIN)

        def refresh(t: float) -> None:
            t_eff = min(max(t, T_MIN), T_MAX)
            for k, orbit in enumerate(ORBITS):
                cut = int(np.searchsorted(orbit["t"], t_eff, side="right"))
                cut = max(cut, 2)
                xy = orbit["xy"][:cut] * MODEL_SCALE
                tracks[k].set_points_as_corners(
                    np.column_stack([xy[:, 0], xy[:, 1], np.zeros(cut)])
                )
                if t_eff < orbit["t_src"]:
                    dots[k].set_opacity(0)
                else:
                    z = flow(min(t_eff, orbit["t_exit"]), ORBIT_INITS[k])
                    dots[k].move_to(to_scene(z)).set_opacity(1)
                arrow = orbit["arrow"]
                if arrow is not None:
                    arrows[k].set_opacity(1 if t_eff >= arrow[2] else 0)

        # The refresh host must not be the animation target of the tracker.
        tracks.add_updater(lambda m: refresh(tracker.get_value()))
        self.add(tracker)
        refresh(T_MIN)

        self.wait(STILL_FROM)
        self.play(
            tracker.animate.set_value(T_MAX),
            run_time=MOTION_SECONDS,
            rate_func=linear,
        )
        tracks.clear_updaters()
        self.play(
            *[FadeOut(dot, rate_func=linear) for dot in dots],
            run_time=FADE_SECONDS,
            rate_func=linear,
        )
        self.wait(TOTAL_SECONDS - STILL_FROM - MOTION_SECONDS - FADE_SECONDS)
