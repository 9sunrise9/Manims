"""Lie-bracket teaching scene with exact flows and active-field motion."""
from __future__ import annotations

import os
import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from manim import *  # noqa: F403

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

WHITE_PAGE = film_utils.PAPER
PREVIEW = os.environ.get("LIE_BRACKET_PREVIEW", "0") == "1"
if PREVIEW:
    config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P960_540_30
else:
    config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P1920_1080_30

FRAME_WIDTH = 14.222222222222
FRAME_HEIGHT = FRAME_WIDTH * config.pixel_height / config.pixel_width
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT
config.background_color = WHITE_PAGE
CAMERA_CENTER = np.array([0.0, 0.0, 0.0])
PX_PER_UNIT_X = config.pixel_width / FRAME_WIDTH
PX_PER_UNIT_Y = config.pixel_height / FRAME_HEIGHT

PART_BOUNDARIES = (0, 14, 18, 24, 32, 40, 49, 53)
T_SLOT = 2.5
T_MOTION = 2.1
T_HOLD = 0.4
AFFINE_MOTION_TIME = 1.5
ENDPOINT_RESULT_DWELL = 1.0
T_TOTAL = 53.0
MODEL_STEP_TIME = 0.75
CONSTANT_STEP_TIME = 1.0
MAIN_ORIGIN = (-1.4, -2.2)
MAIN_SCALE = 2.8
AXIS_Y_MIN = -0.6
AXIS_X_RANGE = (-1.0, 2.2)
AXIS_Y_RANGE = (AXIS_Y_MIN, 2.0)

FIELD_X_COLUMNS = (-0.75, -0.25, 0.25, 0.75, 1.25, 1.75)
FIELD_X_ROWS = (-0.375, 0.075, 0.525, 0.975, 1.425)
FIELD_Y_COLUMNS = (-0.5, -0.08, 0.42, 0.92, 1.42, 1.92)
FIELD_Y_ROWS = (-0.15, 0.3, 0.75, 1.2, 1.65)
FIELD_X_BASES = tuple((x, y) for y in FIELD_X_ROWS for x in FIELD_X_COLUMNS)
FIELD_Y_BASES = tuple((x, y) for y in FIELD_Y_ROWS for x in FIELD_Y_COLUMNS)
FIELD_ARROW_SCALE = 0.34
AFFINE_FIELD_ARROW_SCALE = 0.115
FIELD_ARROW_WIDTH = 1.8
FIELD_STATIC_OPACITY = 0.42

LOCAL_VELOCITY_ARROW_SCALE = 0.13
LOCAL_VELOCITY_ARROW_WIDTH = 3.4
DOT_RADIUS = 0.09
ORIGIN_RING_RADIUS = 0.14

BRACKET_FIELD_COLUMNS = (-0.3, 0.3)
BRACKET_FIELD_ROWS = (0.15, 0.55, 0.95)
BRACKET_FIELD_BASES = tuple((x, y) for y in BRACKET_FIELD_ROWS for x in BRACKET_FIELD_COLUMNS)
BRACKET_ARROW_SCALE = 0.30
BRACKET_ARROW_WIDTH = 2.4

AXIS_GREY = "#66788D"
BLUE = "#1F6FB2"
ORANGE = "#E2701A"
MAGENTA = film_utils.MAGENTA
GOLD = "#B8860B"


def field_X(point: Sequence[float]) -> np.ndarray:  # noqa: N802
    """The constant field X=(1,0)."""
    del point
    return np.array([1.0, 0.0])


def field_Y(case: str, point: Sequence[float]) -> np.ndarray:  # noqa: N802
    """Y=(0,1) for A and Y=(1,1+x) for B."""
    if case == "constant":
        return np.array([0.0, 1.0])
    if case == "affine":
        return np.array([1.0, 1.0 + float(point[0])])
    raise ValueError(f"Unknown field case: {case}")


def signed_field(case: str, step: int, point: Sequence[float]) -> np.ndarray:
    if step == 0:
        return field_X(point)
    if step == 1:
        return field_Y(case, point)
    if step == 2:
        return -field_X(point)
    if step == 3:
        return -field_Y(case, point)
    raise ValueError(f"Step index must be 0..3, got {step}")


def flow_segment(case: str, step: int, start: Sequence[float], tau: float) -> np.ndarray:
    """Closed-form exact flow; tau is physical evolution time."""
    x, y = map(float, start)
    tau = float(tau)
    if case not in ("constant", "affine"):
        raise ValueError(f"Unknown field case: {case}")
    if step == 0:
        return np.array([x + tau, y])
    if step == 1:
        if case == "constant":
            return np.array([x, y + tau])
        return np.array([x + tau, y + (1.0 + x) * tau + 0.5 * tau * tau])
    if step == 2:
        return np.array([x - tau, y])
    if step == 3:
        if case == "constant":
            return np.array([x, y - tau])
        return np.array([x - tau, y - (1.0 + x) * tau + 0.5 * tau * tau])
    raise ValueError(f"Step index must be 0..3, got {step}")


