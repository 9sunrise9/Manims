"""Graphical conservative Duffing orbit: globally stable, not attractive."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    Axes, Arrow, Circle, Dot, MathTex, ORIGIN, Scene, WHITE,
    UpdateFromAlphaFunc, VGroup, VMobject, ValueTracker, linear,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))
import stability_flow_field as flow
from duffing_global import integrate, rhs

VIEW_X = (-20.8, 20.8)
VIEW_Y = (-16.0, 16.0)
AXES_LENGTH = (11.7, 9.0)
DELTA = 10.0
EPSILON = 130.0
ENERGY_BOUND = 7550.0
CLIP_HALF = (AXES_LENGTH[0] / 2, AXES_LENGTH[1] / 2)
C_AXIS = "#333333"
C_ORBIT = "#C026A7"
C_ORBIT_2 = "#D58A38"
C_FLOW = "#8C99A6"
C_TEXT = "#2B2B2B"
W_AXIS = 3.5
W_ORBIT = 4.4
R_ORIGIN = 0.055
R_DOT = 0.100
R_START = 0.105
FIELD_CELL = (2.60, 1.55)
FIELD_JITTER = 0.26
FIELD_PERIOD = 1.5
FIELD_BAND_WIDTHS = (0.05, 22.5)
MODEL_DURATION = 2.2
VIDEO_DURATION = 13.0
SAMPLES = 1201
INITIALS = ((3.0, 9.0), (0.0, -6.0))
COLORS = (C_ORBIT, C_ORBIT_2)


def build_axes(view_x=VIEW_X, view_y=VIEW_Y) -> Axes:
    return Axes(
        x_range=[*view_x, 1.0], y_range=[*view_y, 1.0],
        x_length=AXES_LENGTH[0], y_length=AXES_LENGTH[1],
        axis_config={"color": C_AXIS, "stroke_width": W_AXIS,
                     "include_ticks": False, "include_numbers": False},
        tips=False,
    ).move_to(ORIGIN)

def solution_points(axes, states):
    return np.asarray([axes.c2p(float(q), float(p)) for q, p in states], dtype=float)


def make_field(axes, gamma, trajectories):
    field_rhs = flow.frame_rhs(axes, lambda z: rhs(0.0, z, gamma))
    blocked = [(solution_points(axes, states), 0.12) for states in trajectories]
    may_draw = flow.drawable(CLIP_HALF, discs=[(0.0, 0.0, 0.20)], polylines=blocked)
    return flow.field_group(
        field_rhs, CLIP_HALF, FIELD_CELL, may_draw,
        period=FIELD_PERIOD, jitter=FIELD_JITTER, mirror=True, color=C_FLOW,
        band_widths=FIELD_BAND_WIDTHS,
    )


def update_solution_time(mobject, alpha, states, axes):
    """Reveal the trail and move its point using uniform ODE-time samples."""
    position = alpha * (len(states) - 1)
    left = min(int(position), len(states) - 2)
    fraction = position - left
    state = states[left] + fraction * (states[left + 1] - states[left])
    points = [axes.c2p(float(q), float(p)) for q, p in states[:left + 1]]
    points.append(axes.c2p(float(state[0]), float(state[1])))
    if len(points) == 1:
        points.append(points[0])
    mobject[0].set_points_as_corners(points)
    mobject[1].move_to(points[-1])


class GlobalStability(Scene):
    def construct(self):
        self.camera.background_color = WHITE
        detail = build_axes()
        _, trajectories = zip(*(integrate(initial, 0.0, MODEL_DURATION, samples=SAMPLES)
                                for initial in INITIALS))

        start_pairs = []
        for initial, color in zip(INITIALS, COLORS):
            detail_point = detail.c2p(*initial)
            target_pair = VGroup(
                Circle(radius=R_START, stroke_color=color, stroke_width=2.4,
                       fill_opacity=0).move_to(detail_point),
                Dot(detail_point, color=color, radius=R_DOT),
            )
            start_pairs.append(target_pair)

        field = make_field(detail, 0.0, trajectories)
        field.set_z_index(-2)
        arrows = VGroup(
            Arrow(detail.x_axis.get_start(), detail.x_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.18, max_tip_length_to_length_ratio=0.025),
            Arrow(detail.y_axis.get_start(), detail.y_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.18, max_tip_length_to_length_ratio=0.025),
        ).set_z_index(2)
        detail.set_z_index(1)
        origin = Dot(detail.c2p(0, 0), radius=R_ORIGIN, color=C_AXIS).set_z_index(3)
        stability_def = (
            MathTex(
                r"\forall\varepsilon>0,\ \exists\delta(\varepsilon)>0:\ \lVert z_0\rVert < \delta \Rightarrow \lVert z(t)\rVert < \varepsilon,\ \forall t \ge 0",
                color=C_TEXT,
                font_size=26,
            )
            .scale(0.68)
            .move_to(np.array([-3.8, 3.1, 0]))
            .set_z_index(10)
        )
        self.add(field, detail, arrows, origin, stability_def)
        model_time = ValueTracker(0.0)
        field.add_updater(flow.field_updater(model_time))

        orbits = []
        for color, states, pair in zip(COLORS, trajectories, start_pairs):
            start_ring, dot = pair
            start = detail.c2p(*states[0])
            trail = VMobject(stroke_color=color, stroke_width=W_ORBIT).set_z_index(5)
            trail.set_points_as_corners([start, start])
            dot.set_z_index(6)
            motion = VGroup(trail, dot)
            start_ring.set_z_index(4)
            self.add(start_ring, motion)
            orbits.append((motion, states))
        for motion, states in orbits:
            clock_end = model_time.get_value() + MODEL_DURATION
            self.play(
                UpdateFromAlphaFunc(
                    motion, lambda mob, alpha, s=states: update_solution_time(mob, alpha, s, detail),
                    rate_func=linear,
                ),
                model_time.animate.set_value(clock_end),
                run_time=VIDEO_DURATION, rate_func=linear,
            )
        self.wait(2.0)



if __name__ == "__main__":
    pass
