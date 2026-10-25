#!/usr/bin/env python3
"""Feedback-linearization scene: curved closed x paths, F_s morph, straight z paths."""
from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
from manim import (
    Scene, Axes, VGroup, Dot, VMobject, Arrow, Rectangle, ValueTracker,
    linear, smooth, config, WHITE, Text, Transform, UL, MathTex, TexTemplate,
    DOWN,
)

for parent in Path(__file__).resolve().parents:
    shared = parent / "stability_defin atone" / "_shared"
    if (shared / "mapped_flow_field.py").is_file():
        sys.path.insert(0, str(shared))
        break
else:
    raise RuntimeError("Could not locate stability_defin atone/_shared/mapped_flow_field.py")

from mapped_flow_field import mapped_streamline_group

from stability_flow_field import polyline_distance
def open_rhs(x):
    """Original open-loop vector field, retained as a math-only reference."""
    x1, x2 = float(x[0]), float(x[1])
    return np.array([x2 + x1 * x1, 0.0])


def alpha(x):
    x1, x2 = float(x[0]), float(x[1])
    return -2.0 * x1 * (x2 + x1 * x1)


def closed_rhs(x):
    x1, x2 = float(x[0]), float(x[1])
    c = x2 + x1 * x1
    return np.array([c, -2.0 * x1 * c])


def phi(x):
    x1, x2 = float(x[0]), float(x[1])
    return np.array([x1, x2 + x1 * x1])


def phi_inv(z):
    z1, z2 = float(z[0]), float(z[1])
    return np.array([z1, z2 - z1 * z1])


def F_s(x, s):
    x1, x2 = float(x[0]), float(x[1])
    return np.array([x1, x2 + float(s) * x1 * x1])


def DF_s(x, s):
    x1 = float(x[0])
    return np.array([[1.0, 0.0], [2.0 * float(s) * x1, 1.0]])

DISPLAY_CLEARANCE_SCENE = 0.045
DISPLAY_CLEARANCE_SAMPLES = 101


def _polyline_segment_distance(first, second):
    """Exact minimum over segment pairs, pruning pairs by conservative AABBs."""
    first, second = np.asarray(first, dtype=float), np.asarray(second, dtype=float)
    if len(first) == 1:
        first = np.vstack((first, first))
    if len(second) == 1:
        second = np.vstack((second, second))
    a, b, c, d = first[:-1], first[1:], second[:-1], second[1:]
    u, v = b - a, d - c
    c_min, c_max = np.minimum(c, d), np.maximum(c, d)
    best_sq = float("inf")
    # Bound temporary arrays: only AABB-near pairs in these small chunks get
    # exact geometry, while the conservative lower bound safely prunes others.
    for offset in range(0, len(a), 32):
        ends = min(offset + 32, len(a))
        aa, bb, uu = a[offset:ends], b[offset:ends], u[offset:ends]
        lo, hi = np.minimum(aa, bb), np.maximum(aa, bb)
        gap = np.maximum(np.maximum(lo[:, None, :] - c_max[None, :, :],
                                    c_min[None, :, :] - hi[:, None, :]), 0.0)
        ii, jj = np.nonzero(np.sum(gap * gap, axis=2) < best_sq)
        if not len(ii):
            continue
        ii += offset
        p, q, r, t = a[ii], u[ii], c[jj], v[jj]
        w = r - p
        cross = q[:, 0] * t[:, 1] - q[:, 1] * t[:, 0]
        nonparallel = np.abs(cross) > 1e-24
        divisor = np.where(nonparallel, cross, 1.0)
        along_p = (w[:, 0] * t[:, 1] - w[:, 1] * t[:, 0]) / divisor
        along_q = (w[:, 0] * q[:, 1] - w[:, 1] * q[:, 0]) / divisor
        crossing = (nonparallel & (along_p >= 0.) & (along_p <= 1.)
                    & (along_q >= 0.) & (along_q <= 1.))
        distance_sq = np.full(len(ii), np.inf)
        for point, origin, direction in (
            (p, r, t), (p + q, r, t),
            (r, p, q), (r + t, p, q),
        ):
            delta = point - origin
            length_sq = np.sum(direction * direction, axis=1)
            fraction = np.clip(np.sum(delta * direction, axis=1) /
                               np.maximum(length_sq, 1e-24), 0., 1.)
            residual = delta - fraction[:, None] * direction
            distance_sq = np.minimum(distance_sq, np.sum(residual * residual, axis=1))
        distance_sq[crossing] = 0.0
        best_sq = min(best_sq, float(np.min(distance_sq)))
        if best_sq == 0.0:
            return 0.0
    return float(np.sqrt(best_sq))


