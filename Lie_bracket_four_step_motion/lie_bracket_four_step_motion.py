"""Lie-bracket teaching scene with exact flows and active-field motion."""
from __future__ import annotations

import os
from collections.abc import Sequence

import numpy as np
from manim import *  # noqa: F403

WHITE_PAGE = "#FFFFFF"
PREVIEW = os.environ.get("LIE_BRACKET_PREVIEW", "0") == "1"
if PREVIEW:
    config.pixel_width, config.pixel_height, config.frame_rate = 960, 540, 15
else:
    config.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, 30

FRAME_WIDTH = 14.222222222222
FRAME_HEIGHT = FRAME_WIDTH * config.pixel_height / config.pixel_width
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT
config.background_color = WHITE_PAGE
CAMERA_CENTER = np.array([0.0, 0.0, 0.0])
PX_PER_UNIT_X = config.pixel_width / FRAME_WIDTH
PX_PER_UNIT_Y = config.pixel_height / FRAME_HEIGHT

PART_BOUNDARIES = (0, 3, 15, 20, 23, 35, 40, 45, 50)
T_SLOT = 3.0
T_MOTION = 2.6
T_HOLD = 0.4
T_TOTAL = 50.0
MODEL_STEP_TIME = 1.0
MAIN_ORIGIN = (-1.4, -2.2)
MAIN_SCALE = 2.8
PART_C_SCALE = 1.55
PART_C_LEFT_ORIGIN = (-3.68, -1.0)
PART_C_RIGHT_ORIGIN = (1.82, -1.0)
AXIS_Y_MIN = -0.6
AXIS_X_RANGE = (-1.0, 2.2)
AXIS_Y_RANGE = (AXIS_Y_MIN, 2.0)

FIELD_X_COLUMNS = (-0.75, -0.25, 0.25, 0.75, 1.25, 1.75)
FIELD_X_ROWS = (-0.375, 0.075, 0.525, 0.975, 1.425)
FIELD_Y_COLUMNS = (-0.5, 0.0, 0.5, 1.0, 1.5, 2.0)
FIELD_Y_ROWS = (-0.15, 0.3, 0.75, 1.2, 1.65)
FIELD_X_BASES = tuple((x, y) for y in FIELD_X_ROWS for x in FIELD_X_COLUMNS)
FIELD_Y_BASES = tuple((x, y) for y in FIELD_Y_ROWS for x in FIELD_Y_COLUMNS)
FIELD_ARROW_SCALE = 0.34
FIELD_ARROW_WIDTH = 1.8
FIELD_ACTIVE_OPACITY = 0.68
FIELD_INACTIVE_OPACITY = 0.15
FIELD_STATIC_OPACITY = 0.42
FIELD_LOCAL_BOOST = 0.07
FIELD_LOCAL_RADIUS = 1.25

LOCAL_VELOCITY_ARROW_SCALE = 0.42
LOCAL_VELOCITY_ARROW_MAX = 1.2
LOCAL_VELOCITY_ARROW_WIDTH = 3.4
DOT_RADIUS = 0.09
ORIGIN_RING_RADIUS = 0.14

FLOW_TRACER_GLOBAL_COUNT = 10
FLOW_TRACER_LOCAL_COUNT = 4
FLOW_TRACER_CYCLE = 0.42
FLOW_TRACER_LIFE = 0.22
FLOW_TRACER_FADE = 0.045
FLOW_TRACER_LENGTH = 0.12
FLOW_TRACER_GLOBAL_OPACITY = 0.96
FLOW_TRACER_LOCAL_OPACITY = 0.98
FLOW_TRACER_GLOBAL_SEEDS = (
    (-0.5, -0.15), (0.5, -0.15), (1.5, -0.15),
    (-0.5, 0.45), (0.5, 0.45), (1.5, 0.45),
    (-0.5, 1.05), (0.5, 1.05), (1.5, 1.05), (2.0, 1.5),
)
FLOW_TRACER_LOCAL_OFFSETS = ((-0.16, 0.0), (0.16, 0.0), (0.0, -0.16), (0.0, 0.16))

