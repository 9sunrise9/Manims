#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lyapunov stability of the equilibrium: delta implies eps, drawn as two revolutions.

The system, the initial value and the two neighbourhoods (design document §1-3):

    x1' = x2
    x2' = -x1 - 3 x1^3                      the only vector field in this file
    ||x(0)|| = 0.6403 < delta = 0.65 < eps = 0.85

The orbit is integrated once with RK4 (step 0.01, dense until x1 comes back
through x1(0) with positive velocity), then that measured closed path is
concatenated for two displayed revolutions.  It is the same orbit the background
flow is integrated from, so the picture cannot contradict the maths.

Background layer (ANIMATION_STYLE_GUIDE.md sections 2, 3.3, 4.4): the layer is a
flow field, not a quiver plot.  Streamlines of f are integrated once with RK4 in
frame units, frozen, and only re-stroked per frame; a soft band travels along
each line with phase tau(s) - t, where tau(s) = integral ds/|f|, so every crest
running downstream at the actual local speed.  Because dtau/ds = 1/|f| the
crest's spatial width is period*|f|/2 frame units, and the band gate holds that
width inside FIELD_MIN_BAND_WIDTH..FIELD_MAX_BAND_WIDTH by way of the frame
speeds band_fwhm inverts.  The budget gates the crest and nothing else: outside
its window the streamline is still drawn, carrying its base stroke and no band,
so the layer covers the paper (outside explicit keep-outs for equilibrium disc,
drawn orbit and labels) on the finite sampling grid -- the seed cell is 0.68
frame units, mirrored into all four quadrants; the equilibrium marker is
excluded via origin-disc clearance (coverage measured on the paper_sample grid;
no claim of continuous-plane guarantee outside sampled points and keep-outs).
The conserved energy
H = x2^2/2 + x1^2/2 + 3 x1^4/4 makes these streamlines closed ovals; the
negative angular cross product only establishes clockwise circulation.  Each
closed line carries a whole number of crests and wraps seamlessly at the join.
No arrow and no particle is drawn anywhere in this file.  The layer itself
lives in ``stability_flow_field.py`` and is shared with
``lyapunov_asymptotic_local.py``.

Clock: one shared model-time ValueTracker advances at FIELD_RATE model units per
video second.  The field reads it directly; trajectory fraction is mapped
explicitly from the scheduled video interval [T_ORBIT_START,
T_ORBIT_START + T_ORBIT_MOVE].  The 14-second interval displays two full laps at
7 seconds per lap, and the clock is not advanced during the final hold.

Render (run from repository root; media is stored beside this topic):

    manim render \
        --media_dir "stability_definition/lyapunov_stability" \
        "stability_definition/lyapunov_stability/lyapunov_stability_animation.py" LyapunovStabilityAnimation

Quick low-resolution smoke render (identical timing):

    LYAPUNOV_SMOKE=1 manim render \
        --media_dir "stability_definition/lyapunov_stability" \
        "stability_definition/lyapunov_stability/lyapunov_stability_animation.py" LyapunovStabilityAnimation
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Axes,
    Circle,
    Create,
    DashedVMobject,
    DecimalNumber,
    Dot,
    FadeIn,
    MathTex,
    ReplacementTransform,
    Scene,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    config,
    linear,
)

import stability_flow_field as flow

import utils as film_utils

_SMOKE = os.environ.get("LYAPUNOV_SMOKE", "") != ""
config.pixel_width, config.pixel_height = (854, 480) if _SMOKE else (1440, 1080)
config.frame_rate = 15 if _SMOKE else 30


# --------------------------------------------------------------------------- #
# The model.  One right-hand side, used by the orbit *and* by the field.
# --------------------------------------------------------------------------- #
def vector_field(state) -> np.ndarray:
    """x1' = x2, x2' = -x1 - 3 x1^3 -- the system itself, never -grad V."""
    x1, x2 = state
    return np.array([x2, -x1 - 3.0 * x1**3], dtype=float)


def field_rhs():
    """The drawn field is this system's own right-hand side."""
    return vector_field


