#!/usr/bin/env python3
"""Feedback-linearization scene: curved closed x paths, F_s morph, straight z paths."""
from __future__ import annotations

from pathlib import Path
import numpy as np
from manim import (
    Scene, Axes, VGroup, Dot, VMobject, Arrow, Rectangle, ValueTracker,
    linear, smooth, config, WHITE, Text, DashedVMobject, DecimalNumber,
    Line, MathTex, TexTemplate, DOWN, LEFT, RIGHT,
)
from manim.mobject.text.numbers import string_to_mob_map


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
AXES_COLOR = "#333333"
#: the new coordinates: straight, dashed, above the black mapped axes
Z_AXES_COLOR = "#4C78A8"
TEXT_COLOR = "#2B2B2B"
T_ESTABLISH = 0.5
T_PRETRAVEL_HOLD = 0.15
# One model-time rate for the whole film: MODEL_RATE model units per video
# second, before and after the homotopy.  The opening is sized from the same
# interval it always simulated, so the dots never change speed just because
# the coordinates did.
MODEL_RATE = 0.2
T_OPENING = (2.65 - 0.35) / MODEL_RATE
T_PRE_MORPH_HOLD = 0.5
T_MORPH = 16.0
T_AXES_SHOW = 0.6
T_Z = 9.0
T_FREEZE = 0.5
T_MODEL_START = 0.0
T_MODEL_OPENING = 0.35
T_MODEL_MORPH = 2.65
# Post-morph model endpoint: the z phase advances 2.65 -> 4.45 (1.8 model
# units) at MODEL_RATE, so T_Z = 9.0 s is the same simulation rate as the
# x-phase opening.
T_MODEL_END = 4.45
T_TOTAL = (T_ESTABLISH + T_PRETRAVEL_HOLD + T_OPENING + T_PRE_MORPH_HOLD
           + T_MORPH + T_AXES_SHOW + T_Z + T_FREEZE)
GRID_STEP_X = 0.42
GRID_STEP_Y = 0.38
# Tuples are (initial x1, invariant c); x2(0)=c-x1(0)^2.
SEEDS = [(-1.6, 0.70), (-0.85, 0.78), (1.10, -0.72)]

BOLD_TEX_TEMPLATE = TexTemplate()
BOLD_TEX_TEMPLATE.add_to_document(r"\boldmath")
FORMULA_FONT_SIZE = 24
LEGEND_FONT_SIZE = 20
LEGEND_SAMPLE = 0.42
FORMULA_MARGIN = 0.3
FORMULA_PANEL_PADDING = 0.13
FORMULA_ROW_BUFF = 0.12
#: draw layer of everything printed on the readout card; the opaque card
#: sits one layer below, and every leaf -- including freshly regenerated
#: DecimalNumber digits -- must stay above it
FORMULA_Z_INDEX = 10
FORMULA_X_SYSTEM = (
    r"\begin{cases}\dot x_1=x_2+x_1^2\\[2pt]"
    r"\dot x_2=-2x_1\,(x_2+x_1^2)\end{cases}"
)
FORMULA_Z_SYSTEM = (
    r"\begin{cases}\dot z_1=z_2\\[2pt]"
    r"\dot z_2=v=0\end{cases}"
)
FORMULA_HOMOTOPY = r"q_1=x_1,\quad q_2=x_2+s\,x_1^2"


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
    """The two black mapped axes, with the arrow-carrying x arm clipped.

    The positive ``x_1`` arm stops exactly at the same visible endpoint the
    arrowhead rides (``visible_x_axis_endpoint``), so the shaft never runs
    out through its own arrowhead; the negative arm keeps running off the
    frame edge, where it reads as an axis that continues.
    """
    y_axis = make_warped_strokes(axes, [axis_source_y()], warp_s, AXES_COLOR, 2.8)[0]
    x_axis = VMobject(color=AXES_COLOR, stroke_width=2.8, fill_opacity=0.0)

    def update_axis(mobject):
        s = warp_s.get_value()
        limit = visible_x_axis_endpoint(s)
        xs = np.linspace(X_MIN, limit, 241)
        mobject.set_points_as_corners([axes.c2p(*F_s((x, 0.0), s)) for x in xs])
        return mobject

    x_axis.add_updater(update_axis)
    update_axis(x_axis)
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
        # Ride *outward* of the transported curve: the offset is along the
        # right-hand normal of the bent axis at its tip, so the glyph keeps
        # the same clearance from the sloped line at every chart parameter.
        s = warp_s.get_value()
        end_x = visible_x_axis_endpoint(s)
        tip = np.asarray(F_s((end_x, 0.0), s), dtype=float)
        tangent = DF_s(np.array([end_x, 0.0]), s) @ np.array([1.0, 0.0])
        normal = np.array([tangent[1], -tangent[0]])
        normal = normal / np.linalg.norm(normal)
        mob.move_to(axes.c2p(*(tip + X_LABEL_NORMAL_OFFSET * normal)))
    def update_y_label(mob):
        mob.move_to(axes.c2p(0.25, Y_MAX - 0.12))
    def attach_updater(mob, callback):
        mob.add_updater(lambda m, dt=0, fn=callback: fn(m))

    for mob, updater in ((x_tip, update_x_tip), (y_tip, update_y_tip),
                         (x_label, update_x_label), (y_label, update_y_label)):
        attach_updater(mob, updater)
        updater(mob)
    return x_tip, y_tip, x_label, y_label