AXIS_GREY = "#66788D"
BLUE = "#1F6FB2"
ORANGE = "#E2701A"
MAGENTA = "#C026A7"
GOLD = "#B8860B"


def field_X(point: Sequence[float]) -> np.ndarray:  # noqa: N802
    """The constant field X=(1,0)."""
    del point
    return np.array([1.0, 0.0])


def field_Y(case: str, point: Sequence[float]) -> np.ndarray:  # noqa: N802
    """Y=(0,1) for A and Y=(0,1+0.6*x) for B."""
    if case == "constant":
        return np.array([0.0, 1.0])
    if case == "affine":
        return np.array([0.0, 1.0 + 0.6 * float(point[0])])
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
    """Closed-form exact flow; each active segment has constant velocity."""
    x, y = map(float, start)
    tau = float(tau)
    if case not in ("constant", "affine"):
        raise ValueError(f"Unknown field case: {case}")
    if step == 0:
        return np.array([x + tau, y])
    if step == 1:
        return np.array([x, y + tau * field_Y(case, (x, y))[1]])
    if step == 2:
        return np.array([x - tau, y])
    if step == 3:
        return np.array([x, y - tau * field_Y(case, (x, y))[1]])
    raise ValueError(f"Step index must be 0..3, got {step}")


def flow_velocity(case: str, step: int, start: Sequence[float], tau: float) -> np.ndarray:
    """Exact derivative of the segment flow, equal to the signed field."""
    point = flow_segment(case, step, start, tau)
    return signed_field(case, step, point)


def tracer_position(case: str, step: int, start: Sequence[float], elapsed: float) -> np.ndarray:
    """Exact particle position under the currently signed control field."""
    return flow_segment(case, step, start, elapsed)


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


def model_position(case: str, step: int, progress: float) -> np.ndarray:
    """Exact state at normalized progress through one unit of model time."""
    points = flow_keyframes(case, MODEL_STEP_TIME)
    return flow_segment(case, step, points[step], float(np.clip(progress, 0.0, 1.0)))


def lie_bracket_at_origin(case: str) -> np.ndarray:
    if case == "constant":
        return np.array([0.0, 0.0])
    if case == "affine":
        return np.array([0.0, 0.6])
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
        end = start + FIELD_ARROW_SCALE * np.array([vector[0], vector[1], 0.0])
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
    """Preallocated exact path segments; every future edge starts invisible."""
    points = flow_keyframes(case, MODEL_STEP_TIME)
    colors = (BLUE, ORANGE, BLUE, ORANGE)
    segments = []
    for index, color in enumerate(colors):
        segment = Line(
            map_point(points[index], origin, scale),
            map_point(points[index + 1], origin, scale),
            color=color,
            stroke_width=3.5,
        )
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
) -> Arrow:
    """Exact point-attached signed velocity arrow with common speed scale."""
    velocity = signed_field(case, step, point)
    speed = float(np.linalg.norm(velocity))
    if speed <= 0.0:
        raise ValueError("The local control arrow requires a nonzero field vector")
    length = min(LOCAL_VELOCITY_ARROW_SCALE * speed, LOCAL_VELOCITY_ARROW_MAX)
    start = map_point(point, origin, scale)
    direction = np.array([velocity[0], velocity[1], 0.0]) / speed
    end = start + direction * length
    arrow = make_arrow(start, end, BLUE if step in (0, 2) else ORANGE,
                       LOCAL_VELOCITY_ARROW_WIDTH, opacity, tip_ratio=0.30)
    arrow.set_z_index(7)
    return arrow


def local_opacity(
    bases: Sequence[Sequence[float]],
    point: Sequence[float],
    base_opacity: float,
    transition: float,
    boost: float = 0.0,
) -> list[float]:
    point_array = np.asarray(point, dtype=float)
    opacities = []
    for base in bases:
        distance = float(np.linalg.norm(np.asarray(base, dtype=float) - point_array))
        remaining = max(0.0, 1.0 - distance / FIELD_LOCAL_RADIUS)
        weight = remaining * remaining * (3.0 - 2.0 * remaining)
        opacities.append(float(np.clip(base_opacity + boost * weight * transition, 0.0, 1.0)))
    return opacities


