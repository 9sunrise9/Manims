#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Frozen streamlines of a real planar vector field, with local-speed bands.

The helper serves the legacy stability scenes and the newer global Duffing
scenes.  Each hands it the right-hand side of the field shown in that scene:

    lyapunov_stability_animation       -- conservative Duffing, gamma=0
    lyapunov_asymptotic_local          -- transformed local model,
                                           x' = J(u,v) (u',v')
    global_stability                   -- conservative Duffing, gamma=0
    global_asymptotic_stability        -- damped Duffing, gamma=1

The newer scenes share the Duffing model implementation in ``duffing_global``;
this module remains the single implementation of frozen streamlines and bands.
``test_stability_flow_field.py`` exercises its geometric contract on the two
legacy scene fields, while ``test_global_duffing.py`` checks global model
behavior and contour geometry.

*   The layer is a FLOW field, not a quiver plot.  Every drawn vertex is an
    RK4 step of the right-hand side itself, taken from a seed and then frozen;
    no arrow, no head and no particle is ever drawn.  The geometry is integrated
    once and is never rewritten -- only strokes are.
*   ``travel_time`` is the trapezoidal integral of ds/|f| along that frozen
    polyline, so the band's phase is (tau(s) - t - phase_line) / period and a
    crest runs downstream at the actual local |f|.  A crest is therefore where
    ``crest_arc_length`` inverts that relation.
*   An open line fades out smoothly over FIELD_FADE of arc length at each of its
    drawn ends.  A closed line has no drawn end at all: its period is divided
    into a whole number of crests, so the profile wraps seamlessly at the join.
    Closure is recognised by one full turn of the angle about the origin *and*
    a return to the seed itself, which is what separates a conservative orbit
    from a spiral that merely circles once.
*   Where a line may be drawn is a property of the plane alone (``drawable``),
    so every cut is fixed in space and cannot flicker.
*   A crest is a cosine of phase, and phase advances by one over a spatial arc
    of ``period*|f|``, so the crest's full width at half maximum is
    ``period*|f|/2`` frame units -- a width that grows with the local frame
    speed (``band_fwhm``).  ``min_band_speed`` inverts that for a minimum width
    and ``max_band_speed`` for a maximum one; they are separate rules, and only
    the minimum is an anti-aliasing bound.  ``period/|f|`` is neither: it is not
    a width, and a scene must never compare it with one.
*   That width budget gates the CREST, never the streamline.  ``band_gate``
    closes the crest on every drawn piece whose width would fall outside the
    budget, and such a piece keeps its base stroke: the field still crosses the
    paper there, which is what keeps the layer from growing bare patches, while
    a sub-pixel band is not drawn because it would alias and a band stretched
    over half the plot is not drawn because it reads as a flat tint.
    ``band_speed_window`` and ``band_speed_allowed`` are the same rule as one
    number pair and one predicate, so a scene cannot apply it twice.
*   ``coverage_gap`` / ``coverage_report`` measure the layer against the paper:
    the distance from a sample point to the nearest drawn streamline, and how
    much of the paper comes within a stated reach.  The one place a scene is
    allowed to be empty is the equilibrium neighbourhood, where streamlines
    converge onto a point instead of crossing the paper; it is passed in as
    ``blank_radius`` rather than assumed.
*   Geometry lives in frame units.  ``frame_rhs`` carries a state-space field
    through an isotropic screen map and refuses a stretched one, because a
    stretched map would draw a plausible-looking relative of the field instead
    of the field.

Style tokens are the guide's (ANIMATION_STYLE_GUIDE.md sections 4.2 and 4.4), so
the four scenes share the same field language; each uses its own right-hand side
and may override only the *period*, since travel time is measured in model units.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

from manim import Line, VGroup

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# --------------------------------------------------------------------------- #
# Style tokens.
# --------------------------------------------------------------------------- #
OP_FIELD_BASE = 0.13   # the faint line that is always there
OP_FIELD_BAND = 0.26   # extra ink a crest adds; a crest reads 0.39
W_FIELD_BASE = 1.4     # the always-there stroke
W_FIELD_BAND = 1.3     # the extra stroke a crest adds: a soft band, not a stripe