def integrate_one_orbit(initial_state, step=0.01, search_duration=8.0):
    """RK4-integrate through the first return to x1(0) with positive velocity."""
    count = int(round(search_duration / step))
    states = np.empty((count + 1, 2), dtype=float)
    states[0] = initial_state
    for i in range(count):
        state = states[i]
        k1 = vector_field(state)
        k2 = vector_field(state + 0.5 * step * k1)
        k3 = vector_field(state + 0.5 * step * k2)
        k4 = vector_field(state + step * k3)
        states[i + 1] = state + (step / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)

    crossing = next(
        i for i in range(1, count)
        if states[i, 0] < initial_state[0] <= states[i + 1, 0] and states[i + 1, 1] > 0
    )
    fraction = (initial_state[0] - states[crossing, 0]) / (states[crossing + 1, 0] - states[crossing, 0])
    endpoint = states[crossing] + fraction * (states[crossing + 1] - states[crossing])
    orbit = np.vstack((states[:crossing + 1], endpoint))
    times = np.arange(len(orbit), dtype=float) * step
    times[-1] = (crossing + fraction) * step
    return times, orbit


# --------------------------------------------------------------------------- #
# Initial value and the two Euclidean neighbourhoods.
# --------------------------------------------------------------------------- #
EPSILON = 0.85
DELTA = 0.65
# H = 0.5||x||^2 + 0.75x_1^4 is conserved, so every initial ||x(0)||<delta
# obeys ||x(t)|| <= sqrt(delta^2 + 1.5delta^4) for all t.
DELTA_ENERGY_RADIUS = float(np.sqrt(DELTA**2 + 1.5 * DELTA**4))
INITIAL_STATE = np.array([0.64, 0.02])

ORBIT_PERIOD_TIMES, ORBIT_PERIOD_STATES = integrate_one_orbit(INITIAL_STATE)
ORBIT_PERIOD = float(ORBIT_PERIOD_TIMES[-1])
ORBIT_TIMES = np.concatenate(
    (ORBIT_PERIOD_TIMES, ORBIT_PERIOD_TIMES[1:] + ORBIT_PERIOD)
)
ORBIT_STATES = np.concatenate(
    (ORBIT_PERIOD_STATES, ORBIT_PERIOD_STATES[1:]), axis=0
)
ORBIT_RADII = np.linalg.norm(ORBIT_STATES, axis=1)
if not (DELTA_ENERGY_RADIUS < EPSILON
        and np.linalg.norm(INITIAL_STATE) < DELTA
        and ORBIT_RADII.max() > DELTA
        and ORBIT_RADII.max() < EPSILON):
    raise ValueError("The full delta-ball and selected orbit must stay within epsilon")
# --------------------------------------------------------------------------- #
# View.  Isotropic: one frame unit per state unit on both axes.
# --------------------------------------------------------------------------- #
VIEW_X = (-1.82, 1.82)
VIEW_Y = (-1.40, 1.40)
AXES_LENGTH = (11.7, 9.0)
UNIT = AXES_LENGTH[0] / (VIEW_X[1] - VIEW_X[0])
if abs(UNIT * (VIEW_Y[1] - VIEW_Y[0]) - AXES_LENGTH[1]) > 1.0e-9:
    raise ValueError("the screen map must be isotropic")
CLIP_HALF = (0.5 * AXES_LENGTH[0], 0.5 * AXES_LENGTH[1])

# --------------------------------------------------------------------------- #
# Style (guide section 4.2/4.3).  Semantic colours, not decoration.
# --------------------------------------------------------------------------- #
C_AXIS = film_utils.AXIS_INK
C_TEXT = "#2B2B2B"
C_ORBIT = film_utils.MAGENTA  # the state and its whole orbit
C_EPS = "#D39A24"         # the eps neighbourhood
C_DELTA = "#BB3FA8"       # the delta neighbourhood, safe initial values
C_DELTA_FILL = "#AFC9C3"

# Foreground weight, stated for the 1440x1080 delivery: the background layer is
# a texture across the whole paper, so everything the viewer has to read is at
# least twice the field's own stroke and every marker is a readable disc.
W_AXIS = 3.6
W_ORBIT = 4.6
W_BALL = 4.2
R_ORIGIN = 0.060
R_DOT = 0.105
LABEL_SCALE = 0.72
PANEL_SCALE = 0.95        # the equation panel and the live state under it
OP_EPS_FILL = 0.72        # calms the background inside the eps ball; on white
OP_DELTA_FILL = 0.30      # the safe set stays the quieter region

Z_AXES, Z_TRACE, Z_DOT, Z_PANEL = 1.0, 2.0, 3.0, 4.0