X_LABEL_NORMAL_OFFSET = 0.45


def make_z_axis_labels(axes):
    """Labels on the *true* straight z axes, never on a bent x image.

    ``z_1`` is the horizontal line ``z_2 = 0`` and ``z_2`` the vertical line
    ``z_1 = 0``; the mapped original ``x_2`` image coincides with ``z_2``,
    so the two labels ride opposite sides of the same vertical axis.
    """
    z1 = MathTex(r"z_1", color=Z_AXES_COLOR, font_size=36,
                 tex_template=BOLD_TEX_TEMPLATE)
    z2 = MathTex(r"z_2", color=Z_AXES_COLOR, font_size=36,
                 tex_template=BOLD_TEX_TEMPLATE)
    # z1 rides the horizontal axis beyond every trajectory's x1 reach; z2
    # rides the vertical axis on the side opposite the black x2 label.
    z1.move_to(axes.c2p(X_MAX - 0.25, 0.26))
    z2.move_to(axes.c2p(-0.45, Y_MAX - 0.32))
    return z1, z2


def _straight_axis(axes, start, end, color, width=2.8, dashed=False,
                   num_dashes=13, dashed_ratio=0.62):
    line = Line(axes.c2p(*start), axes.c2p(*end), color=color,
                stroke_width=width)
    if not dashed:
        return line
    return DashedVMobject(line, num_dashes=num_dashes,
                          dashed_ratio=dashed_ratio, color=color)


def _z_axes_reveal(warp_value):
    """Opacity of the new-coordinate frame: the z chart's axes only.

    The dashed blue frame belongs to the design chart, so it is shown *only*
    at ``s = 1`` and hidden at every interior parameter: it never poses as
    the axes of the intermediate ``q`` chart.
    """
    return 1.0 if float(warp_value) >= 1.0 else 0.0


def make_z_axes(axes, warp_s):
    """Straight dashed z1 (z2=0) and z2 (z1=0) axes, revealed towards s=1.

    ``z2`` is geometrically coincident with the image of the original
    ``x_2`` axis, so the black solid axis and the blue dashed axis are both
    drawn on top of each other; only the colour tells them apart.
    """
    z1 = _straight_axis(axes, (X_MIN, 0.0), (X_MAX, 0.0), Z_AXES_COLOR,
                        dashed=True, num_dashes=13, dashed_ratio=0.62)
    z2 = _straight_axis(axes, (0.0, Y_MIN), (0.0, Y_MAX), Z_AXES_COLOR,
                        dashed=True, num_dashes=13, dashed_ratio=0.62)
    z1_tip = Arrow(axes.c2p(X_MAX - 0.18, 0.0), axes.c2p(X_MAX, 0.0), buff=0,
                   color=Z_AXES_COLOR, stroke_width=2.6,
                   max_tip_length_to_length_ratio=0.45)
    z2_tip = Arrow(axes.c2p(0.0, Y_MAX - 0.18), axes.c2p(0.0, Y_MAX), buff=0,
                   color=Z_AXES_COLOR, stroke_width=2.6,
                   max_tip_length_to_length_ratio=0.45)
    z1_label, z2_label = make_z_axis_labels(axes)
    group = VGroup(z1, z2, z1_tip, z2_tip, z1_label, z2_label)

    def update(mobject):
        opacity = _z_axes_reveal(warp_s.get_value())
        for member in mobject:
            member.set_opacity(opacity)
        return mobject

    group.add_updater(update)
    update(group)
    return group