FIELD_BAND_TRAVEL_TIME = 1.0  # nominal model time between crests on one line
FIELD_BAND_GAMMA = 1.0        # crest profile exponent
FIELD_FADE = 0.60             # arc length over which a drawn end fades out

FIELD_JITTER = 0.26           # how far a seed may wander off its grid cell
FIELD_GOLDEN = 0.6180339887498949  # irrational stride: deterministic, aperiodic

#: chord error one drawn piece may carry, in frame units
FIELD_SAGITTA = 0.004
FIELD_ARC_MIN = 0.10
FIELD_ARC_MAX = 0.12
FIELD_TAU_MIN = 0.0e-4        # guard on the model-time step
FIELD_TAU_MAX = 0.5
FIELD_MAX_STEPS = 4000        # runaway guard; no streamline comes near it

#: two seeds, or a line and its own closing point, closer than this are the same
#: thing; it is also the tolerance within which an orbit counts as closed.
FIELD_CLOSE_TOL = 0.5 * FIELD_ARC_MIN
#: below this radius the angle about the origin is not used to test closure
FIELD_MIN_RADIUS = 1.0e-4
#: a step that would advance the curve by less than this draws nothing: the line
#: has reached an equilibrium or an asymptote, and further points are invisible.
FIELD_MIN_ARC_STEP = 1.0e-3

#: slate grey-blue: background flow, neither gold nor magenta (guide section 4.2)
C_FIELD = film_utils.SLATE
#: the layer sits below everything that moves (guide section 4.3)
Z_FIELD = -1.0


# --------------------------------------------------------------------------- #
# Numerical kernels.
# --------------------------------------------------------------------------- #
def _radius(point: np.ndarray) -> float:
    return float(np.hypot(float(point[0]), float(point[1])))


def _speed(f, point: np.ndarray) -> float:
    return float(np.linalg.norm(np.asarray(f(point), dtype=float)))


