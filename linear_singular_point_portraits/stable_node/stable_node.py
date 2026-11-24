"""Stable node phase portrait:  x' = A x on [-3, 3]^2, animated from source to sink.

r2 course-style version: 15 s clock, M02 palette, MathTex axis labels, full-frame
grid, native axis tips, and 1 model unit = 1 scene unit on a 7.8-unit square.
The system, the 24 unit-circle initials, the analytic flow, and the window-entry
/ near-origin events are unchanged from the approved scientific still.

Video clock (15.0 s):
    static 0.0-0.5 s : the t = t_min slice
    motion 0.5-14.0 s: linear model-time ramp t_min -> t_max
    hold  14.0-15.0 s: phase dots FadeOut 14.0-14.4 s (rate_func=linear), then still

Render (CLI supplies pixel size and fps):
    /workspace/.venvs/manim/bin/manim -r 1440,1440 --fps 30 --disable_caching \
        stable_node.py StableNode -o stable_node.mp4 --media_dir /tmp/sn_media
"""
from __future__ import annotations

import numpy as np
from manim import (
    Axes,
    CapStyleType,
    Dot,
    DOWN,
    FadeOut,
    LEFT,
    Line,
    MathTex,
    Point,
    Polygon,
    RIGHT,
    Scene,
    TexTemplateLibrary,
    UP,
    VGroup,
    VMobject,
    ValueTracker,
    config,
    linear,
)
from scipy.optimize import brentq

# --------------------------------------------------------------------------- spec
FRAME_WIDTH = 7.8  # [-3.9, 3.9]^2; data window [-3,3]^2 at 1 model = 1 scene unit
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_WIDTH
config.background_color = "#FFFFFF"

# --------------------------------------------------------------------------- model
A = np.array([[-4.0, -1.0], [-2.0, -5.0]])  # eigenvalues -3, -6
WINDOW = 3.0
N_TRAJ = 24
GRID_STEP = 0.5
ARROW_R_TARGET = 1.85
ARROW_WALK = 0.28
ARROW_MIN_WALK = 0.08
ARROW_WINDOW_MARGIN = 0.05
ORIGIN_STOP = 2e-3

# --------------------------------------------------------------------------- palette
AXIS_COLOR = "#333333"
ORBIT_COLOR = "#C026A7"
FIELD_COLOR = "#AAB7BD"
GRID_COLOR = "#D9E0E2"
GRID_STROKE_WIDTH = 1.1
TEXT_CLEARANCE = 0.10

# --------------------------------------------------------------------------- geometry
FIELD_ARROW_LEN = 0.22
FIELD_HEAD_LEN = 0.081
FIELD_HEAD_HALF_W = 0.069
FIELD_STROKE = 1.8
TRAJ_STROKE = 3.6
PHASE_DOT_R = 0.055
ORIGIN_DOT_R = 0.045

AXIS_RANGE = 3.20
AXIS_LENGTH = 6.40
AXIS_STROKE = 3.6
AXIS_TIP_WIDTH = 0.26
AXIS_TIP_HEIGHT = 0.21
AXIS_LABEL_FONT_SIZE = 52

TICK_VALUES = (-3, -2, -1, 1, 2, 3)
TICK_STROKE = 2.2
TICK_LEN = 0.07
TICK_BUFF = 0.08
TICK_FONT_SIZE = 36

# --------------------------------------------------------------------------- clock
STATIC_S = 0.5
MOTION_S = 13.5
FADE_S = 0.4
HOLD_S = 0.6

# z order: grid -1 < field 0 < trajectory 2 < trajectory arrow 3
#          < axes/ticks/labels 4 < phase dots 6 < origin 7
Z_GRID = -1
Z_QUIVER = 0
Z_TRAJ = 2
Z_TRAJ_ARROW = 3
Z_AXES = 4
Z_DOT = 6
Z_ORIGIN = 7


# --------------------------------------------------------------------------- analytic flow
def initial_conditions() -> np.ndarray:
    theta = 2.0 * np.pi * (np.arange(N_TRAJ) + 0.5) / N_TRAJ
    return np.column_stack([np.cos(theta), np.sin(theta)])


# eigenbasis: v(-3) = (1,-1), v(-6) = (1,2); x(t) = a e^{-3t}(1,-1)+b e^{-6t}(1,2)
_EIG = np.array([[1.0, 1.0], [-1.0, 2.0]])


def orbit_coefficients() -> tuple[np.ndarray, np.ndarray]:
    x0 = initial_conditions().T
    coeff = np.linalg.solve(_EIG, x0)
    return coeff[0], coeff[1]


