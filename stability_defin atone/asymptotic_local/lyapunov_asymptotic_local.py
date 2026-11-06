#!/usr/bin/env python3
"""M10 local asymptotic stability using the direct E model."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np
from manim import (
    WHITE,
    Axes,
    Circle,
    DashedVMobject,
    Dot,
    Line,
    MathTex,
    Rectangle,
    Scene,
    ValueTracker,
    VGroup,
    VMobject,
    config,
    linear,
)

FRAME_WIDTH, FRAME_HEIGHT = 14.4, 10.8
config.pixel_width = 1440
config.pixel_height = 1080
config.frame_rate = 30
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT
config.background_color = WHITE

EPSILON = 1.3
DELTA = 0.6
NEIGHBORHOOD_RADIUS = 0.8
TAU_END = 24.0
SCALE = 3.0
GRID_STEP = 0.2
GRID_COLOR = "#E4E9EC"
GRID_STROKE = 0.9
GRID_CLEARANCE = 0.10
AXIS_COLOR = "#333333"
EPSILON_COLOR = "#4C86B8"
DELTA_COLOR = "#4E8C83"
PURPLE = "#C026A7"
ORANGE = "#D58A38"

OPENING_DURATION = 6.0
MOTION_DURATION = 12.0
A_HOLD_DURATION = 1.0
TRANSITION_DURATION = 0.3
B_SETUP_DURATION = 2.0
B_HOLD_DURATION = 2.0
TOTAL_DURATION = 35.3

FRAME_HALF_WIDTH = FRAME_WIDTH / 2.0
FRAME_HALF_HEIGHT = FRAME_HEIGHT / 2.0
AXIS_MARGIN = 0.2
X_HALF_RANGE = (FRAME_HALF_WIDTH - AXIS_MARGIN) / SCALE
Y_HALF_RANGE = (FRAME_HALF_HEIGHT - AXIS_MARGIN) / SCALE
HISTORY_TAUS = tuple(np.linspace(0.0, TAU_END, 241))


@dataclass(frozen=True)
class Trial:
    name: str
    r0: float
    theta0: float
    color: str
    label_tex: str
    label_direction: tuple[float, float, float]


TRIALS = (
    Trial("A", 0.5, math.pi / 2.0, PURPLE, r"x_A(0)", (1.0, 1.0, 0.0)),
    Trial("B", 0.7, 1.85, ORANGE, r"x_B(0)", (-1.0, 1.0, 0.0)),
)


def rhs(state) -> np.ndarray:
    x, y = float(state[0]), float(state[1])
    radius_squared = x * x + y * y
    return np.array([-radius_squared * x - y, -radius_squared * y + x])


def state_at(r0: float, theta0: float, tau: float) -> np.ndarray:
    scale = 1.0 / math.sqrt(1.0 + 2.0 * r0 * r0 * tau)
    angle = theta0 + tau
    return scale * r0 * np.array([math.cos(angle), math.sin(angle)])


def to_scene(state) -> np.ndarray:
    return SCALE * np.array([float(state[0]), float(state[1]), 0.0])


def causal_history(trial: Trial, tau: float) -> tuple[np.ndarray, np.ndarray]:
    now = min(max(float(tau), 0.0), TAU_END)
    times = tuple(sample for sample in HISTORY_TAUS if sample < now - 1e-12) + (now,)
    if now == 0.0:
        times = (0.0, 0.0)
    states = np.array([state_at(trial.r0, trial.theta0, sample) for sample in times])
    return np.array(times), states


def build_axes() -> Axes:
    axes = Axes(
        x_range=(-X_HALF_RANGE, X_HALF_RANGE, 1.0),
        y_range=(-Y_HALF_RANGE, Y_HALF_RANGE, 1.0),
        x_length=2.0 * X_HALF_RANGE * SCALE,
        y_length=2.0 * Y_HALF_RANGE * SCALE,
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


def build_rings() -> VGroup:
    epsilon = Circle(
        radius=EPSILON * SCALE,
        color=EPSILON_COLOR,
        stroke_width=2.6,
        fill_color=EPSILON_COLOR,
        fill_opacity=0.025,
    ).set_z_index(1)
    delta = DashedVMobject(
        Circle(radius=DELTA * SCALE, color=DELTA_COLOR, stroke_width=2.2),
        num_dashes=36,
        dashed_ratio=0.58,
    ).set_z_index(1)
    rings = VGroup(epsilon, delta)
    rings.epsilon = epsilon
    rings.delta = delta
    return rings


def build_common_labels(axes: Axes, rings: VGroup) -> VGroup:
    x_label = MathTex(r"x_1", color=AXIS_COLOR).scale(0.64)
    x_label.move_to(axes.x_axis.get_end() + np.array([-0.46, 0.30, 0.0]))
    y_label = MathTex(r"x_2", color=AXIS_COLOR).scale(0.64)
    y_label.move_to(axes.y_axis.get_end() + np.array([0.30, -0.46, 0.0]))
    epsilon_label = MathTex(r"\varepsilon", color=EPSILON_COLOR).scale(0.68)
    epsilon_label.move_to(to_scene([EPSILON * math.cos(0.72), EPSILON * math.sin(0.72)]) + np.array([0.24, 0.24, 0.0]))
    delta_label = MathTex(r"\delta", color=DELTA_COLOR).scale(0.68)
    delta_label.move_to(to_scene([DELTA * math.cos(2.45), DELTA * math.sin(2.45)]) + np.array([-0.22, 0.22, 0.0]))
    return VGroup(x_label, y_label, epsilon_label, delta_label).set_z_index(9)


def _subtract_interval(intervals, cut_low: float, cut_high: float):
    remaining = []
    for low, high in intervals:
        if cut_high <= low or cut_low >= high:
            remaining.append((low, high))
            continue
        if low < cut_low:
            remaining.append((low, cut_low))
        if cut_high < high:
            remaining.append((cut_high, high))
    return remaining


def build_grid(labels) -> VGroup:
    boxes = tuple(
        (
            label.get_left()[0] - GRID_CLEARANCE,
            label.get_right()[0] + GRID_CLEARANCE,
            label.get_bottom()[1] - GRID_CLEARANCE,
            label.get_top()[1] + GRID_CLEARANCE,
        )
        for label in labels
    )
    lines = []
    x_indices = range(
        math.ceil(-FRAME_HALF_WIDTH / (GRID_STEP * SCALE)),
        math.floor(FRAME_HALF_WIDTH / (GRID_STEP * SCALE)) + 1,
    )
    for index in x_indices:
        x = index * GRID_STEP * SCALE
        intervals = [(-FRAME_HALF_HEIGHT, FRAME_HALF_HEIGHT)]
        for left, right, bottom, top in boxes:
            if left < x < right:
                intervals = _subtract_interval(intervals, bottom, top)
        lines.extend(Line([x, low, 0.0], [x, high, 0.0]) for low, high in intervals if high - low > 1e-9)

    y_indices = range(
        math.ceil(-FRAME_HALF_HEIGHT / (GRID_STEP * SCALE)),
        math.floor(FRAME_HALF_HEIGHT / (GRID_STEP * SCALE)) + 1,
    )
    for index in y_indices:
        y = index * GRID_STEP * SCALE
        intervals = [(-FRAME_HALF_WIDTH, FRAME_HALF_WIDTH)]
        for left, right, bottom, top in boxes:
            if bottom < y < top:
                intervals = _subtract_interval(intervals, left, right)
        lines.extend(Line([low, y, 0.0], [high, y, 0.0]) for low, high in intervals if high - low > 1e-9)

    return VGroup(*lines).set_color(GRID_COLOR).set_stroke(width=GRID_STROKE).set_z_index(-10)


def build_trial_layer(trial: Trial, tau: ValueTracker) -> VGroup:
    initial = to_scene(state_at(trial.r0, trial.theta0, 0.0))
    history = VMobject(stroke_color=trial.color, stroke_width=3.2).set_z_index(3)
    history.set_points_as_corners([initial, initial])
    initial_marker = Circle(radius=0.13, color=trial.color, stroke_width=2.4).move_to(initial).set_z_index(4)
    current_dot = Dot(initial, radius=0.095, color=trial.color).set_z_index(5)
    initial_label = MathTex(trial.label_tex, color=trial.color).scale(0.64)
    initial_label.next_to(initial_marker, np.array(trial.label_direction), buff=0.12).set_z_index(9)
    layer = VGroup(history, initial_marker, current_dot, initial_label)
    layer.history = history
    layer.initial_marker = initial_marker
    layer.current_dot = current_dot
    layer.initial_label = initial_label
    layer.trial = trial

    def update(_layer) -> None:
        _times, states = causal_history(trial, tau.get_value())
        points = [to_scene(state) for state in states]
        history.set_points_as_corners(points)
        current_dot.move_to(points[-1])

    layer.add_updater(update)
    update(layer)
    return layer


class LyapunovAsymptoticLocal(Scene):
    def construct(self) -> None:
        self.camera.background_color = WHITE
        tau = ValueTracker(0.0)
        axes = build_axes()
        rings = build_rings()
        origin = Dot(np.zeros(3), radius=0.045, color=AXIS_COLOR).set_z_index(2)
        common_labels = build_common_labels(axes, rings)
        common = VGroup(axes, rings, origin, common_labels)

        trial_a = build_trial_layer(TRIALS[0], tau)
        trial_b = build_trial_layer(TRIALS[1], tau)
        grid_a = build_grid((*common_labels, trial_a.initial_label))
        grid_b = build_grid((*common_labels, trial_b.initial_label))

        self.add(tau, grid_a, common, trial_a)
        self.wait(OPENING_DURATION)
        self.play(tau.animate.set_value(TAU_END), run_time=MOTION_DURATION, rate_func=linear)
        self.wait(A_HOLD_DURATION)

        white = Rectangle(
            width=FRAME_WIDTH,
            height=FRAME_HEIGHT,
            fill_color=WHITE,
            fill_opacity=1.0,
            stroke_width=0.0,
        ).set_z_index(100)
        self.add(white)
        trial_a.clear_updaters()
        self.remove(grid_a, trial_a)
        tau.set_value(0.0)
        trial_b.update(0.0)
        self.add(grid_b, trial_b)
        self.wait(TRANSITION_DURATION)
        self.remove(white)

        self.wait(B_SETUP_DURATION)
        self.play(tau.animate.set_value(TAU_END), run_time=MOTION_DURATION, rate_func=linear)
        self.wait(B_HOLD_DURATION)