class FlowTracers(VGroup):
    """Small preallocated pool of short, exact-flow line tracers."""

    def __init__(self, origin: Sequence[float], scale: float) -> None:
        self.origin = tuple(origin)
        self.scale = scale
        self.global_tracers = VGroup(*[
            Line(ORIGIN, RIGHT * 0.1, color=BLUE, stroke_width=3.2).set_opacity(0.0)
            for _ in range(FLOW_TRACER_GLOBAL_COUNT)
        ])
        self.local_tracers = VGroup(*[
            Line(ORIGIN, RIGHT * 0.1, color=BLUE, stroke_width=3.2).set_opacity(0.0)
            for _ in range(FLOW_TRACER_LOCAL_COUNT)
        ])
        super().__init__(self.global_tracers, self.local_tracers)
        self.all_tracers = [*self.global_tracers, *self.local_tracers]
        self.active = False
        self.case = "constant"
        self.step = 0
        self.seeds: list[np.ndarray] = []
        self.phase_offsets: list[float] = []
        self.max_opacities: list[float] = []
        self.colors: list[str] = []
        self.set_z_index(2)

    def configure(
        self,
        case: str,
        step: int,
        state: Sequence[float],
        origin: Sequence[float],
        scale: float,
    ) -> None:
        self.case = case
        self.step = step
        self.origin = tuple(origin)
        self.scale = scale
        self.seeds = [np.asarray(seed, dtype=float) for seed in FLOW_TRACER_GLOBAL_SEEDS]
        self.seeds.extend(
            np.asarray(state, dtype=float) + np.asarray(offset, dtype=float)
            for offset in FLOW_TRACER_LOCAL_OFFSETS
        )
        count = len(self.all_tracers)
        self.phase_offsets = [index * FLOW_TRACER_CYCLE / count for index in range(count)]
        self.max_opacities = (
            [FLOW_TRACER_GLOBAL_OPACITY] * FLOW_TRACER_GLOBAL_COUNT
            + [FLOW_TRACER_LOCAL_OPACITY] * FLOW_TRACER_LOCAL_COUNT
        )
        self.colors = [BLUE if step in (0, 2) else ORANGE] * count
        for line, color in zip(self.all_tracers, self.colors):
            line.set_color(color)
            line.set_opacity(0.0)
        self.active = True

    def update_progress(self, progress: float) -> None:
        if not self.active:
            return
        progress = float(np.clip(progress, 0.0, 1.0))
        motion_gate = min(smooth_unit(progress / 0.06), smooth_unit((1.0 - progress) / 0.05))
        for index, line in enumerate(self.all_tracers):
            phase = (progress + self.phase_offsets[index]) % FLOW_TRACER_CYCLE
            if phase >= FLOW_TRACER_LIFE:
                line.set_opacity(0.0)
                continue
            fade_in = smooth_unit(phase / FLOW_TRACER_FADE)
            fade_out = smooth_unit((FLOW_TRACER_LIFE - phase) / FLOW_TRACER_FADE)
            opacity = self.max_opacities[index] * motion_gate * min(fade_in, fade_out)
            if opacity <= 1e-5:
                line.set_opacity(0.0)
                continue
            seed = self.seeds[index]
            position = tracer_position(self.case, self.step, seed, phase)
            velocity = signed_field(self.case, self.step, position)
            speed = float(np.linalg.norm(velocity))
            unit_velocity = velocity / speed
            start = position - FLOW_TRACER_LENGTH * unit_velocity
            line.put_start_and_end_on(
                map_point(start, self.origin, self.scale),
                map_point(position, self.origin, self.scale),
            )
            line.set_opacity(float(opacity))

    def deactivate(self) -> None:
        self.active = False
        for line in self.all_tracers:
            line.set_opacity(0.0)