def state_at(t: float, a: float, b: float) -> np.ndarray:
    e3 = np.exp(-3.0 * t)
    e6 = np.exp(-6.0 * t)
    return np.array([a * e3 + b * e6, -a * e3 + 2.0 * b * e6])


def orbit_events(a: float, b: float) -> tuple[float, float]:
    def outside(tt: float) -> float:
        z = state_at(tt, a, b)
        return max(abs(z[0]), abs(z[1])) - WINDOW

    def near_origin(tt: float) -> float:
        return float(np.hypot(*state_at(tt, a, b))) - ORIGIN_STOP

    t_entry = brentq(outside, -12.0, 0.0, xtol=1e-13, rtol=1e-14)
    t_stop = brentq(near_origin, 0.0, 60.0, xtol=1e-13, rtol=1e-14)
    return t_entry, t_stop


def direction_arrow(
    times: np.ndarray, states: np.ndarray
) -> tuple[np.ndarray, np.ndarray, float] | None:
    """One arrow per orbit: r_target, a fixed walk along +t, inside the window."""
    radius = np.hypot(states[:, 0], states[:, 1])
    idx = int(np.argmin(np.abs(radius - ARROW_R_TARGET)))
    idx = int(np.clip(idx, 1, len(times) - 3))
    acc = 0.0
    j = idx
    while j < len(times) - 1 and acc < ARROW_WALK:
        acc += float(np.hypot(*(states[j + 1] - states[j])))
        j += 1
    if acc < ARROW_MIN_WALK:
        return None
    p0, p1 = states[idx], states[j]
    if max(abs(p0[0]), abs(p0[1]), abs(p1[0]), abs(p1[1])) > WINDOW - ARROW_WINDOW_MARGIN:
        return None
    return np.append(p0, 0.0), np.append(p1, 0.0), float(times[j])


