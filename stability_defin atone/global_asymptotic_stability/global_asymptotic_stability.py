"""Graphical damped Duffing trajectories approaching the origin asymptotically."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    Axes, Arrow, Circle, Dot, ORIGIN, WHITE, Scene, UpdateFromAlphaFunc,
    VGroup, VMobject, ValueTracker, config, linear,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))
import stability_flow_field as flow
from duffing_global import energy_contour, integrate, rhs

config.pixel_width, config.pixel_height, config.frame_rate = 1440, 1080, 30
VIEW_X = (-13.0, 13.0)
VIEW_Y = (-10.0, 10.0)
AXES_LENGTH = (11.7, 9.0)
CLIP_HALF = (AXES_LENGTH[0] / 2, AXES_LENGTH[1] / 2)
C_AXIS = "#333333"
C_ORBIT = "#C026A7"
C_ORBIT_2 = "#D58A38"
C_FLOW = "#8C99A6"
C_ENERGY = "#AFC9C3"
W_AXIS = 3.5
W_ORBIT = 4.4
R_ORIGIN = 0.055
R_DOT = 0.100
R_START = 0.105
FIELD_CELL = (2.60, 1.55)
FIELD_JITTER = 0.26
FIELD_PERIOD = 1.5
FIELD_BAND_WIDTHS = (0.05, 22.5)
MODEL_DURATION = 20.0
VIDEO_DURATION = 60.0
SAMPLES = 1201
INITIALS = ((0.0, 8.0), (0.0, -9.0), (2.0, 8.0), (-2.0, 8.0), (2.0, -8.0), (-2.0, -8.0))
COLORS = (C_ORBIT, C_ORBIT_2)
CONTOUR_LEVELS = (10.0, 20.0, 30.0)


def build_axes() -> Axes:
    return Axes(
        x_range=[*VIEW_X, 1.0], y_range=[*VIEW_Y, 1.0],
        x_length=AXES_LENGTH[0], y_length=AXES_LENGTH[1],
        axis_config={"color": C_AXIS, "stroke_width": W_AXIS,
                     "include_ticks": False, "include_numbers": False},
        tips=False,
    ).move_to(ORIGIN)


def solution_points(axes, states):
    return np.asarray([axes.c2p(float(q), float(p)) for q, p in states], dtype=float)


def make_field(axes, trajectories, references):
    field_rhs = flow.frame_rhs(axes, lambda z: rhs(0.0, z, 1.0))
    blocked = [(solution_points(axes, states), 0.12) for states in trajectories]
    blocked.extend((reference, 0.07) for reference in references)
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


class GlobalAsymptoticStability(Scene):
    def construct(self):
        self.camera.background_color = WHITE
        axes = build_axes()
        integrated = [integrate(initial, 1.0, MODEL_DURATION, samples=SAMPLES)[1]
                      for initial in INITIALS]
        contour_states = [energy_contour(level, samples=SAMPLES) for level in CONTOUR_LEVELS]
        contour_points = [solution_points(axes, states) for states in contour_states]
        field = make_field(axes, integrated, contour_points)
        field.set_z_index(-2)

        references = []
        for points in contour_points:
            contour = VMobject(stroke_color=C_ENERGY, stroke_opacity=0.68, stroke_width=1.2)
            contour.set_points_as_corners(points)
            contour.set_z_index(-1)
            references.append(contour)

        arrows = VGroup(
            Arrow(axes.x_axis.get_start(), axes.x_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.18, max_tip_length_to_length_ratio=0.025),
            Arrow(axes.y_axis.get_start(), axes.y_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.18, max_tip_length_to_length_ratio=0.025),
        ).set_z_index(2)
        axes.set_z_index(1)
        origin = Dot(axes.c2p(0, 0), radius=R_ORIGIN, color=C_AXIS).set_z_index(3)
        self.add(field, *references, axes, arrows, origin)
        model_time = ValueTracker(0.0)
        field.add_updater(flow.field_updater(model_time))

        color_list = [COLORS[i % len(COLORS)] for i in range(len(INITIALS))]
        orbits = []
        for initial, color, states in zip(INITIALS, color_list, integrated):
            start = axes.c2p(*initial)
            start_ring = Circle(radius=R_START, stroke_color=color, stroke_width=2.4,
                                fill_opacity=0).move_to(start).set_z_index(4)
            trail = VMobject(stroke_color=color, stroke_width=W_ORBIT).set_z_index(5)
            trail.set_points_as_corners([start, start])
            dot = Dot(start, color=color, radius=R_DOT).set_z_index(6)
            motion = VGroup(trail, dot)
            self.add(start_ring, motion)
            orbits.append((motion, states))
        self.play(
            *[
                UpdateFromAlphaFunc(
                    motion, lambda mob, alpha, s=sts: update_solution_time(mob, alpha, s, axes),
                    rate_func=linear,
                )
                for motion, sts in orbits
            ],
            model_time.animate.set_value(MODEL_DURATION),
            run_time=VIDEO_DURATION, rate_func=linear,
        )
        self.wait(2.0)


if __name__ == "__main__":
    pass
