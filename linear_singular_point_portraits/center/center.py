"""Center phase portrait, animated:  x' = A x on [-3, 3]^2.

    A = [[0, -1],
         [4,  0]]        eigenvalues lambda = +/- 2i

Orbits are the closed ellipses 4 x1^2 + x2^2 = 4 a^2 for the five locked
seeds a = 0.15 ... 0.80, drawn in the M02 course style.

Video clock (15.0 s / 450 frames @ 30 fps), one linear ValueTracker s:
    static 0.0-0.5 s : analytic t = 0 slice
    motion 0.5-14.0 s: t = (s - 0.5) / 13.5 * pi    (one full period, T = pi)
    hold  14.0-15.0 s: moving points fade out 14.0-14.4 s, then pure still

Render (CLI supplies pixel size and fps):
    /workspace/.venvs/manim/bin/manim -r 1440,1440 --fps 30 --disable_caching \
        center.py CenterPortrait -o center.mp4 --media_dir /tmp/center_media
"""
from __future__ import annotations

import numpy as np
from manim import (
    Axes,
    Dot,
    FadeOut,
    Line,
    MathTex,
    Point,
    Polygon,
    Scene,
    VGroup,
    VMobject,
    ValueTracker,
    config,
    linear,
)

# ---------------------------------------------------------------------------
# Output frame (pixel size and fps come from the CLI)
# ---------------------------------------------------------------------------
config.frame_width = 6.9
config.frame_height = 6.9
config.background_color = "#FFFFFF"

# ---------------------------------------------------------------------------
# Palette (M02 course style)
# ---------------------------------------------------------------------------
AXIS_COLOR = "#333333"
ORBIT_COLOR = "#C026A7"
FIELD_COLOR = "#AAB7BD"
GRID_COLOR = "#D9E0E2"
GRID_STROKE_WIDTH = 1.1
TEXT_CLEARANCE = 0.10

# ---------------------------------------------------------------------------
# Locked system and drawing parameters
# ---------------------------------------------------------------------------
A = np.array([[0.0, -1.0], [4.0, 0.0]], dtype=float)
OMEGA = 2.0
WINDOW = 3.0
GRID_STEP = 0.5
SEEDS = (0.15, 0.25, 0.35, 0.45, 0.80)
PERIOD = np.pi

N_TRAJ = 720              # trajectory intervals; arrays hold N_TRAJ + 1 points
TRAJ_STROKE = 2.8

QUIVER_LEN = 0.22
QUIVER_HEAD_AXIS = 0.0805
QUIVER_HEAD_HALF = 0.0345
QUIVER_STROKE = 1.8

ARROW_SAMPLES = 4000      # full-ellipse intervals for arrow placement
ARROW_R_TARGET = 1.85
ARROW_WALK = 0.28
ARROW_HEAD_LEN = 0.15
ARROW_HEAD_WIDTH = 0.085

TICK_VALUES = (-3, -2, -1, 1, 2, 3)
TICK_STROKE = 3.6
TICK_LEN = 0.0915
TICK_BUFF = 0.16
TICK_FONT_SIZE = 20

AXIS_RANGE = 3.4
AXIS_LENGTH = 6.8
AXIS_STROKE = 3.6
AXIS_TIP_WIDTH = 0.26
AXIS_TIP_HEIGHT = 0.21
AXIS_LABEL_FONT_SIZE = 44
AXIS_LABEL_BOX = {
    "x_1": (3.02, 0.08),    # (left, bottom) of the ink box
    "x_2": (0.10, 3.03),
}

ORIGIN_DOT_R = 0.040
PHASE_DOT_R = 0.035

# ---------------------------------------------------------------------------
# Video clock
# ---------------------------------------------------------------------------
STATIC_END = 0.5
MOTION_END = 14.0
FADE_END = 14.4
TOTAL = 15.0
MOTION_SECONDS = 13.5

# z order: grid -1 < field 0 < trajectory 1 < on-orbit arrow 2 < axes/ticks 3
#          < labels 4 < moving points 5 < origin 6
Z_GRID = -1
Z_QUIVER = 0
Z_TRAJ = 1
Z_TRAJ_ARROW = 2
Z_SPINE = 3
Z_LABEL = 4
Z_DOT = 5
Z_ORIGIN = 6


# ---------------------------------------------------------------------------
# Analytic ellipse x1 = a cos(2t), x2 = 2a sin(2t)
# ---------------------------------------------------------------------------
def ellipse_points(a: float, ts: np.ndarray) -> np.ndarray:
    ts = np.asarray(ts, dtype=float)
    return np.column_stack(
        [a * np.cos(OMEGA * ts), 2.0 * a * np.sin(OMEGA * ts)]
    )