def flow_velocity(case: str, step: int, start: Sequence[float], tau: float) -> np.ndarray:
    """Exact derivative of the segment flow, equal to the signed field."""
    point = flow_segment(case, step, start, tau)
    return signed_field(case, step, point)


def probe_field_Y(case: str, point: Sequence[float]) -> np.ndarray:
    """Positive sampled Y value, independent of the signed step control."""
    return field_Y(case, point)

def case_step_time(case: str) -> float:
    if case == "constant":
        return CONSTANT_STEP_TIME
    if case == "affine":
        return MODEL_STEP_TIME
    raise ValueError(f"Unknown field case: {case}")


def flow_keyframes(case: str, step_time: float) -> tuple[tuple[float, float], ...]:
    """Exact endpoints of +X,+Y,-X,-Y at the specified model time."""
    if case not in ("constant", "affine"):
        raise ValueError(f"Unknown field case: {case}")
    point = np.array([0.0, 0.0])
    points = [tuple(point)]
    for step in range(4):
        point = flow_segment(case, step, point, step_time)
        points.append(tuple(point))
    return tuple(tuple(float(value) for value in point) for point in points)


def model_position(case: str, step: int, progress: float,
                   start_point: Sequence[float] | None = None) -> np.ndarray:
    """Exact state at normalized progress from the step's explicit start."""
    step_time = case_step_time(case)
    start = (flow_keyframes(case, step_time)[step] if start_point is None
             else start_point)
    return flow_segment(case, step, start, step_time * float(np.clip(progress, 0.0, 1.0)))

def lie_bracket_at_origin(case: str) -> np.ndarray:
    if case == "constant":
        return np.array([0.0, 0.0])
    if case == "affine":
        return np.array([0.0, 1.0])
    raise ValueError(f"Unknown field case: {case}")


def net_displacement(case: str, step_time: float) -> np.ndarray:
    points = flow_keyframes(case, step_time)
    return np.asarray(points[-1]) - np.asarray(points[0])


def assert_scene_time(scene: Scene, expected: float) -> None:
    if abs(scene.time - expected) > 1e-6:
        raise AssertionError(f"scene time expected {expected:.3f}s, got {scene.time:.3f}s")


def map_point(point: Sequence[float], origin: Sequence[float], scale: float) -> np.ndarray:
    return np.array([origin[0] + scale * point[0], origin[1] + scale * point[1], 0.0])


def smooth_unit(value: float) -> float:
    value = float(np.clip(value, 0.0, 1.0))
    return value * value * (3.0 - 2.0 * value)


def make_arrow(
    start: Sequence[float],
    end: Sequence[float],
    color: str,
    stroke_width: float = 1.5,
    opacity: float = 1.0,
    tip_ratio: float = 0.28,
) -> Arrow:
    return Arrow(
        np.asarray(start),
        np.asarray(end),
        buff=0.0,
        color=color,
        stroke_width=stroke_width,
        max_tip_length_to_length_ratio=tip_ratio,
    ).set_opacity(opacity)




def build_axes(
    origin: Sequence[float],
    scale: float,
    x_range=AXIS_X_RANGE,
    y_range=AXIS_Y_RANGE,
) -> VGroup:
    axes = VGroup(
        Line(map_point((x_range[0], 0), origin, scale), map_point((x_range[1], 0), origin, scale),
             color=AXIS_GREY, stroke_width=1.5),
        Line(map_point((0, y_range[0]), origin, scale), map_point((0, y_range[1]), origin, scale),
             color=AXIS_GREY, stroke_width=1.5),
    )
    axes.set_z_index(1)
    return axes