class _PreparedClearancePaths:
    """Mapped trajectory polylines shared by all candidate lines in a field."""
    def __init__(self, paths, axes):
        self.samples = tuple(
            (float(s), tuple(
                np.asarray([axes.c2p(*F_s(point, s))[:2] for point in path])
                for path in paths
            ))
            for s in np.linspace(0.0, 1.0, DISPLAY_CLEARANCE_SAMPLES)
        )


def mapped_minimum_clearance(streamline, paths, axes, prepared_paths=None):
    """Exact segment gap at each of the inclusive 101 sampled homotopy values."""
    streamline = np.asarray(streamline, dtype=float)[:, :2]
    prepared = prepared_paths or _PreparedClearancePaths(paths, axes)
    best = float("inf")
    for s, mapped_paths in prepared.samples:
        mapped_line = np.asarray([
            axes.c2p(*F_s(point, s))[:2] for point in streamline
        ])
        for mapped_path in mapped_paths:
            best = min(best, _polyline_segment_distance(mapped_line, mapped_path))
    return best


def pushforward_field(x, s, f):
    return DF_s(x, s) @ np.asarray(f, dtype=float)


def closed_state(t, x0, c):
    x1 = float(x0[0]) + float(c) * float(t)
    return np.array([x1, float(c) - x1 * x1])


def c_from_state(x):
    x1, x2 = float(x[0]), float(x[1])
    return x2 + x1 * x1


def make_trajectory_curve(points, width=2.1, opacity=0.85):
    curve = VMobject(color=PATH_COLOR, stroke_width=width, fill_opacity=0.0)
    if points:
        corners = [np.array([*np.asarray(p, dtype=float).ravel()[:2], 0.0]) for p in points]
        curve.set_points_as_corners(corners)
    curve.set_fill(opacity=0.0)
    curve.set_stroke(opacity=opacity)
    return curve


# Timing is video time; MODEL_TIME_* is physical time. The homotopy freezes physics.
X_MIN, X_MAX = -3.1, 3.1
Y_MIN, Y_MAX = -2.2, 2.2
GRID_Y_MIN = Y_MIN - X_MAX ** 2
PATH_COLOR = "#C026A7"
GRID_COLOR = "#8C99A6"
AXES_COLOR = "#6B7A8C"
TEXT_COLOR = "#2B2B2B"
CLOSED_ARROW_COLOR = "#7890A0"
T_ESTABLISH = 0.5
T_PRETRAVEL_HOLD = 0.15
T_OPENING = 4.5
T_PRE_MORPH_HOLD = 0.5
T_MORPH = 16.0
T_Z = 9.0
T_FREEZE = 0.5
T_MODEL_START = 0.0
T_MODEL_OPENING = 0.35
T_MODEL_MORPH = 2.65
# Post-morph model endpoint: the z phase advances 2.65 -> 4.45 (1.8 model
# units) at the established rate of 0.2 model units per video second, so
# T_Z = 9.0 s keeps the previous simulation rate unchanged.
T_MODEL_END = 4.45
T_LABEL_SWITCH = 0.35
T_TOTAL = T_ESTABLISH + T_PRETRAVEL_HOLD + T_OPENING + T_PRE_MORPH_HOLD + T_MORPH + T_Z + T_FREEZE
GRID_STEP_X = 0.42
GRID_STEP_Y = 0.38
# Tuples are (initial x1, invariant c); x2(0)=c-x1(0)^2.
SEEDS = [(-1.6, 0.70), (-0.85, 0.78), (1.10, -0.72)]

BOLD_TEX_TEMPLATE = TexTemplate()
BOLD_TEX_TEMPLATE.add_to_document(r"\boldmath")
FORMULA_FONT_SIZE = 32


def initial_state(a, c):
    return np.array([float(a), float(c) - float(a) ** 2])