def _rk4(f, point: np.ndarray, tau_step: float) -> np.ndarray:
    """One classical RK4 step of dx/dtau = f(x)."""
    k1 = np.asarray(f(point), dtype=float)
    k2 = np.asarray(f(point + 0.5 * tau_step * k1), dtype=float)
    k3 = np.asarray(f(point + 0.5 * tau_step * k2), dtype=float)
    k4 = np.asarray(f(point + tau_step * k3), dtype=float)
    return point + (tau_step / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def _arc_target(point: np.ndarray) -> float:
    """The arc length one step should cover.

    A piece of length L on a turn of radius r sags by about L^2/(8r); solving for
    the L that keeps that sag at FIELD_SAGITTA samples the tight inner turns
    finely, the open outer field coarsely, and keeps the drawn pieces the same
    length whatever the seed is.
    """
    return float(
        np.clip(np.sqrt(8.0 * _radius(point) * FIELD_SAGITTA), FIELD_ARC_MIN, FIELD_ARC_MAX)
    )


def _wrapped_delta(previous: float, following: float) -> float:
    """Angle difference taken into (-pi, pi], so it follows the turn, not the seam."""
    return float((following - previous + math.pi) % (2.0 * math.pi) - math.pi)


def _branch(f, seed: np.ndarray, direction: float, may_draw) -> tuple[list[np.ndarray], bool]:
    """One arm of a streamline: downstream (+1) or upstream (-1) of the seed.

    Returns the drawn vertices and whether the arm came back to the seed.  An arm
    is closed when the angle about the origin has advanced through one full turn
    and the point reached there is the seed again: on a closed orbit each ray
    from the origin meets the curve exactly once, so a full turn returns to the
    seed, while a spiral turns too but lands on a different radius every time.
    Such a turn ends the arm there -- everything it would draw afterwards lies
    within a hair of the same loop -- and a step that would advance the curve by
    less than FIELD_MIN_ARC_STEP ends it too, because the line has reached an
    equilibrium.  A closed arm ends exactly on the seed, so the drawn loop has no
    gap and no duplicated arc.
    """
    current = np.asarray(seed, dtype=float).copy()
    points = [current.copy()]
    angle = math.atan2(float(current[1]), float(current[0]))
    total = 0.0
    for _ in range(FIELD_MAX_STEPS):
        speed = _speed(f, current)
        if speed <= 0.0:
            break
        tau_step = direction * float(
            np.clip(_arc_target(current) / speed, FIELD_TAU_MIN, FIELD_TAU_MAX)
        )
        if speed * abs(tau_step) < FIELD_MIN_ARC_STEP:
            break  # converged onto an equilibrium: the rest would be invisible
        following = _rk4(f, current, tau_step)
        if not bool(may_draw(following)):
            break
        if _radius(following) > FIELD_MIN_RADIUS:
            step_angle = _wrapped_delta(angle, math.atan2(float(following[1]), float(following[0])))
            walked = total + step_angle
            if abs(walked) >= 2.0 * math.pi:
                excess = abs(walked) - 2.0 * math.pi
                closing = current + (1.0 - excess / abs(step_angle)) * (following - current)
                if float(np.linalg.norm(closing - seed)) <= FIELD_CLOSE_TOL and bool(
                    may_draw(closing)
                ):
                    points.append(closing)
                    return points, True
                break  # a spiral turned a full circle without coming home
            total = walked
            angle += step_angle
        points.append(following)
        current = following
    return points, False


# --------------------------------------------------------------------------- #
# Seeds.
# --------------------------------------------------------------------------- #
def _jitter(step: int) -> np.ndarray:
    """Two deterministic offsets in [-1, 1), one irrational stride apart."""
    first = (step * FIELD_GOLDEN) % 1.0
    second = (step * FIELD_GOLDEN + FIELD_GOLDEN) % 1.0
    return np.array([2.0 * first - 1.0, 2.0 * second - 1.0])


def seed_bases(clip_half, cell, may_draw, jitter: float = FIELD_JITTER,
               mirror: bool = True) -> np.ndarray:
    """Where the streamlines start: a sparse, balanced, fixed set of seeds.

    A grid aligned with both axes covers the clip box evenly; points on an axis
    stay on it while other points receive irrational-stride jitter.  With
    ``mirror`` the seeds are reflected into all quadrants; otherwise the plain
    jittered grid is kept.  Seeds inside keep-out regions are dropped rather
    than moved, and the result is deterministic for every render and frame.
    """
    cell_x, cell_y = float(cell[0]), float(cell[1])
    centres_x = np.concatenate((
        np.arange(0.0, float(clip_half[0]) - 1.0e-9, cell_x),
        [max(0.0, float(clip_half[0]) - 0.5 * cell_x)],
    ))
    centres_y = np.concatenate((
        np.arange(0.0, float(clip_half[1]) - 1.0e-9, cell_y),
        [max(0.0, float(clip_half[1]) - 0.5 * cell_y)],
    ))
    bases: list[np.ndarray] = []
    for index_x, centre_x in enumerate(centres_x):
        for index_y, centre_y in enumerate(centres_y):
            offset = jitter * _jitter(index_x * centres_y.size + index_y)
            if centre_x == 0.0:
                offset[0] = 0.0
            if centre_y == 0.0:
                offset[1] = 0.0
            mirrors = ((1, 1), (1, -1), (-1, 1), (-1, -1)) if mirror else ((1, 1),)
            for mirror_x, mirror_y in mirrors:
                base = np.array(
                    [mirror_x * (centre_x + offset[0]), mirror_y * (centre_y + offset[1]), 0.0]
                )
                if not bool(may_draw(base)):
                    continue
                if any(float(np.linalg.norm(base - kept)) <= FIELD_CLOSE_TOL for kept in bases):
                    continue  # crowding a seed that is already there
                bases.append(base)
    return np.array(bases) if bases else np.zeros((0, 3))


# --------------------------------------------------------------------------- #
# Streamlines.
# --------------------------------------------------------------------------- #
class FieldLine:
    """One frozen integral curve with smooth local-speed travel coordinates."""

    __slots__ = ("seed", "points", "arc", "travel_time", "inverse_speed",
                 "phase", "period", "closed")

    def __init__(self, seed, points, arc, travel_time, inverse_speed, phase,
                 period, closed) -> None:
        self.seed = np.asarray(seed, dtype=float)
        self.points = np.asarray(points, dtype=float)
        self.arc = np.asarray(arc, dtype=float)
        self.travel_time = np.asarray(travel_time, dtype=float)
        self.inverse_speed = np.asarray(inverse_speed, dtype=float)
        self.phase = float(phase)
        self.period = float(period)
        self.closed = bool(closed)

    @property
    def length(self) -> float:
        return float(self.arc[-1])

    @property
    def travel_span(self) -> float:
        return float(self.travel_time[-1])

    @property
    def middles(self) -> np.ndarray:
        return 0.5 * (self.arc[:-1] + self.arc[1:])

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (f"FieldLine(closed={self.closed}, length={self.length:.3f}, "
                f"travel_span={self.travel_span:.3f}, period={self.period:.3f})")


def streamlines(f, seeds, may_draw, period: float = FIELD_BAND_TRAVEL_TIME) -> tuple[FieldLine, ...]:
    """Integrate fixed lines from ``f`` once; precompute local travel coordinates.

    A closed downstream arm already is the whole orbit, so the upstream arm is
    not added to it again; every other line is the seed with an upstream and a
    downstream arm joined end to end.
    """
    lines: list[FieldLine] = []
    for seed in np.asarray(seeds, dtype=float).reshape(-1, 3):
        downstream, closed = _branch(f, seed, +1.0, may_draw)
        if closed:
            points = downstream
        else:
            upstream, _upstream_closed = _branch(f, seed, -1.0, may_draw)
            points = list(reversed(upstream)) + downstream[1:]
        if len(points) < 3:
            continue
        points = np.asarray(points, dtype=float)
        arc = np.concatenate(
            [[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        )
        speeds = np.linalg.norm(np.asarray([f(point) for point in points]), axis=1)
        inverse_speed = 1.0 / np.maximum(speeds, 1.0e-12)
        delta_tau = 0.5 * np.diff(arc) * (inverse_speed[:-1] + inverse_speed[1:])
        travel_time = np.concatenate(([0.0], np.cumsum(delta_tau)))
        span = float(travel_time[-1])
        line_period = float(period)
        if closed and span > 0.0:
            # A whole number of crests, so the profile wraps at the join.
            line_period = span / max(1, int(round(span / period)))
        phase = line_period * float((FIELD_GOLDEN * len(lines)) % 1.0)
        lines.append(
            FieldLine(
                seed=np.asarray(seed, dtype=float),
                points=points,
                arc=arc,
                travel_time=travel_time,
                inverse_speed=inverse_speed,
                phase=phase,
                period=line_period,
                closed=closed,
            )
        )
    return tuple(lines)


# --------------------------------------------------------------------------- #
# The travelling profile.
# --------------------------------------------------------------------------- #
def band_fwhm(period: float, speed: float) -> float:
    """Spatial full width at half maximum of one crest, in frame units.

    ``band_crest`` is ``(1 + cos(2*pi*phase))/2`` with ``phase = (tau - t -
    phase_0)/period`` and ``dtau/ds = 1/|f|``, so phase advances by one over a
    spatial arc of ``period*|f|`` frame units: a crest is *period* wide, and
    the cosine is at half maximum a quarter cycle either side of the crest, i.e.
    over half of that arc.  With ``FIELD_BAND_GAMMA == 1`` this is the FWHM.

    It is a width, so it grows with the local frame speed: ``period/speed`` is
    not a width at all and must never be compared with one.
    """
    return 0.5 * float(period) * float(speed)


def min_band_speed(period: float, width: float) -> float:
    """The frame speed below which one crest would be thinner than ``width``.

    The anti-aliasing floor, solved from ``band_fwhm`` instead of guessed at:
    ``period*|f|/2 >= width``  <=>  ``|f| >= 2*width/period``.  Slow field is
    what narrows a crest, so this cuts near an equilibrium, never in a fast
    corner.
    """
    return 2.0 * float(width) / float(period)


def max_band_speed(period: float, width: float) -> float:
    """The frame speed above which one crest would be wider than ``width``.

    The mirror image of `min_band_speed`, and a separate legibility rule: fast
    field stretches a crest over so much of its own line that the band stops
    reading as travelling ink.  It has nothing to do with the thin-band floor.
    """
    return 2.0 * float(width) / float(period)


def band_speed_window(period: float, min_width: float, max_width: float) -> tuple[float, float]:
    """The frame-speed window in which a crest of this period reads as ink.

    Both ends come from `band_fwhm`: ``period*|f|/2`` has to land between the
    two budgets, so ``2*min_width/period <= |f| <= 2*max_width/period``.  This is
    the single place the budget is turned into speeds, and it is a window, not a
    test on a ratio of the period to a speed.
    """
    return min_band_speed(period, min_width), max_band_speed(period, max_width)


def band_speed_allowed(speed: float, low: float, high: float) -> bool:
    """Whether one frame speed may carry a crest under that window, ends included."""
    return bool(float(low) <= float(speed) <= float(high))


def band_gate(line: FieldLine, min_width: float, max_width: float) -> np.ndarray:
    """Per drawn piece: does a crest here fit the width budget?  ``True`` = yes.

    The window is solved with the period this line is actually drawn with, so a
    closed line -- whose period is rounded to a whole number of crests -- is
    judged on its own budget rather than on the nominal one.  A piece keeps its
    crest only when *both* of its ends are inside the window, which makes the
    guarantee hold for every point of the piece and not just its vertices.
    """
    low, high = band_speed_window(line.period, min_width, max_width)
    inverse = np.maximum(np.asarray(line.inverse_speed, dtype=float), 1.0e-12)
    slowest = 1.0 / np.maximum(inverse[:-1], inverse[1:])
    fastest = 1.0 / np.minimum(inverse[:-1], inverse[1:])
    return (slowest >= float(low)) & (fastest <= float(high))


def travel_times(line: FieldLine, arc_lengths) -> np.ndarray:
    """Evaluate smooth tau(s), integrating linearly varying 1/|f| per segment."""
    arc = np.clip(np.atleast_1d(np.asarray(arc_lengths, dtype=float)), 0.0, line.length)
    index = np.clip(np.searchsorted(line.arc, arc, side="right") - 1, 0, len(line.arc) - 2)
    segment = line.arc[index + 1] - line.arc[index]
    safe = np.where(segment > 0.0, segment, 1.0)
    fraction = np.where(segment > 0.0, (arc - line.arc[index]) / safe, 0.0)
    inverse_start = line.inverse_speed[index]
    inverse_delta = line.inverse_speed[index + 1] - inverse_start
    return line.travel_time[index] + segment * (
        inverse_start * fraction + 0.5 * inverse_delta * fraction * fraction
    )


def band_crest(line: FieldLine, arc_lengths, t_value: float) -> np.ndarray:
    """Soft periodic brightness profile moving at the actual local flow speed."""
    tau = travel_times(line, arc_lengths)
    phase = (tau - float(t_value) - line.phase) / line.period
    return ((1.0 + np.cos(2.0 * np.pi * phase)) / 2.0) ** FIELD_BAND_GAMMA


def endpoint_envelope(line: FieldLine, arc_lengths) -> np.ndarray:
    """0 at both drawn ends of an open line, 1 well inside, C1 everywhere.

    A smoothstep over FIELD_FADE of arc length, so a line that had to be cut
    short tapers away instead of stopping dead -- and, being a function of the
    arc length alone, it cannot flicker either.  A closed line has no drawn end
    and no gap: the envelope is 1 everywhere.
    """
    arc = np.asarray(arc_lengths, dtype=float)
    if line.closed:
        return np.ones_like(arc)
    ramp = np.clip(np.minimum(arc, line.length - arc) / FIELD_FADE, 0.0, 1.0)
    return ramp * ramp * (3.0 - 2.0 * ramp)


def stroke_arrays(line: FieldLine, t_value: float, min_width: float | None = None,
                  max_width: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Per-frame stroke state on the fixed pieces of one line.

    With a width budget the crest is switched off on every piece whose width
    would fall outside it (`band_gate`), and that piece keeps its base stroke:
    the streamline is still the field, only the travelling band is left off,
    because a crest narrower than a pixel aliases and one stretched over half
    the plot reads as a flat tint instead of as moving ink.  Without a budget
    the profile is drawn whole, which is what the ungated layer is for.
    """
    middles = line.middles
    crest = band_crest(line, middles, t_value)
    envelope = endpoint_envelope(line, middles)
    if min_width is None or max_width is None:
        gate = np.ones_like(crest)
    else:
        gate = band_gate(line, float(min_width), float(max_width)).astype(float)
    crest = crest * envelope * gate
    widths = W_FIELD_BASE + W_FIELD_BAND * crest
    opacities = np.minimum(1.0, envelope * (OP_FIELD_BASE + OP_FIELD_BAND * crest))
    return widths, opacities


def points_at(line: FieldLine, arc_lengths) -> np.ndarray:
    """Points on the frozen polyline at the given arc lengths (clipped to it)."""
    arc = np.clip(np.atleast_1d(np.asarray(arc_lengths, dtype=float)), 0.0, line.length)
    index = np.clip(np.searchsorted(line.arc, arc, side="right") - 1, 0, len(line.arc) - 2)
    segment = line.arc[index + 1] - line.arc[index]
    blend = (arc - line.arc[index]) / np.where(segment > 0.0, segment, 1.0)
    return line.points[index] + blend[:, None] * (line.points[index + 1] - line.points[index])


def point_at(line: FieldLine, arc_length: float) -> np.ndarray:
    """The point on the frozen polyline at one arc length."""
    return points_at(line, float(arc_length))[0]


def tangent_at(line: FieldLine, arc_length: float) -> np.ndarray:
    """The unit tangent of the line there -- the direction f points at that point."""
    first = point_at(line, float(arc_length) - 0.5)
    second = point_at(line, float(arc_length) + 0.5)
    direction = second - first
    return direction / float(np.linalg.norm(direction))


def crest_arc_length(line: FieldLine, t_value: float, label: int = 0) -> float:
    """Invert smooth tau(s) = t + phase + label*period to locate one moving crest."""
    target = float(t_value) + line.phase + int(label) * line.period
    target = float(np.clip(target, line.travel_time[0], line.travel_time[-1]))
    index = int(
        np.clip(np.searchsorted(line.travel_time, target, side="right") - 1, 0, len(line.arc) - 2)
    )
    segment = float(line.arc[index + 1] - line.arc[index])
    delta_tau = target - float(line.travel_time[index])
    inverse_start = float(line.inverse_speed[index])
    inverse_delta = float(line.inverse_speed[index + 1] - inverse_start)
    average_inverse_speed = delta_tau / segment
    if abs(inverse_delta) <= 1.0e-12 * inverse_start:
        fraction = average_inverse_speed / inverse_start
    else:
        fraction = (
            2.0 * average_inverse_speed
            / (inverse_start + np.sqrt(
                inverse_start * inverse_start + 2.0 * inverse_delta * average_inverse_speed
            ))
        )
    return float(line.arc[index] + segment * np.clip(fraction, 0.0, 1.0))


# --------------------------------------------------------------------------- #
# Drawing.
# --------------------------------------------------------------------------- #
class FlowPiece(Line):
    """One fixed piece of a streamline.

    Its endpoints are written once and never touched again; only the stroke of
    this piece is re-written per frame, by `advance_field`.  Keeping the pieces
    as Line objects with their own points is what makes "no arrow, no particle"
    and "the geometry never moves" true by construction rather than by promise.
    """

    def __init__(self, line: FieldLine, index: int, color: str = C_FIELD) -> None:
        super().__init__(
            np.asarray(line.points[index], dtype=float),
            np.asarray(line.points[index + 1], dtype=float),
            color=color,
            stroke_width=W_FIELD_BASE,
        )
        self.line = line
        self.index = int(index)
        self.set_fill(opacity=0.0)


def lines_of(group) -> list:
    """[(line, its pieces)] for a built field group, found once and cached."""
    cached = getattr(group, "field_lines", None)
    if cached is None:
        table: dict = {}
        for member in group.family_members_with_points():
            if isinstance(member, FlowPiece):
                table.setdefault(id(member.line), (member.line, []))[1].append(member)
        cached = list(table.values())
        group.field_lines = cached
    return cached


def advance_field(group, t_value: float) -> None:
    """Carry the bands to model time t, writing only strokes onto fixed pieces."""
    budget = getattr(group, "field_band_widths", None)
    min_width, max_width = budget if budget is not None else (None, None)
    for line, pieces in lines_of(group):
        widths, opacities = stroke_arrays(line, float(t_value),
                                         min_width=min_width, max_width=max_width)
        for piece, width, opacity in zip(pieces, widths, opacities):
            piece.set_stroke(width=float(width), opacity=float(opacity))


def model_time_at_video_second(video_second: float, rate: float) -> float:
    """Map absolute video seconds onto the shared scene model-time clock."""
    if rate <= 0.0:
        raise ValueError("model-time rate must be positive")
    return float(video_second) * float(rate)


def video_fraction_from_model_time(
    model_time: float,
    *,
    rate: float,
    video_start: float,
    video_duration: float,
) -> float:
    """Map shared model time to a scheduled video interval, clamped at its ends."""
    if rate <= 0.0 or video_duration <= 0.0:
        raise ValueError("model-time rate and video duration must be positive")
    video_second = float(model_time) / float(rate)
    fraction = (video_second - float(video_start)) / float(video_duration)
    return float(np.clip(fraction, 0.0, 1.0))


def field_updater(tracker):
    """The one updater a scene installs: read model time, push the bands."""

    def update(mobject) -> None:
        advance_field(mobject, tracker.get_value())

    return update


def field_group(f, clip_half, cell, may_draw, period: float = FIELD_BAND_TRAVEL_TIME,
                jitter: float = FIELD_JITTER, mirror: bool = True,
                color: str = C_FIELD, z_index: float = Z_FIELD,
                band_widths: tuple[float, float] | None = None):
    """Build the whole background layer once: seeds, frozen lines, strokes.

    Nothing here depends on a clock.  The band at t = 0 is written before the
    group is handed to the scene, so the opening frame already shows the field
    where time zero puts it instead of a uniformly opaque layer that the first
    updater would have to undo.

    ``band_widths`` is the (min, max) crest width budget in frame units.  It is
    stored on the group because `advance_field` is called from the scene's
    updater with nothing but the group, and it decides where a crest is drawn
    at all -- not where a streamline is.
    """
    seeds = seed_bases(clip_half, cell, may_draw, jitter=jitter, mirror=mirror)
    lines = streamlines(f, seeds, may_draw, period=period)
    group = VGroup()
    for line in lines:
        for index in range(len(line.points) - 1):
            group.add(FlowPiece(line, index, color=color))
    group.set_z_index(z_index)
    group.field_band_widths = band_widths
    advance_field(group, 0.0)
    group.field_lines = [(line, pieces) for line, pieces in lines_of(group)]
    group.field_seeds = seeds
    group.field_lines_data = lines
    return group


# --------------------------------------------------------------------------- #
# Keep-out geometry: pure functions of the plane, so every cut is fixed in space.
# --------------------------------------------------------------------------- #
def frame_rhs(axes, rhs):
    """Carry a state-space right-hand side into frame units through ``axes``.

    The screen map must be isotropic: a stretched one would draw something that
    is not the system's field, only a plausible-looking relative of it.
    """
    scale_x = float(axes.x_length) / float(axes.x_range[1] - axes.x_range[0])
    scale_y = float(axes.y_length) / float(axes.y_range[1] - axes.y_range[0])
    if abs(scale_x - scale_y) > 1.0e-9:
        raise ValueError(f"screen scaling must stay isotropic, got {scale_x} and {scale_y}")

    def f(point):
        x_1, x_2 = axes.p2c(point)
        value = np.asarray(rhs(np.array([float(x_1), float(x_2)])), dtype=float).reshape(2)
        return np.array([scale_x * value[0], scale_y * value[1], 0.0])

    return f


def box(mob, inflate: float = 0.0) -> tuple[float, float, float, float]:
    """(cx, cy, hx, hy) of a drawn mobject's bounding box, optionally inflated."""
    points = np.asarray(mob.get_all_points(), dtype=float)
    return (
        0.5 * (float(points[:, 0].min()) + float(points[:, 0].max())),
        0.5 * (float(points[:, 1].min()) + float(points[:, 1].max())),
        0.5 * float(points[:, 0].max() - points[:, 0].min()) + inflate,
        0.5 * float(points[:, 1].max() - points[:, 1].min()) + inflate,
    )


def polyline_distance(points: np.ndarray, polyline: np.ndarray) -> np.ndarray:
    """Distance from every point to the drawn segments of a polyline.

    Measured against the segments, not only their vertices, so the number is the
    true gap and not a sampling artefact.
    """
    points = np.atleast_2d(np.asarray(points, dtype=float))
    polyline = np.asarray(polyline, dtype=float)
    starts = polyline[:-1]
    direction = polyline[1:] - starts
    squared = np.sum(direction**2, axis=1)
    offset = points[:, None, :] - starts[None, :, :]
    along = np.clip(
        np.sum(offset * direction[None, :, :], axis=2)
        / np.where(squared > 0.0, squared, 1.0)[None, :],
        0.0,
        1.0,
    )
    gaps = offset - along[:, :, None] * direction[None, :, :]
    return np.min(np.linalg.norm(gaps, axis=2), axis=1)


def drawable(clip_half, boxes=(), discs=(), polylines=()):
    """Whether a frame-space point may carry field ink.

    Inside the clip rectangle and outside every keep-out region: the clip keeps
    the layer inside the plot, the boxes keep it off the live numbers and the
    labels, the discs off the equilibrium marker, and the polylines off the
    drawn trajectories.  Every rule is a property of the plane alone, so where a
    streamline gets cut is fixed too.
    """
    half_x, half_y = float(clip_half[0]), float(clip_half[1])
    boxes = tuple(boxes)
    discs = tuple(discs)
    polylines = tuple(polylines)

    def may_draw(point) -> bool:
        x, y = float(point[0]), float(point[1])
        if not (-half_x < x < half_x) or not (-half_y < y < half_y):
            return False
        for centre_x, centre_y, box_x, box_y in boxes:
            if abs(x - centre_x) <= box_x and abs(y - centre_y) <= box_y:
                return False
        for centre_x, centre_y, radius in discs:
            if (x - centre_x) ** 2 + (y - centre_y) ** 2 <= radius * radius:
                return False
        for polyline, clearance in polylines:
            if float(np.min(polyline_distance(point[None, :], polyline))) <= clearance:
                return False
        return True

    return may_draw


def coverage_gap(points: np.ndarray, lines) -> np.ndarray:
    """Distance from every point to the nearest drawn streamline, in frame units.

    Measured against the drawn segments, so a hole between two neighbouring
    lines is measured as the gap it is and not as the distance to a vertex.
    An empty layer reaches nothing and every gap is infinite.
    """
    probes = np.atleast_2d(np.asarray(points, dtype=float))
    lines = tuple(lines)
    if not lines:
        return np.full(probes.shape[0], np.inf)
    return np.min(
        np.stack([polyline_distance(probes, line.points) for line in lines]), axis=0)


def coverage_report(points: np.ndarray, lines, reach: float,
                   blank_radius: float = 0.0) -> dict:
    """How much of a sample of the plotting paper the drawn lines reach.

    ``reach`` is how far from a line counts as covered.  ``blank_radius`` is the
    equilibrium neighbourhood the scene deliberately leaves empty -- streamlines
    converge onto a point there instead of crossing the paper -- so the holes
    inside it are reported separately and never counted as missing coverage.
    """
    probes = np.atleast_2d(np.asarray(points, dtype=float))
    gap = coverage_gap(probes, lines)
    inside_blank = np.hypot(probes[:, 0], probes[:, 1]) <= float(blank_radius)
    covered = (gap <= float(reach)) | inside_blank
    return {
        "points sampled": int(probes.shape[0]),
        "reach [frame]": round(float(reach), 3),
        "blank disc [frame]": round(float(blank_radius), 3),
        "within reach": round(float(np.mean(covered)), 4),
        "largest gap [frame]": (round(float(np.max(gap[gap < np.inf])), 3)
                                if bool(np.any(gap < np.inf)) else None),
        "holes beyond the blank disc": int(np.sum((gap > float(reach)) & ~inside_blank)),
    }