# --------------------------------------------------------------------------- #
# Background flow layer (guide section 4.4, scaled to this plot).
# --------------------------------------------------------------------------- #
FIELD_PERIOD = 1.5         # model time between crests on one line
ORBIT_SECONDS_PER_LAP = 7.0
FIELD_RATE = ORBIT_PERIOD / ORBIT_SECONDS_PER_LAP
#: Seed spacing is uniform and includes the plot axes; an extra half-cell row
#: reaches the paper edges.  The grid is mirrored into all four quadrants.
#: 0.68 frame units is the coarsening of the 0.46 cell that halves the drawn
#: field.  Measured with this scene's real label keep-outs and the current
#: x(0) = (0.64, 0.02) orbit: 524 seeds at the 0.46 cell and 262 at this cell,
#: i.e. the same factor two, and 100 % of the 23659 free paper_sample points
#: within the unchanged 0.69 frame-unit reach, with no hole beyond the
#: equilibrium disc (largest gap 0.332 frame units).  The 262 count holds for
#: every cell in 0.67922 .. 0.68012; 260 is not reachable at any cell here.
FIELD_CELL = (0.68, 0.68)
FIELD_MIRROR = True
FIELD_JITTER = 0.24
#: One crest is a cosine of phase (tau - t - phase_0)/period with dtau/ds =
#: 1/|f|, so its spatial full width at half maximum is period*|f|/2 frame units
#: -- a width that grows with the local frame speed (see
#: ``stability_flow_field.band_fwhm``).  The budget is stated in those frame
#: units and enforced as a frame-speed floor and cap, never as a ratio of the
#: period to a speed.
#: a crest must never be thinner than this many frame units, or it would alias
FIELD_MIN_BAND_WIDTH = 0.05
#: ... and never wider than this, or a crest would be stretched over so much of
#: the line it rides that the band would stop reading as travelling ink.  This
#: is a separate legibility rule, not part of the anti-aliasing floor.  Both
#: ends gate the crest only: outside the window the streamline is still drawn,
#: carrying its base stroke and no band.
FIELD_MAX_BAND_WIDTH = 22.5
FIELD_ORIGIN_CLEARANCE = 0.80    # keep the field off the equilibrium marker
FIELD_ORBIT_CLEARANCE = 0.10     # background may pass beneath the bold trajectory
FIELD_LABEL_CLEARANCE = 0.10     # ... and off the live numbers

# --------------------------------------------------------------------------- #
# Timeline: the intro through x(0) remains 9 s; two turns take 14 s at the
# existing 7 s per-turn pace, followed by the same label change and frozen hold.
T_AXES_HOLD = 2.0        # 0.0 -> 2.0    axes + equilibrium, present in frame one
T_EPS_IN = 0.6           # 2.0 -> 2.6
T_EPS_HOLD = 2.4         # 2.6 -> 5.0
T_DELTA_IN = 0.6         # 5.0 -> 5.6
T_DELTA_HOLD = 1.4       # 5.6 -> 7.0
T_PANEL_IN = 0.6         # 7.0 -> 7.6    equations + live state
T_START_HOLD = 1.4       # 7.6 -> 9.0
T_ORBIT_MOVE = 2.0 * ORBIT_SECONDS_PER_LAP  # two periods at the original 7 s per lap
T_LABEL = 0.5            # 23.0 -> 23.5  x(0) becomes x(t)
T_END_HOLD = 3.5         # 23.5 -> 27.0
SEGMENTS = (
    ("axes hold", T_AXES_HOLD),
    ("eps appear", T_EPS_IN),
    ("eps hold", T_EPS_HOLD),
    ("delta appear", T_DELTA_IN),
    ("delta hold", T_DELTA_HOLD),
    ("panel appears", T_PANEL_IN),
    ("initial condition hold", T_START_HOLD),
    ("orbit moves", T_ORBIT_MOVE),
    ("label", T_LABEL),
    ("end hold", T_END_HOLD),
)
TOTAL_RUNTIME = sum(seconds for _, seconds in SEGMENTS)
T_ORBIT_START = sum(seconds for _, seconds in SEGMENTS[:7])


# --------------------------------------------------------------------------- #
# Scene furniture, built once and shared with the tests.
# --------------------------------------------------------------------------- #
def build_axes() -> Axes:
    """The plot: one isotropic, tick-free pair of axes, drawn in frame zero."""
    return Axes(
        x_range=[VIEW_X[0], VIEW_X[1], 0.4],
        y_range=[VIEW_Y[0], VIEW_Y[1], 0.4],
        x_length=AXES_LENGTH[0],
        y_length=AXES_LENGTH[1],
        axis_config={
            "color": C_AXIS,
            "stroke_width": W_AXIS,
            "include_ticks": False,
            "include_numbers": False,
        },
        tips=False,
    ).move_to(np.zeros(3))