class MovingFlowRig(VGroup):
    """One ordered Cairo updater owns the active trail, local arrow, and state dot."""

    def __init__(
        self,
        case: str,
        origin: Sequence[float],
        scale: float,
        field_x: VGroup,
        field_y: VGroup,
        tracers: FlowTracers,
    ) -> None:
        self.case = case
        self.origin = tuple(origin)
        self.scale = scale
        self.field_x = field_x
        self.field_y = field_y
        self.tracers = tracers
        self.path_segments = build_trajectory(case, origin, scale, opacity=0.0)
        self.local_velocity_arrow = build_local_velocity_arrow(
            case, 0, (0.0, 0.0), origin, scale, opacity=0.0
        )
        self.dot = build_state_dot((0.0, 0.0), origin, scale)
        self.dot.set_z_index(8)
        super().__init__(self.path_segments, self.local_velocity_arrow, self.dot)
        self.tracker: ValueTracker | None = None
        self.active_step = 0
        self.start_point = np.array([0.0, 0.0])
        self.path_segments.set_z_index(4)
        self.set_z_index(0)
        self.add_updater(lambda _mob: self._update_motion())

    def replace_path_segments(self, case: str) -> None:
        new_path = build_trajectory(case, self.origin, self.scale, opacity=0.0)
        self.remove(self.path_segments)
        self.path_segments = new_path
        self.path_segments.set_z_index(4)
        self.submobjects.insert(0, new_path)
        self.case = case

    def configure_step(self, case: str, step: int, tracker: ValueTracker) -> None:
        self.case = case
        self.active_step = step
        self.start_point = np.asarray(flow_keyframes(case, MODEL_STEP_TIME)[step], dtype=float)
        self.tracker = tracker
        active_segment = self.path_segments[step]
        active_segment.set_stroke(opacity=0.0, width=3.5)
        self.tracers.configure(case, step, self.start_point, self.origin, self.scale)
        self._update_motion()

    def _update_field_opacities(self, point: Sequence[float], progress: float) -> None:
        transition = min(smooth_unit(progress / 0.06), smooth_unit((1.0 - progress) / 0.06))
        x_is_active = self.active_step in (0, 2)
        x_base = FIELD_ACTIVE_OPACITY if x_is_active else FIELD_INACTIVE_OPACITY
        y_base = FIELD_ACTIVE_OPACITY if not x_is_active else FIELD_INACTIVE_OPACITY
        x_base = FIELD_STATIC_OPACITY + (x_base - FIELD_STATIC_OPACITY) * transition
        y_base = FIELD_STATIC_OPACITY + (y_base - FIELD_STATIC_OPACITY) * transition
        x_boost = FIELD_LOCAL_BOOST if x_is_active else 0.0
        y_boost = FIELD_LOCAL_BOOST if not x_is_active else 0.0
        for arrow, opacity in zip(self.field_x, local_opacity(FIELD_X_BASES, point, x_base, transition, x_boost)):
            arrow.set_opacity(opacity)
        for arrow, opacity in zip(self.field_y, local_opacity(FIELD_Y_BASES, point, y_base, transition, y_boost)):
            arrow.set_opacity(opacity)

    def _update_motion(self) -> None:
        if self.tracker is None:
            return
        progress = float(np.clip(self.tracker.get_value(), 0.0, 1.0))
        point = model_position(self.case, self.active_step, progress)
        pixel_point = map_point(point, self.origin, self.scale)
        start_pixel = map_point(self.start_point, self.origin, self.scale)
        segment = self.path_segments[self.active_step]
        if progress > 0.0:
            segment.put_start_and_end_on(start_pixel, pixel_point)
            segment.set_stroke(opacity=0.90, width=3.5)
        else:
            segment.set_stroke(opacity=0.0, width=3.5)
        fade = min(smooth_unit(progress / 0.06), smooth_unit((1.0 - progress) / 0.08))
        arrow = build_local_velocity_arrow(
            self.case, self.active_step, point, self.origin, self.scale, opacity=fade
        )
        self.local_velocity_arrow.become(arrow)
        self.local_velocity_arrow.set_z_index(7)
        self.dot.move_to(pixel_point)
        self.dot.set_opacity(1.0)
        self.dot.set_z_index(8)
        self._update_field_opacities(point, progress)
        self.tracers.update_progress(progress)

    def finish_step(self) -> None:
        self._update_motion()
        self.tracker = None
        self.tracers.deactivate()
        self.local_velocity_arrow.set_opacity(0.0)
        for arrow in self.field_x:
            arrow.set_opacity(FIELD_STATIC_OPACITY)
        for arrow in self.field_y:
            arrow.set_opacity(FIELD_STATIC_OPACITY)