def get_grid_sources():
    sources = []
    xs = np.concatenate((np.arange(X_MIN, X_MAX, GRID_STEP_X), [X_MAX]))
    ys = np.concatenate((np.arange(GRID_Y_MIN, Y_MAX, GRID_STEP_Y), [Y_MAX]))
    xs = np.unique(np.append(xs, X_MAX))
    ys = np.unique(np.append(ys, Y_MAX))
    for x in xs:
        sources.append(np.stack([np.full(65, x), np.linspace(GRID_Y_MIN, Y_MAX, 65)], axis=1))
    for y in ys:
        sources.append(np.stack([np.linspace(X_MIN, X_MAX, 241), np.full(241, y)], axis=1))
    return sources


def axis_source_x():
    return np.column_stack([np.linspace(X_MIN, X_MAX, 241), np.zeros(241)])


def axis_source_y():
    return np.column_stack([np.zeros(65), np.linspace(Y_MIN, Y_MAX, 65)])


def make_warped_strokes(axes, sources, warp_s, color, stroke_width, stroke_opacity=1.0):
    strokes = VGroup()
    for source in sources:
        line = VMobject(color=color, stroke_width=stroke_width,
                        stroke_opacity=stroke_opacity, fill_opacity=0.0)

        def update_stroke(mobject, source_points=source):
            s = warp_s.get_value()
            mobject.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in source_points])
            return mobject

        line.add_updater(update_stroke)
        update_stroke(line)
        strokes.add(line)
    return strokes


def make_warped_axes(axes, warp_s):
    source_x, source_y = axis_source_x(), axis_source_y()
    x_axis = make_warped_strokes(axes, [source_x], warp_s, AXES_COLOR, 2.8)[0]
    y_axis = make_warped_strokes(axes, [source_y], warp_s, AXES_COLOR, 2.8)[0]
    return x_axis, y_axis


def visible_x_axis_endpoint(warp_s, inset=0.16):
    """Clip the positive x-axis tip to the inset visible top during its parabola."""
    s = float(warp_s)
    if s <= 0:
        return X_MAX
    return min(X_MAX, float(np.sqrt(max(0.0, (Y_MAX - inset) / s))))


def make_axis_decorations(axes, warp_s):
    """Updater-driven direction tips and small labels at visible positive axis ends."""
    x_tip = Arrow(axes.c2p(0, 0), axes.c2p(0.18, 0), buff=0,
                  color=AXES_COLOR, stroke_width=2.6, max_tip_length_to_length_ratio=0.45)
    y_tip = Arrow(axes.c2p(0, 0), axes.c2p(0, 0.18), buff=0,
                  color=AXES_COLOR, stroke_width=2.6, max_tip_length_to_length_ratio=0.45)
    x_label = Text("x₁", color=AXES_COLOR, font_size=36, weight="BOLD")
    y_label = Text("x₂", color=AXES_COLOR, font_size=36, weight="BOLD")

    def update_x_tip(mob):
        s = warp_s.get_value()
        end_x = visible_x_axis_endpoint(s)
        start = F_s((end_x - 0.13, 0), s)
        end = F_s((end_x, 0), s)
        mob.put_start_and_end_on(axes.c2p(*start), axes.c2p(*end))
    def update_y_tip(mob):
        mob.put_start_and_end_on(axes.c2p(0, Y_MAX - 0.18), axes.c2p(0, Y_MAX))
    def update_x_label(mob):
        s = warp_s.get_value()
        end_x = visible_x_axis_endpoint(s)
        mob.move_to(axes.c2p(*F_s((end_x, 0), s) + np.array([-0.23, -0.28])))
    def update_y_label(mob):
        mob.move_to(axes.c2p(0.25, Y_MAX - 0.12))
    def attach_updater(mob, callback):
        mob.add_updater(lambda m, dt=0, fn=callback: fn(m))

    for mob, updater in ((x_tip, update_x_tip), (y_tip, update_y_tip),
                         (x_label, update_x_label), (y_label, update_y_label)):
        attach_updater(mob, updater)
        updater(mob)
    return x_tip, y_tip, x_label, y_label


def make_z_axis_labels(axes, warp_s):
    """Create positioned z-label Transform targets for the current coordinate warp."""
    s = warp_s.get_value()
    x = Text("z₁", color=AXES_COLOR, font_size=36, weight="BOLD")
    y = Text("z₂", color=AXES_COLOR, font_size=36, weight="BOLD")
    x_endpoint = visible_x_axis_endpoint(s)
    x.move_to(axes.c2p(*F_s((x_endpoint, 0), s) + np.array([-0.23, -0.28])))
    y.move_to(axes.c2p(0.25, Y_MAX - 0.12))
    return x, y


