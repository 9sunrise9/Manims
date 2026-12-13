#!/usr/bin/env python3
"""Closed-loop FL: motion under twisted axes, restore to upright X, replay dots from x0.

Background coordinate net, warped frame and closed-loop paths all share the same
F_s homotopy, so the net bends exactly like the axes it belongs to.

Layout: the plot box fills almost the whole canvas, the net and the frame are
drawn with a heavier stroke than the bare minimum, and every piece of maths is
typeset bold through one shared LaTeX template. The top-left readout sits on a
white quiet-zone panel so the equations stay legible where the net reaches the
frame edge.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from manim import (Scene, Axes, VGroup, Dot, VMobject, Arrow, Rectangle,
                   ValueTracker, FadeOut, linear, smooth, config, WHITE,
                   DashedVMobject, DecimalNumber, Line, MathTex, TexTemplate,
                   DL, DOWN, LEFT, RIGHT)
from manim.mobject.text.numbers import string_to_mob_map

A = np.array([[0.0, 1.0], [-1.0, -0.8]])
X_MIN, X_MAX = -3.1, 3.1
Y_MIN, Y_MAX = -2.2, 2.2
GRID_Y_MIN = Y_MIN - X_MAX**2
GRID_COLOR, AXES_COLOR, PATH_COLOR = "#8C99A6", "#333333", "#C026A7"
#: the new coordinates: straight, dashed, above the black mapped axes
Z_AXES_COLOR = "#4C78A8"
TEXT_COLOR = "#2B2B2B"
# Plot box: the coordinate net and the frame fill almost the whole 16:9 canvas,
# so the picture no longer floats in a wide white margin.
AXES_X_LENGTH, AXES_Y_LENGTH = 12.7, 7.4
GRID_STEP_X, GRID_STEP_Y = .40, .40
GRID_WIDTH, GRID_OPACITY = 1.7, .34
AXIS_WIDTH = 2.8
HISTORY_WIDTH, HISTORY_OPACITY = 2.6, .40
TRAIL_SEGMENTS = 32
TRAIL_WINDOW = 2.2          # model-time window covered by the bright tail
TRAIL_WIDTH_MIN, TRAIL_WIDTH_MAX = 2.0, 7.0
TRAIL_OPACITY_MIN, TRAIL_OPACITY_MAX = .12, 1.0
TRAIL_AGE_GAMMA = .85
DOT_RADIUS = .105
SEEDS = [(-1.4, .9), (1.2, .6), (-.5, -1.1), (.9, -.8)]
# All math in this scene is typeset with the document-wide \boldmath switch, so
# the weight comes from the TeX font itself instead of a fake stroke.
BOLD_TEX_TEMPLATE = TexTemplate()
BOLD_TEX_TEMPLATE.add_to_document(r"\boldmath")
AXIS_LABEL_FONT_SIZE = 40
AXIS_TIP_LENGTH = .22        # data units
AXIS_TIP_WIDTH = 2.6
# Offsets of the coordinate labels from the frame tips. The x label rides the
# bent frame end and sits below its arrow shaft, so it never lies on the axis
# and stays inside the canvas for every warp.
X_LABEL_DISTANCE = .60        # scene units, below the arrow shaft
X_LABEL_X_SHIFT = -.15        # scene units, towards the origin side of the tip
Y_LABEL_OFFSET = np.array([.20, -.22])   # data units, from the y-axis tip
LABEL_FRAME_MARGIN = .12      # labels keep this much clear of the canvas edge
# Top-left readout: one change-of-coordinates line plus the closed loop written
# as a two-row system in whichever coordinates the frame currently shows.
FORMULA_FRAMES = ("z", "x")
FORMULA_COORD_CHANGE = r"z_1=x_1,\ z_2=x_2+x_1^2"
FORMULA_SYSTEM = {
    # z coordinates: the linear design the feedback linearization asks for.
    "z": (
        r"\begin{cases}\dot z_1=z_2\\[2pt]"
        r"\dot z_2=-z_1-0.8\,z_2\end{cases}"
    ),
    # x coordinates: the same trajectories in the physical plane.
    "x": (
        r"\begin{cases}\dot x_1=x_2+x_1^2\\[2pt]"
        r"\dot x_2=-2x_1\,(x_2+x_1^2)-x_1-0.8\,(x_2+x_1^2)\end{cases}"
    ),
}
#: the intermediate chart, shown only while 0 < s < 1
FORMULA_HOMOTOPY = r"q_1=x_1,\quad q_2=x_2+s\,x_1^2"
FORMULA_ROW_BUFF = 0.12
LEGEND_FONT_SIZE = 20
LEGEND_SAMPLE = 0.42
FORMULA_FONT_SIZE = 23
FORMULA_MARGIN = .30
FORMULA_Z_INDEX = 10
# White quiet zone under the readout: the net reaches the frame edge, so the
# equations need a clear panel to stay legible. It never touches the motion.
FORMULA_PANEL_PADDING = .13
FORMULA_PANEL_OPACITY = 1.
# Clearance the readout must keep from the moving trajectories, trails and dots.
FORMULA_CONTENT_CLEARANCE = .2
# Narrative: twisted frame + warped net → motion → restore s:1→0 → replay from x0.
T_ESTABLISH = .75
T_TWISTED_RUN = 10.   # wall time: closed-loop under F_s(s=1) twisted axes
T_RESTORE = 11.       # wall time: F_s axes+trails s:1→0; clock frozen
# The readout now switches with the homotopy itself (the card is driven by
# the chart parameter), so the only fixed beat left is a short hold on the
# restored x frame while the old markers leave.
T_FRAME_SHOW = .6
T_REPLAY = 9.         # wall time for Euclidean re-run from x0
T_FREEZE = .9
T_MODEL_START = 0.
T_MODEL_MORPH = 10.   # model time at end of twisted run / restore freeze
T_MODEL_END = T_MODEL_MORPH
# Back-compat aliases used by older test imports / docs
T_OPENING = T_TWISTED_RUN
T_MORPH = T_RESTORE
T_TOTAL = (
    T_ESTABLISH + T_TWISTED_RUN + T_RESTORE
    + T_FRAME_SHOW + T_REPLAY + T_FREEZE
)


def phi(x):
    x1, x2 = map(float, x[:2])
    return np.array([x1, x2 + x1 * x1])


def phi_inv(z):
    z1, z2 = map(float, z[:2])
    return np.array([z1, z2 - z1 * z1])


def alpha(x):
    x1, x2 = map(float, x[:2])
    return -2.0 * x1 * (x2 + x1 * x1)


def v(z):
    z1, z2 = map(float, z[:2])
    return -z1 - 0.8 * z2


def closed_rhs(x):
    x1, x2 = map(float, x[:2])
    z = phi((x1, x2))
    return np.array([z[1], -2.0 * x1 * z[1] + v(z)])


def analytic_z(t, z0):
    """Exact underdamped solution with omega=sqrt(0.84)."""
    t = float(t)
    z1, z2 = map(float, z0[:2])
    omega = np.sqrt(0.84)
    envelope = np.exp(-0.4 * t)
    cosine, sine = np.cos(omega * t), np.sin(omega * t)
    return envelope * np.array([
        z1 * cosine + (z2 + 0.4 * z1) * sine / omega,
        z2 * cosine - (z1 + 0.4 * z2) * sine / omega,
    ])


def analytic_state(t, x0):
    return phi_inv(analytic_z(t, phi(x0)))


def F_s(x, s):
    x1, x2 = map(float, x[:2])
    return np.array([x1, x2 + float(s) * x1 * x1])


def DF_s(x, s):
    return np.array([[1.0, 0.0], [2.0 * float(s) * float(x[0]), 1.0]])


def initial_state(a, b):
    return phi_inv((a, b))


def get_grid_sources():
    """Source lattice whose F_s image covers the viewport for every s in [0, 1].

    The horizontal family is extended down to GRID_Y_MIN so that the sheared
    image of the lattice still fills the frame once the net is warped.
    """
    xs = np.unique(np.append(np.arange(X_MIN, X_MAX + 1e-8, GRID_STEP_X), X_MAX))
    ys = np.unique(np.append(np.arange(GRID_Y_MIN, Y_MAX + 1e-8, GRID_STEP_Y), Y_MAX))
    lines = []
    for q in xs:
        lines.append(np.column_stack(
            (np.full(41, q), np.linspace(GRID_Y_MIN, Y_MAX, 41))
        ))
    for q in ys:
        lines.append(np.column_stack(
            (np.linspace(X_MIN, X_MAX, 97), np.full(97, q))
        ))
    return lines


GRID_SOURCES = get_grid_sources()


def axis_source_y():
    return np.column_stack((np.zeros(101), np.linspace(Y_MIN, Y_MAX, 101)))


def visible_fs_x_endpoint(s, inset=0.16):
    """Clip positive F_s(x-axis) tip so the upward parabola stays in frame."""
    s = float(s)
    if s <= 1e-9:
        return X_MAX
    return min(X_MAX, float(np.sqrt(max(0.0, (Y_MAX - inset) / s))))


def build_trajectory_data():
    times = np.linspace(T_MODEL_START, T_MODEL_MORPH, 501)
    result = []
    for a, b in SEEDS:
        x0 = initial_state(a, b)
        states = np.stack([analytic_state(t, x0) for t in times])
        result.append(dict(x0=x0, z0=np.array([a, b]), times=times, states=states))
    return result


def _partial_history(md, t):
    t = float(np.clip(t, T_MODEL_START, T_MODEL_MORPH))
    count = int(np.searchsorted(md['times'], t, side='right'))
    return np.vstack((md['states'][:max(count, 1)], analytic_state(t, md['x0'])))


def _curve(points, color, width, opacity=1.):
    m = VMobject(color=color, stroke_width=width, fill_opacity=0.)
    p = np.asarray(points)
    m.set_points_as_corners([np.array([q[0], q[1], 0.]) for q in p])
    m.set_stroke(opacity=opacity)
    return m


def make_warped_strokes(axes, sources, warp, color, width, opacity=1.):
    """Strokes carried by the shared F_s homotopy (net, frame, paths)."""
    group = VGroup()
    for source in sources:
        line = VMobject(color=color, stroke_width=width, stroke_opacity=opacity,
                        fill_opacity=0.)

        def update(m, q=source):
            s = warp.get_value()
            m.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in q])
            return m

        line.add_updater(update)
        update(line)
        group.add(line)
    return group


def make_warped_net(axes, warp):
    """Background coordinate net: same F_s map as the frame and the closed paths."""
    net = make_warped_strokes(
        axes, GRID_SOURCES, warp, GRID_COLOR, GRID_WIDTH, GRID_OPACITY
    )
    net.set_z_index(0)
    return net


def make_warped_x_axis(axes, warp):
    """Bent x-axis clipped to the visible frame; straightens to the full axis at s=0."""
    line = VMobject(color=AXES_COLOR, stroke_width=AXIS_WIDTH, fill_opacity=0.)

    def update(m):
        s = warp.get_value()
        limit = visible_fs_x_endpoint(s)
        xs = np.linspace(-limit, limit, 121)
        m.set_points_as_corners([axes.c2p(*F_s((x, 0.0), s)) for x in xs])
        return m

    line.add_updater(update)
    update(line)
    return line


def make_warped_y_axis(axes, warp):
    """Vertical frame line; F_s leaves the x1 = 0 line fixed."""
    return make_warped_strokes(
        axes, [axis_source_y()], warp, AXES_COLOR, AXIS_WIDTH
    )[0]


def x_label_position(axes, s):
    """Scene position of the x-axis label for a given warp.

    The label rides the end of the (possibly bent) frame and is placed below
    the arrow shaft, so it never sits on the axis and always stays inside the
    canvas: the frame end itself moves with the warp, but the label keeps a
    constant distance below the shaft it belongs to.
    """
    x = visible_fs_x_endpoint(s)
    tip = np.array(axes.c2p(*F_s((x, 0.0), s))[:2], dtype=float)
    back = np.array(
        axes.c2p(*F_s((max(0.0, x - AXIS_TIP_LENGTH), 0.0), s))[:2], dtype=float)
    y = min(tip[1], back[1]) - X_LABEL_DISTANCE
    return np.array([tip[0] + X_LABEL_X_SHIFT, y, 0.])


def make_fs_axis_decor(axes, warp):
    """Tips and coordinate labels that ride the warped frame."""
    tx = Arrow(axes.c2p(0, 0), axes.c2p(AXIS_TIP_LENGTH, 0), buff=0,
               color=AXES_COLOR, stroke_width=AXIS_TIP_WIDTH,
               max_tip_length_to_length_ratio=0.45)
    ty = Arrow(axes.c2p(0, 0), axes.c2p(0, AXIS_TIP_LENGTH), buff=0,
               color=AXES_COLOR, stroke_width=AXIS_TIP_WIDTH,
               max_tip_length_to_length_ratio=0.45)
    # The black labels name the *mapped original* axes for the whole film:
    # at s=1 the x1 image is the bent F_1(x1) curve, never Cartesian z1.
    lx = MathTex("x_1", color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                 tex_template=BOLD_TEX_TEMPLATE)
    ly = MathTex("x_2", color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                 tex_template=BOLD_TEX_TEMPLATE)

    def update_x_tip(mob):
        s = warp.get_value()
        x = visible_fs_x_endpoint(s)
        start = F_s((max(0.0, x - AXIS_TIP_LENGTH), 0.0), s)
        end = F_s((x, 0.0), s)
        mob.put_start_and_end_on(axes.c2p(*start), axes.c2p(*end))

    def update_y_tip(mob):
        mob.put_start_and_end_on(
            axes.c2p(0.0, Y_MAX - AXIS_TIP_LENGTH), axes.c2p(0.0, Y_MAX))

    def update_x_label(mob):
        mob.move_to(x_label_position(axes, warp.get_value()))

    def update_y_label(mob):
        mob.move_to(axes.c2p(*(np.array([0.0, Y_MAX]) + Y_LABEL_OFFSET)))

    for mob, updater in (
        (tx, update_x_tip), (ty, update_y_tip),
        (lx, update_x_label), (ly, update_y_label),
    ):
        mob.add_updater(lambda m, fn=updater: fn(m))
        updater(mob)
    return VGroup(tx, ty), VGroup(lx, ly)


def make_history_curve(axes, md, clock, warp):
    """Faint travelled history of the closed loop under the current warp."""
    curve = _curve([axes.c2p(*F_s(md['x0'], 0))], PATH_COLOR, HISTORY_WIDTH, 0.)

    def update(m):
        pts = _partial_history(md, clock.get_value())
        s = warp.get_value()
        m.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in pts])
        m.set_stroke(opacity=HISTORY_OPACITY)
        return m

    curve.add_updater(update)
    return curve


def make_recent_trail(axes, md, clock, warp):
    """Bright tail: fixed segments, shared endpoints, newest segment at the state."""
    group = VGroup(*[
        VMobject(color=PATH_COLOR, stroke_width=TRAIL_WIDTH_MIN, fill_opacity=0.)
        for _ in range(TRAIL_SEGMENTS)
    ])
    offsets = np.linspace(0., TRAIL_WINDOW, TRAIL_SEGMENTS + 1)

    def update(group):
        t = clock.get_value()
        s = warp.get_value()
        times = t - offsets
        pts = [
            axes.c2p(*F_s(analytic_state(max(ti, T_MODEL_START), md['x0']), s))
            for ti in times
        ]
        for k, seg in enumerate(group):
            if times[k] < T_MODEL_START - 1e-12:
                # Not travelled yet: keep the segment collapsed and invisible.
                seg.set_points_as_corners([pts[0], pts[0]])
                seg.set_stroke(width=TRAIL_WIDTH_MIN, opacity=0.)
                continue
            gain = (1. - offsets[k] / TRAIL_WINDOW) ** TRAIL_AGE_GAMMA
            seg.set_points_as_corners(pts[k:k + 2])
            seg.set_stroke(
                width=TRAIL_WIDTH_MIN + (TRAIL_WIDTH_MAX - TRAIL_WIDTH_MIN) * gain,
                opacity=TRAIL_OPACITY_MIN + (TRAIL_OPACITY_MAX - TRAIL_OPACITY_MIN) * gain,
            )
        return group

    group.add_updater(update)
    return group


def make_state_dot(axes, md, clock, warp):
    """Solid state marker; follows the analytic state under the current warp."""
    dot = Dot(axes.c2p(*F_s(md['x0'], warp.get_value())), radius=DOT_RADIUS,
              color=PATH_COLOR, fill_opacity=1.)
    dot.add_updater(
        lambda m: m.move_to(
            axes.c2p(*F_s(analytic_state(clock.get_value(), md['x0']), warp.get_value()))
        )
    )
    return dot


def _z_axes_reveal(warp_value):
    """Opacity of the new-coordinate frame: the twisted chart's axes only.

    The dashed blue frame belongs to the design chart, so it is shown *only*
    at ``s = 1`` and hidden at every interior parameter: it never poses as
    the axes of the intermediate ``q`` chart.
    """
    return 1.0 if float(warp_value) >= 1.0 else 0.0


def _stage_opacity(warp_value, stage):
    """Exactly which equation stage the chart parameter calls for.

    The stages are exclusive: the z system is shown *only* at ``s = 1``, the
    x system *only* at ``s = 0``, and at every interior parameter only the
    intermediate-coordinate relations (plus the frozen model time).  There
    is no crossfade.
    """
    s = float(warp_value)
    if stage == "x":
        return 1.0 if s <= 0.0 else 0.0
    if stage == "z":
        return 1.0 if s >= 1.0 else 0.0
    return 1.0 if 0.0 < s < 1.0 else 0.0


def make_z_axis_labels(axes):
    """Labels on the *true* straight z axes, never on a bent x image."""
    z1 = MathTex("z_1", color=Z_AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                 tex_template=BOLD_TEX_TEMPLATE)
    z2 = MathTex("z_2", color=Z_AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                 tex_template=BOLD_TEX_TEMPLATE)
    # z1 rides the horizontal axis beyond every trajectory's x1 reach; z2
    # rides the vertical axis on the side opposite the black x2 label.
    z1.move_to(axes.c2p(X_MAX - 0.25, 0.26))
    z2.move_to(axes.c2p(-0.45, Y_MAX - 0.32))
    return z1, z2


def make_z_axes(axes, warp):
    """Straight dashed z1 (z2=0) and z2 (z1=0), faded out on the restore.

    ``z2`` is geometrically coincident with the image of the original ``x_2``
    axis, so the black solid axis and the blue dashed axis are drawn on top
    of each other and only the colour tells them apart.
    """
    z1_line = Line(axes.c2p(X_MIN, 0.0), axes.c2p(X_MAX, 0.0),
                   color=Z_AXES_COLOR, stroke_width=AXIS_WIDTH)
    z2_line = Line(axes.c2p(0.0, Y_MIN), axes.c2p(0.0, Y_MAX),
                   color=Z_AXES_COLOR, stroke_width=AXIS_WIDTH)
    z1 = DashedVMobject(z1_line, num_dashes=13, dashed_ratio=0.62,
                        color=Z_AXES_COLOR)
    z2 = DashedVMobject(z2_line, num_dashes=13, dashed_ratio=0.62,
                        color=Z_AXES_COLOR)
    z1_tip = Arrow(axes.c2p(X_MAX - 0.18, 0.0), axes.c2p(X_MAX, 0.0), buff=0,
                   color=Z_AXES_COLOR, stroke_width=2.6,
                   max_tip_length_to_length_ratio=0.45)
    z2_tip = Arrow(axes.c2p(0.0, Y_MAX - 0.18), axes.c2p(0.0, Y_MAX), buff=0,
                   color=Z_AXES_COLOR, stroke_width=2.6,
                   max_tip_length_to_length_ratio=0.45)
    z1_label, z2_label = make_z_axis_labels(axes)
    group = VGroup(z1, z2, z1_tip, z2_tip, z1_label, z2_label)

    def update(mobject):
        opacity = _z_axes_reveal(warp.get_value())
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
                 color=GRID_COLOR, stroke_width=GRID_WIDTH)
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


def make_legend(warp):
    """Bottom-left colour key; the motion envelope never reaches this strip."""
    rows = make_legend_rows()
    rows.to_corner(DL, buff=FORMULA_MARGIN + FORMULA_PANEL_PADDING)
    card = Rectangle(
        width=rows.width + 2 * FORMULA_PANEL_PADDING,
        height=rows.height + 2 * FORMULA_PANEL_PADDING,
        fill_color=WHITE, fill_opacity=FORMULA_PANEL_OPACITY, stroke_width=0,
    ).move_to(rows)
    card.set_z_index(FORMULA_Z_INDEX - 1)
    rows.set_z_index(FORMULA_Z_INDEX)

    def update(mobject):
        rows[1].set_opacity(_z_axes_reveal(warp.get_value()))
        return mobject

    group = VGroup(card, rows)
    group.add_updater(update)
    update(group)
    group.card = card
    group.rows = rows
    return group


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


def make_formula(clock, warp):
    """Top-left readout of the closed loop in the coordinates on screen.

    The card carries the model clock ``t`` and the chart parameter ``s`` plus
    the change of coordinates; the system underneath follows the picture:
    the z system while the frame is twisted, the x system after the restore,
    and only the intermediate-coordinate relations while it is being
    restored.  ``t`` therefore visibly freezes for the whole homotopy.

    The readout sits on a white knockout panel: the coordinate net reaches
    the frame edge, and the panel is the quiet zone that keeps the equations
    legible.  It lives in the top-left corner, above the motion envelope, so
    it never covers a trajectory, a trail or a state dot.
    """
    t_row = _readout("t=", clock.get_value(), TEXT_COLOR)
    s_row = _readout("s=", warp.get_value(), Z_AXES_COLOR)
    # Shown next to the live (held) t during the homotopy only: the model
    # time is frozen while the chart, not the state, moves.
    t_const = MathTex(r"t=\text{const.}", font_size=FORMULA_FONT_SIZE,
                      color=TEXT_COLOR, tex_template=BOLD_TEX_TEMPLATE)
    readout = VGroup(t_row, t_const, s_row).arrange(RIGHT, buff=0.24)
    relation = MathTex(FORMULA_COORD_CHANGE, color=TEXT_COLOR,
                       font_size=FORMULA_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)
    z_system = MathTex(FORMULA_SYSTEM["z"], color=TEXT_COLOR,
                       font_size=FORMULA_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)
    q_system = MathTex(FORMULA_HOMOTOPY, color=TEXT_COLOR,
                       font_size=FORMULA_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)
    x_system = MathTex(FORMULA_SYSTEM["x"], color=TEXT_COLOR,
                       font_size=FORMULA_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)
    systems = (z_system, q_system, x_system)

    left = -config.frame_width / 2 + FORMULA_MARGIN
    top = config.frame_height / 2 - FORMULA_MARGIN
    width = max(mob.width for mob in (*systems, relation, readout))
    readout.move_to([left + readout.width / 2, top - readout.height / 2, 0])
    relation_top = top - readout.height - FORMULA_ROW_BUFF
    relation.move_to([left + relation.width / 2,
                      relation_top - relation.height / 2, 0])
    stage_top = relation_top - relation.height - FORMULA_ROW_BUFF
    stage_height = max(mob.height for mob in systems)
    for mob in systems:
        mob.move_to([left + mob.width / 2, stage_top - mob.height / 2, 0])
    bottom = stage_top - stage_height
    card = Rectangle(
        width=width + 2 * FORMULA_PANEL_PADDING,
        height=(top - bottom) + 2 * FORMULA_PANEL_PADDING,
        fill_color=WHITE, fill_opacity=FORMULA_PANEL_OPACITY, stroke_width=0,
    ).move_to([left + width / 2, 0.5 * (top + bottom), 0])
    card.set_z_index(FORMULA_Z_INDEX - 1)
    for mob in (readout, relation, z_system, q_system, x_system):
        mob.set_z_index(FORMULA_Z_INDEX)

    def update(mobject):
        s = warp.get_value()
        z_system.set_opacity(_stage_opacity(s, "z"))
        q_system.set_opacity(_stage_opacity(s, "q"))
        x_system.set_opacity(_stage_opacity(s, "x"))
        t_const.set_opacity(_stage_opacity(s, "q"))
        t_row[1].set_value(clock.get_value())
        s_row[1].set_value(s)
        # set_value regenerates the digit glyphs at z_index 0, which would
        # drop them behind the opaque card: keep the whole family above it
        t_row[1].set_z_index(FORMULA_Z_INDEX)
        s_row[1].set_z_index(FORMULA_Z_INDEX)
        return mobject

    panel = VGroup(card, readout, relation, z_system, q_system, x_system)
    panel.add_updater(update)
    update(panel)
    panel.card = card
    panel.readout = readout
    panel.relation = relation
    panel.t_value = t_row[1]
    panel.s_value = s_row[1]
    panel.z_system = z_system
    panel.q_system = q_system
    panel.x_system = x_system
    panel.t_const = t_const
    return panel


here = Path(__file__).resolve().parent
config.media_dir = str(here / 'media')
config.tex_dir = str(here / 'media' / 'Tex')
config.video_dir = str(here / 'media' / 'videos')
config.images_dir = str(here / 'media' / 'images')
config.background_color = WHITE


class FeedbackLinearizationClosedLoop(Scene):
    """Twisted-coord motion, restore to upright X, then replay dots from x0."""

    def construct(self):
        prewarm_numeric_glyphs()
        clock = ValueTracker(T_MODEL_START)
        warp = ValueTracker(1.)  # F_s for net, axes and trails; 1=twisted, 0=Euclidean
        self.clock = clock
        self.warp = warp
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False,
            axis_config={
                'color': AXES_COLOR, 'stroke_width': AXIS_WIDTH,
                'include_numbers': False, 'include_ticks': False,
            },
        )
        formula = make_formula(clock, warp)   # picture opens in the twisted chart
        legend = make_legend(warp)
        self.readout = formula
        self.legend = legend

        data = build_trajectory_data()
        net = make_warped_net(axes, warp)
        frame = VGroup(make_warped_x_axis(axes, warp), make_warped_y_axis(axes, warp))
        frame.set_z_index(1)
        z_axes = make_z_axes(axes, warp)
        z_axes.set_z_index(2)
        fs_tips, fs_labels = make_fs_axis_decor(axes, warp)
        fs_tips.set_z_index(2)
        fs_labels.set_z_index(3)
        self.frame_labels = fs_labels
        histories, trails, dots = VGroup(), VGroup(), VGroup()
        for md in data:
            histories.add(make_history_curve(axes, md, clock, warp))
            trails.add(make_recent_trail(axes, md, clock, warp))
            dots.add(make_state_dot(axes, md, clock, warp))
        histories.set_z_index(4)
        trails.set_z_index(5)
        dots.set_z_index(6)
        for g in (net, frame, z_axes, fs_tips, fs_labels, histories, trails,
                  dots, formula, legend):
            g.update(0)
        self.add(net, frame, z_axes, fs_tips, fs_labels, histories, trails,
                 dots, formula, legend)
        self.wait(T_ESTABLISH, frozen_frame=False)

        # 1) Motion under twisted coordinates (warp stays at 1)
        self.play(
            clock.animate.set_value(T_MODEL_MORPH),
            run_time=T_TWISTED_RUN, rate_func=linear,
        )

        # 2) Restore: net, frame, z frame and trails all follow F_s s:1→0;
        #    physics frozen.  The card follows the homotopy by itself, so the
        #    z system is replaced by the q relations and then the x system.
        self.play(warp.animate.set_value(0.), run_time=T_RESTORE, rate_func=smooth)

        # The travelled history is now the Euclidean (x-plane) image: freeze it.
        histories.clear_updaters()
        for mob in histories:
            mob.clear_updaters()

        # 3) The restored frame and its x system get a short beat while the
        #    twisted-chart markers leave; the labels never change identity.
        self.play(FadeOut(trails), FadeOut(dots),
                  run_time=T_FRAME_SHOW, rate_func=linear)
        self.remove(trails, dots)

        # 4) Re-run the closed loop from x0 in the restored frame; old history stays
        replay_warp = ValueTracker(0.)
        clock.set_value(T_MODEL_START)
        replay_trails, replay_dots = VGroup(), VGroup()
        for md in data:
            replay_trails.add(make_recent_trail(axes, md, clock, replay_warp))
            replay_dots.add(make_state_dot(axes, md, clock, replay_warp))
        replay_trails.set_z_index(5)
        replay_dots.set_z_index(6)
        for g in (replay_trails, replay_dots):
            g.update(0)
        self.add(replay_trails, replay_dots)

        self.play(
            clock.animate.set_value(T_MODEL_MORPH),
            run_time=T_REPLAY, rate_func=linear,
        )

        for g in (net, frame, z_axes, fs_tips, fs_labels, histories,
                  replay_trails, replay_dots, formula, legend):
            g.clear_updaters()
            for mob in g:
                mob.clear_updaters()
        self.wait(T_FREEZE)
