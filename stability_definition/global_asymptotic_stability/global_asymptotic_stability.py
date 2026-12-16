#!/usr/bin/env python3
"""M12 global asymptotic stability using a scalar elapsed-time chart."""

from __future__ import annotations

from dataclasses import dataclass
import math
import sys
from pathlib import Path

import numpy as np
from manim import (
    WHITE,
    Axes,
    Dot,
    Line,
    Scene,
    ValueTracker,
    VGroup,
    VMobject,
    config,
    linear,
)

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

FRAME_WIDTH, FRAME_HEIGHT = film_utils.FRAME_STANDARD
config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P1440_1080_30
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT
config.background_color = WHITE

TAU_END = 12.0
TAU_VIEW_MAX = 12.6
X_VIEW_MAX = 4.5
GRID_STEP = 0.2
GRID_COLOR = film_utils.STABILITY_GRID
GRID_STROKE = 0.9
AXIS_COLOR = film_utils.AXIS_INK
STATIC_DURATION = 1.0
MOTION_DURATION = 12.0
HOLD_DURATION = 2.0
TOTAL_DURATION = 15.0
SAMPLE_TAUS = tuple(np.linspace(0.0, TAU_END, 241))


@dataclass(frozen=True)
class FlowCase:
    x0: float
    t0: float
    color: str
    stroke_width: float
    stroke_opacity: float
    marker_radius: float


CASES = (
    FlowCase(1.0, 0.0, film_utils.AXIS_INK, 4.2, 0.95, 0.150),
    FlowCase(1.0, 9.0, film_utils.MAGENTA, 3.3, 0.88, 0.105),
    FlowCase(1.0, 99.0, "#D58A38", 2.4, 0.82, 0.065),
    FlowCase(2.0, 0.0, film_utils.SLATE, 3.2, 0.90, 0.090),
    FlowCase(4.0, 0.0, "#AFC9C3", 2.8, 0.95, 0.090),
)


def rhs(x: float, absolute_time: float) -> float:
    return -float(x) / (1.0 + float(absolute_time))


def x_of_tau(x0: float, t0: float, tau: float) -> float:
    return float(x0) * (1.0 + float(t0)) / (1.0 + float(t0) + float(tau))


def causal_history(case: FlowCase, tau: float) -> tuple[np.ndarray, np.ndarray]:
    now = min(max(float(tau), 0.0), TAU_END)
    times = tuple(sample for sample in SAMPLE_TAUS if sample < now - 1e-12) + (now,)
    if now == 0.0:
        times = (0.0, 0.0)
    values = np.array([x_of_tau(case.x0, case.t0, sample) for sample in times])
    return np.array(times), values


def build_axes() -> Axes:
    axes = Axes(
        x_range=(0.0, TAU_VIEW_MAX, 2.0),
        y_range=(0.0, X_VIEW_MAX, 1.0),
        x_length=13.6,
        y_length=9.6,
        tips=False,
        axis_config={
            "color": AXIS_COLOR,
            "stroke_width": 2.6,
            "include_ticks": False,
            "include_numbers": False,
        },
    )
    for axis in axes.axes:
        axis.add_tip(tip_length=0.28, tip_width=0.24)
        axis.set_z_index(0)
    return axes.set_z_index(0)


def build_grid(axes: Axes) -> VGroup:
    half_width, half_height = FRAME_WIDTH / 2.0, FRAME_HEIGHT / 2.0
    origin = axes.c2p(0.0, 0.0)
    tau_unit = axes.c2p(1.0, 0.0)[0] - origin[0]
    x_unit = axes.c2p(0.0, 1.0)[1] - origin[1]
    tau_low = (-half_width - origin[0]) / tau_unit
    tau_high = (half_width - origin[0]) / tau_unit
    x_low = (-half_height - origin[1]) / x_unit
    x_high = (half_height - origin[1]) / x_unit

    lines = []
    for index in range(
        math.ceil(tau_low / GRID_STEP - 1e-9),
        math.floor(tau_high / GRID_STEP + 1e-9) + 1,
    ):
        scene_x = origin[0] + index * GRID_STEP * tau_unit
        lines.append(Line([scene_x, -half_height, 0.0], [scene_x, half_height, 0.0]))
    for index in range(
        math.ceil(x_low / GRID_STEP - 1e-9),
        math.floor(x_high / GRID_STEP + 1e-9) + 1,
    ):
        scene_y = origin[1] + index * GRID_STEP * x_unit
        lines.append(Line([-half_width, scene_y, 0.0], [half_width, scene_y, 0.0]))
    for line in lines:
        line.set_color(GRID_COLOR).set_stroke(width=GRID_STROKE).set_z_index(-10)
    return VGroup(*lines).set_z_index(-10)


def build_trajectory_layer(axes: Axes, tau: ValueTracker) -> VGroup:
    histories = VGroup()
    current_dots = VGroup()
    for case in CASES:
        start = axes.c2p(0.0, case.x0)
        history = VMobject(
            stroke_color=case.color,
            stroke_width=case.stroke_width,
            stroke_opacity=case.stroke_opacity,
        ).set_z_index(2)
        history.set_points_as_corners([start, start])
        histories.add(history)
        current_dots.add(Dot(start, radius=case.marker_radius, color=case.color).set_z_index(3))

    layer = VGroup(histories, current_dots)
    layer.histories = histories
    layer.current_dots = current_dots

    def update(_layer) -> None:
        now = tau.get_value()
        for case, history, dot in zip(CASES, histories, current_dots):
            times, values = causal_history(case, now)
            points = [axes.c2p(float(sample), float(value)) for sample, value in zip(times, values)]
            history.set_points_as_corners(points)
            dot.move_to(points[-1])

    layer.add_updater(update)
    update(layer)
    return layer


class GlobalAsymptoticStability(Scene):
    def construct(self) -> None:
        self.camera.background_color = WHITE
        tau = ValueTracker(0.0)
        self.axes = build_axes()
        grid = build_grid(self.axes)
        trajectories = build_trajectory_layer(self.axes, tau)
        self.add(tau, grid, self.axes, trajectories)
        self.wait(STATIC_DURATION)
        self.play(tau.animate.set_value(TAU_END), run_time=MOTION_DURATION, rate_func=linear)
        self.wait(HOLD_DURATION)