GRID_SOURCES = get_grid_sources()




def make_coordinate_formula():
    """Bold fixed-screen coordinate relation, matching the displayed formula style."""
    formula = MathTex(
        r"z_1=x_1,\quad z_2=x_2+x_1^2",
        color=TEXT_COLOR,
        font_size=FORMULA_FONT_SIZE,
        tex_template=BOLD_TEX_TEMPLATE,
    )
    formula.to_corner(UL, buff=0.3)
    formula.set_z_index(10)
    return formula


def build_trajectory_data():
    """Exact closed paths sampled through the end of post-morph z motion."""
    data = []
    times = np.linspace(T_MODEL_START, T_MODEL_END, 401)
    for a, c in SEEDS:
        x0 = initial_state(a, c)
        states = np.stack([closed_state(t, x0, c) for t in times])
        data.append({"x0": x0, "c": c, "times": times, "closed_phys": states})
    return data

def make_mapped_fields(axes, warp, model_time):
    """Sparse background plus a denser true-flow layer near trajectory families."""
    common = dict(
        axes=axes, rhs=closed_rhs, pushforward=pushforward_field,
        map_state=F_s, warp=warp, clock=model_time,
        source_half=(abs(X_MIN), abs(GRID_Y_MIN)),
        clip=(abs(X_MIN), abs(Y_MAX)),
        line_key=c_from_state,
    )
    paths = [item["closed_phys"] for item in build_trajectory_data()]
    prepared_paths = _PreparedClearancePaths(paths, axes)

    def display_clear(line):
        return mapped_minimum_clearance(
            np.asarray(line.points)[:, :2], paths, axes, prepared_paths,
        ) >= DISPLAY_CLEARANCE_SCENE
    background = mapped_streamline_group(
        **common, cell=(2.15, 1.9), key_spacing=0.58,
        color=CLOSED_ARROW_COLOR,
        excluded_keys=tuple(c for _, c in SEEDS), exclusion_radius=0.55,
        line_filter=display_clear, opacity_scale=0.34,
    )

    def near_trajectory_family(line):
        key = c_from_state(line.seed[:2])
        gap = min(abs(key - c) for _, c in SEEDS)
        clearance = mapped_minimum_clearance(
            np.asarray(line.points)[:, :2], paths, axes, prepared_paths,
        )
        return 0.08 < gap <= 0.55 and DISPLAY_CLEARANCE_SCENE <= clearance < 1.5

    local = mapped_streamline_group(
        **common, cell=(0.58, 0.52), key_spacing=0.11,
        color="#617381",
        excluded_keys=tuple(c for _, c in SEEDS), exclusion_radius=0.08,
        line_filter=near_trajectory_family, opacity_scale=0.78,
    )
    fields = VGroup(background, local)
    fields.background_field = background
    fields.near_trajectory_field = local
    return fields


def _partial_history(md, t):
    """Travelled prefix only; include the exact analytic current endpoint."""
    t = float(np.clip(t, T_MODEL_START, T_MODEL_END))
    times = md["times"]
    count = int(np.searchsorted(times, t, side="right"))
    prefix = md["closed_phys"][:max(count, 1)].tolist()
    prefix.append(closed_state(t, md["x0"], md["c"]))
    return prefix


def make_closed_trajectory_curve(axes, md, model_time, warp_s):
    """Build the real updater-driven closed history, mapped by the current F_s."""
    initial = F_s(md["x0"], 0.0)
    curve = make_trajectory_curve([axes.c2p(*initial)], width=2.6, opacity=0.0)

    def update(mobject):
        t = model_time.get_value()
        s = warp_s.get_value()
        points = [axes.c2p(*F_s(p, s)) for p in _partial_history(md, t)]
        mobject.set_points_as_corners(points)
        mobject.set_stroke(opacity=0.95)
        return mobject

    curve.add_updater(update)
    return curve

def make_closed_dot(axes, md, model_time, warp_s):
    """Build the real solid state marker and synchronize it to the analytic state."""
    initial = F_s(md["x0"], warp_s.get_value())
    dot = Dot(axes.c2p(*initial), radius=0.105,
              color=PATH_COLOR, fill_opacity=1.0)

    def update(mobject):
        state = closed_state(model_time.get_value(), md["x0"], md["c"])
        mobject.move_to(axes.c2p(*F_s(state, warp_s.get_value())))
        return mobject

    dot.add_updater(update)
    return dot


