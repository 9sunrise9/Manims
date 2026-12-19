"""Graphical conservative Duffing orbits: globally stable, not attractive."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    Axes, Arrow, Circle, Dot, DOWN, LEFT, Line, MathTex, ORIGIN, RIGHT, Scene, UP,
    UpdateFromAlphaFunc, VGroup, VMobject, ValueTracker, WHITE, linear,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# Export params live in export.py.
film_utils.apply_scene_export(Path(__file__), "GlobalStability")
import stability_flow_field as flow
from duffing_global import integrate, rhs

# State-space window.  x_1 and x_2 are shown at different scales -- 11.7/24
# scene units per unit of x_1, 8.4/72 per unit of x_2 -- so the drawn plane is
# anisotropic.  The axes are centred on the frame origin, so the state origin
# is the exact centre of the screen.
VIEW_X = (-12.0, 12.0)
VIEW_Y = (-36.0, 36.0)
AXES_LENGTH = (11.7, 8.4)
PLOT_CENTRE = ORIGIN
DELTA = 10.0
EPSILON = 130.0
ENERGY_BOUND = 7550.0
CLIP_HALF = (AXES_LENGTH[0] / 2, AXES_LENGTH[1] / 2)
C_AXIS = film_utils.AXIS_INK
C_ORBIT = film_utils.MAGENTA
C_FLOW = film_utils.SLATE
C_TEXT = "#2B2B2B"
W_AXIS = 3.5
W_ORBIT = 4.4
W_TICK = 2.0
W_LEADER = 1.6
OP_LEADER = 0.85
R_ORIGIN = 0.055
R_DOT = 0.100
R_START = 0.105
LEADER_GAP_START = 0.16
LEADER_GAP_EDGE = 0.04
FIELD_CELL = (0.46, 0.46)
FIELD_JITTER = 0.24
FIELD_PERIOD = 1.5
FIELD_BAND_WIDTHS = (0.05, 22.5)
FIELD_ORIGIN_CLEARANCE = 0.20
FIELD_ORBIT_CLEARANCE = 0.12
FIELD_PANEL_CLEARANCE = 0.10
MODEL_DURATION = 4.4
VIDEO_DURATION = 19.0
END_HOLD = 2.0
SAMPLES = 2401
PANEL_FONT_SIZE = 36
PANEL_BUFF = 0.16
#: reserved upper-left text zone (x_min, x_max, y_min, y_max) in frame units
PANEL_BOX = (-6.70, -2.60, 3.85, 5.00)
PANEL_PAD = 0.12
TICK_FONT_SIZE = 24
AXIS_NAME_FONT_SIZE = 26
INITIAL_FONT_SIZE = 18
TICK_LENGTH = 0.10
TICK_GAP = 0.06
X_NAME_GAP = 0.18
Y_NAME_GAP = 0.22
#: Sparse scales: a mark plus the number it carries, kept near the axis ends.
#: Each number keeps its mark's own position -- centred directly under an x mark,
#: level with a y mark -- so the association is pure alignment, never a lateral
#: shift.  Zero is left out.  So is x_1 = +-4: the +4 mark lands on the (4,0)
#: initial ring, and the pair is dropped together to keep the scale symmetric.
X_TICK_ROW = 0.28
X_TICKS = (-12.0, -8.0, 8.0, 12.0)
Y_TICKS = (-36.0, -24.0, -12.0, 12.0, 24.0, 36.0)
INITIALS = ((3.0, 9.0), (0.0, -6.0), (4.0, 0.0), (-5.0, 0.0))
#: every drawn orbit, its ring, its point, its label and its leader share one colour
COLORS = (C_ORBIT,) * len(INITIALS)
#: two motions per pass, so four initial states are drawn in two 19 s groups
GROUPS = ((0, 1), (2, 3))
#: Frame-space offsets that park each tuple in a free pocket beside its point.
#: Each one was checked against all four drawn trails: neither the label box nor
#: its leader crosses a stroke, and no two labels or leaders touch.  (4,0) has
#: no free pocket inside its own orbit -- the smaller (3,9) and (0,-6) orbits
#: fill that region -- so its label sits in the corridor the outer orbits leave
#: open above it.
INITIAL_LABEL_OFFSETS = ((-1.04, 0.15), (0.45, -0.50), (-0.01, 1.78), (-1.06, 0.60))


def build_axes(centre=PLOT_CENTRE) -> Axes:
    return Axes(
        x_range=[*VIEW_X, 2.0], y_range=[*VIEW_Y, 12.0],
        x_length=AXES_LENGTH[0], y_length=AXES_LENGTH[1],
        axis_config={"color": C_AXIS, "stroke_width": W_AXIS,
                     "include_ticks": False, "include_numbers": False},
        tips=False,
    ).move_to(centre)


def solution_points(axes, states):
    return np.asarray([axes.c2p(float(q), float(p)) for q, p in states], dtype=float)


def build_panel() -> VGroup:
    """The upper-left text block: the system in the state components only."""
    lines = [
        MathTex(r"\dot x_1 = x_2", color=C_TEXT, font_size=PANEL_FONT_SIZE),
        MathTex(r"\dot x_2 = -x_1 - 3x_1^{3}", color=C_TEXT, font_size=PANEL_FONT_SIZE),
    ]
    return VGroup(*lines).arrange(DOWN, buff=PANEL_BUFF, aligned_edge=LEFT)


def place_panel(panel) -> VGroup:
    """Pin the panel inside the reserved upper-left text zone."""
    panel.move_to(np.array([
        PANEL_BOX[0] + PANEL_PAD + panel.width / 2,
        PANEL_BOX[3] - PANEL_PAD - panel.height / 2,
        0.0,
    ]))
    return panel


def build_ticks(axes) -> VGroup:
    """Numeric scales: a tick mark on the axis and the number it carries.

    Every number keeps the true position of its mark: an x number is centred
    directly below its mark and a y number sits level with its mark, so the
    reading is pure alignment and never a sideways nudge.
    """
    ticks = VGroup()
    for value in X_TICKS:
        base = axes.c2p(value, 0.0)
        ticks.add(Line(base, base + DOWN * TICK_LENGTH,
                       color=C_AXIS, stroke_width=W_TICK))
        number = MathTex(f"{value:g}", font_size=TICK_FONT_SIZE, color=C_TEXT)
        number.move_to(base + DOWN * X_TICK_ROW)
        ticks.add(number)
    for value in Y_TICKS:
        base = axes.c2p(0.0, value)
        ticks.add(Line(base, base + LEFT * TICK_LENGTH,
                       color=C_AXIS, stroke_width=W_TICK))
        number = MathTex(f"{value:g}", font_size=TICK_FONT_SIZE, color=C_TEXT)
        number.next_to(base + LEFT * TICK_LENGTH, LEFT, buff=TICK_GAP)
        ticks.add(number)
    return ticks


def build_axis_names(axes) -> VGroup:
    """Name the two state components where their axes end."""
    x_name = MathTex(r"x_1", font_size=AXIS_NAME_FONT_SIZE, color=C_TEXT)
    x_name.next_to(axes.c2p(VIEW_X[1], 0.0), RIGHT, buff=X_NAME_GAP)
    y_name = MathTex(r"x_2", font_size=AXIS_NAME_FONT_SIZE, color=C_TEXT)
    y_name.next_to(axes.c2p(0.0, VIEW_Y[1]), UP, buff=Y_NAME_GAP)
    return VGroup(x_name, y_name)


def _label_leader(point, label, color) -> Line:
    """A hairline from a state to the near edge of its label box."""
    centre = np.asarray(label.get_center(), dtype=float)
    direction = centre - point
    direction[2] = 0.0
    length = float(np.linalg.norm(direction))
    unit = direction / length
    half = np.array([label.width / 2.0, label.height / 2.0])
    reach = np.min(np.where(np.abs(unit[:2]) > 1.0e-9,
                            half / np.maximum(np.abs(unit[:2]), 1.0e-9), np.inf))
    edge = point + direction * (1.0 - reach / length)
    start = point + unit * LEADER_GAP_START
    stop = edge - unit * LEADER_GAP_EDGE
    return Line(start, stop, color=color, stroke_width=W_LEADER, stroke_opacity=OP_LEADER)


def build_initial_labels(axes) -> VGroup:
    """Name each drawn initial state with its actual tuple, in the orbit colour."""
    labels = VGroup()
    for initial, offset, color in zip(INITIALS, INITIAL_LABEL_OFFSETS, COLORS):
        point = axes.c2p(*initial)
        text = MathTex(rf"({initial[0]:g},{initial[1]:g})",
                       font_size=INITIAL_FONT_SIZE, color=color)
        text.move_to(point + np.array([offset[0], offset[1], 0.0]))
        labels.add(VGroup(_label_leader(point, text, color), text))
    return labels


def frame_rhs(axes, rhs):
    """Push a state-space right-hand side into frame units through ``axes``.

    The screen map here is deliberately anisotropic -- x_1 and x_2 carry
    different scales -- so the field is carried by the two axis basis vectors,
    which is the exact derivative of the drawn position map: not one isotropic
    scale, and not a normalised direction that would only resemble the field.
    The axes are centred on the frame origin, which shifts nothing here: the
    basis vectors alone define the image.
    """
    origin = axes.c2p(0.0, 0.0)
    basis_q = axes.c2p(1.0, 0.0) - origin
    basis_p = axes.c2p(0.0, 1.0) - origin

    def f(point):
        q, p = axes.p2c(point)
        dq, dp = np.asarray(rhs(np.array([float(q), float(p)])), dtype=float).reshape(2)
        return basis_q * dq + basis_p * dp

    return f


def build_field(axes, gamma, trajectories, keep_out=()):
    """Dense grey-blue field of the real system, over the plot rectangle.

    The shared seed grid, clip rectangle and keep-out predicates are all
    written around the frame origin, and the axes are centred there, so the
    layer needs no local copy and no shift: the frame origin is the plot
    origin.  The layer's geometry is fixed at build time and its updater only
    rewrites strokes.
    """
    field_rhs = frame_rhs(axes, lambda z: rhs(0.0, z, gamma))
    boxes = [flow.box(mob, FIELD_PANEL_CLEARANCE) for mob in keep_out]
    blocked = [(solution_points(axes, states), FIELD_ORBIT_CLEARANCE)
               for states in trajectories]
    may_draw = flow.drawable(
        CLIP_HALF, boxes=boxes,
        discs=[(0.0, 0.0, FIELD_ORIGIN_CLEARANCE)], polylines=blocked,
    )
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


def keep_out_leaves(groups) -> list:
    """Flatten labelled furniture to the individual boxes the field must avoid.

    A whole group's bounding box would span the plot and blank the entire
    layer, so only the drawn leaves -- each number, each stroke -- are used.
    """
    leaves = []
    for group in groups:
        for member in group.submobjects or (group,):
            leaves.extend(member.submobjects or (member,))
    return leaves


class GlobalStability(Scene):
    def construct(self):
        self.camera.background_color = WHITE
        axes = build_axes()
        trajectories = [integrate(initial, 0.0, MODEL_DURATION, samples=SAMPLES)[1]
                        for initial in INITIALS]

        panel = place_panel(build_panel()).set_z_index(10)
        ticks = build_ticks(axes).set_z_index(3)
        names = build_axis_names(axes).set_z_index(3)
        labels = build_initial_labels(axes).set_z_index(7)
        field = build_field(axes, 0.0, trajectories,
                            keep_out=(panel, *keep_out_leaves((ticks, names, labels))))
        field.set_z_index(-2)
        arrows = VGroup(
            Arrow(axes.x_axis.get_start(), axes.x_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.18, max_tip_length_to_length_ratio=0.025),
            Arrow(axes.y_axis.get_start(), axes.y_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.18, max_tip_length_to_length_ratio=0.025),
        ).set_z_index(2)
        axes.set_z_index(1)
        origin = Dot(axes.c2p(0.0, 0.0), radius=R_ORIGIN, color=C_AXIS).set_z_index(3)
        self.add(field, axes, arrows, ticks, names, origin, labels, panel)
        model_time = ValueTracker(0.0)
        field.add_updater(flow.field_updater(model_time))

        motions = []
        for initial, color, states in zip(INITIALS, COLORS, trajectories):
            start = axes.c2p(*initial)
            ring = Circle(radius=R_START, stroke_color=color, stroke_width=2.4,
                          fill_opacity=0).move_to(start).set_z_index(4)
            trail = VMobject(stroke_color=color, stroke_width=W_ORBIT).set_z_index(5)
            trail.set_points_as_corners([start, start])
            dot = Dot(start, color=color, radius=R_DOT).set_z_index(6)
            motion = VGroup(trail, dot)
            self.add(ring, motion)
            motions.append((motion, states))

        for group in GROUPS:
            clock_end = model_time.get_value() + MODEL_DURATION
            animations = [
                UpdateFromAlphaFunc(
                    motions[index][0],
                    lambda mob, alpha, s=motions[index][1]: update_solution_time(
                        mob, alpha, s, axes),
                    rate_func=linear,
                )
                for index in group
            ]
            self.play(
                *animations,
                model_time.animate.set_value(clock_end),
                run_time=VIDEO_DURATION, rate_func=linear,
            )
        self.wait(END_HOLD)


if __name__ == "__main__":
    pass