def drawn_trajectories(axes=None) -> list[np.ndarray]:
    """The drawn orbit in frame coordinates -- the one curve the field avoids."""
    axes = build_axes() if axes is None else axes
    return [np.array([axes.c2p(float(x), float(y)) for x, y in ORBIT_STATES[::4]])]


def field_min_frame_speed() -> float:
    """The guard: the frame speed below which one crest is thinner than budget.

    A crest's spatial half-maximum width is ``FIELD_PERIOD * |f| / 2`` frame
    units, so keeping it at least ``FIELD_MIN_BAND_WIDTH`` wide is exactly
    ``|f| >= 2 * FIELD_MIN_BAND_WIDTH / FIELD_PERIOD``.  It is a *floor*: slow
    field is what narrows a crest into aliasing.  These two numbers are the
    configured guard the band gate applies, not a measurement of the layer; what
    the layer actually draws is measured off its own points in `field_report`.
    """
    return flow.min_band_speed(FIELD_PERIOD, FIELD_MIN_BAND_WIDTH)


def field_max_frame_speed() -> float:
    """The guard: the frame speed above which one crest is wider than budget.

    The mirror image of `field_min_frame_speed` and a different rule.  Where
    |f| exceeds this the crest is stretched over more than half of the plotted
    width and the layer thickens into a flat tint instead of carrying bands.
    Fast field cannot alias, so this is not a substitute for the anti-aliasing
    floor, and the two are kept apart on purpose.  Past it the streamline keeps
    being drawn -- only its crest is left off.
    """
    return flow.max_band_speed(FIELD_PERIOD, FIELD_MAX_BAND_WIDTH)


def field_blank_radius() -> float:
    """Clearance radius around the equilibrium marker that the layer deliberately avoids.

    This origin disc is a drawing keep-out for the equilibrium marker (see
    FIELD_ORIGIN_CLEARANCE); the layer is cut there so the marker remains
    readable. Coverage is assessed on the finite paper_sample grid, which excludes
    this disc and the orbit corridor; label boxes only mask field drawing.
    """
    return FIELD_ORIGIN_CLEARANCE


def scene_may_draw(axes: Axes, keep_out=()):
    """The one predicate the background layer is cut by: keep-out geometry only.

    ``keep_out`` is whatever has to stay readable -- the axis names, the eps and
    delta labels, the live panel.  The equilibrium marker and the drawn orbit are
    always avoided.  The crest width budget is *not* a cut here: it decides where
    a band is drawn (`stability_flow_field.band_gate`), so a slow or a fast
    corner still shows its streamline and the paper keeps no bare patches.  Every
    rule is a property of the plane, so where a streamline is cut is fixed in
    space and cannot flicker.
    """
    boxes = [flow.box(mob, FIELD_LABEL_CLEARANCE) for mob in keep_out]
    polylines = [(drawn_trajectories(axes)[0], FIELD_ORBIT_CLEARANCE)]
    return flow.drawable(
        CLIP_HALF,
        boxes=boxes,
        discs=[(0.0, 0.0, FIELD_ORIGIN_CLEARANCE)],
        polylines=polylines,
    )


def flow_field_group(axes: Axes, keep_out=()):
    """Build the background layer once: frozen streamlines plus their bands."""
    f = flow.frame_rhs(axes, vector_field)
    return flow.field_group(
        f, CLIP_HALF, FIELD_CELL, scene_may_draw(axes, keep_out),
        period=FIELD_PERIOD, jitter=FIELD_JITTER, mirror=FIELD_MIRROR,
        band_widths=(FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH),
    )