here = Path(__file__).resolve().parent
config.media_dir = str(here / "media")
config.tex_dir = str(here / "media" / "Tex")
config.video_dir = str(here / "media" / "videos")
config.images_dir = str(here / "media" / "images")
config.background_color = WHITE


class FeedbackLinearizationWarp(Scene):
    """Curved closed-loop parabolas morph into horizontal z trajectories with axis labels."""

    def construct(self):
        model_time = ValueTracker(T_MODEL_OPENING)
        warp_s = ValueTracker(0.0)
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1.0], y_range=[Y_MIN, Y_MAX, 1.0],
            x_length=12.7, y_length=7.4, tips=False,
            axis_config={"color": AXES_COLOR, "stroke_width": 2.8,
                         "include_numbers": False, "include_ticks": False},
        )
        axis_x, axis_y = make_warped_axes(axes, warp_s)
        axis_tips = VGroup()
        axis_x_tip, axis_y_tip, x_label, y_label = make_axis_decorations(axes, warp_s)
        axis_tips.add(axis_x_tip, axis_y_tip)
        grid = make_warped_strokes(
            axes, GRID_SOURCES, warp_s, GRID_COLOR, stroke_width=1.7, stroke_opacity=0.34)


        data = build_trajectory_data()
        dots, trails = VGroup(), VGroup()
        for md in data:
            dots.add(make_closed_dot(axes, md, model_time, warp_s))
            trails.add(make_closed_trajectory_curve(axes, md, model_time, warp_s))

        field = make_mapped_fields(axes, warp_s, model_time)
        grid.set_z_index(-2)

        axis_strokes = VGroup(axis_x, axis_y)
        axis_strokes.set_z_index(1)
        axis_tips.set_z_index(2)
        axis_labels = VGroup(x_label, y_label).set_z_index(3)
        trails.set_z_index(4)
        dots.set_z_index(5)
        coordinate_formula = make_coordinate_formula()
        formula_panel = Rectangle(
            width=coordinate_formula.width + 0.26,
            height=coordinate_formula.height + 0.22,
            stroke_width=0,
            fill_color=WHITE,
            fill_opacity=1.0,
        ).move_to(coordinate_formula).set_z_index(9)
        coordinate_formula.set_z_index(10)
        # Initialize every updater before display.
        for group in (grid, dots, trails, field, axis_tips, axis_labels):
            group.update(0)
        for axis in (axis_x, axis_y):
            axis.update(0)
        self.add(grid, field, axis_strokes, axis_tips, axis_labels, trails, dots,
                 formula_panel, coordinate_formula)
        self.wait(T_ESTABLISH, frozen_frame=False)
        self.wait(T_PRETRAVEL_HOLD)

        # Genuine closed-loop motion reveals and extends the curved x histories.
        self.play(model_time.animate.set_value(T_MODEL_MORPH),
                  run_time=T_OPENING, rate_func=linear)
        self.play(coordinate_formula.animate.set_opacity(1.0),
                  run_time=T_PRE_MORPH_HOLD, rate_func=linear)
        # Coordinate homotopy is the longest phase; physical clock remains frozen.
        self.play(warp_s.animate.set_value(1.0),
                  run_time=T_MORPH, rate_func=smooth)

        z_x_label, z_y_label = make_z_axis_labels(axes, warp_s)
        # Switch labels during the first part of the existing z-motion interval.
        label_switch_time = T_MODEL_MORPH + (
            (T_MODEL_END - T_MODEL_MORPH) * T_LABEL_SWITCH / T_Z)
        self.play(model_time.animate.set_value(label_switch_time),
                  Transform(x_label, z_x_label), Transform(y_label, z_y_label),
                  run_time=T_LABEL_SWITCH, rate_func=linear)
        self.play(model_time.animate.set_value(T_MODEL_END),
                  run_time=T_Z - T_LABEL_SWITCH, rate_func=linear)
        for group in (grid, dots, trails, field, axis_strokes, axis_tips, axis_labels):
            group.clear_updaters()
            for mob in group:
                mob.clear_updaters()
        self.wait(T_FREEZE)