def build_labeled_axes(origin: Sequence[float], scale: float) -> VGroup:
    """Positive arrowed axes followed by in-frame x1, x2, and origin labels."""
    x_axis = Arrow(map_point((AXIS_X_RANGE[0], 0), origin, scale),
                   map_point((AXIS_X_RANGE[1], 0), origin, scale),
                   buff=0, color=AXIS_GREY, stroke_width=1.5,
                   max_tip_length_to_length_ratio=0.04)
    y_axis = Arrow(map_point((0, AXIS_Y_MIN), origin, scale),
                   map_point((0, AXIS_Y_RANGE[1]), origin, scale),
                   buff=0, color=AXIS_GREY, stroke_width=1.5,
                   max_tip_length_to_length_ratio=0.04)
    labels = VGroup(
        MathTex("x_1", color=AXIS_GREY).scale(0.38).move_to(
            map_point((AXIS_X_RANGE[1] - 0.20, -0.16), origin, scale)),
        MathTex("x_2", color=AXIS_GREY).scale(0.38).move_to(
            map_point((-0.19, AXIS_Y_RANGE[1] - 0.20), origin, scale)),
        MathTex("0", color=AXIS_GREY).scale(0.34).move_to(
            map_point((-0.18, -0.18), origin, scale)),
    )
    result = VGroup(x_axis, y_axis, *labels)
    result.set_z_index(1)
    return result


def build_field_x(
    origin: Sequence[float], scale: float, opacity: float = FIELD_STATIC_OPACITY
) -> VGroup:
    """A fixed 6×5 grid of positive X arrows, staggered from the Y grid."""
    arrows = []
    for point in FIELD_X_BASES:
        start = map_point(point, origin, scale)
        vector = field_X(point)
        end = start + FIELD_ARROW_SCALE * np.array([vector[0], vector[1], 0.0])
        arrow = make_arrow(start, end, BLUE, FIELD_ARROW_WIDTH, opacity, tip_ratio=0.34)
        arrow.set_z_index(0)
        arrows.append(arrow)
    return VGroup(*arrows)


def build_field_y(
    case: str, origin: Sequence[float], scale: float, opacity: float = FIELD_STATIC_OPACITY
) -> VGroup:
    """A fixed 6×5 positive Y grid with unnormalized local field speed."""
    arrows = []
    for point in FIELD_Y_BASES:
        start = map_point(point, origin, scale)
        vector = field_Y(case, point)
        arrow_scale = AFFINE_FIELD_ARROW_SCALE if case == "affine" else FIELD_ARROW_SCALE
        end = start + arrow_scale * np.array([vector[0], vector[1], 0.0])
        arrow = make_arrow(start, end, ORANGE, FIELD_ARROW_WIDTH, opacity, tip_ratio=0.34)
        arrow.set_z_index(0)
        arrows.append(arrow)
    return VGroup(*arrows)


def build_state_dot(point: Sequence[float], origin: Sequence[float], scale: float) -> Dot:
    dot = Dot(map_point(point, origin, scale), radius=DOT_RADIUS, color=GOLD)
    dot.set_z_index(8)
    return dot


def build_origin_ring(origin: Sequence[float], scale: float) -> Circle:
    ring = Circle(radius=ORIGIN_RING_RADIUS, color=AXIS_GREY, stroke_width=2.0, fill_opacity=0.0)
    ring.move_to(map_point((0.0, 0.0), origin, scale))
    ring.set_z_index(5)
    return ring


def build_trajectory(
    case: str,
    origin: Sequence[float],
    scale: float,
    opacity: float = 0.0,
) -> VGroup:
    points = flow_keyframes(case, case_step_time(case))
    colors = (BLUE, ORANGE, BLUE, ORANGE)
    segments = []
    for index, color in enumerate(colors):
        segment = VMobject(color=color, stroke_width=3.5)
        segment.set_points_as_corners([map_point(points[index], origin, scale),
                                       map_point(points[index], origin, scale)])
        segment.set_stroke(opacity=opacity)
        segment.set_z_index(4)
        segments.append(segment)
    return VGroup(*segments)


def build_local_velocity_arrow(
    case: str,
    step: int,
    point: Sequence[float],
    origin: Sequence[float],
    scale: float,
    opacity: float = 1.0,
    length_multiplier: float = 1.0,
) -> Arrow:
    """Point-attached signed control velocity, preserving direction at any scale."""
    velocity = signed_field(case, step, point)
    speed = float(np.linalg.norm(velocity))
    if speed <= 0.0:
        raise ValueError("The local control arrow requires a nonzero field vector")
    length = scale * LOCAL_VELOCITY_ARROW_SCALE * speed * length_multiplier
    start = map_point(point, origin, scale)
    direction = np.array([velocity[0], velocity[1], 0.0]) / speed
    arrow = make_arrow(start, start + direction * length,
                       BLUE if step in (0, 2) else ORANGE,
                       LOCAL_VELOCITY_ARROW_WIDTH, opacity, tip_ratio=0.30)
    arrow.set_z_index(7)
    return arrow