def build_residual_arrow(origin: Sequence[float], scale: float) -> Arrow:
    """Exact zero-buffer vector from p0 to the affine model terminal."""
    start = map_point((0.0, 0.0), origin, scale)
    terminal = map_point(flow_keyframes("affine", MODEL_STEP_TIME)[-1], origin, scale)
    arrow = make_arrow(start, terminal, MAGENTA, 6.0, 1.0, tip_ratio=0.36)
    arrow.set_z_index(6)
    return arrow


def build_panel_geometry(
    case: str,
    origin: Sequence[float],
    scale: float,
    field_opacity: float = FIELD_STATIC_OPACITY,
) -> VGroup:
    """Complete comparison panel; only affine case receives a residual vector."""
    axes = build_axes(origin, scale)
    field_x = build_field_x(origin, scale, field_opacity)
    field_y = build_field_y(case, origin, scale, field_opacity)
    path = build_trajectory(case, origin, scale, opacity=0.90)
    ring = build_origin_ring(origin, scale)
    terminal = flow_keyframes(case, MODEL_STEP_TIME)[-1]
    elements: list[Mobject] = [axes, field_x, field_y, path, ring]
    if case == "affine":
        elements.append(build_residual_arrow(origin, scale))
    dot = build_state_dot(terminal, origin, scale)
    dot.set_z_index(8)
    elements.append(dot)
    return VGroup(*elements)


