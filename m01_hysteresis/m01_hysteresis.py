"""M01 -- hysteresis / hard nonlinearity: a rectangular relay in the (u, y) plane.

One video, one knowledge point: *the current input alone does not determine the
output; an internal memory must be kept.*  The operator is multivalued, not a
single-valued map ``y = h(u)`` and not ``M_h * sgn(u)``.

Binding contract sources (read before changing anything here)
--------------------------------------------------------------
* ``/workspace/manims-brief/math-targets-20261029/m01_hysteresis/设计稿.md``
  -- r1.2 storyboard: shot list, clock contract, identity colours, red lines.
* ``/workspace/manims-brief/math-targets-20261029/_shared/身份色与时间语法-r1.2.md``
  -- global identity colours, the no-word time track, the white-frame hard reset.
* ``/workspace/manims-brief/math-targets-20261029/MATH-EXPRESSION-DESIGN-MERGED-20261029.md``
  -- §1 shared math contract, §2 (L1 p35 · M01) the authoritative statement.
* ``/workspace/manims-brief/review/math-targets-storyboard-r1.2-math-20261029.md``
  -- mathematician sign-off on the r1.2 storyboard.
* ``ANIMATION_STYLE_GUIDE.md`` §2 (user defaults: white 2-D, no text by default,
  complete opening frame, solid state point), §3.1-3.3 (math / single clock /
  layout), §6 (acceptance checklist).

LaTeX is *not* installed in this environment, so ``MathTex``/``Tex`` would fail.
The only two glyphs on screen are the axis names ``u`` and ``y`` (Pango ``Text``).

Exact render commands (run from the ``m01_hysteresis/`` directory)
-------------------------------------------------------------------
Preview only -- fast iteration, NOT the deliverable (960x720@15, 4:3 kept so the
framing is identical to the master):

    export PATH=/workspace/.venvs/manim/bin:$PATH
    source ../.manim-env.sh
    M01_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 manim -ql --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis

Final deliverable (1440x1080@30, 14.0 s, 420 frames):

    export PATH=/workspace/.venvs/manim/bin:$PATH
    source ../.manim-env.sh
    PYTHONDONTWRITEBYTECODE=1 manim --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis

The module-level ``config`` pin wins over ``-qh``/``-ql`` in Manim CE; the
``M01_PREVIEW=1`` environment switch is the only way to get the small preview.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from manim import (
    ITALIC,
    Circle,
    DashedLine,
    Dot,
    Line,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    config,
    linear,
)

# --- Config: self-contained, local media, preview support (final never overridden) ---
WHITE_PAGE = "#FFFFFF"
PREVIEW = os.environ.get("M01_PREVIEW", "0") == "1"
if PREVIEW:
    # Only the pixel size / frame rate change; the 4:3 aspect ratio is kept so the
    # preview frames the scene exactly like the master.
    config.pixel_width, config.pixel_height, config.frame_rate = 960, 720, 15
else:
    config.pixel_width, config.pixel_height, config.frame_rate = 1440, 1080, 30

config.background_color = WHITE_PAGE
# 4:3 view: 14.2222/10.6666 = 4/3, matching 1440x1080 pixels.
config.frame_width = 14.222222222222221
config.frame_height = 10.666666666666667
config.media_dir = str(Path(__file__).parent / "media")

# --- Identity colours (frozen r1.2 table) ---
C_AXIS = "#333333"  # axes, time track
C_RELAY = "#8C99A6"  # relay edges == threshold levels (dashed)
C_STATE = "#C026A7"  # state point, progress dot, record markers, jump afterimage

# --- Frozen model (normalised: b = 1, M_h = 1) ---
B = 1.0  # switching threshold
M_H = 1.0  # output amplitude
T_SWITCH_UP = 2.0 * math.pi / 3.0  # u reaches +b: jump up
T_SWITCH_DOWN = 5.0 * math.pi / 3.0  # u reaches -b: jump down

# Render-only machine-epsilon guard (never in sigma_of_t or other pure model fns).
# RENDER_ULP_SNAP = 2 * math.ulp(T_SWITCH_DOWN) is exactly 2 ULPs at the
# down-switch value and ~4 ULPs at the up-switch value due to different float
# spacing. ValueTracker linear animation at 30 fps can land the model time 1
# ULP or so below an exact switch instant; we snap *only* inside updaters.
# This is strictly for rendered state; the snap is confined to rendering,
# never model semantics.
RENDER_ULP_SNAP = 2 * math.ulp(T_SWITCH_DOWN)
STATIC_S = 1.5  # s in [0, 1.5]: static opening, clock frozen
MOVE_S = 11.0  # s in [1.5, 12.5]: t(s) = 2*pi*(s - 1.5)/11, strictly linear
HOLD_S = 1.0  # s in [12.5, 13.5]: hold at the end state, clock frozen
WHITE_S = 0.5  # s in [13.5, 14.0]: pure-white hard reset
MOVE_START_S = STATIC_S
MOVE_END_S = STATIC_S + MOVE_S
TOTAL_S = MOVE_END_S + HOLD_S + WHITE_S

# --- Scene layout (model units -> scene units) ---
SCALE = 2.2  # scene units per model unit
U_AXIS_RANGE = (-2.8, 2.8)
Y_AXIS_RANGE = (-1.9, 1.9)
TRACK_Y = -4.7  # no-word time track, near the bottom of the frame
TRACK_X = (U_AXIS_RANGE[0] * SCALE, U_AXIS_RANGE[1] * SCALE)

# Relay geometry in model units.  The rectangle [-b, b] x [-M_h, M_h] is the
# memory band; each horizontal branch additionally carries the part of the
# branch that this run actually reaches while the output stays saturated:
# the lower branch is travelled from u = -2b to u = +b, the upper branch from
# u = +b (jump) out to u = +2b and back to u = -b (jump).
LOWER_BRANCH_U = (-2.0 * B, B)
UPPER_BRANCH_U = (-B, 2.0 * B)

# --- Stroke widths / sizes (source values, not pixel measurements) ---
AXIS_STROKE = 2.0
RELAY_STROKE = 2.6
RELAY_DASH = 0.24  # long dash
RELAY_DASH_RATIO = 0.45  # gap = ratio * dash  (short gap)
FLASH_STROKE = 5.0
MARKER_STROKE = 2.5
TRACK_STROKE = 1.2
DOT_RADIUS = 0.10
PROGRESS_RADIUS = 0.075
MARKER_RADIUS = 0.16
LABEL_SIZE = 32

# --- Fades ---
FPS = 30  # frames per second of the delivered video
FLASH_OPACITY = 0.45  # jump afterimage, low opacity flash of the vertical edge
FLASH_S = 3.0 / FPS  # three frames of video time
MARKER_OPACITY = 0.55  # semi-transparent hollow record markers

# Record-marker schedule (video seconds, derived from the model clock):
# the second visit of u = 0 happens at t = 3*pi/2 -> s = 9.75 (frame 292.5).
S_SECOND_VISIT = MOVE_START_S + MOVE_S * 0.75
MARKER_LOWER_IN = (S_SECOND_VISIT - 1.5 / FPS, S_SECOND_VISIT + 1.5 / FPS)
MARKER_UPPER_IN = (S_SECOND_VISIT + 0.5 / FPS, S_SECOND_VISIT + 3.5 / FPS)


# --------------------------------------------------------------------------
# Pure model functions (imported by the test module -- no scene state here)
# --------------------------------------------------------------------------
def u_of_t(t: float) -> float:
    """Input drive u(t) = -2*b*cos(t)."""
    return -2.0 * B * math.cos(t)


def sigma_of_t(t: float) -> int:
    """Internal memory sigma in {-1, +1}.

    Right-continuous relay: touching the threshold switches, and the output at
    the switch instant already carries the NEW value.

        sigma(t) = +1  for  2*pi/3 <= t < 5*pi/3
        sigma(t) = -1  for  t <  2*pi/3  or  t >= 5*pi/3
    """
    if t >= T_SWITCH_UP and t < T_SWITCH_DOWN:
        return 1
    return -1


def y_of_t(t: float) -> float:
    """Output y(t) = M_h * sigma(t); always one of {-M_h, +M_h}."""
    return M_H * sigma_of_t(t)


def t_of_s(s: float) -> float:
    """Model time for a video second.  Frozen outside the motion segment."""
    if s <= MOVE_START_S:
        return 0.0
    if s >= MOVE_END_S:
        return 2.0 * math.pi
    return 2.0 * math.pi * (s - MOVE_START_S) / MOVE_S


def s_of_t(t: float) -> float:
    """Video second for a model time (inverse of :func:`t_of_s`)."""
    if t <= 0.0:
        return MOVE_START_S
    if t >= 2.0 * math.pi:
        return MOVE_END_S
    return MOVE_START_S + MOVE_S * t / (2.0 * math.pi)


def to_scene(u: float, y: float) -> np.ndarray:
    """Map model coordinates (u, y) to scene coordinates."""
    return np.array([u * SCALE, y * SCALE, 0.0])


def _ramp(s: float, s0: float, s1: float) -> float:
    """Linear 0 -> 1 ramp of the video second ``s`` on ``[s0, s1]``."""
    if s <= s0:
        return 0.0
    if s >= s1:
        return 1.0
    return (s - s0) / (s1 - s0)


# --------------------------------------------------------------------------
# Updaters -- every dynamic object reads the one model-time ValueTracker
# --------------------------------------------------------------------------
def update_state_point(dot: Dot, tracker: ValueTracker) -> None:
    """Teleport the state point to the relay position of the current model time.

    The vertical edges are never interpolated: the output jumps from -M_h to
    +M_h between two consecutive frames, so no intermediate level is drawn.

    A machine-precision snap (only here, never in sigma_of_t or other pure model
    functions) corrects for the linear ValueTracker landing ~1 ULP below an
    exact switch instant at 30 fps frame boundaries. RENDER_ULP_SNAP width is
    2 ULPs at down-switch and ~4 ULPs at up-switch (float spacing); snap
    confined to rendering, never model semantics.
    """
    t = tracker.get_value()
    if abs(t - T_SWITCH_UP) <= RENDER_ULP_SNAP:
        t = T_SWITCH_UP
    elif abs(t - T_SWITCH_DOWN) <= RENDER_ULP_SNAP:
        t = T_SWITCH_DOWN
    dot.move_to(to_scene(u_of_t(t), y_of_t(t)))


def update_progress_dot(dot: Dot, tracker: ValueTracker) -> None:
    """Move the no-word time-track progress dot linearly with the model clock."""
    fraction = min(max(tracker.get_value() / (2.0 * math.pi), 0.0), 1.0)
    x = TRACK_X[0] + fraction * (TRACK_X[1] - TRACK_X[0])
    dot.move_to(np.array([x, TRACK_Y, 0.0]))


def _flash_opacity(s: float, s_switch: float) -> float:
    """Opacity of the jump afterimage: on for FLASH_S after the switch instant.

    A tiny display-only tolerance (scaled from the ULP snap) keeps the flash on
    at the switch frame itself when the frame-quantised s lands within the
    render snap tolerance below.  This tolerance is isolated to display timing
    and never affects the mathematical model.
    """
    elapsed = s - s_switch
    tol = RENDER_ULP_SNAP * (MOVE_S / (2.0 * math.pi))
    if elapsed < -tol or elapsed >= FLASH_S - tol:
        return 0.0
    return FLASH_OPACITY


def update_jump_flash(flash: VGroup, tracker: ValueTracker) -> None:
    """Flash the vertical edge that was just crossed (exactly vertical, 3 frames)."""
    s = s_of_t(tracker.get_value())
    flash[0].set_stroke(opacity=_flash_opacity(s, s_of_t(T_SWITCH_UP)))
    flash[1].set_stroke(opacity=_flash_opacity(s, s_of_t(T_SWITCH_DOWN)))


def update_record_markers(markers: VGroup, tracker: ValueTracker) -> None:
    """Fade in the two hollow records of the second visit of u = 0."""
    s = s_of_t(tracker.get_value())
    markers[0].set_stroke(opacity=MARKER_OPACITY * _ramp(s, *MARKER_LOWER_IN))
    markers[1].set_stroke(opacity=MARKER_OPACITY * _ramp(s, *MARKER_UPPER_IN))


# --------------------------------------------------------------------------
# Scene
# --------------------------------------------------------------------------
class M01Hysteresis(Scene):
    """Rectangular relay hysteresis loop in the (u, y) plane.

    14.0 s: static opening (1.5 s) -- motion (11 s) -- hold (1 s) -- white
    frame (0.5 s).  One model-time ValueTracker drives every dynamic object.
    """

    def construct(self) -> None:
        tracker = ValueTracker(0.0)

        axes = self.build_axes()
        relay = self.build_relay()
        time_track = self.build_time_track()
        flash = VGroup(self.build_flash_line(B), self.build_flash_line(-B))
        markers = VGroup(
            self.build_record_circle(0.0, -M_H),
            self.build_record_circle(0.0, M_H),
        )
        state_dot = Dot(radius=DOT_RADIUS, color=C_STATE)
        progress_dot = Dot(radius=PROGRESS_RADIUS, color=C_STATE)

        flash.set_stroke(opacity=0.0)
        markers.set_stroke(opacity=0.0)
        state_dot.move_to(to_scene(u_of_t(0.0), y_of_t(0.0)))
        progress_dot.move_to(np.array([TRACK_X[0], TRACK_Y, 0.0]))

        state_dot.add_updater(lambda m: update_state_point(m, tracker))
        progress_dot.add_updater(lambda m: update_progress_dot(m, tracker))
        flash.add_updater(lambda m: update_jump_flash(m, tracker))
        markers.add_updater(lambda m: update_record_markers(m, tracker))

        # z order: axes -> dashed relay -> time track -> afterimage -> records -> point
        self.add(axes, relay, time_track, flash, markers, state_dot, progress_dot)

        self.wait(STATIC_S)
        self.play(
            tracker.animate.set_value(2.0 * math.pi),
            run_time=MOVE_S,
            rate_func=linear,
        )
        self.wait(HOLD_S)
        # White-frame hard reset: every mobject disappears instantly, no fade,
        # and the end state is not connected back to the opening frame.
        self.remove(*self.mobjects)
        self.wait(WHITE_S)

    # -- geometry ---------------------------------------------------------
    def build_axes(self) -> VGroup:
        u_line = Line(
            to_scene(U_AXIS_RANGE[0], 0.0),
            to_scene(U_AXIS_RANGE[1], 0.0),
            color=C_AXIS,
            stroke_width=AXIS_STROKE,
        )
        y_line = Line(
            to_scene(0.0, Y_AXIS_RANGE[0]),
            to_scene(0.0, Y_AXIS_RANGE[1]),
            color=C_AXIS,
            stroke_width=AXIS_STROKE,
        )
        u_label = Text("u", font_size=LABEL_SIZE, color=C_AXIS, slant=ITALIC)
        u_label.move_to(
            to_scene(U_AXIS_RANGE[1], 0.0) + np.array([0.42, 0.30, 0.0])
        )
        y_label = Text("y", font_size=LABEL_SIZE, color=C_AXIS, slant=ITALIC)
        y_label.move_to(
            to_scene(0.0, Y_AXIS_RANGE[1]) + np.array([0.0, 0.38, 0.0])
        )
        return VGroup(u_line, y_line, u_label, y_label)

    def build_relay(self) -> VGroup:
        """Dashed relay: two horizontal branches and the two threshold edges."""
        lower = DashedLine(
            to_scene(LOWER_BRANCH_U[0], -M_H),
            to_scene(LOWER_BRANCH_U[1], -M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
            dash_length=RELAY_DASH,
            dashed_ratio=RELAY_DASH_RATIO,
        )
        upper = DashedLine(
            to_scene(UPPER_BRANCH_U[0], M_H),
            to_scene(UPPER_BRANCH_U[1], M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
            dash_length=RELAY_DASH,
            dashed_ratio=RELAY_DASH_RATIO,
        )
        right_edge = DashedLine(
            to_scene(B, -M_H),
            to_scene(B, M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
            dash_length=RELAY_DASH,
            dashed_ratio=RELAY_DASH_RATIO,
        )
        left_edge = DashedLine(
            to_scene(-B, -M_H),
            to_scene(-B, M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
            dash_length=RELAY_DASH,
            dashed_ratio=RELAY_DASH_RATIO,
        )
        return VGroup(lower, upper, right_edge, left_edge)

    def build_time_track(self) -> VGroup:
        """No-word time track: thin line, start tick, end cap (no text)."""
        x0, x1 = TRACK_X
        line = Line(
            np.array([x0, TRACK_Y, 0.0]),
            np.array([x1, TRACK_Y, 0.0]),
            color=C_AXIS,
            stroke_width=TRACK_STROKE,
        )
        start_tick = Line(
            np.array([x0, TRACK_Y, 0.0]),
            np.array([x0, TRACK_Y + 0.28, 0.0]),
            color=C_AXIS,
            stroke_width=TRACK_STROKE,
        )
        end_cap = Line(
            np.array([x1, TRACK_Y, 0.0]),
            np.array([x1, TRACK_Y + 0.28, 0.0]),
            color=C_AXIS,
            stroke_width=TRACK_STROKE,
        )
        return VGroup(line, start_tick, end_cap)

    def build_flash_line(self, u: float) -> Line:
        """Vertical edge used for the instantaneous-jump afterimage."""
        return Line(
            to_scene(u, -M_H),
            to_scene(u, M_H),
            color=C_STATE,
            stroke_width=FLASH_STROKE,
        )

    def build_record_circle(self, u: float, y: float) -> Circle:
        """Hollow, unfilled record marker of one visit of the input u."""
        return Circle(
            radius=MARKER_RADIUS,
            color=C_STATE,
            fill_opacity=0.0,
            stroke_width=MARKER_STROKE,
        ).move_to(to_scene(u, y))