def make_legend_rows():
    """Three-row colour key: mapped axes, new coordinates, mapped grid."""
    solid = Line(LEFT * LEGEND_SAMPLE / 2, RIGHT * LEGEND_SAMPLE / 2,
                 color=AXES_COLOR, stroke_width=2.6)
    dashed = DashedVMobject(
        Line(LEFT * LEGEND_SAMPLE / 2, RIGHT * LEGEND_SAMPLE / 2,
             color=Z_AXES_COLOR, stroke_width=2.6),
        num_dashes=7, dashed_ratio=0.62, color=Z_AXES_COLOR)
    faint = Line(LEFT * LEGEND_SAMPLE / 2, RIGHT * LEGEND_SAMPLE / 2,
                 color=GRID_COLOR, stroke_width=1.7)
    x_row = VGroup(
        solid,
        MathTex(r"F_s(x\text{-axes})", color=AXES_COLOR,
                font_size=LEGEND_FONT_SIZE, tex_template=BOLD_TEX_TEMPLATE),
    ).arrange(RIGHT, buff=0.12)
    z_row = VGroup(
        dashed,
        MathTex(r"z_1,\ z_2", color=Z_AXES_COLOR,
                font_size=LEGEND_FONT_SIZE, tex_template=BOLD_TEX_TEMPLATE),
    ).arrange(RIGHT, buff=0.12)
    grid_row = VGroup(
        faint,
        MathTex(r"F_s(\text{source grid})", color=GRID_COLOR,
                font_size=LEGEND_FONT_SIZE, tex_template=BOLD_TEX_TEMPLATE),
    ).arrange(RIGHT, buff=0.12)
    return VGroup(x_row, z_row, grid_row).arrange(DOWN, buff=0.10,
                                                  aligned_edge=LEFT)


def _stage_opacity(warp_value, stage):
    """Exactly which equation stage the chart parameter calls for.

    The stages are exclusive: the original closed loop is shown *only* at
    ``s = 0``, the linearized one *only* at ``s = 1``, and at every interior
    parameter only the intermediate-coordinate relations (plus the frozen
    model time).  There is no crossfade.
    """
    s = float(warp_value)
    if stage == "x":
        return 1.0 if s <= 0.0 else 0.0
    if stage == "z":
        return 1.0 if s >= 1.0 else 0.0
    return 1.0 if 0.0 < s < 1.0 else 0.0


def _readout(variable, value, color):
    """``variable = value`` with a live two-decimal number."""
    label = MathTex(variable, font_size=FORMULA_FONT_SIZE, color=color,
                    tex_template=BOLD_TEX_TEMPLATE)
    number = DecimalNumber(value, num_decimal_places=2,
                           font_size=FORMULA_FONT_SIZE, color=color)
    return VGroup(label, number).arrange(RIGHT, buff=0.08)


def prewarm_numeric_glyphs():
    """Compile the readout digits before the first wait."""
    for character in "0123456789.-":
        if character not in string_to_mob_map:
            string_to_mob_map[character] = MathTex(character)