# --------------------------------------------------------------------------- scene
class StableNode(Scene):
    def construct(self) -> None:
        a, b = orbit_coefficients()
        events = [orbit_events(a[i], b[i]) for i in range(N_TRAJ)]
        t_min = min(e[0] for e in events)
        t_max = max(e[1] for e in events)
        print(f"[clock] t_min={t_min:.6f} t_max={t_max:.6f} span={t_max - t_min:.6f}")

        axes, decorations, text_labels = self._build_axes()
        self.add(self._build_grid(axes, text_labels))
        self._add_field()
        self.add(axes, decorations)

        tracker = ValueTracker(t_min)

        dots: list[Dot] = []
        groups: list[VGroup] = []
        sync_fns = []

        for i in range(N_TRAJ):
            t_entry, t_stop = events[i]
            times = np.linspace(t_entry, t_stop, 900)
            states = np.array([state_at(t, a[i], b[i]) for t in times])

            full = VMobject(stroke_color=ORBIT_COLOR, stroke_width=TRAJ_STROKE, fill_opacity=0.0)
            full.set_points_as_corners(np.column_stack([states, np.zeros(len(states))]))
            full.cap_style = CapStyleType.BUTT

            path = VMobject(stroke_color=ORBIT_COLOR, stroke_width=TRAJ_STROKE, fill_opacity=0.0)
            path.set_points_as_corners(
                np.column_stack([states[:2], np.zeros(2)])
            )
            path.cap_style = CapStyleType.BUTT
            path.set_stroke(opacity=0.0)
            path.z_index = Z_TRAJ

            dot = Dot(radius=PHASE_DOT_R, color=ORBIT_COLOR, fill_opacity=1.0, stroke_width=0.0)
            dot.move_to(np.append(states[0], 0.0))
            dot.set_opacity(0.0)
            dot.z_index = Z_DOT

            # dense sample only for the arrow rule
            dense_t = np.linspace(t_entry, t_stop, 5000)
            dense_s = np.array([state_at(t, a[i], b[i]) for t in dense_t])
            arrow_data = direction_arrow(dense_t, dense_s)
            if arrow_data is None:
                arrow = VGroup()
                arrow_time = np.inf
            else:
                p0, p1, arrow_time = arrow_data
                arrow = self._direction_arrow(p0, p1)
                arrow.set_opacity(0.0)
            arrow.z_index = Z_TRAJ_ARROW

            group = VGroup(path, arrow, dot)
            groups.append(group)
            dots.append(dot)

            def sync(
                _m,
                _dt=0.0,
                path=path,
                full=full,
                dot=dot,
                arrow=arrow,
                times=times,
                states=states,
                t_entry=t_entry,
                t_stop=t_stop,
                arrow_time=arrow_time,
                tracker=tracker,
            ):
                t = tracker.get_value()
                # brentq can split the two symmetric entry times by ~1e-15;
                # a tolerance keeps both dots visible on the opening slice.
                if t < t_entry - 1e-9:
                    path.set_stroke(opacity=0.0)
                    dot.set_opacity(0.0)
                else:
                    alpha = min((t - t_entry) / (t_stop - t_entry), 1.0)
                    path.pointwise_become_partial(full, 0.0, max(alpha, 1e-4))
                    path.set_stroke(opacity=1.0)
                    te = min(t, t_stop)
                    dot.move_to(
                        [
                            float(np.interp(te, times, states[:, 0])),
                            float(np.interp(te, times, states[:, 1])),
                            0.0,
                        ]
                    )
                    dot.set_opacity(1.0)
                if arrow_time <= t:
                    arrow.set_opacity(1.0)

            group.add_updater(sync)
            sync_fns.append(sync)
            self.add(group)

        self._sync(sync_fns, tracker)
        self.wait(STATIC_S)

        self.play(
            tracker.animate.set_value(t_max),
            run_time=MOTION_S,
            rate_func=linear,
        )

        for group in groups:
            group.clear_updaters()
        self.play(
            *[FadeOut(dot, rate_func=linear) for dot in dots],
            run_time=FADE_S,
        )
        self.wait(HOLD_S)

    @staticmethod
    def _sync(sync_fns, tracker) -> None:
        for fn in sync_fns:
            fn(None)

    # ----------------------------------------------------------------- field
    def _add_field(self) -> None:
        values = np.arange(-WINDOW, WINDOW + 1e-12, GRID_STEP)
        group = VGroup()
        for x in values:
            for y in values:
                if abs(x) < 1e-12 and abs(y) < 1e-12:
                    continue
                z = np.array([x, y])
                dz = A @ z
                norm = float(np.hypot(*dz))
                unit = dz / norm
                tip = z + FIELD_ARROW_LEN * unit
                base = tip - FIELD_HEAD_LEN * unit
                normal = np.array([-unit[1], unit[0]])
                shaft = Line(
                    np.append(z, 0.0),
                    np.append(base, 0.0),
                    stroke_color=FIELD_COLOR,
                    stroke_width=FIELD_STROKE,
                )
                shaft.cap_style = CapStyleType.BUTT
                head = Polygon(
                    np.append(tip, 0.0),
                    np.append(base + 0.5 * FIELD_HEAD_HALF_W * normal, 0.0),
                    np.append(base - 0.5 * FIELD_HEAD_HALF_W * normal, 0.0),
                    color=FIELD_COLOR,
                    fill_opacity=1.0,
                    stroke_width=0.0,
                )
                group.add(shaft, head)
        group.z_index = Z_QUIVER
        self.add(group)

    # ----------------------------------------------------------------- axes
    def _build_axes(self) -> tuple[Axes, VGroup, list[MathTex]]:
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
        scale_x = float(np.linalg.norm(axes.c2p(1, 0) - axes.c2p(0, 0)))
        scale_y = float(np.linalg.norm(axes.c2p(0, 1) - axes.c2p(0, 0)))
        assert abs(scale_x - 1.0) < 1e-9, scale_x
        assert abs(scale_y - 1.0) < 1e-9, scale_y
        axes.set_z_index(Z_AXES)

        tick_marks = VGroup()
        for value in TICK_VALUES:
            xt = Line(
                axes.c2p(value, 0.0),
                axes.c2p(value, 0.0) + np.array([0.0, -TICK_LEN, 0.0]),
                stroke_color=AXIS_COLOR,
                stroke_width=TICK_STROKE,
            )
            yt = Line(
                axes.c2p(0.0, value),
                axes.c2p(0.0, value) + np.array([-TICK_LEN, 0.0, 0.0]),
                stroke_color=AXIS_COLOR,
                stroke_width=TICK_STROKE,
            )
            xt.cap_style = yt.cap_style = CapStyleType.BUTT
            tick_marks.add(xt, yt)
        tick_marks.set_z_index(Z_AXES)

        labels: list[MathTex] = []
        x1 = MathTex(
            r"x_1",
            font_size=AXIS_LABEL_FONT_SIZE,
            color=AXIS_COLOR,
            tex_template=TexTemplateLibrary.simple,
        )
        x1.next_to(axes.x_axis.get_end(), RIGHT, buff=0.12)
        x2 = MathTex(
            r"x_2",
            font_size=AXIS_LABEL_FONT_SIZE,
            color=AXIS_COLOR,
            tex_template=TexTemplateLibrary.simple,
        )
        x2.next_to(axes.y_axis.get_end(), UP, buff=0.12)
        labels.extend((x1, x2))

        for value in TICK_VALUES:
            text = str(value)
            x_label = MathTex(
                text,
                font_size=TICK_FONT_SIZE,
                color=AXIS_COLOR,
                tex_template=TexTemplateLibrary.simple,
            )
            x_label.next_to(Point(axes.c2p(value, 0.0)), DOWN, buff=TICK_BUFF)
            y_label = MathTex(
                text,
                font_size=TICK_FONT_SIZE,
                color=AXIS_COLOR,
                tex_template=TexTemplateLibrary.simple,
            )
            y_label.next_to(Point(axes.c2p(0.0, value)), LEFT, buff=TICK_BUFF)
            labels.extend((x_label, y_label))

        text_group = VGroup(*labels)
        text_group.set_z_index(Z_AXES)

        decorations = VGroup(tick_marks, text_group)
        decorations.set_z_index(Z_AXES)

        origin = Dot(
            [0.0, 0.0, 0.0],
            radius=ORIGIN_DOT_R,
            color=AXIS_COLOR,
            fill_opacity=1.0,
            stroke_width=0.0,
        )
        origin.z_index = Z_ORIGIN
        decorations.add(origin)

        return axes, decorations, labels

    # ----------------------------------------------------------------- grid
    def _build_grid(self, axes: Axes, labels: list[MathTex]) -> VGroup:
        """Low-contrast full-frame grid, cut around every label bbox."""
        half_w = config.frame_width / 2.0
        half_h = config.frame_height / 2.0
        blockers = [
            (
                mob.get_left()[0] - TEXT_CLEARANCE,
                mob.get_bottom()[1] - TEXT_CLEARANCE,
                mob.get_right()[0] + TEXT_CLEARANCE,
                mob.get_top()[1] + TEXT_CLEARANCE,
            )
            for mob in labels
        ]
        u_left, v_bottom = axes.p2c(np.array([-half_w, -half_h, 0.0]))[:2]
        u_right, v_top = axes.p2c(np.array([half_w, half_h, 0.0]))[:2]

        def free_spans(fixed: float, lo: float, hi: float, vertical: bool):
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
            int(np.ceil(u_left / GRID_STEP)),
            int(np.floor(u_right / GRID_STEP)) + 1,
        ):
            if k == 0:
                continue  # x=0 coincides with the vertical axis
            x = float(axes.c2p(k * GRID_STEP, 0.0)[0])
            for y0, y1 in free_spans(x, -half_h, half_h, vertical=True):
                if y1 - y0 > 1e-6:
                    segments.add(Line((x, y0, 0.0), (x, y1, 0.0)))
        for k in range(
            int(np.ceil(v_bottom / GRID_STEP)),
            int(np.floor(v_top / GRID_STEP)) + 1,
        ):
            if k == 0:
                continue  # y=0 coincides with the horizontal axis
            y = float(axes.c2p(0.0, k * GRID_STEP)[1])
            for x0, x1 in free_spans(y, -half_w, half_w, vertical=False):
                if x1 - x0 > 1e-6:
                    segments.add(Line((x0, y, 0.0), (x1, y, 0.0)))
        segments.set_stroke(color=GRID_COLOR, width=GRID_STROKE_WIDTH)
        segments.set_z_index(Z_GRID)
        return segments

    @staticmethod
    def _direction_arrow(p0: np.ndarray, p1: np.ndarray) -> VGroup:
        delta = p1 - p0
        length = float(np.hypot(delta[0], delta[1]))
        unit = delta / length
        normal = np.array([-unit[1], unit[0], 0.0])
        head_len = 0.105
        half_w = 0.038
        base = p1 - head_len * unit
        shaft = Line(
            p0,
            base,
            stroke_color=ORBIT_COLOR,
            stroke_width=TRAJ_STROKE,
        )
        shaft.cap_style = CapStyleType.BUTT
        tip = Polygon(
            p1,
            base + half_w * normal,
            base - half_w * normal,
            color=ORBIT_COLOR,
            fill_opacity=1.0,
            stroke_width=0.0,
        )
        return VGroup(shaft, tip)