def build_local_y_probe(
    case: str,
    point: Sequence[float],
    origin: Sequence[float],
    scale: float,
    opacity: float = 1.0,
    length_multiplier: float = 1.0,
) -> Arrow:
    """Positive-Y field sample attached to the state; never represents signed control."""
    value = probe_field_Y(case, point)
    start = map_point(point, origin, scale)
    end = start + scale * np.array([value[0], value[1], 0.0]) * LOCAL_VELOCITY_ARROW_SCALE * length_multiplier
    arrow = make_arrow(start, end, ORANGE, LOCAL_VELOCITY_ARROW_WIDTH, opacity, tip_ratio=0.30)
    arrow.set_z_index(7)
    return arrow
def bracket_field(point: Sequence[float]) -> np.ndarray:
    """Affine example's exact Lie-bracket field, constant on the sampled region."""
    del point
    return np.array([0.0, 1.0])


def build_bracket_field(origin: Sequence[float], scale: float) -> VGroup:
    arrows = []
    for point in BRACKET_FIELD_BASES:
        start = map_point(point, origin, scale)
        vector = bracket_field(point)
        end = start + scale * BRACKET_ARROW_SCALE * np.array([vector[0], vector[1], 0.0])
        arrow = make_arrow(start, end, MAGENTA, BRACKET_ARROW_WIDTH, 0.0, tip_ratio=0.30)
        arrow.set_z_index(2)
        arrows.append(arrow)
    return VGroup(*arrows)

class MovingFlowRig(VGroup):
    """One model-time tracker synchronizes the active trail, point, and positive-Y sample."""

    def __init__(self, case: str, origin: Sequence[float], scale: float, probe: Arrow) -> None:
        self.case = case
        self.origin = tuple(origin)
        self.scale = scale
        self.probe = probe
        self.probe_opacity = 0.0
        self.length_multiplier = 1.0
        self.path_segments = build_trajectory(case, origin, scale, opacity=0.0)
        self.local_velocity_arrow = build_local_velocity_arrow(case, 0, (0, 0), origin, scale, 0.0)
        self.dot = build_state_dot((0, 0), origin, scale)
        self.translated_probe = DashedLine(ORIGIN, RIGHT * 0.01, color=ORANGE, stroke_width=2.0)
        self.probe_difference = Arrow(ORIGIN, RIGHT * 0.01, color=MAGENTA, buff=0, stroke_width=2.0)
        self.translated_probe.set_opacity(0.0)
        self.probe_difference.set_opacity(0.0)
        super().__init__(self.path_segments, self.local_velocity_arrow, self.dot,
                         self.translated_probe, self.probe_difference)
        self.tracker: ValueTracker | None = None
        self.active_step = 0
        self.start_point = np.array([0.0, 0.0])
        self.add_updater(lambda _mob: self._update_motion())
    def replace_path_segments(self, case: str) -> None:
        self.remove(self.path_segments)
        self.path_segments = build_trajectory(case, self.origin, self.scale, opacity=0.0)
        self.submobjects.insert(0, self.path_segments)
        self.case = case

    def configure_step(self, case: str, step: int, tracker: ValueTracker,
                       start_point: Sequence[float] | None = None) -> None:
        self.case, self.active_step = case, step
        self.start_point = np.asarray(
            flow_keyframes(case, case_step_time(case))[step] if start_point is None else start_point,
            dtype=float)
        self.tracker = tracker
        self._update_motion()
    def _update_motion(self) -> None:
        if self.tracker is None:
            return
        progress = float(np.clip(self.tracker.get_value(), 0.0, 1.0))
        point = model_position(self.case, self.active_step, progress, self.start_point)
        segment = self.path_segments[self.active_step]
        if progress > 0.0:
            samples = [flow_segment(self.case, self.active_step, self.start_point,
                                    case_step_time(self.case) * u)
                       for u in np.linspace(0.0, progress, max(2, int(40 * progress) + 1))]
            segment.set_points_as_corners([map_point(sample, self.origin, self.scale) for sample in samples])
            segment.set_stroke(opacity=0.90, width=3.5)
        else:
            segment.set_stroke(opacity=0.0, width=3.5)
        control_opacity = 1.0 if self.case == "affine" else 0.0
        self.local_velocity_arrow.become(build_local_velocity_arrow(
            self.case, self.active_step, point, self.origin, self.scale, control_opacity,
            self.length_multiplier))
        end = map_point(point, self.origin, self.scale)
        self.dot.move_to(end)
        self.probe.become(build_local_y_probe(
            self.case, point, self.origin, self.scale,
            opacity=self.probe_opacity, length_multiplier=self.length_multiplier))
        if self.case == "affine" and self.active_step in (0, 1):
            ref_start = end
            ref_end = ref_start + self.scale * LOCAL_VELOCITY_ARROW_SCALE * self.length_multiplier * np.array([
                *field_Y("affine", (0.0, 0.0)), 0.0])
            self.translated_probe.become(DashedLine(ref_start, ref_end, color=ORANGE, stroke_width=2.0).set_opacity(0.48))
            actual_tip = self.probe.get_end()
            self.probe_difference.become(Arrow(ref_end, actual_tip, color=MAGENTA, buff=0, stroke_width=2.4,
                                               max_tip_length_to_length_ratio=0.25))
            self.translated_probe.set_opacity(0.48)
            self.probe_difference.set_opacity(0.8)
        else:
            self.translated_probe.set_opacity(0.0)
            self.probe_difference.set_opacity(0.0)

    def finish_step(self) -> None:
        self._update_motion()
        self.tracker = None
        self.local_velocity_arrow.set_opacity(0.0)