def make_formula_panel(model_time, warp_s):
    """Fixed top-left card: parameters, current equations, colour key.

    ``t`` is the model clock and ``s`` the chart parameter, so the card shows
    the physics frozen (``t`` stops) while only ``s`` moves.  Between the two
    endpoints the card shows the intermediate-coordinate relations instead of
    either state system.
    """
    t_row = _readout("t=", model_time.get_value(), TEXT_COLOR)
    s_row = _readout("s=", warp_s.get_value(), Z_AXES_COLOR)
    # Shown next to the live (held) t during the homotopy only: the model
    # time is frozen while the chart, not the state, moves.
    t_const = MathTex(r"t=\text{const.}", font_size=FORMULA_FONT_SIZE,
                      color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    readout = VGroup(t_row, t_const, s_row).arrange(RIGHT, buff=0.24)

    x_system = MathTex(FORMULA_X_SYSTEM, font_size=FORMULA_FONT_SIZE,
                       color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    q_system = MathTex(FORMULA_HOMOTOPY, font_size=FORMULA_FONT_SIZE,
                       color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    z_system = MathTex(FORMULA_Z_SYSTEM, font_size=FORMULA_FONT_SIZE,
                       color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    systems = (x_system, q_system, z_system)
    legend = make_legend_rows()

    left = -config.frame_width / 2 + FORMULA_MARGIN
    top = config.frame_height / 2 - FORMULA_MARGIN
    width = max(mob.width for mob in (*systems, legend))
    readout.move_to([left + readout.width / 2, top - readout.height / 2, 0])
    stage_top = top - readout.height - FORMULA_ROW_BUFF
    stage_height = max(mob.height for mob in systems)
    for mob in systems:
        mob.move_to([left + mob.width / 2, stage_top - mob.height / 2, 0])
    legend_top = stage_top - stage_height - FORMULA_ROW_BUFF
    legend.shift([left - legend.get_left()[0],
                  legend_top - legend.get_top()[1], 0])
    bottom = legend_top - legend.height
    card = Rectangle(
        width=width + 2 * FORMULA_PANEL_PADDING,
        height=(top - bottom) + 2 * FORMULA_PANEL_PADDING,
        stroke_width=0, fill_color=WHITE, fill_opacity=1.0,
    ).move_to([left + width / 2, 0.5 * (top + bottom), 0])
    card.set_z_index(FORMULA_Z_INDEX - 1)
    for mob in (readout, x_system, q_system, z_system, legend):
        mob.set_z_index(FORMULA_Z_INDEX)

    z_row = legend[1]

    def update(mobject):
        s = warp_s.get_value()
        x_system.set_opacity(_stage_opacity(s, "x"))
        q_system.set_opacity(_stage_opacity(s, "q"))
        z_system.set_opacity(_stage_opacity(s, "z"))
        z_row.set_opacity(_z_axes_reveal(s))
        t_const.set_opacity(_stage_opacity(s, "q"))
        t_row[1].set_value(model_time.get_value())
        s_row[1].set_value(s)
        # set_value regenerates the digit glyphs at z_index 0, which would
        # drop them behind the opaque card: keep the whole family above it
        t_row[1].set_z_index(FORMULA_Z_INDEX)
        s_row[1].set_z_index(FORMULA_Z_INDEX)
        return mobject

    panel = VGroup(card, readout, x_system, q_system, z_system, legend)
    panel.add_updater(update)
    update(panel)
    panel.card = card
    panel.readout = readout
    panel.t_value = t_row[1]
    panel.s_value = s_row[1]
    panel.x_system = x_system
    panel.q_system = q_system
    panel.z_system = z_system
    panel.legend = legend
    panel.t_const = t_const
    return panel


GRID_SOURCES = get_grid_sources()


def build_trajectory_data():
    """Exact closed paths sampled through the end of post-morph z motion."""
    data = []
    times = np.linspace(T_MODEL_START, T_MODEL_END, 401)
    for a, c in SEEDS:
        x0 = initial_state(a, c)
        states = np.stack([closed_state(t, x0, c) for t in times])
        data.append({"x0": x0, "c": c, "times": times, "closed_phys": states})
    return data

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
        prewarm_numeric_glyphs()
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

        z_axes = make_z_axes(axes, warp_s)
        grid.set_z_index(-2)

        # The black strokes are the F_s images of the original axes and keep
        # their x identity for the whole film; the blue dashed frame is the
        # new straight coordinate chart and sits on top where they coincide.
        axis_strokes = VGroup(axis_x, axis_y)
        axis_strokes.set_z_index(1)
        z_axes.set_z_index(2)
        axis_tips.set_z_index(2)
        axis_labels = VGroup(x_label, y_label).set_z_index(3)
        trails.set_z_index(4)
        dots.set_z_index(5)
        panel = make_formula_panel(model_time, warp_s)
        # Initialize every updater before display.
        for group in (grid, dots, trails, axis_tips, axis_labels, z_axes, panel):
            group.update(0)
        for axis in (axis_x, axis_y):
            axis.update(0)
        self.add(grid, axis_strokes, z_axes, axis_tips, axis_labels, trails,
                 dots, panel)
        self.wait(T_ESTABLISH, frozen_frame=False)
        self.wait(T_PRETRAVEL_HOLD)

        # Genuine closed-loop motion reveals and extends the curved x
        # histories at the one model rate the whole film uses.
        self.play(model_time.animate.set_value(T_MODEL_MORPH),
                  run_time=T_OPENING, rate_func=linear)
        self.wait(T_PRE_MORPH_HOLD)
        # Coordinate homotopy is the longest phase; physical clock remains
        # frozen, so neither the dots nor the t readout move.
        self.play(warp_s.animate.set_value(1.0),
                  run_time=T_MORPH, rate_func=smooth)
        # The new straight axes and the linear system are now on screen.
        self.wait(T_AXES_SHOW)
        self.play(model_time.animate.set_value(T_MODEL_END),
                  run_time=T_Z, rate_func=linear)
        for group in (grid, dots, trails, axis_strokes, axis_tips,
                      axis_labels, z_axes, panel):
            group.clear_updaters()
            for mob in group:
                mob.clear_updaters()
        self.wait(T_FREEZE)