class LieBracketFourStepMotion(Scene):
    """One 50-second scene with fixed 2D fields and exact signed motion."""

    def construct(self) -> None:
        self.camera.frame_width = FRAME_WIDTH
        self.camera.frame_height = FRAME_HEIGHT
        self.camera.frame_center = CAMERA_CENTER
        self.part_a()
        assert_scene_time(self, PART_BOUNDARIES[3])
        self.part_b()
        assert_scene_time(self, PART_BOUNDARIES[6])
        self.part_c()
        assert_scene_time(self, T_TOTAL)

    def initialize_main_geometry(self, case: str) -> None:
        self.axes = build_axes(MAIN_ORIGIN, MAIN_SCALE)
        self.axes.set_opacity(0.28)
        self.field_x = build_field_x(MAIN_ORIGIN, MAIN_SCALE, opacity=0.22)
        self.field_y = build_field_y(case, MAIN_ORIGIN, MAIN_SCALE, opacity=0.22)
        self.origin_ring = build_origin_ring(MAIN_ORIGIN, MAIN_SCALE)
        self.origin_ring.set_stroke(opacity=0.35)
        self.tracers = FlowTracers(MAIN_ORIGIN, MAIN_SCALE)
        self.rig = MovingFlowRig(case, MAIN_ORIGIN, MAIN_SCALE, self.field_x, self.field_y, self.tracers)
        self.add(self.field_x, self.field_y, self.axes, self.origin_ring, self.tracers, self.rig)

    def part_a(self) -> None:
        assert_scene_time(self, PART_BOUNDARIES[0])
        self.initialize_main_geometry("constant")
        self.play(
            self.axes.animate.set_opacity(0.42),
            self.field_x.animate.set_opacity(FIELD_STATIC_OPACITY),
            self.field_y.animate.set_opacity(FIELD_STATIC_OPACITY),
            self.origin_ring.animate.set_stroke(opacity=0.62),
            self.rig.dot.animate.set_opacity(1.0),
            run_time=3.0,
            rate_func=linear,
        )
        assert_scene_time(self, PART_BOUNDARIES[1])
        self.run_steps("constant", video_start=3.0)
        assert_scene_time(self, PART_BOUNDARIES[2])
        self.play(
            self.origin_ring.animate.scale(1.12).set_stroke(width=2.5, opacity=0.82),
            run_time=1 / 3,
        )
        self.play(
            self.origin_ring.animate.scale(1 / 1.12).set_stroke(width=2.0, opacity=0.62),
            run_time=1 / 3,
        )
        self.wait(13 / 3)
        assert_scene_time(self, PART_BOUNDARIES[3])

    def run_steps(self, case: str, video_start: float) -> VGroup:
        """One linear progress value drives the point, trail, control arrow and tracers."""
        self.rig.replace_path_segments(case)
        for step in range(4):
            assert_scene_time(self, video_start + step * T_SLOT)
            tracker = ValueTracker(0.0)
            self.remove(self.rig)
            self.add(tracker, self.rig)
            self.rig.configure_step(case, step, tracker)
            self.play(tracker.animate.set_value(1.0), run_time=T_MOTION, rate_func=linear)
            self.rig.finish_step()
            self.remove(tracker)
            self.wait(T_HOLD)
        return self.rig.path_segments

    def part_b(self) -> None:
        assert_scene_time(self, PART_BOUNDARIES[3])
        self.tracers.deactivate()
        self.rig.local_velocity_arrow.set_opacity(0.0)
        affine_field_y = build_field_y("affine", MAIN_ORIGIN, MAIN_SCALE, opacity=FIELD_STATIC_OPACITY)
        self.play(
            FadeOut(self.rig.path_segments),
            Transform(self.field_y, affine_field_y),
            run_time=3.0,
            rate_func=smooth,
        )
        self.rig.replace_path_segments("affine")
        self.rig.dot.move_to(map_point((0.0, 0.0), MAIN_ORIGIN, MAIN_SCALE))
        assert_scene_time(self, PART_BOUNDARIES[4])
        self.run_steps("affine", video_start=23.0)
        assert_scene_time(self, PART_BOUNDARIES[5])

        for segment in (self.rig.path_segments[1], self.rig.path_segments[3]):
            self.play(segment.animate.set_stroke(width=5.8, opacity=1.0), run_time=0.2)
            self.play(segment.animate.set_stroke(width=3.5, opacity=0.90), run_time=0.2)

        self.residual = build_residual_arrow(MAIN_ORIGIN, MAIN_SCALE)
        self.add(self.residual)
        self.play(GrowArrow(self.residual), run_time=0.6, rate_func=linear)
        self.play(
            self.axes.animate.set_opacity(0.30),
            self.field_x.animate.set_opacity(0.28),
            self.field_y.animate.set_opacity(0.28),
            self.rig.path_segments.animate.set_opacity(0.58),
            run_time=0.6,
        )
        self.wait(3.0)
        assert_scene_time(self, PART_BOUNDARIES[6])

    def part_c(self) -> None:
        assert_scene_time(self, PART_BOUNDARIES[6])
        self.tracers.deactivate()
        self.rig.local_velocity_arrow.set_opacity(0.0)
        left_panel = build_panel_geometry("constant", PART_C_LEFT_ORIGIN, PART_C_SCALE)
        right_panel = build_panel_geometry("affine", PART_C_RIGHT_ORIGIN, PART_C_SCALE)
        right_source = VGroup(
            self.axes.copy(),
            self.field_x.copy(),
            self.field_y.copy(),
            self.rig.path_segments.copy(),
            self.origin_ring.copy(),
            self.residual.copy(),
            self.rig.dot.copy(),
        )
        right_source[3].set_opacity(0.58)
        self.clear()
        self.add(right_source)
        self.play(
            Transform(right_source, right_panel),
            FadeIn(left_panel, scale=1.0),
            run_time=5.0,
            rate_func=smooth,
        )
        self.left_panel = left_panel
        self.right_panel = right_source
        assert_scene_time(self, PART_BOUNDARIES[7])
        self.wait(5.0)