def paper_sample(axes: Axes, n_x: int = 181, n_y: int = 141) -> np.ndarray:
    """The plotting paper, minus the geometry the layer is kept off.

    The label boxes are scene objects, so they are not part of this sample: what
    is measured here is whether the *field* reaches the paper, which is a
    statement about the layer and not about where the text happens to sit.  The
    clip boundary is excluded as well -- the draw predicate refuses it, so it is
    not paper any line could reach.
    """
    clear = flow.drawable(
        CLIP_HALF,
        discs=[(0.0, 0.0, FIELD_ORIGIN_CLEARANCE)],
        polylines=[(drawn_trajectories(axes)[0], FIELD_ORBIT_CLEARANCE)],
    )
    grid = np.array([[x, y, 0.0]
                     for y in np.linspace(-CLIP_HALF[1], CLIP_HALF[1], n_y)
                     for x in np.linspace(-CLIP_HALF[0], CLIP_HALF[0], n_x)])
    free = ((np.abs(grid[:, 0]) < CLIP_HALF[0])
            & (np.abs(grid[:, 1]) < CLIP_HALF[1])
            & np.array([bool(clear(point)) for point in grid]))
    return grid[free]


def field_report(group, background: float) -> None:
    """What the layer actually is, printed into the render log.

    The configured guard and the measured layer are two different things and are
    printed as two different lines: the guard is the pair of speeds the budget
    solves to, the drawn range is measured off the points the layer really has.
    """
    lines = list(group.field_lines_data)
    crests = [line.travel_span / line.period for line in lines]
    axes = build_axes()
    f = flow.frame_rhs(axes, vector_field)
    speeds = np.array([float(np.linalg.norm(f(point)))
                       for line in lines for point in line.points])
    # the crest widths that are actually drawn, i.e. of the pieces the budget
    # leaves open -- a piece the gate closes carries no crest to measure
    banded = 0
    banded_widths: list[float] = []
    for line in lines:
        gate = flow.band_gate(line, FIELD_MIN_BAND_WIDTH, FIELD_MAX_BAND_WIDTH)
        if not bool(np.any(gate)):
            continue
        line_speed = np.array([float(np.linalg.norm(f(point))) for point in line.points])
        width = 0.5 * line.period * np.maximum(line_speed[:-1], line_speed[1:])
        banded += int(np.sum(gate))
        banded_widths.extend(float(value) for value in width[gate])
    paper = paper_sample(axes)
    coverage = flow.coverage_report(
        paper, lines, reach=1.5 * max(FIELD_CELL), blank_radius=field_blank_radius())
    print("\n[lyapunov_stability_animation] background flow")
    print(f"  seeds drawn          {len(group.field_seeds)}")
    print(f"  streamlines          {len(lines)}"
          f" ({sum(1 for line in lines if line.closed)} closed)")
    print(f"  line pieces          {sum(len(line.points) - 1 for line in lines)}")
    print(f"  seed cell [frame]    {FIELD_CELL[0]:.2f} x {FIELD_CELL[1]:.2f}, mirrored "
          f"into all four quadrants")
    print(f"  arc length [frame]   "
          f"{min(line.length for line in lines):.3f} .. {max(line.length for line in lines):.3f}")
    print(f"  crests per line      {min(crests):.2f} .. {max(crests):.2f}")
    print(f"  band period [model]  {FIELD_PERIOD:.3f} nominal; "
          f"a whole number of crests on every closed line")
    print(f"  crest width budget   {FIELD_MIN_BAND_WIDTH:.3f} .. {FIELD_MAX_BAND_WIDTH:.1f} "
          f"frame units (full width at half maximum)")
    print(f"  frame speed guard    {field_min_frame_speed():.4f} .. "
          f"{field_max_frame_speed():.2f} frame/model (configured, gates the crest only)")
    print(f"  frame speed drawn    {speeds.min():.4f} .. {speeds.max():.2f} frame/model "
          f"(measured on the drawn points)")
    drawn_width = (f"{min(banded_widths):.4f} .. {max(banded_widths):.2f}"
                   if banded_widths else "none drawn")
    print(f"  crest width drawn    {drawn_width} frame units over "
          f"{banded} banded pieces")
    print(f"  paper within reach   {coverage['within reach'] * 100:.1f} % of "
          f"{coverage['points sampled']} free paper points within "
          f"{coverage['reach [frame]']:.2f} frame units; "
          f"{coverage['holes beyond the blank disc']} holes beyond the "
          f"{coverage['blank disc [frame]']:.2f} equilibrium disc")
    print(f"  background clock     {background:.4f} model units "
          f"({background / FIELD_RATE:.1f} video s); shared clock drives "
          f"the field and the mapped {T_ORBIT_MOVE:.1f} s orbit interval")
    print(f"  runtime (s)          {TOTAL_RUNTIME:.3f}")