def verify_system() -> None:
    """Eigenvalues are +/- 2i and every analytic orbit closes on (a, 0)."""
    vals = np.linalg.eigvals(A)
    vals = vals[np.argsort(-vals.imag)]
    expected = np.array([2.0j, -2.0j])
    if np.max(np.abs(vals - expected)) > 1e-9:
        raise RuntimeError(f"unexpected eigenvalues: {vals}")
    print(
        f"[center] lambda = {vals[0].real:.10g}{vals[0].imag:+.10g}j, "
        f"{vals[1].real:.10g}{vals[1].imag:+.10g}j  (expected +/-2i)"
    )
    for a in SEEDS:
        point = ellipse_points(a, np.array([PERIOD]))[0]
        drift = float(np.hypot(*(point - np.array([a, 0.0]))))
        print(f"[center] a={a:.2f} closure drift={drift:.3e}")
        if drift > 1e-9:
            raise RuntimeError(f"orbit a={a:.2f} fails to close: drift={drift:.3e}")


verify_system()


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def _three(points: np.ndarray) -> np.ndarray:
    points = np.asarray(points, dtype=float).reshape(-1, 2)
    return np.column_stack([points, np.zeros(len(points))])


def _perp(direction: np.ndarray) -> np.ndarray:
    unit = direction / float(np.linalg.norm(direction))
    return np.array([-unit[1], unit[0]])


def make_arrow(tail: np.ndarray, head: np.ndarray, stroke: float,
               head_len: float, head_width: float, color: str) -> VGroup:
    delta = head - tail
    unit = delta / float(np.linalg.norm(delta))
    base = head - head_len * unit
    shaft = Line(
        _three(tail[None, :])[0],
        _three(base[None, :])[0],
        color=color,
        stroke_width=stroke,
        buff=0,
    )
    tip = Polygon(
        _three((base + 0.5 * head_width * _perp(delta))[None, :])[0],
        _three((base - 0.5 * head_width * _perp(delta))[None, :])[0],
        _three(head[None, :])[0],
        stroke_width=0,
        fill_color=color,
        fill_opacity=1.0,
    )
    return VGroup(shaft, tip)


def build_grid(blockers: list[tuple[float, float, float, float]]) -> VGroup:
    """Low-contrast even grid across the frame, cut around text boxes.

    Lines step by GRID_STEP in model units and span the full frame square in
    the other coordinate; every axis-name and tick-label bbox (expanded by
    TEXT_CLEARANCE) removes the covered span. No opaque backplates.
    """
    half_w = config.frame_width / 2.0
    half_h = config.frame_height / 2.0

    def free_spans(fixed: float, lo: float, hi: float,
                   vertical: bool) -> list[tuple[float, float]]:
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
    for k in range(
        int(np.ceil(-half_w / GRID_STEP)),
        int(np.floor(half_w / GRID_STEP)) + 1,
    ):
        if k == 0:
            continue  # x=0 coincides with the vertical axis
        x = k * GRID_STEP
        for y0, y1 in free_spans(x, -half_h, half_h, vertical=True):
            if y1 - y0 > 1e-6:
                segments.add(Line((x, y0, 0.0), (x, y1, 0.0)))
    for k in range(
        int(np.ceil(-half_h / GRID_STEP)),
        int(np.floor(half_h / GRID_STEP)) + 1,
    ):
        if k == 0:
            continue  # y=0 coincides with the horizontal axis
        y = k * GRID_STEP
        for x0, x1 in free_spans(y, -half_w, half_w, vertical=False):
            if x1 - x0 > 1e-6:
                segments.add(Line((x0, y, 0.0), (x1, y, 0.0)))
    segments.set_stroke(color=GRID_COLOR, width=GRID_STROKE_WIDTH)
    segments.set_z_index(Z_GRID)
    return segments


def build_vector_field() -> VGroup:
    group = VGroup()
    coords = np.arange(-WINDOW, WINDOW + 1e-9, GRID_STEP)
    for gx in coords:
        for gy in coords:
            point = np.array([gx, gy], dtype=float)
            direction = A @ point
            norm = float(np.linalg.norm(direction))
            if norm < 1e-12:
                continue
            direction = direction / norm
            tip = point + QUIVER_LEN * direction
            base = tip - QUIVER_HEAD_AXIS * direction
            perp = np.array([-direction[1], direction[0]])
            group.add(
                Line(
                    _three(point[None, :])[0],
                    _three(base[None, :])[0],
                    color=FIELD_COLOR,
                    stroke_width=QUIVER_STROKE,
                    buff=0,
                ),
                Polygon(
                    _three((base + QUIVER_HEAD_HALF * perp)[None, :])[0],
                    _three((base - QUIVER_HEAD_HALF * perp)[None, :])[0],
                    _three(tip[None, :])[0],
                    stroke_width=0,
                    fill_color=FIELD_COLOR,
                    fill_opacity=1.0,
                ),
            )
    group.set_z_index(Z_QUIVER)
    return group