def build_residual_arrow(origin: Sequence[float], scale: float) -> Arrow:
    start = map_point((0.0, 0.0), origin, scale)
    terminal = map_point(flow_keyframes("affine", MODEL_STEP_TIME)[-1], origin, scale)
    arrow = make_arrow(start, terminal, MAGENTA, 6.0, 1.0, tip_ratio=0.36)
    arrow.set_z_index(6)
    return arrow


def build_local_annotation(expression: str, anchor: Sequence[float],
                           offset: Sequence[float], color: str, scale: float = 0.30) -> MathTex:
    """Place a compact formula at a model-space anchor plus offset."""
    annotation = MathTex(expression, color=color).scale(scale)
    annotation.move_to(map_point((float(anchor[0]) + float(offset[0]),
                                  float(anchor[1]) + float(offset[1])),
                                 MAIN_ORIGIN, MAIN_SCALE))
    return annotation

def build_half_time_progress_label(dot: Dot) -> MathTex:
    """Build the half-time marker label and keep it attached to its moving dot."""
    label = MathTex(r"t/2", color=GOLD).scale(0.20)
    label.add_updater(lambda mob: mob.next_to(dot, UP + RIGHT, buff=0.04))
    label.update(0)
    return label




class LieBracketFourStepMotion(Scene):
    """Single-panel 53-second exact-flow illustration, frozen after its final composition."""

    def construct(self) -> None:
        self.camera.frame_width = FRAME_WIDTH
        self.camera.frame_height = FRAME_HEIGHT
        self.camera.frame_center = CAMERA_CENTER
        self.initialize_main_geometry()
        self.part_a()
        assert_scene_time(self, PART_BOUNDARIES[1])
        self.part_b()
        assert_scene_time(self, PART_BOUNDARIES[2])
        self.part_c()
        assert_scene_time(self, PART_BOUNDARIES[5])
        self.part_d()
        assert_scene_time(self, PART_BOUNDARIES[6])
        self.part_e()
        assert_scene_time(self, T_TOTAL)

    def initialize_main_geometry(self) -> None:
        self.axes = build_axes(MAIN_ORIGIN, MAIN_SCALE)
        self.axes.set_opacity(0.28)
        self.field_x = build_field_x(MAIN_ORIGIN, MAIN_SCALE, opacity=0.0)
        self.field_y = build_field_y("constant", MAIN_ORIGIN, MAIN_SCALE, opacity=0.0)
        self.origin_ring = build_origin_ring(MAIN_ORIGIN, MAIN_SCALE)
        self.origin_ring.set_stroke(opacity=0.0)
        self.probe = build_local_y_probe("constant", (0, 0), MAIN_ORIGIN, MAIN_SCALE, 0.0)
        self.rig = MovingFlowRig("constant", MAIN_ORIGIN, MAIN_SCALE, self.probe)
        self.add(self.axes, self.field_x, self.field_y, self.origin_ring, self.rig, self.probe)

    def part_a(self) -> None:
        self.play(self.axes.animate.set_opacity(0.42),
                  self.field_x.animate.set_opacity(FIELD_STATIC_OPACITY),
                  self.field_y.animate.set_opacity(FIELD_STATIC_OPACITY),
                  self.origin_ring.animate.set_stroke(opacity=0.62),
                  self.rig.dot.animate.set_opacity(1.0), run_time=2.0, rate_func=linear)
        self.run_steps("constant", 2.0)
        self.wait(2.0)

    def run_steps(self, case: str, video_start: float, steps: Sequence[int] = (0, 1, 2, 3)) -> None:
        if self.rig.case != case:
            self.rig.replace_path_segments(case)
        step_time = case_step_time(case)
        for offset, step in enumerate(steps):
            assert_scene_time(self, video_start + offset * T_SLOT)
            tracker = ValueTracker(0.0)
            self.rig.configure_step(case, step, tracker)
            if case == "constant":
                self.add(tracker)
                self.play(tracker.animate.set_value(1.0), run_time=T_MOTION, rate_func=linear)
                self.rig.finish_step()
                self.remove(tracker)
                self.wait(T_HOLD)
                continue
            decorations = VGroup()
            time_ring = always_redraw(
                lambda: Arc(radius=0.22, start_angle=PI / 2,
                            angle=-TAU * float(tracker.get_value()), color=AXIS_GREY,
                            stroke_width=2.0).move_to(self.rig.dot.get_center()))
            start_label, end_label = MathTex("0", color=AXIS_GREY), MathTex("t", color=AXIS_GREY)
            start_label.scale(0.26).add_updater(
                lambda mob: mob.move_to(self.rig.dot.get_center() + 0.22 * DOWN + 0.13 * LEFT))
            end_label.scale(0.26).add_updater(
                lambda mob: mob.move_to(self.rig.dot.get_center() + 0.22 * DOWN + 0.13 * RIGHT))
            start_point = np.asarray(flow_keyframes(case, step_time)[step])
            endpoint = flow_segment(case, step, start_point, step_time)
            marks = VGroup(*[
                Dot(map_point(flow_segment(case, step, start_point, step_time * j / 4),
                              MAIN_ORIGIN, MAIN_SCALE), radius=0.035, color=GOLD)
                for j in range(5)])
            phi = MathTex((r"\varphi_s^X", r"\varphi_s^Y", r"\varphi_{-s}^X",
                           r"\varphi_{-s}^Y")[step], color=AXIS_GREY).scale(0.38)

            phi_direction = (UP, UP + LEFT, UP, UP + RIGHT)[step]
            phi.add_updater(
                lambda mob, direction=phi_direction:
                mob.next_to(self.rig.dot, direction, buff=0.34))
            decorations.add(time_ring, start_label, end_label, marks, phi)
            if step == 0:
                anchor = (np.asarray(self.rig.probe_difference.get_center()[:2])
                          - np.asarray(MAIN_ORIGIN)) / MAIN_SCALE
                difference = build_local_annotation(r"\Delta Y=(0,s)", anchor,
                                                    (0.0, 0.12), MAGENTA, 0.34)
                difference.add_updater(
                    lambda mob: mob.next_to(self.rig.probe_difference, UP, buff=0.08))
                decorations.add(difference)
            self.add(*decorations, tracker)
            self.play(tracker.animate.set_value(1.0), run_time=AFFINE_MOTION_TIME, rate_func=linear)
            self.rig.finish_step()
            self.remove(tracker)
            phi.clear_updaters()
            self.remove(phi)
            result_offset = ((-0.35, 0.25) if step == 1 else (0.12, 0.14))
            result = build_local_annotation(
                (r"p_1=(0.75,0)", r"p_2=(1.5,1.59375)",
                 r"p_3=(0.75,1.59375)", r"p_4=(0,0.5625)")[step],
                endpoint, result_offset, BLUE if step in (0, 2) else ORANGE, 0.31)
            self.add(result)
            if step == 0:
                difference.clear_updaters()
                self.remove(difference)
                final_difference = build_local_annotation(
                    r"\Delta Y=t[X,Y]", (0.0, 0.8), (0.35, 0.05), MAGENTA, 0.34)
                final_difference.next_to(self.rig.probe_difference, RIGHT, buff=0.12)
                self.add(final_difference)
                self.wait(ENDPOINT_RESULT_DWELL)
                self.remove(final_difference)
            else:
                self.wait(ENDPOINT_RESULT_DWELL)
            self.remove(result, time_ring, start_label, end_label, marks)
    def part_b(self) -> None:
        affine_field = build_field_y("affine", MAIN_ORIGIN, MAIN_SCALE, opacity=FIELD_STATIC_OPACITY)
        affine_probe = build_local_y_probe(
            "affine", (0.0, 0.0), MAIN_ORIGIN, MAIN_SCALE, opacity=1.0)
        self.play(Transform(self.field_y, affine_field),
                  Transform(self.probe, affine_probe),
                  self.rig.dot.animate.move_to(map_point((0, 0), MAIN_ORIGIN, MAIN_SCALE)),
                  self.rig.path_segments.animate.set_opacity(0.0),
                  run_time=3.0, rate_func=smooth)
        self.rig.probe_opacity = 1.0
        self.rig.probe.become(build_local_y_probe(
            "affine", (0.0, 0.0), MAIN_ORIGIN, MAIN_SCALE, opacity=1.0))
        self.rig.replace_path_segments("affine")
        self.axes.set_opacity(0.0)
        self.labeled_axes = build_labeled_axes(MAIN_ORIGIN, MAIN_SCALE)
        self.labeled_axes.set_opacity(0.6)
        self.add(self.labeled_axes)
        self.wait(1.0)

    def animate_exact_step(self, dot: Dot, trail: VMobject, case: str, step: int,
                           start: Sequence[float], step_time: float,
                           run_time: float, color: str) -> np.ndarray:
        tracker = ValueTracker(0.0)
        trail.set_stroke(color=color, opacity=0.62, width=3.2)

        def update_trail(mob: VMobject) -> None:
            progress = float(np.clip(tracker.get_value(), 0.0, 1.0))
            times = np.linspace(0.0, step_time * progress,
                                max(2, int(40 * progress) + 1))
            positions = [flow_segment(case, step, start, tau) for tau in times]
            mob.set_points_as_corners([map_point(point, MAIN_ORIGIN, MAIN_SCALE)
                                       for point in positions])
            dot.move_to(map_point(positions[-1], MAIN_ORIGIN, MAIN_SCALE))

        trail.add_updater(update_trail)
        self.add(tracker)
        self.play(tracker.animate.set_value(1.0), run_time=run_time, rate_func=linear)
        trail.remove_updater(update_trail)
        self.remove(tracker)
        return flow_segment(case, step, start, step_time)
    def part_c(self) -> None:
        self.field_x.set_opacity(0.12)
        self.field_y.set_opacity(0.12)
        self.rig.length_multiplier = 3.5
        self.rig._update_motion()
        self.run_steps("affine", 18.0, (0,))
        self.wait(3.5)
        self.field_x.set_opacity(FIELD_STATIC_OPACITY)
        self.field_y.set_opacity(FIELD_STATIC_OPACITY)
        self.rig.length_multiplier = 1.0
        self.rig._update_motion()
        self.run_steps("affine", 24.0, (1,))
        p0 = np.array([0.0, 0.0])
        p_xy = np.asarray(flow_keyframes("affine", MODEL_STEP_TIME)[2])
        aux_dot = Dot(map_point(p0, MAIN_ORIGIN, MAIN_SCALE),
                      radius=0.07, color="#707070").set_opacity(0.65)
        trail_y = VMobject(color="#707070", stroke_width=3.2)
        trail_x = VMobject(color="#707070", stroke_width=3.2)
        self.add(aux_dot, trail_y, trail_x)
        flow_y = MathTex(r"\varphi_s^Y", color=AXIS_GREY).scale(0.34)
        flow_y.add_updater(lambda mob: mob.next_to(aux_dot, UP + RIGHT, buff=0.1))
        self.add(flow_y)
        aux_after_y = self.animate_exact_step(
            aux_dot, trail_y, "affine", 1, p0, MODEL_STEP_TIME, 1.1, "#707070")
        flow_y.clear_updaters()
        self.remove(flow_y)
        q1_formula = build_local_annotation(
            r"q_1=(0.75,1.03125)", aux_after_y, (0.12, 0.12), ORANGE, 0.30)
        self.add(q1_formula)
        self.wait(0.2)
        self.remove(q1_formula)
        flow_x = MathTex(r"\varphi_s^X", color=AXIS_GREY).scale(0.34)
        flow_x.add_updater(lambda mob: mob.next_to(aux_dot, UP + RIGHT, buff=0.1))
        self.add(flow_x)
        aux_end = self.animate_exact_step(
            aux_dot, trail_x, "affine", 0, aux_after_y, MODEL_STEP_TIME, 1.1, "#707070")
        flow_x.clear_updaters()
        self.remove(flow_x)
        pyx_formula = build_local_annotation(
            r"p_{YX}=(1.5,1.03125)", aux_end, (0.12, 0.12), ORANGE, 0.30)
        self.add(pyx_formula)
        self.wait(0.2)
        self.remove(pyx_formula)
        endpoint_arrow = Arrow(map_point(aux_end, MAIN_ORIGIN, MAIN_SCALE),
                               map_point(p_xy, MAIN_ORIGIN, MAIN_SCALE),
                               color=MAGENTA, buff=0, stroke_width=2.5,
                               max_tip_length_to_length_ratio=0.2)
        endpoint_marks = VGroup(
            Dot(map_point(aux_end, MAIN_ORIGIN, MAIN_SCALE), radius=0.07, color=GOLD),
            Dot(map_point(p_xy, MAIN_ORIGIN, MAIN_SCALE), radius=0.07, color=GOLD),
        )
        xy_tag = build_local_annotation(r"XY", p_xy, (0.1, 0.12), BLUE, 0.34)
        yx_tag = build_local_annotation(r"YX", aux_end, (0.1, -0.13), ORANGE, 0.34)
        difference_tag = build_local_annotation(
            r"\Delta p_{XY-YX}=(0,t^2)", tuple((np.asarray(p_xy) + aux_end) / 2),
            (0.20, 0.08), MAGENTA, 0.31)
        self.add(endpoint_arrow, endpoint_marks, xy_tag, yx_tag, difference_tag)
        self.wait(1.0)
        self.play(FadeOut(aux_dot), FadeOut(trail_y), FadeOut(trail_x),
                  FadeOut(endpoint_arrow), FadeOut(endpoint_marks),
                  FadeOut(xy_tag), FadeOut(yx_tag), FadeOut(difference_tag),
                  run_time=1.0, rate_func=linear)
        self.wait(0.9)
        self.run_steps("affine", 32.0, (2, 3))
        self.wait(3.0)

    def part_d(self) -> None:
        half_time = MODEL_STEP_TIME / 2
        half_dot = Dot(map_point((0.0, 0.0), MAIN_ORIGIN, MAIN_SCALE),
                       radius=DOT_RADIUS * 0.8, color=GOLD)
        progress_label = build_half_time_progress_label(half_dot)
        full_time_label = build_local_annotation(
            r"t", flow_keyframes("affine", MODEL_STEP_TIME)[-1],
            (0.3, 0.20), GOLD, 0.24)
        self.add(half_dot, progress_label, full_time_label)

        point = np.array([0.0, 0.0])
        half_trails = []
        for step in range(4):
            trail = VMobject(color=GOLD, stroke_width=2.4).set_opacity(0.78)
            self.add(trail)
            point = self.animate_exact_step(
                half_dot, trail, "affine", step, point, half_time, 1.0, GOLD)
            half_trails.append(trail)
        self.wait(0.6)
        self.residual = build_residual_arrow(MAIN_ORIGIN, MAIN_SCALE)
        quarter_arrow = Arrow(
            map_point((0.0, 0.0), MAIN_ORIGIN, MAIN_SCALE),
            map_point(point, MAIN_ORIGIN, MAIN_SCALE),
            color=GOLD, buff=0, stroke_width=3.0,
            max_tip_length_to_length_ratio=0.28)
        self.add(self.residual, quarter_arrow)
        self.play(GrowArrow(self.residual), GrowArrow(quarter_arrow),
                  run_time=1.2, rate_func=linear)
        p4_label = build_local_annotation(
            r"p_4=(0,t^2)", flow_keyframes("affine", MODEL_STEP_TIME)[-1],
            (-0.2, 0.16), BLUE, 0.30)
        displacement_label = build_local_annotation(
            r"\Delta p(t)=(0,t^2)", flow_keyframes("affine", MODEL_STEP_TIME)[-1],
            (0.35, -0.06), MAGENTA, 0.30)
        self.add(p4_label, displacement_label)
        half_relation = build_local_annotation(
            r"\Delta p(t/2)=\tfrac14\Delta p(t)", (0.0, 0.14), (0.2, 0.1), GOLD, 0.30)
        half_relation.next_to(quarter_arrow, RIGHT, buff=0.12)
        self.add(half_relation)
        self.wait(1.0)
        progress_label.clear_updaters()
        self.play(FadeOut(half_dot), FadeOut(progress_label), FadeOut(full_time_label),
                  FadeOut(VGroup(*half_trails)), FadeOut(half_relation),
                  FadeOut(p4_label), FadeOut(displacement_label),
                  FadeOut(quarter_arrow), run_time=0.3, rate_func=linear)
        self.bracket_arrows = build_bracket_field(MAIN_ORIGIN, MAIN_SCALE)
        self.add(self.bracket_arrows)
        limit_label = MathTex(
            r"[X,Y](p_0)=\lim_{t\to0}\frac{\Delta p(t)}{t^2}", color=MAGENTA).scale(0.30)
        limit_label.move_to(map_point((-0.55, 1.35), MAIN_ORIGIN, MAIN_SCALE))
        self.add(limit_label)
        self.play(*[arrow.animate.set_opacity(0.62) for arrow in self.bracket_arrows],
                  run_time=1.5, rate_func=smooth)
        final_label = build_local_annotation(r"[X,Y]=(0,1)", (-0.55, 1.35),
                                             (0.0, 0.0), MAGENTA, 0.34)
        self.play(Transform(limit_label, final_label), run_time=0.4, rate_func=smooth)
        self.bracket_label = limit_label

    def part_e(self) -> None:
        self.rig.tracker = None
        self.rig.clear_updaters()
        self.rig.local_velocity_arrow.set_opacity(0.0)
        self.wait(4.0)
