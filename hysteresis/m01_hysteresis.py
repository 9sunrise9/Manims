"""M01 -- hysteresis / hard nonlinearity: a rectangular relay in the (u, y) plane.

One video, one knowledge point: *the current input alone does not determine the
output; an internal memory must be kept.*  The operator is multivalued, not a
single-valued map ``y = h(u)`` and not ``M_h * sgn(u)``.

Binding contract sources (read before changing anything here)
--------------------------------------------------------------
* ``docs/math-targets-20261029/r1.2/hysteresis/设计稿.md``
  -- r1.2 storyboard: shot list, clock contract, identity colours, red lines.
* ``docs/math-targets-20261029/r1.2/_shared/身份色与时间语法-r1.2.md``
  -- global identity colours and the r1.2 time grammar.  Where that grammar and
  the r1.2 storyboard still describe a no-word progress track and a closing
  white frame, those clauses are superseded by the user's 2026-11-01 unified
  framing rule (``ANIMATION_STYLE_GUIDE.md`` §2): no bottom time track, no
  white/blank ending (the end state is held to the last frame), a low-contrast
  full-frame coordinate grid, and axes with native arrowheads running out near
  the frame edges.
* ``/workspace/manims-brief/math-targets-20261029/MATH-EXPRESSION-DESIGN-MERGED-20261029.md``
  (external, not in this checkout) -- §1 shared math contract, §2 (L1 p35 · M01)
  the authoritative statement.
* ``/workspace/manims-brief/review/math-targets-storyboard-r1.2-math-20261029.md``
  (external, not in this checkout) -- mathematician sign-off on the r1.2 storyboard.
* ``ANIMATION_STYLE_GUIDE.md`` §2 (user defaults: white 2-D, no text by default,
  complete opening frame, solid state point; the 2026-11-01 unified framing rule
  and its geometry detail in §3.3), §3.1-3.3 (math / single clock / layout),
  §6 (acceptance checklist).

LaTeX is *not* installed in this environment, so ``MathTex``/``Tex`` would fail.
The only two glyphs on screen are the axis names ``u`` and ``y`` (Pango ``Text``).

Exact render commands (run from the ``hysteresis/`` directory)
-------------------------------------------------------------------
Manim Community 0.22.0 from the project conda environment: ``manim`` and
``python3`` both resolve to ``/opt/miniconda3/bin``; this checkout uses no
virtualenv and no ``.manim-env.sh``.

Preview only -- fast iteration, NOT the deliverable (960x720@15, 4:3 kept so the
framing is identical to the master):

    M01_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 manim -ql --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis

Final deliverable (1440x1080@30, 14.0 s, 420 frames):

    PYTHONDONTWRITEBYTECODE=1 manim --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis

"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from manim import (
    ITALIC,
    Circle,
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
C_AXIS = "#333333"  # axes
C_RELAY = "#8C99A6"  # relay outline == threshold levels (solid)
C_STATE = "#C026A7"  # state point, record markers, jump afterimage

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
HOLD_S = 1.5  # s in [12.5, 14.0]: hold at the end state, clock frozen
MOVE_START_S = STATIC_S
MOVE_END_S = STATIC_S + MOVE_S
TOTAL_S = MOVE_END_S + HOLD_S

# --- Scene layout (model units -> scene units) ---
# Uniform scale in u and y (no anisotropic stretch).  The drawn subject (the
# relay: u in [-2b, 2b], y in [-M_h, M_h]) fills ~79 % of the 1440 px frame
# width.  Under the 2026-11-01 unified rule the axes now run out to the frame's
# inner safety margin instead of stopping just past the subject: the frame is
# 14.222 x 10.667 scene units, half-width 7.111 and half-height 5.333.
#
#   u = +-2.40        -> scene x = +-6.72   (0.39 units / 40 px to the left and
#                       right frame edge; the ``u`` glyph above the right end
#                       stays 0.235 units inside)
#   y = -1.70..+1.75  -> scene y = -5.01..+4.65 after SCENE_Y_OFFSET
#                       (0.32 units below, 0.68 above the frame edges; the
#                       ``y`` glyph tops out at 4.885, 0.45 units inside)
#
# The subject itself is untouched: SCALE, the relay rectangle, the branch
# extensions and every model-space relation are unchanged by the longer axes.
SCALE = 2.8  # scene units per model unit
U_AXIS_RANGE = (-2.40, 2.40)
Y_AXIS_RANGE = (-1.70, 1.75)
# Whole-composition vertical offset (scene units).  Every drawn element -- axes,
# tips, labels, grid, relay, state point, afterimage, records -- goes through
# ``to_scene``, so one constant here moves the whole composition down by the
# same amount: sizes, aspect and all model-space relations are untouched.
SCENE_Y_OFFSET = -0.25

# --- Background coordinate grid (2026-11-01 unified framing rule) ---
# Low contrast, equidistant in *model* units (0.5 model unit = 1.4 scene units)
# and drawn through the same ``to_scene`` mapping as everything else, so the
# spacing is identical in u and y.  The lines run straight to the frame edges on
# all four sides.  A line that would cross an axis-name glyph is split and
# cleared by ``GRID_LABEL_CLEARANCE`` around that glyph's own bounding box; no
# opaque backing plate is used.
GRID_STEP = 0.5  # model units between neighbouring grid lines
GRID_COLOR = "#DFE4E7"
GRID_STROKE = 1.0
GRID_LABEL_CLEARANCE = 0.18  # scene units added around each axis-name bbox
# Relay geometry in model units.  The rectangle [-b, b] x [-M_h, M_h] is the
# memory band; each horizontal branch additionally carries the part of the
# branch that this run actually reaches while the output stays saturated:
# the lower branch is travelled from u = -2b to u = +b, the upper branch from
# u = +b (jump) out to u = +2b and back to u = -b (jump).
LOWER_BRANCH_U = (-2.0 * B, B)
UPPER_BRANCH_U = (-B, 2.0 * B)

# --- Stroke widths / sizes (source values, not pixel measurements) ---
AXIS_STROKE = 3.0
# Arrowhead on the positive end of each axis (scene units, applied by
# ``Line.add_tip``): the tip apex sits exactly on the axis end point, so the
# drawn extent (u = +2.40, y = +1.75) is unchanged and only the shaft is
# shortened by ``AXIS_TIP_LENGTH``.  Filled triangle, axis colour.
AXIS_TIP_LENGTH = 0.35
AXIS_TIP_WIDTH = 0.35
RELAY_STROKE = 4.0  # solid relay outline + branch extensions
FLASH_STROKE = 7.0
MARKER_STROKE = 3.0
DOT_RADIUS = 0.16
MARKER_RADIUS = 0.24
LABEL_SIZE = 52

# Axis-name anchors: perpendicular offset from the corresponding axis end.  The
# ``y`` glyph sits right of the up-arrowhead, whose half-width is
# ``AXIS_TIP_WIDTH / 2 = 0.175``; 0.42 leaves ~0.08 scene units (~8 px) between
# the tip's rightmost corner and the glyph ink instead of the ~0.002 that a
# 0.34 offset would give at the taller axis end.
U_LABEL_OFFSET = 0.34
Y_LABEL_OFFSET = 0.42

# --- Fades ---
FPS = 30  # frames per second of the delivered video
FLASH_OPACITY = 0.45  # jump afterimage, low opacity flash of the vertical edge
FLASH_FRAMES = 2  # afterimage length in master frames, counted from the switch frame
MARKER_OPACITY = 0.55  # semi-transparent hollow record markers

# Record-marker schedule (video seconds, derived from the model clock):
# the second visit of u = 0 happens at t = 3*pi/2 -> s = 9.75 (frame 292.5).
# Both hollow records fade in together, symmetrically about that visit.
S_SECOND_VISIT = MOVE_START_S + MOVE_S * 0.75
MARKER_FADE_IN = (S_SECOND_VISIT - 1.5 / FPS, S_SECOND_VISIT + 1.5 / FPS)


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
    """Map model coordinates (u, y) to scene coordinates.

    Every drawn element goes through here, so ``SCENE_Y_OFFSET`` shifts the whole
    composition vertically; it changes no model-space relation.
    """
    return np.array([u * SCALE, y * SCALE + SCENE_Y_OFFSET, 0.0])


def _subtract_span(
    lo: float, hi: float, cut: tuple[float, float]
) -> list[tuple[float, float]]:
    """Whole parts of one closed span [lo, hi] outside the open interval ``cut``."""
    if cut[1] <= lo or cut[0] >= hi:
        return [(lo, hi)]
    spans = []
    if cut[0] > lo:
        spans.append((lo, cut[0]))
    if cut[1] < hi:
        spans.append((cut[1], hi))
    return spans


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


def _frame_of_s(s: float) -> int:
    """Master frame index displayed at video second ``s``."""
    return int(round(s * FPS))


def _flash_opacity(s: float, s_switch: float) -> float:
    """Opacity of the jump afterimage, counted in whole master frames.

    The display boundary is quantised to the frame index, so the afterimage is on
    for exactly FLASH_FRAMES frames starting with the frame that already shows
    the jump (155-156 and 320-321 at 30 fps) and off on every other frame.
    Rounding absorbs the tracker's sub-frame error, so no time tolerance is
    needed and the model timing is untouched.
    """
    age = _frame_of_s(s) - _frame_of_s(s_switch)
    if 0 <= age < FLASH_FRAMES:
        return FLASH_OPACITY
    return 0.0


def update_jump_flash(flash: VGroup, tracker: ValueTracker) -> None:
    """Flash the vertical edge that was just crossed (exactly vertical, 2 master frames)."""
    s = s_of_t(tracker.get_value())
    flash[0].set_stroke(opacity=_flash_opacity(s, s_of_t(T_SWITCH_UP)))
    flash[1].set_stroke(opacity=_flash_opacity(s, s_of_t(T_SWITCH_DOWN)))


def update_record_markers(markers: VGroup, tracker: ValueTracker) -> None:
    """Fade in both hollow records of the second visit of u = 0 in lockstep."""
    opacity = MARKER_OPACITY * _ramp(s_of_t(tracker.get_value()), *MARKER_FADE_IN)
    markers[0].set_stroke(opacity=opacity)
    markers[1].set_stroke(opacity=opacity)


# --------------------------------------------------------------------------
# Scene
# --------------------------------------------------------------------------
class M01Hysteresis(Scene):
    """Rectangular relay hysteresis loop in the (u, y) plane.

    14.0 s: static opening (1.5 s) -- motion (11 s) -- hold (1.5 s).  The final
    frame keeps the end state on screen; there is no blank closing frame.  One
    model-time ValueTracker drives every dynamic object.
    """

    def construct(self) -> None:
        tracker = ValueTracker(0.0)

        axes = self.build_axes()
        grid = self.build_grid([axes[2], axes[3]])
        relay = self.build_relay()
        flash = VGroup(self.build_flash_line(B), self.build_flash_line(-B))
        markers = VGroup(
            self.build_record_circle(0.0, -M_H),
            self.build_record_circle(0.0, M_H),
        )
        state_dot = Dot(radius=DOT_RADIUS, color=C_STATE)

        flash.set_stroke(opacity=0.0)
        markers.set_stroke(opacity=0.0)
        state_dot.move_to(to_scene(u_of_t(0.0), y_of_t(0.0)))

        state_dot.add_updater(lambda m: update_state_point(m, tracker))
        flash.add_updater(lambda m: update_jump_flash(m, tracker))
        markers.add_updater(lambda m: update_record_markers(m, tracker))

        # z order: grid -> axes -> solid relay -> afterimage -> records -> point
        self.add(grid, axes, relay, flash, markers, state_dot)

        self.wait(STATIC_S)
        self.play(
            tracker.animate.set_value(2.0 * math.pi),
            run_time=MOVE_S,
            rate_func=linear,
        )
        # Hold the end state through the last frame: the closing image stays the
        # relay with the point back on the lower branch.  This is the 2026-11-01
        # rule that no film ends on a blank/white frame, not a scene exception.
        self.wait(HOLD_S)

    # -- geometry ---------------------------------------------------------
    def build_axes(self) -> VGroup:
        """Axes with an arrowhead on each positive end.

        ``Line.add_tip`` puts the tip apex exactly on the line's end point and
        shortens the shaft to the tip base, so the arrow grows *inward*: the
        drawn extent (u = +-2.40, y = -1.70..+1.75) is what ``U_AXIS_RANGE`` and
        ``Y_AXIS_RANGE`` say and only the shaft's positive end is pulled back by
        ``AXIS_TIP_LENGTH``.  Only the positive ends get a tip; the negative ends
        stay plain.
        """
        u_line = Line(
            to_scene(U_AXIS_RANGE[0], 0.0),
            to_scene(U_AXIS_RANGE[1], 0.0),
            color=C_AXIS,
            stroke_width=AXIS_STROKE,
        ).add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH)
        y_line = Line(
            to_scene(0.0, Y_AXIS_RANGE[0]),
            to_scene(0.0, Y_AXIS_RANGE[1]),
            color=C_AXIS,
            stroke_width=AXIS_STROKE,
        ).add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH)
        u_label = Text("u", font_size=LABEL_SIZE, color=C_AXIS, slant=ITALIC)
        # Above the right axis end: the label costs no horizontal frame margin.
        u_label.move_to(
            to_scene(U_AXIS_RANGE[1], 0.0) + np.array([0.0, U_LABEL_OFFSET, 0.0])
        )
        y_label = Text("y", font_size=LABEL_SIZE, color=C_AXIS, slant=ITALIC)
        # Right of the top axis end, clear of the arrowhead and the frame edge.
        y_label.move_to(
            to_scene(0.0, Y_AXIS_RANGE[1]) + np.array([Y_LABEL_OFFSET, 0.0, 0.0])
        )
        return VGroup(u_line, y_line, u_label, y_label)

    def build_grid(self, keepouts: list[Text]) -> VGroup:
        """Full-frame background grid, cleared around the given glyphs by bbox.

        One low-contrast Line per model multiple of ``GRID_STEP``, drawn through
        the same ``to_scene`` mapping as every other object: vertical lines span
        the whole frame height, horizontal lines the whole width, so the grid is
        flush with all four frame edges and one model unit is the same screen
        distance in u and y.  The two lattice lines at ``u = 0`` / ``y = 0`` are
        left to the axes, which are drawn on top of the lattice anyway.  A line
        whose position falls inside a keepout's cleared bounding box is split
        there and every resulting segment stays outside all cleared boxes (the
        segment list is refined per keepout, so the clearances nest).  No opaque
        backing plate is drawn under a label.
        """
        half_w = config.frame_width / 2.0
        half_h = config.frame_height / 2.0
        boxes = [
            (
                label.get_left()[0] - GRID_LABEL_CLEARANCE,
                label.get_right()[0] + GRID_LABEL_CLEARANCE,
                label.get_bottom()[1] - GRID_LABEL_CLEARANCE,
                label.get_top()[1] + GRID_LABEL_CLEARANCE,
            )
            for label in keepouts
        ]
        # Frame edges in model units: invert the one to_scene mapping.
        u_lo, u_hi = -half_w / SCALE, half_w / SCALE
        y_lo = (-half_h - SCENE_Y_OFFSET) / SCALE
        y_hi = (half_h - SCENE_Y_OFFSET) / SCALE
        grid = VGroup()
        for k in range(
            int(math.ceil(u_lo / GRID_STEP)), int(math.floor(u_hi / GRID_STEP)) + 1
        ):
            if k == 0:
                continue
            x = to_scene(k * GRID_STEP, 0.0)[0]
            spans = [(-half_h, half_h)]
            for box in boxes:
                if box[0] <= x <= box[1]:
                    spans = [
                        piece
                        for span in spans
                        for piece in _subtract_span(span[0], span[1], (box[2], box[3]))
                    ]
            for lo, hi in spans:
                grid.add(
                    Line(
                        np.array([x, lo, 0.0]),
                        np.array([x, hi, 0.0]),
                        color=GRID_COLOR,
                        stroke_width=GRID_STROKE,
                    )
                )
        for k in range(
            int(math.ceil(y_lo / GRID_STEP)), int(math.floor(y_hi / GRID_STEP)) + 1
        ):
            if k == 0:
                continue
            y = to_scene(0.0, k * GRID_STEP)[1]
            spans = [(-half_w, half_w)]
            for box in boxes:
                if box[2] <= y <= box[3]:
                    spans = [
                        piece
                        for span in spans
                        for piece in _subtract_span(span[0], span[1], (box[0], box[1]))
                    ]
            for lo, hi in spans:
                grid.add(
                    Line(
                        np.array([lo, y, 0.0]),
                        np.array([hi, y, 0.0]),
                        color=GRID_COLOR,
                        stroke_width=GRID_STROKE,
                    )
                )
        grid.set_z_index(-1)
        return grid

    def build_relay(self) -> VGroup:
        """Solid relay: the closed rectangle plus the two branch extensions.

        The rectangle [-b, b] x [-M_h, M_h] is drawn as four solid segments of
        the same colour; the horizontal segments continue past the rectangle to
        u = -2b (lower) and u = +2b (upper), the part of each branch this run
        actually travels while the output stays saturated.
        """
        lower = Line(
            to_scene(LOWER_BRANCH_U[0], -M_H),
            to_scene(LOWER_BRANCH_U[1], -M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
        )
        upper = Line(
            to_scene(UPPER_BRANCH_U[0], M_H),
            to_scene(UPPER_BRANCH_U[1], M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
        )
        right_edge = Line(
            to_scene(B, -M_H),
            to_scene(B, M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
        )
        left_edge = Line(
            to_scene(-B, -M_H),
            to_scene(-B, M_H),
            color=C_RELAY,
            stroke_width=RELAY_STROKE,
        )
        return VGroup(lower, upper, right_edge, left_edge)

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