def _tick_label(text: str, point: np.ndarray,
                direction: np.ndarray) -> MathTex:
    label = MathTex(text, font_size=TICK_FONT_SIZE, color=AXIS_COLOR)
    label.next_to(Point(point), direction, buff=TICK_BUFF)
    label.set_z_index(Z_LABEL)
    return label


def _axis_label(tex: str) -> MathTex:
    label = MathTex(tex, font_size=AXIS_LABEL_FONT_SIZE, color=AXIS_COLOR)
    label.set_z_index(Z_LABEL)
    left, bottom = AXIS_LABEL_BOX[tex]
    label.move_to(
        [left + label.width / 2.0, bottom + label.height / 2.0, 0.0]
    )
    return label


def build_axes() -> tuple[VGroup, list[MathTex]]:
    """Native-tipped axes, outward ticks, MathTex ticks and names."""
    axes = Axes(
        x_range=[-AXIS_RANGE, AXIS_RANGE, 1],
        y_range=[-AXIS_RANGE, AXIS_RANGE, 1],
        x_length=AXIS_LENGTH,
        y_length=AXIS_LENGTH,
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

    # NumberLine's tips=True only caps the positive end; cap the negative
    # end with the same native tip so all four axis ends carry arrowheads.
    for axis in (axes.x_axis, axes.y_axis):
        axis.add_tip(
            tip_length=AXIS_TIP_HEIGHT,
            tip_width=AXIS_TIP_WIDTH,
            at_start=True,
        )
        axis.start_tip.set_stroke(axis.stroke_color, axis.stroke_width)
    axes.set_z_index(Z_SPINE)

    group = VGroup(axes)
    texts: list[MathTex] = []
    for value in TICK_VALUES:
        group.add(
            Line(
                [value, 0.0, 0.0],
                [value, -TICK_LEN, 0.0],
                color=AXIS_COLOR,
                stroke_width=TICK_STROKE,
                buff=0,
                z_index=Z_SPINE,
            ),
            Line(
                [0.0, value, 0.0],
                [-TICK_LEN, value, 0.0],
                color=AXIS_COLOR,
                stroke_width=TICK_STROKE,
                buff=0,
                z_index=Z_SPINE,
            ),
        )
        text = f"-{abs(value)}" if value < 0 else str(value)
        x_label = _tick_label(
            text,
            np.array([value, -TICK_LEN, 0.0]),
            np.array([0, -1, 0]),
        )
        y_label = _tick_label(
            text,
            np.array([-TICK_LEN, value, 0.0]),
            np.array([-1, 0, 0]),
        )
        group.add(x_label, y_label)
        texts.extend((x_label, y_label))

    for tex in ("x_1", "x_2"):
        label = _axis_label(tex)
        group.add(label)
        texts.append(label)

    return group, texts


def build_trajectory() -> VMobject:
    mob = VMobject(color=ORBIT_COLOR, stroke_width=TRAJ_STROKE)
    mob.set_fill(opacity=0)
    mob.set_stroke(color=ORBIT_COLOR, width=TRAJ_STROKE, opacity=0.0)
    mob.set_z_index(Z_TRAJ)
    return mob


def build_arrow_geometry(a: float) -> tuple[np.ndarray, np.ndarray, float]:
    """One direction arrow per ellipse, fixed in place on the analytic curve."""
    ts = np.linspace(0.0, PERIOD, ARROW_SAMPLES + 1)
    points = ellipse_points(a, ts)
    radii = np.hypot(points[:, 0], points[:, 1])
    idx = int(np.clip(np.argmin(np.abs(radii - ARROW_R_TARGET)), 1, len(points) - 3))
    acc = 0.0
    j = idx
    while j < len(points) - 1 and acc < ARROW_WALK:
        acc += float(np.hypot(*(points[j + 1] - points[j])))
        j += 1
    return points[idx], points[j], float(ts[j])


def model_time(s: float) -> float:
    if s <= STATIC_END:
        return 0.0
    if s >= MOTION_END:
        return PERIOD
    return (s - STATIC_END) / MOTION_SECONDS * PERIOD


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------
class CenterPortrait(Scene):
    def construct(self) -> None:
        # Trajectory tables: analytic samples, final point forced exactly (a, 0).
        trajectories = []
        for a in SEEDS:
            ts = np.linspace(0.0, PERIOD, N_TRAJ + 1)
            points = ellipse_points(a, ts)
            points[-1] = (a, 0.0)
            trajectories.append({"a": a, "ts": ts, "points": points})
        trajectory_mobs = []
        phase_dots = []
        arrow_specs = []

        arrow_geometry = []
        for a in SEEDS:
            tail, head, t_show = build_arrow_geometry(a)
            arrow_geometry.append({"tail": tail, "head": head, "t_show": t_show})
            print(f"[center] a={a:.2f} on-orbit arrow t_show={t_show:.4f}")

        axes_group, text_mobs = build_axes()
        blockers = [
            (
                mob.get_left()[0] - TEXT_CLEARANCE,
                mob.get_bottom()[1] - TEXT_CLEARANCE,
                mob.get_right()[0] + TEXT_CLEARANCE,
                mob.get_top()[1] + TEXT_CLEARANCE,
            )
            for mob in text_mobs
        ]
        self.add(build_grid(blockers), build_vector_field())

        for orbit, geometry in zip(trajectories, arrow_geometry):
            trajectory = build_trajectory()
            self.add(trajectory)
            trajectory_mobs.append(trajectory)

            arrow = make_arrow(
                geometry["tail"],
                geometry["head"],
                TRAJ_STROKE,
                ARROW_HEAD_LEN,
                ARROW_HEAD_WIDTH,
                ORBIT_COLOR,
            )
            arrow.set_z_index(Z_TRAJ_ARROW)
            arrow.set_opacity(0.0)
            self.add(arrow)
            arrow_specs.append((arrow, geometry["t_show"]))

            dot = Dot(
                _three(orbit["points"][0][None, :])[0],
                radius=PHASE_DOT_R,
                color=ORBIT_COLOR,
                stroke_width=0,
                z_index=Z_DOT,
            )
            self.add(dot)
            phase_dots.append(dot)

        self.add(axes_group)
        origin = Dot(
            [0.0, 0.0, 0.0],
            radius=ORIGIN_DOT_R,
            color=AXIS_COLOR,
            stroke_width=0,
            z_index=Z_ORIGIN,
        )
        self.add(origin)

        clock = ValueTracker(STATIC_END)
        self.add(clock)

        def update_trajectory(mob: VMobject, orbit: dict) -> None:
            t_cur = model_time(clock.get_value())
            count = int(np.searchsorted(orbit["ts"], t_cur, side="right"))
            if count < 2:
                mob.set_stroke(opacity=0)
                return
            if count >= len(orbit["ts"]):
                points = orbit["points"]
            else:
                current = ellipse_points(orbit["a"], np.array([t_cur]))[0]
                points = np.vstack([orbit["points"][:count], current])
            mob.set_stroke(opacity=1)
            mob.set_points_as_corners(_three(points))

        def update_phase_dot(mob: Dot, a: float) -> None:
            t_cur = model_time(clock.get_value())
            mob.move_to(
                _three(
                    np.array(
                        [[a * np.cos(OMEGA * t_cur), 2.0 * a * np.sin(OMEGA * t_cur)]]
                    )
                )[0]
            )
            # Do not touch opacity once the hold FadeOut owns it.
            if clock.get_value() < MOTION_END:
                mob.set_opacity(1.0)

        def update_arrow(mob, t_show: float) -> None:
            shown = model_time(clock.get_value()) >= t_show - 1e-9
            mob.set_opacity(1.0 if shown else 0.0)

        for orbit, trajectory in zip(trajectories, trajectory_mobs):
            trajectory.add_updater(
                lambda mob, orbit=orbit: update_trajectory(mob, orbit)
            )
        for a, dot in zip(SEEDS, phase_dots):
            dot.add_updater(lambda mob, a=a: update_phase_dot(mob, a))
        for arrow, t_show in arrow_specs:
            arrow.add_updater(lambda mob, t_show=t_show: update_arrow(mob, t_show))

        # Apply the t = 0 slice before the first rendered frame.
        for orbit, trajectory in zip(trajectories, trajectory_mobs):
            update_trajectory(trajectory, orbit)
        for a, dot in zip(SEEDS, phase_dots):
            update_phase_dot(dot, a)
        for arrow, t_show in arrow_specs:
            update_arrow(arrow, t_show)

        self.wait(STATIC_END)
        self.play(
            clock.animate.set_value(MOTION_END),
            run_time=MOTION_SECONDS,
            rate_func=linear,
        )
        self.play(
            FadeOut(VGroup(*phase_dots), run_time=FADE_END - MOTION_END, rate_func=linear)
        )
        self.wait(TOTAL - FADE_END)