# --------------------------------------------------------------------------- #
# The scene.
class LyapunovStabilityAnimation(Scene):
    """27 s, 4:3, white: the eps/delta neighbourhoods and two laps of f."""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        axes = build_axes()
        frame_w = config.frame_width
        frame_h = frame_w * config.pixel_height / config.pixel_width

        # --- everything static is placed before the field is integrated, so the
        # --- field can be kept off it.  Nothing is added to the scene yet: each
        # --- object still enters on its own schedule.
        axis_arrows = VGroup(
            Arrow(axes.x_axis.get_start(), axes.x_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.14, max_tip_length_to_length_ratio=0.02),
            Arrow(axes.y_axis.get_start(), axes.y_axis.get_end(), buff=0, color=C_AXIS,
                  stroke_width=W_AXIS, tip_length=0.14, max_tip_length_to_length_ratio=0.02),
        ).set_z_index(Z_AXES)
        x1_label = MathTex("x_1", color=C_AXIS).scale(LABEL_SCALE).next_to(
            axes.x_axis.get_end(), RIGHT, buff=0.08).set_z_index(Z_PANEL)
        x2_label = MathTex("x_2", color=C_AXIS).scale(LABEL_SCALE).next_to(
            axes.y_axis.get_end(), UP, buff=0.08).set_z_index(Z_PANEL)
        center = axes.c2p(0, 0)
        origin = Dot(center, radius=R_ORIGIN, color=C_AXIS).set_z_index(Z_AXES)

        # Inward of the former (0.52, 0.52) spot, which the current orbit runs
        # through.  Measured ink clearances at (0.49, 0.49): 6.1 px to the
        # orbit centreline, 3.9 px to the delta ring stroke, 41.2 px to the
        # eps ring at 1440 px width.
        eps_label = MathTex(r"\epsilon", color=C_EPS).scale(LABEL_SCALE).move_to(
            axes.c2p(0.49, 0.49)).set_z_index(Z_PANEL)
        delta_label = MathTex(r"\delta", color=C_DELTA).scale(LABEL_SCALE).move_to(
            axes.c2p(0.34, 0.34)).set_z_index(Z_PANEL)

        model_eqs = VGroup(
            MathTex(r"\dot{x}_1 = x_2", color=C_TEXT, font_size=36),
            MathTex(r"\dot{x}_2 = -x_1 - 3x_1^3", color=C_TEXT, font_size=36),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        state_x1 = DecimalNumber(
            float(INITIAL_STATE[0]), font_size=36, num_decimal_places=3,
            include_sign=True, color=C_ORBIT,
        )
        state_x2 = DecimalNumber(
            float(INITIAL_STATE[1]), font_size=36, num_decimal_places=3,
            include_sign=True, color=C_ORBIT,
        )
        tag_x1 = MathTex(r"x_1(t) =", color=C_TEXT, font_size=36)
        tag_x2 = MathTex(r"x_2(t) =", color=C_TEXT, font_size=36)
        state_lines = VGroup(
            VGroup(tag_x1, state_x1).arrange(RIGHT, buff=0.10, aligned_edge=DOWN),
            VGroup(tag_x2, state_x2).arrange(RIGHT, buff=0.10, aligned_edge=DOWN),
        ).arrange(DOWN, buff=0.10, aligned_edge=LEFT)
        state_panel = VGroup(model_eqs, state_lines).arrange(
            DOWN, buff=0.14, aligned_edge=LEFT).scale(PANEL_SCALE)
        state_panel.move_to(np.array([
            -frame_w * 0.5 + 0.30 + state_panel.width * 0.5,
            frame_h * 0.5 - 0.30 - state_panel.height * 0.5,
            0.0,
        ])).set_z_index(Z_PANEL)

        # The low-opacity field may continue beneath the bold equation/readout
        # panel; the text remains a z-indexed foreground layer.
        field = flow_field_group(axes, keep_out=(x1_label, x2_label, eps_label,
                                                delta_label))
        field_report(field, 0.0)

        # --- 0.0 - 2.0 s: the field, the plot and the equilibrium are all in
        # --- frame one.  The layer is added first, and sits at z = -1.
        axes.set_z_index(Z_AXES)
        origin.set_z_index(Z_AXES)
        self.add(field, axes, axis_arrows, x1_label, x2_label, origin)
        model_time = ValueTracker(0.0)
        field.add_updater(flow.field_updater(model_time))

        def advance(*animations, seconds: float) -> None:
            """Advance the shared model clock at the declared video-time rate."""
            end = flow.model_time_at_video_second(
                model_time.get_value() / FIELD_RATE + seconds, FIELD_RATE
            )
            self.play(*animations, model_time.animate.set_value(end),
                      run_time=seconds, rate_func=linear)

        advance(seconds=T_AXES_HOLD)

        # --- 2.0 - 5.0 s: the eps-neighbourhood.
        eps_disk = Circle(
            radius=EPSILON * UNIT, stroke_color=C_EPS, stroke_width=W_BALL,
            fill_color=WHITE, fill_opacity=OP_EPS_FILL,
        ).move_to(center).set_z_index(Z_AXES)
        advance(FadeIn(eps_disk), Write(eps_label), seconds=T_EPS_IN)
        advance(seconds=T_EPS_HOLD)

        # --- 5.0 - 7.0 s: the delta-neighbourhood, the safe initial values.
        delta_fill = Circle(
            radius=DELTA * UNIT, stroke_opacity=0.0,
            fill_color=C_DELTA_FILL, fill_opacity=OP_DELTA_FILL,
        ).move_to(center).set_z_index(Z_AXES)
        delta_outline = DashedVMobject(
            Circle(radius=DELTA * UNIT, stroke_color=C_DELTA, stroke_width=W_BALL).move_to(center),
            num_dashes=48, dashed_ratio=0.62,
        ).set_z_index(Z_AXES)
        advance(FadeIn(delta_fill), Create(delta_outline), Write(delta_label), seconds=T_DELTA_IN)
        advance(seconds=T_DELTA_HOLD)

        # --- 7.0 - 9.0 s: the live panel and the initial condition enter together,
        # --- the orbit that state belongs to exists.
        orbit_points = [axes.c2p(float(x), float(y)) for x, y in ORBIT_STATES]
        full_orbit = VMobject(color=C_ORBIT, stroke_width=W_ORBIT).set_z_index(Z_TRACE)
        full_orbit.set_points_as_corners(orbit_points)
        partial_orbit = VMobject(color=C_ORBIT, stroke_width=W_ORBIT).set_z_index(Z_TRACE)
        partial_orbit.pointwise_become_partial(full_orbit, 0.0, 0.0)
        dot = Dot(orbit_points[0], radius=R_DOT, color=C_ORBIT).set_z_index(Z_DOT)
        start_label = MathTex("x(0)", color=C_ORBIT).scale(LABEL_SCALE).next_to(
            dot, RIGHT, buff=0.90).shift(0.36 * UP).set_z_index(Z_PANEL)
        advance(FadeIn(dot), Write(start_label), FadeIn(state_panel), seconds=T_PANEL_IN)
        advance(seconds=T_START_HOLD)

        # --- 9.0 - 23.0 s: two periods of the same closed orbit, at 7 s per lap.

        def advance_trace(mob: VMobject) -> None:
            """Derive trace, point and panel from the shared model-time clock."""
            fraction = flow.video_fraction_from_model_time(
                model_time.get_value(), rate=FIELD_RATE,
                video_start=T_ORBIT_START, video_duration=T_ORBIT_MOVE,
            )
            partial_orbit.pointwise_become_partial(full_orbit, 0.0, fraction)
            mob.move_to(partial_orbit.get_end())
            x1_now, x2_now = axes.p2c(partial_orbit.get_end())
            state_x1.set_value(float(x1_now))
            state_x2.set_value(float(x2_now))
            tag_x1.next_to(state_x1, LEFT, buff=0.10, aligned_edge=DOWN)
            tag_x2.next_to(state_x2, LEFT, buff=0.10, aligned_edge=DOWN)

        dot.add_updater(advance_trace)
        self.add(partial_orbit)
        advance(seconds=T_ORBIT_MOVE)
        dot.clear_updaters()

        # --- 23.0 - 23.5 s: x(0) has become x(t); two revolutions are complete.
        final_label = MathTex("x(t)", color=C_ORBIT).scale(LABEL_SCALE).next_to(
            dot, RIGHT, buff=0.90).shift(0.36 * UP).set_z_index(Z_PANEL)
        advance(ReplacementTransform(start_label, final_label), seconds=T_LABEL)

        # --- 23.5 - 27.0 s: still frame; the shared clock is frozen.
        self.wait(T_END_HOLD)

        field_report(field, model_time.get_value())
