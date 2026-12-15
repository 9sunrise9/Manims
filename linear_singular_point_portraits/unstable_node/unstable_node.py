"""Unstable-node phase portrait as an animation: ẋ = A x on [-3, 3]².

A = [[4, 1], [2, 5]], eigenvalues 3, 6.  The dynamics and the 24 initial
conditions are the approved unstable-node phase portrait; the visual language
now follows the course films (M02 phase plane) and the 2026-11-01 style rules:
white ground, #333333 axes/ticks/labels/origin, #C026A7 orbits and phase
points, #AAB7BD unit field, #D9E0E2 full-frame grid, native axis tips.

Motion grammar is unchanged: phase points travel from the visible source on
each solution, radius 0.10, to the exact window exit max(|x1|, |x2|) = 3.  The
short core r ∈ [2e-3, 0.10] is part of the same solution and is only revealed
up to the current model time.  Opening frame is the t = t_min slice.

Clock (r2): static 0–0.5 s, motion 0.5–14.0 s (13.5 s, linear model time),
hold 14.0–15.0 s with phase points fading over 14.0–14.4 s.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from manim import (
    WHITE,
    Axes,
    CapStyleType,
    Dot,
    FadeOut,
    Line,
    ManimColor,
    MathTex,
    RIGHT,
    UP,
    Polygon,
    Scene,
    ValueTracker,
    VMobject,
    VGroup,
    config,
    linear,
)

# ---------------------------------------------------------------------------
# Locked frame and style
# ---------------------------------------------------------------------------
config.frame_width = 6.8
config.frame_height = 6.8
config.background_color = WHITE

A = np.array([[4.0, 1.0], [2.0, 5.0]], dtype=float)
WINDOW = 3.0
GRID_STEP = 0.5
N_TRAJ = 24

AXIS_COLOR = ManimColor("#333333")
FIELD_COLOR = ManimColor("#AAB7BD")
ORBIT_COLOR = ManimColor("#C026A7")
GRID_COLOR = ManimColor("#D9E0E2")

# M02 is authored in an 11.8-unit-wide frame; this film keeps the locked
# [-3, 3]² window in 6.8 units with the same proportional margin, so M02's
# scene-unit tokens are scaled by 6.8 / 11.8 to keep the same pixel weight.
M02_FRAME_WIDTH = 11.8
STYLE_SCALE = config.frame_width / M02_FRAME_WIDTH

AXIS_STROKE = 3.6 * STYLE_SCALE
GRID_STROKE = 1.1 * STYLE_SCALE
FIELD_STROKE = 1.8 * STYLE_SCALE
ORBIT_STROKE = 4.6 * STYLE_SCALE
TICK_STROKE = 1.8 * STYLE_SCALE
AXIS_TIP_WIDTH = 0.26 * STYLE_SCALE
AXIS_TIP_HEIGHT = 0.21 * STYLE_SCALE
AXIS_LABEL_FONT = 56.0 * STYLE_SCALE

ARROW_LEN = 0.22
TICK_LEN = 0.09
TICK_FONT = 20.0
X_TICK_LABEL_Y = -0.245
Y_TICK_LABEL_RIGHT = -0.160
GRID_TEXT_CLEARANCE = 0.06

TARGET_R = 1.85
ARROW_WALK = 0.28
ORIGIN_STOP = 2e-3
SOURCE_R = 0.10
N_SAMPLES = 1200

MOVE_DOT_R = 0.045
ORIGIN_R = 0.030

QUIVER_HEAD_LEN = 4.2 * 0.0032 * 2 * WINDOW
QUIVER_HEAD_HALF = 3.6 * 0.0032 * 2 * WINDOW / 2.0

VIDEO_STATIC = 0.5
VIDEO_MOTION = 13.5
VIDEO_FADE = 0.4
VIDEO_HOLD = 1.0


# ---------------------------------------------------------------------------
# Exact dynamics (unchanged)
# ---------------------------------------------------------------------------
def _spectrum():
    w, V = np.linalg.eig(A)
    order = np.argsort(w.real)
    w = w[order].real
    V = V[:, order].real
    if not np.allclose(w, [3.0, 6.0], atol=1e-10):
        raise RuntimeError(f"unexpected eigenvalues: {w}")
    return w, V, np.linalg.inv(V)


W_EIG, V_EIG, V_EIG_INV = _spectrum()


def state(t: float, c: np.ndarray) -> np.ndarray:
    """Exact solution x(t) = V diag(e^{λt}) c."""
    return V_EIG @ (c * np.exp(W_EIG * t))


def radius(t: float, c: np.ndarray) -> float:
    return float(np.linalg.norm(state(t, c)))


def initial_conditions() -> np.ndarray:
    theta = 2.0 * np.pi * (np.arange(N_TRAJ) + 0.5) / N_TRAJ
    return np.column_stack([np.cos(theta), np.sin(theta)])


def _time_at_radius(c: np.ndarray, r: float) -> float:
    return float(brentq(lambda t: radius(t, c) - r, -8.0, -1e-12))


def _exit_time(c: np.ndarray) -> float:
    def gap(t: float) -> float:
        z = state(t, c)
        return max(abs(z[0]), abs(z[1])) - WINDOW

    return float(brentq(gap, 0.0, 5.0))


def _arrow_on_path(points: np.ndarray, times: np.ndarray):
    """Same rule as fig.py: near r = 1.85, walk forward 0.28 in data space."""
    r = np.hypot(points[:, 0], points[:, 1])
    idx = int(np.argmin(np.abs(r - TARGET_R)))
    idx = int(np.clip(idx, 1, len(points) - 3))
    acc = 0.0
    j = idx
    while j < len(points) - 1 and acc < ARROW_WALK:
        acc += float(np.linalg.norm(points[j + 1] - points[j]))
        j += 1
    if acc < 0.08:
        return None
    if max(np.abs(points[idx]).max(), np.abs(points[j]).max()) > WINDOW - 0.05:
        return None
    return points[idx].copy(), points[j].copy(), float(times[j])


def compute_orbits(n_samples: int = N_SAMPLES):
    """Exact sampled solutions plus their source/exit/arrow events."""
    orbits = []
    for x0 in initial_conditions():
        c = V_EIG_INV @ x0
        t_start = _time_at_radius(c, ORIGIN_STOP)
        t_source = _time_at_radius(c, SOURCE_R)
        t_exit = _exit_time(c)
        times = np.linspace(t_start, t_exit, n_samples)
        points = np.array([state(t, c) for t in times])
        orbits.append(
            {
                "c": c,
                "x0": x0,
                "t_start": t_start,
                "t_source": t_source,
                "t_exit": t_exit,
                "times": times,
                "points": points,
                "arrow": _arrow_on_path(points, times),
            }
        )
    return orbits


def event_summary(orbits) -> dict:
    t_sources = np.array([o["t_source"] for o in orbits])
    t_exits = np.array([o["t_exit"] for o in orbits])
    return {
        "t_min": float(t_sources.min()),
        "t_max": float(t_exits.max()),
        "t_start_min": float(min(o["t_start"] for o in orbits)),
        "t_source_max": float(t_sources.max()),
        "t_exit_min": float(t_exits.min()),
    }


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def _line(p0, p1, color, width, z):
    mob = Line(p0, p1, stroke_color=color, stroke_width=width)
    mob.set_cap_style(CapStyleType.BUTT)
    mob.set_z_index(z)
    return mob


def _triangle(tip, direction, length, half_width, color, z):
    u = np.asarray(direction, dtype=float)[:2]
    u = u / np.linalg.norm(u)
    n = np.array([-u[1], u[0], 0.0])
    tip3 = np.asarray(tip, dtype=float)
    u3 = np.array([u[0], u[1], 0.0])
    base = tip3 - u3 * length
    verts = [tip3, base + n * half_width, base - n * half_width]
    mob = Polygon(*verts, color=color, fill_opacity=1.0, stroke_width=0)
    mob.set_z_index(z)
    return mob


def _grid_points():
    coords = np.arange(-WINDOW, WINDOW + 1e-9, GRID_STEP)
    return [
        (float(x), float(y))
        for x in coords
        for y in coords
        if abs(x) > 1e-9 or abs(y) > 1e-9
    ]


def build_axes() -> Axes:
    axes = Axes(
        x_range=[-WINDOW, WINDOW, 1],
        y_range=[-WINDOW, WINDOW, 1],
        x_length=2 * WINDOW,
        y_length=2 * WINDOW,
        tips=True,
        axis_config={
            "color": AXIS_COLOR,
            "stroke_width": AXIS_STROKE,
            "include_numbers": False,
            "include_ticks": False,
            "tip_width": AXIS_TIP_WIDTH,
            "tip_height": AXIS_TIP_HEIGHT,
        },
    )
    axes.set_z_index(3)
    return axes


def build_quiver() -> VGroup:
    field = VGroup()
    for x, y in _grid_points():
        u, v = A @ np.array([x, y])
        norm = np.hypot(u, v)
        u, v = ARROW_LEN * u / norm, ARROW_LEN * v / norm
        tail = np.array([x, y, 0.0])
        tip = np.array([x + u, y + v, 0.0])
        direction = tip - tail
        base = tip - direction / np.linalg.norm(direction) * QUIVER_HEAD_LEN
        field.add(_line(tail, base, FIELD_COLOR, FIELD_STROKE, 0))
        field.add(
            _triangle(
                tip,
                direction,
                QUIVER_HEAD_LEN,
                QUIVER_HEAD_HALF,
                FIELD_COLOR,
                0,
            )
        )
    return field


def build_ticks() -> VGroup:
    ticks = VGroup()
    for tick in (-3, -2, -1, 1, 2, 3):
        ticks.add(_line([tick, 0, 0], [tick, -TICK_LEN, 0], AXIS_COLOR, TICK_STROKE, 3))
        ticks.add(_line([0, tick, 0], [-TICK_LEN, tick, 0], AXIS_COLOR, TICK_STROKE, 3))
    return ticks


def build_labels(axes: Axes) -> VGroup:
    labels = VGroup()
    for tick in (-3, -2, -1, 1, 2, 3):
        xt = MathTex(str(tick), font_size=TICK_FONT, color=AXIS_COLOR)
        xt.move_to([tick, X_TICK_LABEL_Y, 0])
        labels.add(xt)
        yt = MathTex(str(tick), font_size=TICK_FONT, color=AXIS_COLOR)
        yt.move_to([Y_TICK_LABEL_RIGHT - yt.width / 2.0, tick, 0])
        labels.add(yt)

    x1 = MathTex(r"x_1", font_size=AXIS_LABEL_FONT, color=AXIS_COLOR)
    x1.next_to(axes.x_axis.get_end(), RIGHT, buff=0.06)
    labels.add(x1)
    x2 = MathTex(r"x_2", font_size=AXIS_LABEL_FONT, color=AXIS_COLOR)
    x2.next_to(axes.y_axis.get_end(), UP, buff=0.14)
    labels.add(x2)
    labels.set_z_index(3)
    return labels


def build_grid(labels: VGroup) -> VGroup:
    """Low-contrast 0.5-step grid filling the frame, cut around text boxes."""
    half = config.frame_width / 2.0
    blockers = [
        (
            mob.get_left()[0] - GRID_TEXT_CLEARANCE,
            mob.get_bottom()[1] - GRID_TEXT_CLEARANCE,
            mob.get_right()[0] + GRID_TEXT_CLEARANCE,
            mob.get_top()[1] + GRID_TEXT_CLEARANCE,
        )
        for mob in labels
    ]

    def free_spans(fixed, lo, hi, vertical):
        blocked = []
        for left, bottom, right, top in blockers:
            if vertical:
                if left <= fixed <= right:
                    blocked.append((max(bottom, lo), min(top, hi)))
            elif bottom <= fixed <= top:
                blocked.append((max(left, lo), min(right, hi)))
        blocked.sort()
        spans = []
        cursor = lo
        for start, stop in blocked:
            if stop <= cursor:
                continue
            if start > cursor:
                spans.append((cursor, start))
            cursor = max(cursor, stop)
        if cursor < hi:
            spans.append((cursor, hi))
        return spans

    segments = VGroup()
    k_lo, k_hi = int(np.ceil(-half / GRID_STEP)), int(np.floor(half / GRID_STEP))
    for k in range(k_lo, k_hi + 1):
        if k == 0:
            continue
        x = k * GRID_STEP
        for y0, y1 in free_spans(x, -half, half, vertical=True):
            if y1 - y0 > 1e-6:
                segments.add(_line([x, y0, 0], [x, y1, 0], GRID_COLOR, GRID_STROKE, -1))
        y = k * GRID_STEP
        for x0, x1 in free_spans(y, -half, half, vertical=False):
            if x1 - x0 > 1e-6:
                segments.add(_line([x0, y, 0], [x1, y, 0], GRID_COLOR, GRID_STROKE, -1))
    return segments


def _path_mobject(points: np.ndarray) -> VMobject:
    path = VMobject(stroke_color=ORBIT_COLOR, stroke_width=ORBIT_STROKE, fill_opacity=0)
    path.set_cap_style(CapStyleType.BUTT)
    path.set_points_as_corners([np.array([x, y, 0.0]) for x, y in points])
    path.set_z_index(1)
    return path


def _arrow_mobject(start, end) -> VGroup:
    start3 = np.array([start[0], start[1], 0.0])
    end3 = np.array([end[0], end[1], 0.0])
    direction = end3 - start3
    group = VGroup(
        _line(start3, end3, ORBIT_COLOR, ORBIT_STROKE, 2),
        _triangle(end3, direction, 0.075, 0.032, ORBIT_COLOR, 2),
    )
    return group


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------
class UnstableNode(Scene):
    def construct(self):
        orbits = compute_orbits()
        events = event_summary(orbits)
        t_min, t_max = events["t_min"], events["t_max"]
        print(
            "[events] t_min=%.6f t_max=%.6f span=%.6f t_start_min=%.6f "
            "t_exit_min=%.6f"
            % (
                t_min,
                t_max,
                t_max - t_min,
                events["t_start_min"],
                events["t_exit_min"],
            )
        )

        axes = build_axes()
        ticks = build_ticks()
        labels = build_labels(axes)
        grid = build_grid(labels)
        quiver = build_quiver()
        origin = Dot([0, 0, 0], radius=ORIGIN_R, color=AXIS_COLOR, stroke_width=0)
        origin.set_z_index(5)

        self.add(grid, quiver)

        tracker = ValueTracker(t_min)

        paths = VGroup()
        arrows = VGroup()
        dots = VGroup()

        for orb in orbits:
            full = _path_mobject(orb["points"])
            visible = VMobject(
                stroke_color=ORBIT_COLOR, stroke_width=ORBIT_STROKE, fill_opacity=0
            )
            visible.set_cap_style(CapStyleType.BUTT)
            visible.set_z_index(1)

            def sync_path(mob, full=full, orb=orb):
                t = tracker.get_value()
                alpha = (t - orb["t_start"]) / (orb["t_exit"] - orb["t_start"])
                alpha = float(np.clip(alpha, 1e-6, 1.0))
                mob.pointwise_become_partial(full, 0.0, alpha)

            sync_path(visible)
            visible.add_updater(sync_path)
            paths.add(visible)

            if orb["arrow"] is None:
                continue
            start, end, t_arrow = orb["arrow"]
            arrow = _arrow_mobject(start, end)
            arrow.set_opacity(0.0)

            def sync_arrow(mob, t_arrow=t_arrow):
                mob.set_opacity(1.0 if tracker.get_value() >= t_arrow else 0.0)

            sync_arrow(arrow)
            arrow.add_updater(sync_arrow)
            arrows.add(arrow)

        for orb in orbits:
            dot = Dot([0, 0, 0], radius=MOVE_DOT_R, color=ORBIT_COLOR, stroke_width=0)
            dot.set_z_index(4)

            def sync_dot(mob, orb=orb):
                t = tracker.get_value()
                if t < orb["t_source"]:
                    mob.set_opacity(0.0)
                    return
                tt = min(t, orb["t_exit"])
                z = state(tt, orb["c"])
                mob.move_to([z[0], z[1], 0.0])
                mob.set_opacity(1.0)

            sync_dot(dot)
            dot.add_updater(sync_dot)
            dots.add(dot)

        self.add(paths, arrows, axes, ticks, labels, dots, origin)

        self.wait(VIDEO_STATIC)
        self.play(
            tracker.animate.set_value(t_max),
            run_time=VIDEO_MOTION,
            rate_func=linear,
        )
        for dot in dots:
            dot.clear_updaters()
        self.play(
            *[FadeOut(dot, rate_func=linear) for dot in dots],
            run_time=VIDEO_FADE,
        )
        self.wait(VIDEO_HOLD - VIDEO_FADE)
