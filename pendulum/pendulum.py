"""Controlled pendulum: fixed-pivot, point mass, rigid massless rod.

Model (page convention, angle from downward vertical, positive to right)::

    m l theta_ddot = -m g sin(theta) - k omega + u + d

Parameters: m=1, l=1.5, g=9.81, k=1.2

Scenario:
  Stage 1: Passive launch from theta0=40deg, omega0=-7.2 rad/s (downward)
           swings passively to capture theta=-pi+0.2
  Stage 2: Controlled balance at upright for 2 s
  Stage 3: Withdrawal + finite disturbance pulse d=0.5 sin^2(pi*elapsed/0.2) for 0.2 s
  Stage 4: Passive decay to bottom equilibrium

Video timeline: 3 s opening hold, then model time at 1:1 except disturbance
window plays at 0.25x (slow motion), then 2 s closing hold.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
from manim import (
    Arrow,
    Circle,
    DashedLine,
    DashedVMobject,
    Dot,
    DOWN,
    Line,
    MathTex,
    RIGHT,
    Scene,
    UP,
    ValueTracker,
    VGroup,
    VMobject,
    WHITE,
    config,
)
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ---------------------------------------------------------------------------
# Output configuration
# ---------------------------------------------------------------------------

PREVIEW = film_utils.preview_enabled("PENDULUM_PREVIEW")


def _is_manim_cli() -> bool:
    argv0 = Path(sys.argv[0])
    return "manim" in argv0.name.lower() or argv0.parent.name == "manim"


def _cli_flag_present(flags: tuple[str, ...]) -> bool:
    if not _is_manim_cli():
        return False
    for arg in sys.argv[1:]:
        for flag in flags:
            if arg == flag or arg.startswith(flag + "="):
                return True
    return False


def _cli_resolution_requested() -> bool:
    if not _is_manim_cli():
        return False
    for arg in sys.argv[1:]:
        if arg.startswith("-q"):
            return True
    return _cli_flag_present(
        ("--quality", "--frame_rate", "--fps", "--pixel_width", "--pixel_height")
    )


if not _cli_resolution_requested():
    if PREVIEW:
        config.pixel_width, config.pixel_height, config.frame_rate = 700, 630, 15
    else:
        config.pixel_width, config.pixel_height, config.frame_rate = 1400, 1260, 30
config.background_color = WHITE
# Tight 10:9 composition.  Across the whole animation the ink spans
# x in [-3.13, 2.94] and y in [-2.89, 2.72] scene units; this frame keeps at
# least 0.34 units of clearance on every side at every swing phase.
FRAME_HEIGHT = 6.3
config.frame_height = FRAME_HEIGHT
config.frame_width = FRAME_HEIGHT * config.pixel_width / config.pixel_height
FRAME_CENTER = np.array([-0.09, -0.085, 0.0])

if not _cli_flag_present(("--media_dir",)):
    config.media_dir = str(Path(__file__).resolve().parent / "media")

# ---------------------------------------------------------------------------
# Model and pure input laws
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PendulumModel:
    m: float = 1.0
    l: float = 1.5
    g: float = 9.81
    k: float = 1.2
    theta0: float = math.radians(40.0)
    omega0: float = -7.2
    capture_angle: float = 0.2
    balance_kp: float = 16.0
    balance_kd: float = 8.0
    balance_duration: float = 2.0
    pulse_amplitude: float = 0.5
    pulse_duration: float = 0.2
    passive_duration: float = 26.0


MODEL = PendulumModel()


def theta_ddot(model, theta, omega, u=0.0, d=0.0):
    return (-model.m * model.g * math.sin(theta) - model.k * omega + u + d) / (
        model.m * model.l
    )


def energy(model: PendulumModel, theta: float, omega: float) -> float:
    return 0.5 * model.m * model.l * omega**2 + model.m * model.g * (
        1.0 - math.cos(theta)
    )


def balance_input(model: PendulumModel, theta: float, omega: float) -> float:
    e = math.atan2(math.sin(theta - math.pi), math.cos(theta - math.pi))
    return (
        model.m * model.g * math.sin(theta)
        + model.k * omega
        - model.m * model.l * (model.balance_kp * e + model.balance_kd * omega)
    )


def disturbance_input(model: PendulumModel, t: float, start: float) -> float:
    elapsed = t - start
    if 0.0 <= elapsed < model.pulse_duration:
        return model.pulse_amplitude * math.sin(math.pi * elapsed / model.pulse_duration) ** 2
    return 0.0


# ---------------------------------------------------------------------------
# Offline dense trajectory
# ---------------------------------------------------------------------------

RTOL = 2e-11
ATOL = 2e-13
MAX_STEP = 0.01


@dataclass(frozen=True)
class DenseSegment:
    name: str
    t0: float
    t1: float
    solution: Any
    u_of_t: Callable[[float, np.ndarray], float]
    d_of_t: Callable[[float], float]

    def state(self, t: float) -> np.ndarray:
        return np.asarray(self.solution.sol(t), dtype=float)


@dataclass(frozen=True)
class Phase:
    name: str
    start: float
    end: float
    controller: bool
    disturbance: bool


class PendulumTrajectory:
    def __init__(self, model: PendulumModel) -> None:
        self.model = model
        initial = np.array([model.theta0, model.omega0], dtype=float)

        def capture_event(t, state):
            return math.cos(state[0]) + math.cos(model.capture_angle)

        capture_event.terminal = True
        capture_event.direction = -1

        def launch_rhs(t, state):
            return [state[1], theta_ddot(model, state[0], state[1], 0.0, 0.0)]

        launch_solution = solve_ivp(
            launch_rhs,
            (0.0, 30.0),
            initial,
            method="DOP853",
            dense_output=True,
            rtol=RTOL,
            atol=ATOL,
            max_step=MAX_STEP,
            events=capture_event,
        )
        if len(launch_solution.t_events[0]) == 0:
            raise RuntimeError("passive launch never reached capture")
        capture_time = float(launch_solution.t_events[0][0])
        capture_state = np.asarray(launch_solution.y_events[0][0], dtype=float)

        def balance_rhs(t, state):
            u = balance_input(model, state[0], state[1])
            return [state[1], theta_ddot(model, state[0], state[1], u, 0.0)]

        withdrawal_time = capture_time + model.balance_duration
        balance_solution = solve_ivp(
            balance_rhs,
            (capture_time, withdrawal_time),
            capture_state,
            method="DOP853",
            dense_output=True,
            rtol=RTOL,
            atol=ATOL,
            max_step=MAX_STEP,
        )
        withdrawal_state = np.asarray(balance_solution.y[:, -1], dtype=float)

        def pulse_rhs(t, state):
            d = disturbance_input(model, t, withdrawal_time)
            return [state[1], theta_ddot(model, state[0], state[1], 0.0, d)]

        pulse_end = withdrawal_time + model.pulse_duration
        pulse_solution = solve_ivp(
            pulse_rhs,
            (withdrawal_time, pulse_end),
            withdrawal_state,
            method="DOP853",
            dense_output=True,
            rtol=RTOL,
            atol=ATOL,
            max_step=MAX_STEP,
        )

        def passive_rhs(t, state):
            return [state[1], theta_ddot(model, state[0], state[1], 0.0, 0.0)]

        end_time = pulse_end + model.passive_duration
        passive_solution = solve_ivp(
            passive_rhs,
            (pulse_end, end_time),
            pulse_solution.y[:, -1],
            method="DOP853",
            dense_output=True,
            rtol=RTOL,
            atol=ATOL,
            max_step=MAX_STEP,
        )

        self.segments = (
            DenseSegment(
                "launch",
                0.0,
                capture_time,
                launch_solution,
                lambda t, state: 0.0,
                lambda t: 0.0,
            ),
            DenseSegment(
                "balance",
                capture_time,
                withdrawal_time,
                balance_solution,
                lambda t, state: balance_input(model, state[0], state[1]),
                lambda t: 0.0,
            ),
            DenseSegment(
                "pulse",
                withdrawal_time,
                pulse_end,
                pulse_solution,
                lambda t, state: 0.0,
                lambda t: disturbance_input(model, t, withdrawal_time),
            ),
            DenseSegment(
                "passive",
                pulse_end,
                end_time,
                passive_solution,
                lambda t, state: 0.0,
                lambda t: 0.0,
            ),
        )
        self.phases = (
            Phase("launch", 0.0, capture_time, False, False),
            Phase("balance", capture_time, withdrawal_time, True, False),
            Phase("pulse", withdrawal_time, pulse_end, False, True),
            Phase("passive", pulse_end, end_time, False, False),
        )
        self.end_time = end_time

    def _segment_at(self, t: float) -> DenseSegment:
        if t < self.segments[0].t1:
            return self.segments[0]
        if t < self.segments[1].t1:
            return self.segments[1]
        if t < self.segments[2].t1:
            return self.segments[2]
        return self.segments[3]

    def _clamp(self, t: float) -> float:
        return min(max(t, 0.0), self.end_time)

    def state_at(self, t: float) -> tuple[float, float]:
        t = self._clamp(t)
        state = self._segment_at(t).state(t)
        return float(state[0]), float(state[1])

    def u_at(self, t: float) -> float:
        t = self._clamp(t)
        segment = self._segment_at(t)
        return float(segment.u_of_t(t, segment.state(t)))

    def d_at(self, t: float) -> float:
        t = self._clamp(t)
        return self._segment_at(t).d_of_t(t)

    def controller_enabled_at(self, t: float) -> bool:
        t = self._clamp(t)
        for phase in self.phases:
            if phase.start <= t < phase.end:
                return phase.controller
        return False


TRAJECTORY = PendulumTrajectory(MODEL)
LAUNCH_PHASE, BALANCE_PHASE, PULSE_PHASE, PASSIVE_PHASE = TRAJECTORY.phases
CAPTURE_TIME = BALANCE_PHASE.start
WITHDRAWAL_TIME = PULSE_PHASE.start
PULSE_END_TIME = PASSIVE_PHASE.start
END_TIME = PASSIVE_PHASE.end


def tangential_resultant(
    model: PendulumModel, theta: float, omega: float, u: float = 0.0, d: float = 0.0
) -> float:
    return -model.m * model.g * math.sin(theta) - model.k * omega + u + d


# ---------------------------------------------------------------------------
# Timeline
# ---------------------------------------------------------------------------

INTRODUCTION_S = 0.0
CROSSFADE_S = 0.0
OPENING_HOLD_S = 3.0
CLOSING_HOLD_S = 2.0
SLOWMO_FACTOR = 0.25

DISTURBANCE_VIDEO_S = (PULSE_END_TIME - WITHDRAWAL_TIME) / SLOWMO_FACTOR
MOTION_VIDEO_S = WITHDRAWAL_TIME + DISTURBANCE_VIDEO_S + (END_TIME - PULSE_END_TIME)
TOTAL_S = INTRODUCTION_S + CROSSFADE_S + OPENING_HOLD_S + MOTION_VIDEO_S + CLOSING_HOLD_S
MOTION_START_VIDEO_S = INTRODUCTION_S + CROSSFADE_S + OPENING_HOLD_S


def video_time(model_time: float) -> float:
    if model_time <= WITHDRAWAL_TIME:
        return MOTION_START_VIDEO_S + model_time
    if model_time <= PULSE_END_TIME:
        return MOTION_START_VIDEO_S + WITHDRAWAL_TIME + (
            model_time - WITHDRAWAL_TIME
        ) / SLOWMO_FACTOR
    return (
        MOTION_START_VIDEO_S
        + WITHDRAWAL_TIME
        + DISTURBANCE_VIDEO_S
        + (model_time - PULSE_END_TIME)
    )


def model_time_at_video_time(video_time_s: float) -> float:
    """Inverse of video_time: the model time shown at a given video timestamp."""
    offset = video_time_s - MOTION_START_VIDEO_S
    if offset <= WITHDRAWAL_TIME:
        return offset
    if offset <= WITHDRAWAL_TIME + DISTURBANCE_VIDEO_S:
        return WITHDRAWAL_TIME + (offset - WITHDRAWAL_TIME) * SLOWMO_FACTOR
    return PULSE_END_TIME + (offset - WITHDRAWAL_TIME - DISTURBANCE_VIDEO_S)


def model_time_rate_func(progress: float) -> float:
    """Playback rate function: linear video time maps to slow-motion model time.

    Returns the model-time value divided by ``END_TIME``; the scene's tracker
    reaches model time ``model_time_rate_func(progress) * END_TIME``.
    """
    model = model_time_at_video_time(MOTION_START_VIDEO_S + progress * MOTION_VIDEO_S)
    return model / END_TIME


# ---------------------------------------------------------------------------
# Scene geometry and colours
# ---------------------------------------------------------------------------

PIVOT = np.array([0.0, 0.0, 0.0])
DISPLAY_LENGTH = 2.5
ROD_LENGTH = DISPLAY_LENGTH
ROD_LENGTH = DISPLAY_LENGTH

ROD_STROKE_WIDTH = 5.0
LOCUS_STROKE = 2.6
REFERENCE_STROKE = 2.6
VELOCITY_ARROW_STROKE = 4.0
FORCE_ARROW_STROKE = 3.6
PARALLELOGRAM_STROKE = 1.6
DISTURBANCE_MARK_STROKE = 3.0
BOB_RADIUS = 0.105
PIVOT_DOT_RADIUS = 0.055
PIVOT_CUE_RADIUS = 0.095
REFERENCE_LENGTH = 2.1
THETA_ARC_RADIUS = 0.30
THETA_ARC_STROKE = 2.2
THETA_LABEL_RADIUS = THETA_ARC_RADIUS + 0.19
THETA_ARC_STEPS = 49

VELOCITY_ARROW_SCALE = 0.10
FORCE_SCALE = 0.04
DISTURBANCE_ARROW_SCALE = 0.624
ARROW_LABEL_MIN_LENGTH = 0.18
PARALLELOGRAM_STROKE = 1.6
C_CENTRIPETAL = "#7B1FA2"
C_NET_FORCE = "#FF0000"
C_ROD = "#2B343B"
C_BOB = "#1B1F24"
C_PIVOT = "#1B1F24"
C_VELOCITY = "#1F6FD0"
C_FORCE = "#1E7A5E"
C_CONTROL = "#4A90E2"
C_CUE_OFF = "#9AA3AB"
C_DISTURBANCE = "#D2691E"
C_GRAVITY = "#DC143C"
C_FRICTION = "#FF4500"
C_REFERENCE = "#C9CED3"


def state_to_scene(theta: float) -> np.ndarray:
    return PIVOT + ROD_LENGTH * np.array([math.sin(theta), -math.cos(theta), 0.0])


def tangent_direction(theta: float) -> np.ndarray:
    return np.array([math.cos(theta), math.sin(theta), 0.0])


def wrapped_theta(theta: float) -> float:
    """Rod angle from the downward vertical, wrapped to (-pi, pi]."""
    return math.atan2(math.sin(theta), math.cos(theta))

def variable_label_targets(theta: float) -> dict[str, np.ndarray]:
    """Scene positions of the l, theta, and gravity labels."""
    bob = state_to_scene(theta)
    radial = np.array([math.sin(theta), -math.cos(theta), 0.0])
    tangent = tangent_direction(theta)
    mid = PIVOT + (ROD_LENGTH / 2.0) * radial
    bisector = -math.pi / 2.0 + wrapped_theta(theta) / 2.0
    gravity = FORCE_SCALE * MODEL.m * MODEL.g
    return {
        "l": mid + tangent * 0.20,
        "theta": PIVOT + THETA_LABEL_RADIUS * np.array(
            [math.cos(bisector), math.sin(bisector), 0.0]
        ),
        "mg": bob
        + DOWN * (gravity / 2.0)
        + RIGHT * math.copysign(0.46, math.sin(theta)),
    }


def build_variable_labels(theta0: float) -> VGroup:
    targets = variable_label_targets(theta0)
    return VGroup(
        MathTex("l", font_size=28, color=C_ROD).move_to(targets["l"]),
        MathTex(r"\theta", font_size=28, color=C_ROD).move_to(targets["theta"]),
        MathTex("mg", font_size=24, color=C_GRAVITY).move_to(targets["mg"]),
    )


def theta_arc_points(angle: float, radius: float) -> np.ndarray:
    """Polyline sampling the angle arc between the downward vertical and the rod."""
    a = -math.pi / 2.0 + angle * np.linspace(0.0, 1.0, THETA_ARC_STEPS)
    return np.stack(
        [radius * np.cos(a), radius * np.sin(a), np.zeros(THETA_ARC_STEPS)], axis=1
    )




class PendulumScene(Scene):
    def construct(self):
        self.camera.frame_center = FRAME_CENTER
        self.clock = ValueTracker(0.0)
        theta0, _ = TRAJECTORY.state_at(0.0)
        start = state_to_scene(theta0)
        tangent = tangent_direction(theta0)

        locus = DashedVMobject(
            Circle(radius=ROD_LENGTH, color=C_REFERENCE, stroke_width=LOCUS_STROKE).move_to(
                PIVOT
            ),
            num_dashes=72,
            dashed_ratio=0.55,
            color=C_REFERENCE,
            stroke_width=LOCUS_STROKE,
        )
        vertical = DashedLine(
            PIVOT,
            PIVOT + DOWN * REFERENCE_LENGTH,
            color=C_REFERENCE,
            stroke_width=REFERENCE_STROKE,
            dash_length=0.09,
        )

        self.rod = Line(PIVOT, start, color=C_ROD, stroke_width=ROD_STROKE_WIDTH)
        self.velocity_arrow = Arrow(
            start,
            start + 0.5 * tangent,
            buff=0.0,
            color=C_VELOCITY,
            stroke_width=VELOCITY_ARROW_STROKE,
            tip_length=0.07,
            max_tip_length_to_length_ratio=1.0,
        )
        self.gravity_arrow = Arrow(
            start,
            start + DOWN * 0.1,
            buff=0.0,
            color=C_GRAVITY,
            stroke_width=FORCE_ARROW_STROKE,
            tip_length=0.07,
            max_tip_length_to_length_ratio=1.0,
        )
        self.friction_arrow = Arrow(
            start,
            start + tangent * 0.1,
            buff=0.0,
            color=C_FRICTION,
            stroke_width=FORCE_ARROW_STROKE,
            tip_length=0.07,
            max_tip_length_to_length_ratio=1.0,
        )
        self.centripetal_arrow = Arrow(
            start,
            start + (-np.array([math.sin(theta0), -math.cos(theta0), 0.0])) * 0.1,
            buff=0.0,
            color=C_CENTRIPETAL,
            stroke_width=FORCE_ARROW_STROKE,
            tip_length=0.07,
            max_tip_length_to_length_ratio=1.0,
        )
        self.net_force_arrow = Arrow(
            start,
            start + tangent * 0.1,
            buff=0.0,
            color=C_NET_FORCE,
            stroke_width=FORCE_ARROW_STROKE + 1.0,
            tip_length=0.09,
            max_tip_length_to_length_ratio=1.0,
        )
        self.para_line_1 = DashedLine(
            start, start + UP * 0.1,
            color=C_GRAVITY,
            stroke_width=PARALLELOGRAM_STROKE,
        )
        self.para_line_2 = DashedLine(
            start, start + UP * 0.1,
            color=C_FRICTION,
            stroke_width=PARALLELOGRAM_STROKE,
        )
        self.para_line_3 = DashedLine(
            start, start + UP * 0.1,
            color=C_ROD,
            stroke_width=PARALLELOGRAM_STROKE,
        )
        self.para_line_4 = DashedLine(
            start, start + UP * 0.1,
            color=C_NET_FORCE,
            stroke_width=PARALLELOGRAM_STROKE,
        )
        self.disturbance_arrow = Arrow(
            start,
            start + 0.5 * tangent,
            buff=0.0,
            color=C_DISTURBANCE,
            stroke_width=FORCE_ARROW_STROKE,
            tip_length=0.07,
            max_tip_length_to_length_ratio=1.0,
        )
        self.disturbance_mark = Circle(
            radius=0.12,
            color=C_DISTURBANCE,
            stroke_width=DISTURBANCE_MARK_STROKE,
            fill_opacity=0.0,
        ).move_to(start)
        self.pivot_cue = Circle(
            radius=PIVOT_CUE_RADIUS,
            color=C_CONTROL,
            stroke_width=3.5,
            fill_opacity=0.0,
        ).move_to(PIVOT)
        self.pivot = Dot(PIVOT, radius=PIVOT_DOT_RADIUS, color=C_PIVOT)
        self.bob = Dot(start, radius=BOB_RADIUS, color=C_BOB)

        labels = build_variable_labels(theta0)
        (
            self.l_label,
            self.theta_label,
            self.mg_label,
        ) = labels
        self.labels = labels

        self.friction_label = MathTex(
            r"-k\theta", font_size=24, color=C_FRICTION
        )
        self.force_label = MathTex(r"F_t", font_size=24, color=C_FORCE)

        self.theta_arc = VMobject(
            color=C_ROD, stroke_width=THETA_ARC_STROKE, fill_opacity=0.0
        )
        self.theta_arc.set_points_as_corners(
            theta_arc_points(0.0, THETA_ARC_RADIUS)
        )

        self.dynamics = VGroup(
            self.rod,
            self.velocity_arrow,
            self.gravity_arrow,
            self.centripetal_arrow,
            self.net_force_arrow,
            self.para_line_1,
            self.para_line_2,
            self.disturbance_mark,
            self.theta_arc,
            self.pivot_cue,
            self.pivot,
            self.bob,
            self.l_label,
            self.theta_label,
            self.mg_label,
            self.friction_label,
            self.force_label,
        )
        self.dynamics.add_updater(lambda _m, dt: self.update_geometry(dt))

        self.add(locus, vertical, self.dynamics)
        self.add(self.clock)
        self.update_geometry(0.0)

        self.wait(OPENING_HOLD_S)
        self.play(
            self.clock.animate.set_value(END_TIME),
            run_time=MOTION_VIDEO_S,
            rate_func=model_time_rate_func,
        )
        self.wait(CLOSING_HOLD_S)

    def update_geometry(self, _dt: float = 0.0) -> None:
        t = self.clock.get_value()
        theta, omega = TRAJECTORY.state_at(t)
        bob = state_to_scene(theta)
        radial = np.array([math.sin(theta), -math.cos(theta), 0.0])
        direction = tangent_direction(theta)
        u = TRAJECTORY.u_at(t)
        d = TRAJECTORY.d_at(t)
        force = tangential_resultant(MODEL, theta, omega, u, d)

        self.bob.move_to(bob)
        self.rod.put_start_and_end_on(PIVOT, bob)

        gravity_vec = np.array([0.0, -MODEL.m * MODEL.g * FORCE_SCALE, 0.0])
        gravity_tangent_vec = (-MODEL.m * MODEL.g * math.sin(theta)) * direction * FORCE_SCALE
        friction_vec = (-MODEL.k * omega) * direction * FORCE_SCALE
        centripetal_vec = -MODEL.m * MODEL.l * omega**2 * radial * FORCE_SCALE
        net_force_vec = gravity_tangent_vec + friction_vec + centripetal_vec
        self._set_arrow(self.gravity_arrow, bob, DOWN, MODEL.m * MODEL.g * FORCE_SCALE)
        self._set_arrow(
            self.friction_arrow, bob, direction, -MODEL.k * omega * FORCE_SCALE
        )
        self._set_arrow(
            self.centripetal_arrow,
            bob,
            -radial,
            MODEL.m * MODEL.l * omega**2 * FORCE_SCALE,
        )
        if np.linalg.norm(net_force_vec) > 0:
            self._set_arrow(
                self.net_force_arrow,
                bob,
                net_force_vec / np.linalg.norm(net_force_vec),
                np.linalg.norm(net_force_vec),
            )
        else:
            self._set_arrow(self.net_force_arrow, bob, direction, 0.0)
        gravity_tangent_end = bob + gravity_tangent_vec
        friction_end = bob + friction_vec
        net_end = bob + net_force_vec
        mid_point = bob + gravity_tangent_vec + friction_vec
        self.para_line_1.put_start_and_end_on(gravity_tangent_end, mid_point)
        self.para_line_2.put_start_and_end_on(friction_end, mid_point)
        self.para_line_3.put_start_and_end_on(mid_point, net_end)
        self.friction_label.set_opacity(
            1.0
            if abs(-MODEL.k * omega * FORCE_SCALE) >= ARROW_LABEL_MIN_LENGTH
            else 0.0
        )
        self._set_arrow(
            self.disturbance_arrow, bob, direction, DISTURBANCE_ARROW_SCALE * d
        )

        self.net_force_arrow.set_opacity(0.0)
        self.para_line_3.set_opacity(0.0)
        self.para_line_4.set_opacity(0.0)
        self.friction_label.set_opacity(0.0)
        self.force_label.set_opacity(0.0)

        self._update_disturbance_mark(bob, t)
        self.pivot_cue.set_stroke(
            color=C_CONTROL if TRAJECTORY.controller_enabled_at(t) else C_CUE_OFF
        )

        targets = variable_label_targets(theta)
        self.l_label.move_to(targets["l"])
        self.theta_label.move_to(targets["theta"])
        self.mg_label.move_to(targets["mg"])

        self._update_theta_arc(theta)

    def _draw_arrow(self, arrow, label, origin, direction, signed_length, offset):
        self._set_arrow(arrow, origin, direction, signed_length)
        label.move_to(origin + signed_length * direction + offset)
        label.set_opacity(
            1.0 if abs(signed_length) >= ARROW_LABEL_MIN_LENGTH else 0.0
        )

    def _update_theta_arc(self, theta: float) -> None:
        wrapped = wrapped_theta(theta)
        opacity = min(1.0, abs(wrapped) / 0.15)
        self.theta_arc.set_points_as_corners(
            theta_arc_points(wrapped, THETA_ARC_RADIUS)
        )
        self.theta_arc.set_stroke(opacity=opacity)
        self.theta_label.set_opacity(opacity)

    @staticmethod
    def _set_arrow(arrow, origin, direction, signed_length):
        if signed_length == 0.0:
            arrow.set_opacity(0.0)
            return
        endpoint = origin + signed_length * direction
        arrow.put_start_and_end_on(origin, endpoint)
        arrow.set_opacity(1.0)

    def _update_disturbance_mark(self, bob: np.ndarray, t: float) -> None:
        if not WITHDRAWAL_TIME <= t <= PULSE_END_TIME:
            self.disturbance_mark.set_opacity(0.0)
            return
        span = PULSE_END_TIME - WITHDRAWAL_TIME
        progress = (t - WITHDRAWAL_TIME) / span
        self.disturbance_mark.move_to(bob)
        self.disturbance_mark.set_width(0.12 + 0.33 * progress)
        self.disturbance_mark.set_opacity(0.9 * (1.0 - progress))