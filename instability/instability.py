"""M09 · Instability: a fixed tolerance boundary that arbitrarily small starts still leave.

Mathematical contract
    ż = (0.2·I + J) z,  J = [[0, −1], [1, 0]]
    z(τ) = e^{0.2τ} · R(τ) · z0,  R the counter-clockwise rotation
    ‖z(τ)‖ = ‖z0‖ · e^{0.2τ}, so any nonzero start leaves the fixed ε* = 0.8
    disc after the finite time τ = 5·ln(ε*/‖z0‖).

Clock contract (video seconds s; requested boundaries kept exactly, four of them fall on
half frames at 30 fps, so Manim may snap a boundary by at most one frame)
    0.00 –  1.00  first experiment at rest, τ = 0
    1.00 –  4.75  experiment 1: τ = 2·(s − 1.00) : 0 → 7.5
    4.75 –  5.05  white reset (group switch)
    5.05 – 10.55  experiment 2: τ = 2·(s − 5.05) : 0 → 11
   10.55 – 10.85  white reset (group switch)
   10.85 – 18.10  experiment 3: τ = 2·(s − 10.85) : 0 → 14.5
   18.10 – 20.10  hold the nonzero endpoint outside the boundary to film end
                  (no closing white cover; the two white gaps above are
                  inter-replay resets only)

The three experiments start from radii 0.20, 0.10 and 0.05 at the same phase
(+x axis). They are separate replays of the same model: no prior track stays
on screen. Every replay shows the complete past spiral history; each run ends
after its own crossing, never at the crossing itself.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manim import (
    Circle,
    DashedVMobject,
    Dot,
    Line,
    Rectangle,
    Scene,
    ValueTracker,
    VGroup,
    VMobject,
    WHITE,
    config,
    linear,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# A preview swaps only the pixel size; the 4:3 frame and 30 fps keep the preview
# identical in framing to the master.
PREVIEW = film_utils.preview_enabled("INSTABILITY_PREVIEW")
config.pixel_width, config.pixel_height, config.frame_rate = (
    film_utils.P720_540_30 if PREVIEW else film_utils.P1440_1080_30
)
config.frame_width, config.frame_height = film_utils.FRAME_STANDARD
config.background_color = WHITE

A = 0.2
OMEGA = 1.0
EPSILON = 0.8
TAU_PER_SECOND = 2.0

C_STATE = film_utils.MAGENTA
C_AXIS = film_utils.AXIS_INK
C_EPSILON = "#D39A24"

SCALE = 5.4
GRID_STEP = 0.2
GRID_COLOR = film_utils.STABILITY_GRID
GRID_STROKE = 0.9
AXIS_HALF_X = 6.95
AXIS_HALF_Y = 5.15
AXIS_STROKE = 2.5
TIP_LENGTH = 0.22
TIP_WIDTH = 0.20
ORIGIN_RADIUS = 0.045 * SCALE / 4.0
EPSILON_DASHES, EPSILON_DASH_RATIO = 96, 0.55
EPSILON_STROKE = 4.0
DOT_RADIUS = 0.075 * SCALE / 4.0
HISTORY_STROKE = 4.6
HISTORY_SEGMENTS = 360

Z_GRID, Z_AXES, Z_EPSILON, Z_HISTORY, Z_STATE, Z_WHITE = 0, 1, 2, 3, 4, 100


@dataclass(frozen=True)
class Experiment:
    radius: float
    motion_start: float
    motion_end: float
    tau_end: float

    @property
    def duration(self) -> float:
        return self.motion_end - self.motion_start


EXPERIMENTS = (
    Experiment(0.20, 1.00, 4.75, 7.5),
    Experiment(0.10, 5.05, 10.55, 11.0),
    Experiment(0.05, 10.85, 18.10, 14.5),
)
MOTION_INTERVALS = tuple((e.motion_start, e.motion_end, e.tau_end) for e in EXPERIMENTS)

FILM_END = 20.10


def rotation(angle: float) -> np.ndarray:
    return np.array([[math.cos(angle), -math.sin(angle)],
                     [math.sin(angle), math.cos(angle)]])


def rhs(state: np.ndarray) -> np.ndarray:
    x, y = np.asarray(state, dtype=float)
    return np.array([A * x - OMEGA * y, OMEGA * x + A * y])


def flow(tau: float, initial: np.ndarray) -> np.ndarray:
    return math.exp(A * tau) * (rotation(OMEGA * tau) @ np.asarray(initial, dtype=float))


def radius_at(tau: float, radius: float) -> float:
    return radius * math.exp(A * tau)


def touch_time(radius: float) -> float:
    return math.log(EPSILON / radius) / A


def white_intervals() -> tuple[tuple[float, float], ...]:
    """The two inter-replay white resets; the film never ends on a white cover."""
    return tuple((MOTION_INTERVALS[index][1], MOTION_INTERVALS[index + 1][0])
                 for index in range(len(MOTION_INTERVALS) - 1))


def to_scene(point) -> np.ndarray:
    point = np.asarray(point, dtype=float)
    if point.ndim == 1:
        return np.array([SCALE * point[0], SCALE * point[1], 0.0])
    return np.column_stack((SCALE * point[:, 0], SCALE * point[:, 1], np.zeros(len(point))))


def grid_lines() -> VGroup:
    """Low-contrast model-unit grid lines spanning the whole frame."""
    step = SCALE * GRID_STEP
    half_x, half_y = config.frame_width / 2.0, config.frame_height / 2.0
    columns = step * np.arange(-int((half_x - 1e-9) / step), int((half_x - 1e-9) / step) + 1)
    rows = step * np.arange(-int((half_y - 1e-9) / step), int((half_y - 1e-9) / step) + 1)
    lines = VGroup(
        *[Line([x, -half_y, 0], [x, half_y, 0]) for x in columns],
        *[Line([-half_x, y, 0], [half_x, y, 0]) for y in rows],
    )
    return lines.set_color(GRID_COLOR).set_stroke(width=GRID_STROKE).set_z_index(Z_GRID)


def build_axes() -> VGroup:
    """Thin dark axes reaching near the frame edge, with native tips at +x/+y."""
    horizontal = Line([-AXIS_HALF_X, 0, 0], [AXIS_HALF_X, 0, 0],
                      color=C_AXIS, stroke_width=AXIS_STROKE)
    vertical = Line([0, -AXIS_HALF_Y, 0], [0, AXIS_HALF_Y, 0],
                    color=C_AXIS, stroke_width=AXIS_STROKE)
    horizontal.add_tip(tip_length=TIP_LENGTH, tip_width=TIP_WIDTH)
    vertical.add_tip(tip_length=TIP_LENGTH, tip_width=TIP_WIDTH)
    return VGroup(horizontal, vertical).set_z_index(Z_AXES)


def sampled_history(radius: float, tau_end: float, count: int = HISTORY_SEGMENTS) -> tuple[np.ndarray, np.ndarray]:
    taus = np.linspace(0.0, tau_end, count + 1)
    states = np.array([flow(float(tau), np.array([radius, 0.0])) for tau in taus])
    return taus, states


class Instability(Scene):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.model_time = ValueTracker(0.0)

    def construct(self) -> None:
        origin = Dot([0, 0, 0], radius=ORIGIN_RADIUS, color=C_AXIS, fill_opacity=1.0).set_z_index(Z_AXES)
        boundary = DashedVMobject(
            Circle(radius=SCALE * EPSILON, color=C_EPSILON,
                   stroke_width=EPSILON_STROKE, fill_opacity=0),
            num_dashes=EPSILON_DASHES, dashed_ratio=EPSILON_DASH_RATIO,
        ).set_z_index(Z_EPSILON)
        self.add(grid_lines(), build_axes(), origin, boundary, self.model_time)

        group = self._build_experiment(EXPERIMENTS[0])
        self.add(group)
        self.wait(EXPERIMENTS[0].motion_start)

        for index, experiment in enumerate(EXPERIMENTS):
            if index:
                reset_start, reset_end = white_intervals()[index - 1]
                self._cover_white(reset_end - reset_start)
                group = self._build_experiment(experiment)
                self.add(group)
            self.play(self.model_time.animate.set_value(experiment.tau_end),
                      run_time=experiment.duration, rate_func=linear)
            if index < len(EXPERIMENTS) - 1:
                self.remove(group)

        self.wait(FILM_END - EXPERIMENTS[-1].motion_end)

    def _cover_white(self, duration: float) -> None:
        """Fill the frame with white, reset the clock under it, and hold.

        This is an inter-replay reset only: the superseded replay is already
        removed, so no rendered frame shows a jump, and the cover is always
        removed. The film ends on the frozen nonzero end state instead.
        """
        cover = Rectangle(width=config.frame_width, height=config.frame_height,
                          color=WHITE, fill_color=WHITE, fill_opacity=1.0, stroke_width=0)
        cover.set_z_index(Z_WHITE)
        self.add(cover)
        self.model_time.set_value(0.0)
        self.wait(duration)
        self.remove(cover)

    def _build_experiment(self, experiment: Experiment) -> VGroup:
        taus, states = sampled_history(experiment.radius, experiment.tau_end)
        points = to_scene(states)
        history = VMobject(color=C_STATE, stroke_width=HISTORY_STROKE)
        history.set_points_as_corners(np.vstack((points[:1], points[:1]))).set_z_index(Z_HISTORY)
        marker = Dot(points[0], radius=DOT_RADIUS, color=C_STATE, fill_opacity=1.0).set_z_index(Z_STATE)
        group = VGroup(history, marker)

        start = np.array([experiment.radius, 0.0])

        def update(group) -> None:
            tau = self.model_time.get_value()
            current = to_scene(flow(tau, start))
            reached = int(np.searchsorted(taus, tau, side="left"))
            history.set_points_as_corners(np.vstack((points[:max(reached, 1)], current)))
            marker.move_to(current)

        group.add_updater(update)
        update(group)
        return group
