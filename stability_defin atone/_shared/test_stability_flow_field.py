#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Contract tests for the shared background-flow rendering layer.

The shared layer serves four scenes: the legacy conservative Duffing scene,
the transformed local-asymptotic model, and the new gamma=0/gamma=1 global
Duffing scenes. These geometry/stroke contract tests retain direct coverage of
the two legacy fields:

    * conservative Duffing: x1' = x2, x2' = -x1 - 3 x1^3;
    * transformed local model: x' = J(u,v) (u',v'), with spiraling streamlines.

The global scenes use the same ``flow.frame_rhs``/``flow.field_group`` helper
with the respective Duffing gamma values; ``test_global_duffing.py`` covers
their model behavior and energy-contour geometry. This test suite does not
inspect source text or mock the layer.

Run from this directory:

    python3 -m pytest test_stability_flow_field.py -q
"""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_shared"))
sys.path.insert(0, str(ROOT / "asymptotic_local"))
sys.path.insert(0, str(ROOT / "lyapunov_stability"))

import lyapunov_asymptotic_local as pair
import lyapunov_stability_animation as single
import stability_flow_field as flow

FPS = 30.0
#: frame units of the little 4:3 test plot; a scene unit here is a scene unit
#: in the same sense as in the scenes, so arc lengths are comparable.
CLIP = (4.2, 3.2)
SEED_CELL = (1.4, 1.0)
PERIOD = 1.5
CLOCK_RATE = 0.08      # model time per video second (scene 1)
FPS_TIMES = np.arange(300) / FPS * CLOCK_RATE


def conservative_frame_field(point) -> np.ndarray:
    """f of the single-initial-condition scene, in frame units, identity map."""
    return np.array([point[1], -point[0] - 3.0 * point[0] ** 3, 0.0])


def frame_callable(axes, rhs, scale: float):
    """A state-space right-hand side carried into frame units through ``axes``."""

    def f(point):
        x = np.asarray(axes.p2c(point), dtype=float)
        value = np.asarray(rhs(x), dtype=float).reshape(2)
        return np.array([scale * value[0], scale * value[1], 0.0])

    return f


class FlowCase(unittest.TestCase):
    """Frozen streamlines of the conservative field, built once per class."""

    period = PERIOD

    @classmethod
    def setUpClass(cls) -> None:
        from manim import Axes

        cls.axes = Axes(
            x_range=[-CLIP[0], CLIP[0], 1.0],
            y_range=[-CLIP[1], CLIP[1], 1.0],
            x_length=2.0 * CLIP[0],
            y_length=2.0 * CLIP[1],
            axis_config={"include_ticks": False, "include_numbers": False},
            tips=False,
        ).move_to(np.zeros(3))
        cls.field = staticmethod(conservative_frame_field)
        cls.seeds = np.array(
            [[1.05, 0.65, 0.0], [-1.45, 0.95, 0.0], [2.55, 1.45, 0.0],
             [-2.95, -1.35, 0.0], [3.35, -0.95, 0.0], [0.85, -2.35, 0.0]]
        )
        cls.lines = flow.streamlines(cls.field, cls.seeds, _everywhere, period=cls.period)
        cls.by_seed = {tuple(np.round(line.seed, 9)): line for line in cls.lines}

    def guard(self, minimum: int = 3) -> None:
        """Every test starts here: an empty layer must fail as an assertion."""
        self.assertGreaterEqual(
            len(self.lines), minimum,
            "the layer drew no streamlines: the frozen geometry is missing",
        )


def _everywhere(point) -> bool:
    return abs(float(point[0])) < CLIP[0] and abs(float(point[1])) < CLIP[1]


def crest_width(line, field, fraction: float, samples: int = 60):
    """The measured spatial FWHM of one crest on a drawn line, in frame units.

    The crest is placed at ``fraction`` of the line's arc length and band_crest is
    sampled around it over a window wide enough for the fastest part of the line,
    so the two half-maximum crossings are the ends of the *contiguous* half-max
    run containing the peak -- a neighbouring crest cannot join them.  Returns
    None when the crest is not drawn out to both crossings, because a truncated
    crest has no full width.  This measures the profile; it never calls the width
    formula it is used to check, except to size its own search window.
    """
    centre = float(fraction) * line.length
    reach = 1.2 * flow.band_fwhm(
        line.period, max(float(np.linalg.norm(field(point))) for point in line.points))
    step = max(reach / float(samples), 1.0e-4)
    arc = np.arange(max(0.0, centre - reach), min(line.length, centre + reach), step)
    if arc.size < 8:
        return None
    crest = flow.band_crest(line, arc, float(flow.travel_times(line, [centre])[0] - line.phase))
    peak = int(np.argmax(crest))
    if float(crest[peak]) < 0.5:
        return None  # no crest drawn at that arc length
    first, last = peak, peak
    while first > 0 and float(crest[first - 1]) >= 0.5:
        first -= 1
    while last + 1 < crest.size and float(crest[last + 1]) >= 0.5:
        last += 1
    if first == 0 or last + 1 >= crest.size:
        return None  # the crest runs off a drawn end: not a full width

    def crossing(before: int, after: int) -> float:
        low, high = float(crest[before]), float(crest[after])
        return float(arc[before] + (0.5 - low) * (arc[after] - arc[before]) / (high - low))

    return crossing(last + 1, last) - crossing(first - 1, first)


# --------------------------------------------------------------------------- #
# The geometry: integral curves of f, integrated once and then frozen.
# --------------------------------------------------------------------------- #
class StreamlineGeometryTests(FlowCase):
    def test_every_drawn_piece_runs_downstream_along_the_real_field(self) -> None:
        self.guard()
        worst = 1.0
        for line in self.lines:
            points = line.points
            for index in range(0, len(points) - 1):
                chord = points[index + 1] - points[index]
                length = float(np.linalg.norm(chord))
                if length <= 0.0:
                    continue
                midpoint = 0.5 * (points[index] + points[index + 1])
                value = self.field(midpoint)
                worst = min(worst, float(np.dot(chord / length, value / np.linalg.norm(value))))
        self.assertGreater(worst, 0.95, f"worst alignment along f: {worst:.6f}")

    def test_drawn_vertices_lie_on_an_independently_integrated_solution(self) -> None:
        """A second, finer RK4 of the same f reproduces every sampled vertex."""
        self.guard()
        for line in self.lines:
            dense = self._dense(line.seed)
            self.assertGreater(len(dense), 50)
            for vertex in line.points[:: max(1, len(line.points) // 10)]:
                gap = float(flow.polyline_distance(vertex[None, :], dense)[0])
                self.assertLess(gap, 4.0 * flow.FIELD_SAGITTA)

    def _dense(self, seed, arc_step: float = 0.02, limit: float = 60.0):
        """The same f integrated again, far more finely, in both directions."""
        downstream = [np.asarray(seed, dtype=float)]
        upstream = [np.asarray(seed, dtype=float)]
        for branch, sign in ((downstream, +1.0), (upstream, -1.0)):
            current = branch[0]
            for _ in range(int(limit / arc_step)):
                speed = float(np.linalg.norm(self.field(current)))
                if speed <= 0.0:
                    break
                following = flow._rk4(self.field, current, sign * arc_step / speed)
                if not _everywhere(following):
                    break
                branch.append(following)
                current = following
        return np.array(list(reversed(upstream[1:])) + downstream)

    def test_geometry_is_finite_monotone_and_inside_the_clip_box(self) -> None:
        self.guard()
        for line in self.lines:
            self.assertTrue(bool(np.all(np.isfinite(line.points))))
            self.assertTrue(bool(np.all(np.diff(line.arc) > 0.0)))
            self.assertTrue(bool(np.all(np.diff(line.travel_time) > 0.0)))
            self.assertTrue(bool(np.all(line.inverse_speed > 0.0)))
            self.assertTrue(bool(np.all(line.inverse_speed < np.inf)))
            self.assertTrue(bool(np.all(np.abs(line.points[:, 0]) <= CLIP[0])))
            self.assertTrue(bool(np.all(np.abs(line.points[:, 1]) <= CLIP[1])))

    def test_drawn_pieces_keep_the_chord_error_they_were_integrated_with(self) -> None:
        """One step is sized from the sagitta, so pieces never exceed the bound."""
        self.guard()
        for line in self.lines:
            steps = np.diff(line.arc)
            if line.closed:
                steps = steps[:-1]  # the last hop is the closing snap onto the seed
            self.assertGreater(float(steps.size), 0)
            self.assertGreaterEqual(float(steps.min()), 0.5 * flow.FIELD_ARC_MIN)
            self.assertLessEqual(float(steps.max()), 1.5 * flow.FIELD_ARC_MAX)

    def test_the_test_field_is_the_scene_own_right_hand_side(self) -> None:
        """The geometry under test is the model the scene draws, not a stand-in."""
        for point in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (-0.6, 0.4, 0.0), (2.0, -1.5, 0.0)):
            np.testing.assert_array_equal(
                conservative_frame_field(np.array(point, dtype=float)),
                np.append(single.vector_field(np.array(point[:2])), 0.0),
            )


# --------------------------------------------------------------------------- #
# How wide a crest is, in the frame, and the speed bounds that keep it readable.
# --------------------------------------------------------------------------- #
class BandWidthFormulaTests(unittest.TestCase):
    """band_fwhm(period, speed) = period*speed/2, measured off the profile.

    ``band_crest`` is (1 + cos(2*pi*phase))/2 with phase = (tau - t - phase_0) /
    period and dtau/ds = 1/|f|, so phase runs through one full cycle over a
    spatial arc of period*|f| frame units.  The cosine is at half maximum a
    quarter of a cycle away from its crest on each side, i.e. over half of that
    arc.  Nothing below measures the drawn profile itself; TravelBandTests does.
    """

    def test_the_frame_speed_floor_is_the_exact_inverse_of_the_width_budget(self) -> None:
        for period in (0.8, 1.5):
            for width in (0.05, 0.02, 0.5):
                speed = flow.min_band_speed(period, width)
                self.assertGreater(speed, 0.0)
                self.assertAlmostEqual(flow.band_fwhm(period, speed), width, places=12)
                speed = flow.max_band_speed(period, width)
                self.assertGreater(speed, 0.0)
                self.assertAlmostEqual(flow.band_fwhm(period, speed), width, places=12)

    def test_the_floor_is_not_the_inverse_ratio_that_used_to_be_enforced(self) -> None:
        """The floor is 2*width/period, not the period/width rev.7 compared to a width.

        Both are speeds, so the mistake rev.7 made was invisible in the units;
        the two differ by 4/period^2 and the numbers below pin which one is
        enforced.
        """
        self.assertNotAlmostEqual(flow.min_band_speed(0.80, 0.05), 0.80 / 0.05)
        self.assertAlmostEqual(flow.min_band_speed(0.80, 0.05), 0.125)
        self.assertAlmostEqual(flow.min_band_speed(1.5, 0.05), 0.05 / 0.75)

    def test_the_velocity_the_reviewer_measured_would_alias(self) -> None:
        """Pair-scene minimum drawn frame speed: 0.0772236 frame/model time.

        At the pair scene's crest period 0.80 that crest is 0.0309 frame units
        wide -- under the 0.05 budget -- so the floor has to sit above it.
        """
        width = flow.band_fwhm(0.80, 0.0772236)
        self.assertAlmostEqual(width, 0.03088944, places=8)
        self.assertLess(width, 0.05)
        self.assertGreater(flow.min_band_speed(0.80, 0.05), 0.0772236)

    def test_the_speed_window_refuses_a_below_floor_speed_and_accepts_one_inside_it(self) -> None:
        """The width budget is one rule with one place that decides it.

        ``band_speed_allowed`` is the only gate between the drawn line and its
        crest, so it is checked directly, on a below-floor speed and on a speed
        inside the window, for both scenes' budgets.  Both ends are inclusive:
        the floor and the cap are exactly the widths they were solved from.
        """
        for period, min_width, max_width in ((0.80, 0.05, 6.4), (1.5, 0.05, 22.5)):
            window = flow.band_speed_window(period, min_width, max_width)
            low, high = window
            self.assertAlmostEqual(low, flow.min_band_speed(period, min_width), places=12)
            self.assertAlmostEqual(high, flow.max_band_speed(period, max_width), places=12)
            below = 0.25 * low          # a field slower than the anti-aliasing floor
            inside = 0.5 * (low + high)  # an in-budget speed
            self.assertLess(flow.band_fwhm(period, below), min_width)
            self.assertGreaterEqual(flow.band_fwhm(period, inside), min_width)
            self.assertFalse(flow.band_speed_allowed(below, low, high))
            self.assertTrue(flow.band_speed_allowed(low, low, high))
            self.assertTrue(flow.band_speed_allowed(inside, low, high))
            self.assertTrue(flow.band_speed_allowed(high, low, high))
            self.assertFalse(flow.band_speed_allowed(1.01 * high, low, high))


# --------------------------------------------------------------------------- #
# The gate: the width budget decides whether a drawn piece carries a crest.
# --------------------------------------------------------------------------- #
class BandGateTests(unittest.TestCase):
    """Where a crest fits the width budget, the crest is drawn; elsewhere not.

    The gate is built on a field whose speed spans three decades inside the
    clip box, so one drawn line crosses the floor, the window and the cap and
    the gate has to close on both sides of it.
    """

    PERIOD = 1.0
    MIN_WIDTH = 0.05
    MAX_WIDTH = 0.50
    CLIP = 4.0

    @classmethod
    def setUpClass(cls) -> None:
        def f(point):
            return np.array([float(point[0]) * (1.0 + 8.0 * float(point[0]) ** 2), 0.0, 0.0])

        def may_draw(point) -> bool:
            return abs(float(point[0])) < cls.CLIP and abs(float(point[1])) < cls.CLIP

        cls.lines = flow.streamlines(
            f,
            np.array([[0.05, 0.0, 0.0], [2.4, 0.0, 0.0], [-2.4, 0.0, 0.0]]),
            may_draw,
            period=cls.PERIOD,
        )

    def guard(self) -> None:
        self.assertGreaterEqual(len(self.lines), 2, "the probe field drew no streamline")

    def test_the_gate_is_open_exactly_where_the_crest_width_is_inside_the_budget(self) -> None:
        self.guard()
        for line in self.lines:
            speed = 1.0 / np.asarray(line.inverse_speed, dtype=float)
            width = 0.5 * line.period * speed
            inside = (width >= self.MIN_WIDTH - 1.0e-12) & (width <= self.MAX_WIDTH + 1.0e-12)
            gate = flow.band_gate(line, self.MIN_WIDTH, self.MAX_WIDTH)
            # one entry per drawn piece, and a piece keeps its crest only when
            # the whole piece -- both of its ends -- is inside the budget
            self.assertEqual(gate.shape, (len(line.points) - 1,))
            for index, open_piece in enumerate(gate):
                self.assertEqual(
                    bool(open_piece),
                    bool(inside[index] and inside[index + 1]),
                    f"gate disagrees with the width at piece {index} of a {len(line.points)}-point line",
                )
            self.assertGreater(int(gate.sum()), 0, "no piece of this line carries a crest")
            self.assertLess(int(gate.sum()), gate.size, "this line never leaves the window")

    def test_a_closed_piece_carries_the_base_stroke_and_nothing_else(self) -> None:
        self.guard()
        t_value = 0.37
        banded = 0
        for line in self.lines:
            gate = flow.band_gate(line, self.MIN_WIDTH, self.MAX_WIDTH)
            widths, opacities = flow.stroke_arrays(
                line, t_value, min_width=self.MIN_WIDTH, max_width=self.MAX_WIDTH)
            closed = ~gate
            if not bool(closed.any()):
                continue
            np.testing.assert_allclose(
                widths[closed], flow.W_FIELD_BASE, atol=0.0,
                err_msg="a piece outside the width budget still carries a crest",
            )
            self.assertLessEqual(
                float(np.max(opacities[closed])), flow.OP_FIELD_BASE + 1.0e-12)
            banded += int(gate.sum())
            if banded:
                self.assertGreater(
                    float(np.max(widths[gate])), flow.W_FIELD_BASE,
                    "no piece inside the width budget carries a crest",
                )
        self.assertGreater(banded, 0)

    def test_the_gate_leaves_the_ungated_layer_exactly_as_it_was(self) -> None:
        """No width budget means no gate: the plain profile is still available."""
        for line in self.lines:
            bare_widths, _ = flow.stroke_arrays(line, 0.37)
            gated_widths, _ = flow.stroke_arrays(
                line, 0.37, min_width=self.MIN_WIDTH, max_width=self.MAX_WIDTH)
            self.assertLessEqual(
                float(np.max(gated_widths)), float(np.max(bare_widths)) + 1.0e-12)
            self.assertTrue(bool(np.all(gated_widths >= flow.W_FIELD_BASE - 1.0e-12)))


class RenderedBandFloorTests(unittest.TestCase):
    def test_low_speed_field_group_keeps_lines_but_renders_only_base_stroke(self) -> None:
        speed = 0.08
        min_width, max_width, period = 0.05, 0.50, 1.0
        f = lambda _point: np.array([speed, 0.0, 0.0])
        group = flow.field_group(
            f, (1.8, 1.8), (0.9, 0.9),
            lambda point: abs(float(point[0])) < 1.8 and abs(float(point[1])) < 1.8,
            period=period, jitter=0.0, mirror=False,
            band_widths=(min_width, max_width),
        )
        self.assertTrue(group.field_lines_data)
        flow.advance_field(group, 0.37)
        lines = flow.lines_of(group)
        self.assertTrue(lines)
        for line, pieces in lines:
            self.assertEqual(len(pieces), len(line.points) - 1)
            self.assertTrue(bool(pieces), "below-floor streamline geometry was removed")
            self.assertLess(flow.band_fwhm(line.period, speed), min_width)
            self.assertFalse(bool(flow.band_gate(line, min_width, max_width).any()))
            widths = np.array([float(piece.get_stroke_width()) for piece in pieces])
            np.testing.assert_allclose(widths, flow.W_FIELD_BASE, atol=0.0)
            interior = [
                piece for piece, middle in zip(pieces, line.middles)
                if middle > flow.FIELD_FADE and line.length - middle > flow.FIELD_FADE
            ]
            self.assertTrue(interior, "line has no fully opaque interior pieces")
            interior_opacity = np.array([
                float(np.asarray(piece.get_stroke_opacity()).reshape(-1)[0])
                for piece in interior
            ])
            self.assertTrue(bool(np.all(interior_opacity > 0.0)))
            np.testing.assert_allclose(interior_opacity, flow.OP_FIELD_BASE, atol=1.0e-12)


# --------------------------------------------------------------------------- #
# Coverage: how much of the plotting paper the drawn lines actually reach.
# --------------------------------------------------------------------------- #
def _straight_line(y: float, x0: float = -3.0, x1: float = 3.0, samples: int = 61):
    """A hand-built FieldLine: a horizontal segment at height ``y``."""
    points = np.array([[x, y, 0.0] for x in np.linspace(x0, x1, samples)])
    arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    return flow.FieldLine(
        seed=points[0], points=points, arc=arc, travel_time=0.5 * arc,
        inverse_speed=np.full(len(points), 2.0), phase=0.0, period=1.0, closed=False,
    )


class CoverageTests(unittest.TestCase):
    """coverage_gap is measured against drawn segments, on a family with known gaps."""

    LINES = None

    @classmethod
    def setUpClass(cls) -> None:
        cls.LINES = [_straight_line(y) for y in (0.0, 1.0, 2.0, 3.0)]

    def test_the_gap_to_a_known_family_is_exactly_the_distance_to_the_nearest_line(self) -> None:
        probes = np.array([[0.0, y, 0.0] for y in (0.5, 1.5, 2.5, -0.5, 3.5)])
        np.testing.assert_allclose(
            flow.coverage_gap(probes, self.LINES), np.full(5, 0.5), atol=1.0e-12)
        # a probe off the ends measures to the drawn endpoint, not to an
        # infinite extension of the line
        self.assertAlmostEqual(float(flow.coverage_gap(np.array([[10.0, 0.0, 0.0]]),
                                                     self.LINES)[0]), 7.0, places=12)

    def test_an_empty_layer_leaves_every_point_unreached(self) -> None:
        gap = flow.coverage_gap(np.array([[0.0, 0.5, 0.0], [4.0, 4.0, 0.0]]), ())
        self.assertTrue(bool(np.all(np.isinf(gap))))

    def test_the_report_names_the_reach_the_holes_and_the_exempt_disc(self) -> None:
        probes = np.array([[x, y, 0.0]
                           for y in np.linspace(0.0, 3.0, 21)
                           for x in np.linspace(-2.0, 2.0, 21)])
        report = flow.coverage_report(probes, self.LINES, reach=0.6, blank_radius=0.0)
        self.assertAlmostEqual(report["within reach"], 1.0, places=9)
        self.assertEqual(report["points sampled"], int(probes.shape[0]))
        self.assertLessEqual(report["largest gap [frame]"], 0.5 + 1.0e-9)
        self.assertEqual(report["holes beyond the blank disc"], 0)
        tight = flow.coverage_report(probes, self.LINES, reach=0.4, blank_radius=0.0)
        self.assertLess(tight["within reach"], 1.0)
        self.assertGreater(tight["holes beyond the blank disc"], 0)
        # the equilibrium disc is exempt: the holes under it are not counted
        near_origin = np.array([[x, y, 0.0]
                                for y in np.linspace(-0.2, 0.2, 5)
                                for x in np.linspace(-0.2, 0.2, 5)])
        exempt = flow.coverage_report(near_origin, self.LINES, reach=0.05, blank_radius=0.5)
        self.assertEqual(exempt["holes beyond the blank disc"], 0)
        self.assertAlmostEqual(exempt["within reach"], 1.0, places=9)
        counted = flow.coverage_report(near_origin, self.LINES, reach=0.05, blank_radius=0.0)
        self.assertGreater(counted["holes beyond the blank disc"], 0)



# --------------------------------------------------------------------------- #
# tau(s) = integral ds/|f| and the band that rides it.
# --------------------------------------------------------------------------- #
class TravelBandTests(FlowCase):
    def test_travel_time_integrates_one_over_the_local_speed(self) -> None:
        self.guard()
        for line in self.lines:
            rate = np.diff(line.travel_time) / np.diff(line.arc)
            for index in range(0, len(rate), 3):
                midpoint = 0.5 * (line.points[index] + line.points[index + 1])
                expected = 1.0 / float(np.linalg.norm(self.field(midpoint)))
                self.assertAlmostEqual(
                    float(rate[index]), expected, delta=0.02 * expected,
                    msg=f"stored ds/|f| disagrees with the field at {midpoint}",
                )

    def test_a_crest_runs_at_the_local_speed_of_the_field(self) -> None:
        self.guard()
        checked = 0
        for line in self.lines:
            for label in (0, 1, 2):
                target = line.travel_time[0] + line.period * (0.2 + 0.3 * label)
                if target >= line.travel_time[-1]:
                    continue
                step = 1.0e-4 * max(line.travel_span, 1.0e-12)
                here = flow.crest_arc_length(line, target - line.phase)
                later = flow.crest_arc_length(line, target - line.phase + step)
                self.assertGreater(later, here, "the crest went upstream")
                local = float(np.linalg.norm(self.field(flow.point_at(line, 0.5 * (here + later)))))
                self.assertAlmostEqual((later - here) / step, local, delta=0.03 * local)
                checked += 1
        self.assertGreaterEqual(checked, 8)

    def test_a_crest_half_width_is_exactly_half_a_crest_period_of_frame_speed(self) -> None:
        """band_fwhm(period, speed) = period*speed/2, on a constant-speed field.

        A uniform translation keeps |f| the same everywhere on a line, so the
        local formula has to hold exactly: the two half-maximum crossings of
        band_crest have to sit period/4 of travel time either side of the crest,
        which is period*|f|/2 of arc either side.
        """
        speed = 0.9
        uniform = np.array([speed, 0.25 * speed, 0.0])
        lines = flow.streamlines(
            lambda _point, f=uniform: f.copy(),
            np.array([[-1.0, -0.8, 0.0], [0.5, 1.2, 0.0], [1.5, -1.0, 0.0]]),
            _everywhere,
            period=PERIOD,
        )
        self.assertGreaterEqual(len(lines), 3)
        measured = 0
        for line in lines:
            for fraction in (0.25, 0.5, 0.75):
                width = crest_width(line, lambda _point, f=uniform: f.copy(), fraction)
                if width is None:
                    continue
                self.assertAlmostEqual(
                    width, 0.5 * PERIOD * float(np.linalg.norm(uniform)),
                    delta=0.01 * 0.5 * PERIOD * float(np.linalg.norm(uniform)),
                    msg=f"period={line.period:.4f}: crest {width:.5f} wide",
                )
                self.assertAlmostEqual(width, flow.band_fwhm(line.period,
                                                               float(np.linalg.norm(uniform))),
                                       places=9)
                measured += 1
        self.assertGreaterEqual(measured, 4)

    def test_the_half_width_window_is_half_a_crest_period_of_travel_time(self) -> None:
        """The same conversion where the speed is not constant along the line.

        The half-maximum crossings must bracket the crest by exactly period/4 of
        tau = integral ds/|f|, so the arc length between them is the integral of
        |f| over that tau window -- computed here straight from the line's own
        travel coordinate and the field, independently of the width formula.
        """
        self.guard()
        checked = 0
        for line in self.lines:
            for fraction in (0.25, 0.4, 0.5, 0.6, 0.75):
                width = crest_width(line, self.field, fraction)
                if width is None:
                    continue
                centre = fraction * line.length
                tau_centre = float(flow.travel_times(line, [centre])[0])
                taus = np.linspace(tau_centre - 0.25 * line.period,
                                   tau_centre + 0.25 * line.period, 801)
                arcs = np.interp(taus, line.travel_time, line.arc)
                speeds = np.array([np.linalg.norm(self.field(flow.point_at(line, a)))
                                   for a in arcs])
                # integral |f| dtau over the half-maximum window: ds = |f| dtau,
                # so it is the arc length the window actually covers
                predicted = float(np.trapezoid(speeds, taus))
                self.assertAlmostEqual(
                    width, predicted, delta=0.01 * predicted,
                    msg=f"period={line.period:.4f}: measured {width:.5f}, "
                        f"integral over the tau window {predicted:.5f}",
                )
                self.assertAlmostEqual(width, float(arcs[-1] - arcs[0]),
                                       delta=0.01 * predicted)
                checked += 1
        self.assertGreaterEqual(checked, 6)

    def test_the_crest_is_the_brightest_point_and_the_profile_is_subdued(self) -> None:
        self.guard()
        for line in self.lines:
            arc = np.linspace(0.0, line.length, 601)
            for t_value in FPS_TIMES[::30]:
                crest = flow.band_crest(line, arc, float(t_value))
                widths, opacities = flow.stroke_arrays(line, float(t_value))
                self.assertTrue(bool(np.all(np.isfinite(crest))))
                self.assertGreaterEqual(float(crest.min()), 0.0)
                self.assertLessEqual(float(crest.max()), 1.0 + 1.0e-12)
                self.assertGreaterEqual(
                    float(opacities.max()), flow.OP_FIELD_BASE - 1.0e-12,
                    "no band is ever brighter than the base line",
                )
                self.assertLessEqual(
                    float(opacities.max()), flow.OP_FIELD_BASE + flow.OP_FIELD_BAND + 1.0e-12)
                self.assertGreaterEqual(
                    float(widths.min()), flow.W_FIELD_BASE - 1.0e-12)
                self.assertLessEqual(
                    float(widths.max()), flow.W_FIELD_BASE + flow.W_FIELD_BAND + 1.0e-12)

    def test_the_profile_never_jumps_between_delivered_frames(self) -> None:
        self.guard()
        for line in self.lines:
            previous = None
            for t_value in FPS_TIMES[::10]:
                current = flow.stroke_arrays(line, float(t_value))
                if previous is not None:
                    for old, new in zip(previous, current):
                        self.assertLess(
                            float(np.max(np.abs(old - new))),
                            0.5 * (flow.W_FIELD_BAND + flow.OP_FIELD_BAND) + 1.0e-12,
                        )
                previous = current

    def test_every_line_carries_its_own_phase_offset(self) -> None:
        self.guard()
        phases = [line.phase for line in self.lines]
        self.assertEqual(len(set(phases)), len(phases))


# --------------------------------------------------------------------------- #
# Closed ovals (conservative) must wrap; spirals must never be taken for them.
# --------------------------------------------------------------------------- #
class ClosedOrbitTests(FlowCase):
    def test_a_conservative_field_draws_closed_lines(self) -> None:
        self.guard()
        closed = [line for line in self.lines if line.closed]
        self.assertGreater(len(closed), 0, "no closed orbit was recognised")
        for line in closed:
            gap = float(np.linalg.norm(line.points[-1] - line.points[0]))
            self.assertLessEqual(gap, flow.FIELD_CLOSE_TOL)

    def test_a_closed_line_is_not_drawn_twice(self) -> None:
        self.guard()
        for line in self.lines:
            if not line.closed:
                continue
            length = float(np.sum(np.linalg.norm(np.diff(line.points, axis=0), axis=1)))
            self.assertAlmostEqual(line.length, length, places=12)
            spans = float(np.linalg.norm(line.points[-1] - line.points[0]))
            self.assertLess(spans, flow.FIELD_CLOSE_TOL)

    def test_a_closed_line_carries_a_whole_number_of_crests(self) -> None:
        self.guard()
        checked = 0
        for line in self.lines:
            if not line.closed:
                continue
            crests = line.travel_span / line.period
            self.assertAlmostEqual(crests, round(crests), places=9)
            checked += 1
        self.assertGreater(checked, 0)

    def test_a_closed_line_has_no_gap_and_a_seamless_band(self) -> None:
        self.guard()
        checked = 0
        for line in self.lines:
            if not line.closed:
                continue
            for t_value in (0.0, 0.37, 1.91, line.travel_span):
                crest = flow.band_crest(line, [0.0, line.length], float(t_value))
                self.assertAlmostEqual(float(crest[0]), float(crest[1]), places=12)
                envelope = flow.endpoint_envelope(line, [0.0, line.length])
                self.assertAlmostEqual(float(envelope[0]), 1.0, places=12)
                self.assertAlmostEqual(float(envelope[1]), 1.0, places=12)
            checked += 1
        self.assertGreater(checked, 0)

    def test_an_open_line_tapers_away_at_both_of_its_drawn_ends(self) -> None:
        self.guard()
        _assert_open_taper(self, self.lines)


def _assert_open_taper(case: unittest.TestCase, lines) -> None:
    """A line that had to be cut short must fade out, not stop dead."""
    opened = [line for line in lines if not line.closed]
    case.assertGreater(len(opened), 0, "every line closed: nothing was ever cut")
    for line in opened:
        arc = np.linspace(0.0, line.length, 2001)
        envelope = flow.endpoint_envelope(line, arc)
        case.assertAlmostEqual(float(envelope[0]), 0.0, places=12)
        case.assertAlmostEqual(float(envelope[-1]), 0.0, places=12)
        peak = int(np.argmax(envelope))
        case.assertAlmostEqual(float(envelope[peak]), 1.0, places=9)
        case.assertTrue(bool(np.all(np.diff(envelope[:peak + 1]) >= -1.0e-12)))
        case.assertTrue(bool(np.all(np.diff(envelope[peak:]) <= 1.0e-12)))
        ramp = flow.endpoint_envelope(line, np.linspace(0.0, flow.FIELD_FADE, 51))
        case.assertTrue(bool(np.all(np.diff(ramp) > 0.0)))
        case.assertAlmostEqual(float(ramp[-1]), 1.0, places=9)


class SpiralFieldTests(FlowCase):
    """The same contract where the orbits are open spirals."""

    @classmethod
    def setUpClass(cls) -> None:
        from manim import Axes

        cls.axes = Axes(
            x_range=[-CLIP[0], CLIP[0], 1.0],
            y_range=[-CLIP[1], CLIP[1], 1.0],
            x_length=2.0 * CLIP[0],
            y_length=2.0 * CLIP[1],
            axis_config={"include_ticks": False, "include_numbers": False},
            tips=False,
        ).move_to(np.zeros(3))
        cls.field = staticmethod(frame_callable(cls.axes, lambda x: pair.screen_rhs(0.0, x), 2.0))
        cls.seeds = np.array(
            [[1.05, 0.65, 0.0], [-1.45, 0.95, 0.0], [2.55, 1.45, 0.0],
             [-2.95, -1.35, 0.0], [3.35, -0.95, 0.0], [0.85, -2.35, 0.0]]
        )
        cls.lines = flow.streamlines(cls.field, cls.seeds, _everywhere, period=1.0)
        cls.by_seed = {}

    def test_a_spiral_is_never_mistaken_for_a_closed_orbit(self) -> None:
        self.guard()
        self.assertEqual(
            [line.closed for line in self.lines].count(True), 0,
            "an orbit that only approaches its limit cycle was closed by mistake",
        )

    def test_a_spiral_line_still_tapers_where_it_was_cut(self) -> None:
        self.guard()
        _assert_open_taper(self, self.lines)

    def test_the_spiral_layer_carries_the_transformed_field(self) -> None:
        self.guard()
        for line in self.lines:
            for index in range(0, len(line.points) - 1, 2):
                chord = line.points[index + 1] - line.points[index]
                if float(np.linalg.norm(chord)) <= 0.0:
                    continue
                midpoint = 0.5 * (line.points[index] + line.points[index + 1])
                shown = np.asarray(self.field(midpoint), dtype=float)
                x = np.asarray(self.axes.p2c(midpoint), dtype=float)
                self.assertLess(
                    float(np.max(np.abs(shown[:2] - 2.0 * pair.displayed_rhs(0.0, x)))),
                    1.0e-9,
                )
                self.assertGreater(
                    float(np.dot(chord / np.linalg.norm(chord), shown / np.linalg.norm(shown))),
                    0.9,
                )


# --------------------------------------------------------------------------- #
# Seeds, strokes and the keep-out geometry.
# --------------------------------------------------------------------------- #
class LayerTests(FlowCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        from manim import Circle, MathTex

        cls.panel = MathTex(r"x_1(t) = 1.234").move_to([-2.6, 2.4, 0.0])
        cls.disc = Circle(radius=0.8).move_to([1.2, -1.0, 0.0])
        cls.trail = np.array([[0.0, 0.0, 0.0], [2.0, 1.0, 0.0], [3.0, -1.0, 0.0]])
        cls.may_draw = staticmethod(flow.drawable(
            CLIP,
            boxes=[flow.box(cls.panel, 0.1)],
            discs=[(1.2, -1.0, 0.8)],
            polylines=[(cls.trail, 0.5)],
        ))
        cls.group = flow.field_group(cls.field, CLIP, SEED_CELL, cls.may_draw,
                                     period=PERIOD, mirror=False)

    def test_seeds_are_deterministic_sparse_and_inside_the_clip_box(self) -> None:
        first = self.group.field_seeds
        second = flow.field_group(self.field, CLIP, SEED_CELL, self.may_draw, period=PERIOD,
                                  mirror=False).field_seeds
        self.assertGreater(len(first), 4, "the layer drew no seeds")
        self.assertEqual(len(first), len(second))
        np.testing.assert_array_equal(first, second)
        for index, one in enumerate(first):
            self.assertLess(abs(float(one[0])), CLIP[0])
            self.assertLess(abs(float(one[1])), CLIP[1])
            for other in first[index + 1:]:
                self.assertGreater(float(np.linalg.norm(one - other)), flow.FIELD_CLOSE_TOL)

    def test_the_layer_draws_lines_not_arrows_or_particles(self) -> None:
        members = self.group.family_members_with_points()
        self.assertGreater(len(members), 0, "the layer drew nothing")
        for member in members:
            self.assertIsInstance(member, flow.FlowPiece)
            self.assertAlmostEqual(float(member.get_fill_opacity()), 0.0, places=9)
        self.assertEqual(
            len(members), sum(len(line.points) - 1 for line in self.group.field_lines_data))

    def test_only_strokes_change_when_the_clock_runs(self) -> None:
        members = self.group.family_members_with_points()
        self.assertGreater(len(members), 0)
        geometry = [np.array(member.points) for member in members]
        widths = [float(member.get_stroke_width()) for member in members]
        moved = False
        for t_value in FPS_TIMES[::7]:
            flow.advance_field(self.group, float(t_value))
            for member, old in zip(members, geometry):
                np.testing.assert_array_equal(np.array(member.points), old)
            if any(abs(float(member.get_stroke_width()) - old) > 1.0e-12
                   for member, old in zip(members, widths)):
                moved = True
        self.assertTrue(moved, "the band never moved")

    def test_the_layer_sits_below_the_foreground(self) -> None:
        self.assertGreater(len(self.group.family_members_with_points()), 0)
        self.assertLess(float(self.group.z_index), 0.0)

    def test_the_keep_out_regions_refuse_every_point_that_enters_them(self) -> None:
        may_draw = flow.drawable(
            CLIP,
            boxes=[flow.box(self.panel, 0.1)],
            discs=[(1.2, -1.0, 0.8)],
            polylines=[(self.trail, 0.5)],
        )
        self.assertFalse(bool(may_draw(np.array([-2.6, 2.4, 0.0]))))        # the panel
        self.assertFalse(bool(may_draw(np.array([1.2, -1.0, 0.0]))))        # the disc
        self.assertFalse(bool(may_draw(np.array([1.0, 0.0, 0.0]))))        # on the trail
        self.assertFalse(bool(may_draw(np.array([CLIP[0] + 0.5, 0.0, 0.0]))))  # off the plot
        self.assertTrue(bool(may_draw(np.array([2.5, 2.6, 0.0]))))         # clear ground

    def test_polyline_distance_measures_the_segment_not_the_vertices(self) -> None:
        points = np.array([[0.5, 0.25, 0.0], [0.5, -0.25, 0.0], [2.5, 0.5, 0.0]])
        gaps = flow.polyline_distance(points, self.trail)
        self.assertAlmostEqual(float(gaps[0]), 0.0, places=12)
        self.assertAlmostEqual(float(gaps[1]), math.sqrt(0.2), places=12)
        self.assertAlmostEqual(float(gaps[2]), math.sqrt(0.05), places=12)

    def test_no_drawn_point_ever_enters_a_keep_out_region(self) -> None:
        lines = list(self.group.field_lines_data)
        self.assertGreater(len(lines), 0, "the layer drew no streamlines")
        centre = np.array([1.2, -1.0])
        for line in lines:
            in_disc = np.linalg.norm(line.points[:, :2] - centre, axis=1)
            self.assertGreaterEqual(
                float(in_disc.min()), 0.8,
                "a streamline entered the equilibrium disc",
            )
            gaps = flow.polyline_distance(line.points, self.trail)
            self.assertGreaterEqual(
                float(gaps.min()), 0.5,
                "a streamline ran across the drawn trajectory",
            )
            panel = flow.box(self.panel, 0.1)
            inside_panel = (
                (np.abs(line.points[:, 0] - panel[0]) <= panel[2])
                & (np.abs(line.points[:, 1] - panel[1]) <= panel[3])
            )
            self.assertEqual(int(inside_panel.sum()), 0, "field ink reached the live panel")


class ScreenMapTests(unittest.TestCase):
    def test_frame_rhs_carries_the_model_through_an_isotropic_map(self) -> None:
        from manim import Axes

        axes = Axes(x_range=[-2.0, 2.0, 1.0], y_range=[-2.0, 2.0, 1.0],
                    x_length=8.0, y_length=8.0,
                    axis_config={"include_ticks": False, "include_numbers": False},
                    tips=False).move_to(np.zeros(3))
        f = flow.frame_rhs(axes, single.vector_field)
        for point in ((1.0, 0.5, 0.0), (-0.4, 1.2, 0.0), (2.0, -1.0, 0.0)):
            point = np.array(point, dtype=float)
            expected = np.append(2.0 * single.vector_field(np.asarray(axes.p2c(point))), 0.0)
            np.testing.assert_allclose(f(point), expected, rtol=0.0, atol=1.0e-12)

    def test_a_stretched_screen_map_is_refused(self) -> None:
        from manim import Axes

        axes = Axes(x_range=[-2.0, 2.0, 1.0], y_range=[-2.0, 2.0, 1.0],
                    x_length=8.0, y_length=4.0,
                    axis_config={"include_ticks": False, "include_numbers": False},
                    tips=False).move_to(np.zeros(3))
        with self.assertRaises(ValueError):
            flow.frame_rhs(axes, single.vector_field)


# --------------------------------------------------------------------------- #
# What each delivered scene actually builds.
# --------------------------------------------------------------------------- #
class SceneFieldCase(unittest.TestCase):
    """The layer as the scene itself builds it, from that scene's own model."""

    module = None

    @classmethod
    def setUpClass(cls) -> None:
        if cls.module is None:
            raise unittest.SkipTest("abstract contract; see the two subclasses")
        cls.axes = cls.module.build_axes()
        cls.group = cls.module.flow_field_group(cls.axes)
        cls.lines = list(cls.group.field_lines_data)
        cls.field = staticmethod(flow.frame_rhs(cls.axes, cls.module.field_rhs()))
        # the geometry the scene keeps the layer off, rebuilt here without the
        # label boxes so a test can address the rest of the paper point by point
        cls.clear = staticmethod(flow.drawable(
            np.array(cls.module.CLIP_HALF, dtype=float),
            discs=[(0.0, 0.0, cls.module.FIELD_ORIGIN_CLEARANCE)],
            polylines=[(traj, cls.module.FIELD_ORBIT_CLEARANCE)
                       for traj in cls.module.drawn_trajectories(cls.axes)],
        ))

    def guard(self, minimum: int = 4) -> None:
        self.assertGreaterEqual(
            len(self.lines), minimum,
            f"{self.module.__name__} draws no background streamlines",
        )

    def paper_grid(self, n_x: int = 121, n_y: int = 101) -> np.ndarray:
        """A grid over the plotting paper, in the frame the layer is drawn in."""
        half = np.array(self.module.CLIP_HALF, dtype=float)
        return np.array(
            [[x, y, 0.0]
             for y in np.linspace(-half[1], half[1], n_y)
             for x in np.linspace(-half[0], half[0], n_x)]
        )

    def free_paper(self, n_x: int = 121, n_y: int = 101) -> np.ndarray:
        """The part of that grid the scene's own keep-out geometry leaves free.

        Strictly inside the clip box as well: the draw predicate refuses the
        boundary itself, so those samples are not paper the layer can reach.
        """
        grid = self.paper_grid(n_x, n_y)
        half = np.array(self.module.CLIP_HALF, dtype=float)
        inside = ((np.abs(grid[:, 0]) < half[0]) & (np.abs(grid[:, 1]) < half[1])
                  & np.array([bool(self.clear(point)) for point in grid]))
        return grid[inside]

    def probe_point(self):
        """A point every rule of the scene accepts, speed inside the crest budget.

        Probing the width budget at such a point is what makes the result
        unambiguous: nothing but the budget can be responsible for what happens.
        """
        low = self.module.field_min_frame_speed()
        high = self.module.field_max_frame_speed()
        accepted = self.module.scene_may_draw(self.axes)
        for point in self.free_paper(241, 201):
            speed = float(np.linalg.norm(self.field(point)))
            if 1.5 * low <= speed <= 0.5 * high and bool(accepted(point)):
                return point
        self.fail("no point on this scene's paper clears every rule inside the budget")

    def blank_radius(self) -> float:
        """The equilibrium neighbourhood the scene deliberately leaves without ink."""
        return float(self.module.field_blank_radius())

    def band_budget(self) -> tuple[float, float]:
        return float(self.module.FIELD_MIN_BAND_WIDTH), float(self.module.FIELD_MAX_BAND_WIDTH)

    def test_the_scene_layer_is_lines_not_arrows_and_is_deterministic(self) -> None:
        self.guard()
        members = self.group.family_members_with_points()
        self.assertGreater(len(members), 0)
        for member in members:
            self.assertIsInstance(member, flow.FlowPiece)
        again = self.module.flow_field_group(self.module.build_axes())
        np.testing.assert_array_equal(self.group.field_seeds, again.field_seeds)
        self.assertLess(float(self.group.z_index), 0.0)

    def test_the_scene_bounds_the_crest_width_between_two_frame_speeds(self) -> None:
        """The scene states its budget in frame units and enforces it in speeds."""
        self.assertAlmostEqual(
            self.module.field_min_frame_speed(),
            flow.min_band_speed(self.module.FIELD_PERIOD, self.module.FIELD_MIN_BAND_WIDTH),
            places=12,
        )
        self.assertAlmostEqual(
            self.module.field_max_frame_speed(),
            flow.max_band_speed(self.module.FIELD_PERIOD, self.module.FIELD_MAX_BAND_WIDTH),
            places=12,
        )
        self.assertLess(self.module.FIELD_MIN_BAND_WIDTH, self.module.FIELD_MAX_BAND_WIDTH)

    def test_a_band_is_never_thinner_than_the_drawing_budget(self) -> None:
        """The spatial crest width, per drawn piece: 0.5*period*|f| frame units.

        Every piece that carries a crest has to sit inside the width budget, on
        the period that line is actually drawn with -- a closed line carries a
        whole number of crests, so its period is its own travel span divided
        into whole crests -- and every drawn speed has to be finite and strictly
        positive for any of it to mean anything.  A piece whose crest the budget
        switches off carries no crest at all, which is checked separately.
        """
        self.guard()
        min_width, max_width = self.band_budget()
        banded = 0
        thinnest = np.inf
        for line in self.lines:
            speeds = np.array([np.linalg.norm(self.field(point)) for point in line.points])
            self.assertTrue(bool(np.all(np.isfinite(speeds))), "a drawn point has no speed")
            self.assertGreater(float(speeds.min()), 0.0, "a drawn point sits on a stagnation")
            gate = flow.band_gate(line, min_width, max_width)
            if not bool(gate.any()):
                continue
            banded += 1
            width = 0.5 * line.period * np.maximum(speeds[:-1], speeds[1:])
            thinnest = min(thinnest, float(width[gate].min()))
            self.assertGreaterEqual(
                float(width[gate].min()), min_width - 1.0e-12,
                f"a drawn crest is {float(width[gate].min()):.5f} frame units wide",
            )
            self.assertLessEqual(float(width[gate].max()), max_width + 1.0e-12)
        self.assertGreater(banded, 0, "no drawn piece carries a crest at all")
        self.assertLess(thinnest, np.inf)

    def test_ungated_cosine_profile_has_a_measurable_half_max_width(self) -> None:
        """Measure raw ``band_crest`` shape, independently of the renderer gate.

        This profile is intentionally ungated; it checks that the cosine crest
        has a measurable positive half-maximum width, not that a FlowPiece
        renders such a band.  The real below-floor ``field_group`` integration
        is covered by ``RenderedBandFloorTests``.
        """
        self.guard()
        measured = [width for line in self.lines
                    for fraction in np.arange(0.08, 0.93, 0.04)
                    for width in (crest_width(line, self.field, float(fraction)),)
                    if width is not None]
        self.assertGreaterEqual(len(measured), 8, "no raw cosine crest could be measured")
        self.assertTrue(bool(np.all(np.isfinite(measured))))
        self.assertGreater(min(measured), 0.0)

    def test_the_high_speed_cutoff_is_a_separate_legibility_rule(self) -> None:
        """The cap is the mirror of the floor, and it bounds the crest, not the line.

        It is a different rule -- fast field cannot alias, it can only wash a
        crest out -- so it is checked as the cap on the crest width of the
        pieces that carry one, and as a rule the layer does run past: where the
        field outruns the cap the streamline is still drawn, carrying base ink.
        """
        self.guard()
        min_width, max_width = self.band_budget()
        high = self.module.field_max_frame_speed()
        beyond_cap = 0
        for line in self.lines:
            speeds = np.array([np.linalg.norm(self.field(point)) for point in line.points])
            gate = flow.band_gate(line, min_width, max_width)
            width = 0.5 * line.period * np.maximum(speeds[:-1], speeds[1:])
            if bool(gate.any()):
                self.assertLessEqual(float(width[gate].max()), max_width + 1.0e-12)
                self.assertLessEqual(float(np.max(speeds[:-1][gate])), high + 1.0e-12)
                self.assertLessEqual(float(np.max(speeds[1:][gate])), high + 1.0e-12)
            beyond_cap += int(np.sum(np.maximum(speeds[:-1], speeds[1:]) > high))
        self.assertGreater(self.module.field_max_frame_speed(),
                           self.module.field_min_frame_speed())
        self.assertGreater(
            beyond_cap, 0,
            "no drawn piece runs past the cap: the legibility rule is untested",
        )

    def test_a_point_whose_crest_would_be_too_thin_keeps_the_line_and_loses_the_band(self) -> None:
        """The width budget gates the crest; it no longer punches holes in the field.

        The probe point is one the scene accepts for every other reason -- it is
        clear of the keep-outs and the real field there runs well inside the
        budget -- and the speed the budget is asked about is then pushed below
        its floor.  The line must still be drawn there, otherwise slow and fast
        corners grow blank patches, while the crest is switched off, because a
        sub-pixel band would alias instead of read.
        """
        self.guard()
        probe = self.probe_point()
        low = self.module.field_min_frame_speed()
        high = self.module.field_max_frame_speed()
        min_width, _max_width = self.band_budget()
        below = 0.25 * low
        inside = 0.5 * (low + high)
        self.assertLess(flow.band_fwhm(self.module.FIELD_PERIOD, below), min_width)
        self.assertGreaterEqual(flow.band_fwhm(self.module.FIELD_PERIOD, inside), min_width)
        self.assertFalse(flow.band_speed_allowed(below, low, high))
        self.assertTrue(flow.band_speed_allowed(inside, low, high))
        self.assertTrue(
            self.module.scene_may_draw(self.axes)(probe),
            "the predicate refuses a point whose speed is irrelevant to it",
        )
        # ... and the drawn layer is a subset of what the predicate accepts.
        for line in self.lines:
            for point in line.points[::17]:
                self.assertTrue(self.module.scene_may_draw(self.axes)(point))

    def test_no_drawn_piece_carries_a_crest_outside_the_width_budget(self) -> None:
        """The guard the review asked for, on the strokes the renderer writes.

        Every drawn piece is classified by the width its crest would have, and
        the stroke actually on that piece has to agree: base ink where the
        budget is broken, more than base ink where it holds.  Dropping the floor
        from the gate, or forgetting to pass the budget on, fails here.
        """
        self.guard()
        min_width, max_width = self.band_budget()
        t_value = 0.41
        flow.advance_field(self.group, t_value)
        banded = 0
        for line, pieces in flow.lines_of(self.group):
            gate = flow.band_gate(line, min_width, max_width)
            self.assertEqual(gate.shape, (len(pieces),))
            widths, opacities = flow.stroke_arrays(
                line, t_value, min_width=min_width, max_width=max_width)
            drawn_widths = np.array([float(piece.get_stroke_width()) for piece in pieces])
            closed = ~gate
            if bool(closed.any()):
                np.testing.assert_allclose(
                    widths[closed], flow.W_FIELD_BASE, atol=0.0,
                    err_msg=f"{self.module.__name__}: a gated-off piece carries a crest")
                self.assertLessEqual(
                    float(np.max(opacities[closed])), flow.OP_FIELD_BASE + 1.0e-12)
            np.testing.assert_allclose(drawn_widths, widths, atol=1.0e-9)
            banded += int(gate.sum())
        self.assertGreater(banded, 0, "no drawn piece carries a crest at all")

    def test_the_layer_covers_the_paper_outside_the_equilibrium_neighbourhood(self) -> None:
        """The field reads as a field: no bare patch anywhere on the plotting paper.

        Every point the scene's keep-out geometry leaves free has to be within
        reach of a drawn streamline.  The one exempt place is the neighbourhood
        of the equilibrium, where streamlines converge onto a point instead of
        crossing the paper; the scene states its own radius for that.
        """
        self.guard()
        free = self.free_paper()
        self.assertGreater(len(free), 1000, "the sample grid is too small to judge")
        reach = 1.5 * max(self.module.FIELD_CELL)
        gap = flow.coverage_gap(free, self.lines)
        report = flow.coverage_report(free, self.lines, reach=reach,
                                     blank_radius=self.blank_radius())
        self.assertGreater(
            report["within reach"], 0.92,
            f"{self.module.__name__}: only {report['within reach'] * 100:.1f} % of the free "
            f"paper is within {reach:.2f} frame units of a drawn line",
        )
        self.assertEqual(
            report["holes beyond the blank disc"], 0,
            f"{self.module.__name__}: {report['holes beyond the blank disc']} paper points "
            f"further than {reach:.2f} frame units from every line, the largest at "
            f"radius {float(np.max(np.hypot(free[gap > reach][:, 0], free[gap > reach][:, 1]))):.2f}"
            if bool((gap > reach).any()) else "",
        )

    def test_the_layer_is_dense_enough_to_be_read_as_a_field(self) -> None:
        """The seed grid, not a handful of strokes: the whole paper is seeded."""
        self.guard()
        self.assertLessEqual(
            max(self.module.FIELD_CELL), 1.0,
            "the seed cell leaves gaps wider than a frame unit between lines",
        )
        self.assertGreaterEqual(
            len(self.lines), 60,
            f"{self.module.__name__}: {len(self.lines)} streamlines cannot cover the paper",
        )
        pieces = sum(len(line.points) - 1 for line in self.lines)
        self.assertEqual(
            pieces, len(self.group.family_members_with_points()))

    def test_the_layer_keeps_off_the_equilibrium_and_the_drawn_orbits(self) -> None:
        self.guard()
        gaps = []
        for line in self.lines:
            radii = np.linalg.norm(line.points[:, :2], axis=1)
            self.assertGreaterEqual(
                float(radii.min()), self.module.FIELD_ORIGIN_CLEARANCE - 1.0e-12)
            for traj in self.module.drawn_trajectories(self.axes):
                gaps.append(flow.polyline_distance(line.points, traj))
        self.assertGreaterEqual(
            float(np.min(np.concatenate(gaps))), self.module.FIELD_ORBIT_CLEARANCE - 1.0e-12)

    def test_the_streams_run_downstream_along_the_scene_model(self) -> None:
        self.guard()
        worst = 1.0
        for line in self.lines:
            for index in range(0, len(line.points) - 1, 3):
                chord = line.points[index + 1] - line.points[index]
                length = float(np.linalg.norm(chord))
                if length <= 0.0:
                    continue
                value = self.field(0.5 * (line.points[index] + line.points[index + 1]))
                worst = min(worst, float(np.dot(chord / length, value / np.linalg.norm(value))))
        self.assertGreater(worst, 0.95)


class StabilitySceneFieldTests(SceneFieldCase):
    module = single

    def test_every_streamline_is_a_level_curve_of_the_conserved_energy(self) -> None:
        """H = x2^2/2 + x1^2/2 + 3 x1^4/4 is constant along every orbit of f.

        On an open line the drawn vertices are pure RK4 states and H holds them
        to round-off.  A closed line is closed by one chord point interpolated
        onto the seed, so its worst gap is bounded by the chord sagitta the
        pieces are integrated with -- half a pixel at delivery resolution.
        """
        self.guard()
        checked = 0
        for line in self.lines:
            states = np.array([self.axes.p2c(point) for point in line.points])
            energy = 0.5 * states[:, 1] ** 2 + 0.5 * states[:, 0] ** 2 + 0.75 * states[:, 0] ** 4
            spread = float(energy.max() - energy.min()) / float(energy.mean())
            if line.closed:
                radius = float(np.min(np.linalg.norm(states, axis=1)))
                self.assertLessEqual(
                    spread, 6.0 * flow.FIELD_SAGITTA / radius,
                    "a closed line was not snapped back onto its own energy level",
                )
            else:
                self.assertLess(spread, 1.0e-6, "an RK4 strand drifted off its energy level")
            checked += 1
        self.assertGreater(checked, 0)

    def test_the_scene_field_circulates_clockwise(self) -> None:
        self.guard()
        for line in self.lines:
            for point in line.points[::7]:
                x_1, x_2 = (float(c) for c in self.axes.p2c(point))
                value = single.vector_field(np.array([x_1, x_2]))
                self.assertLess(x_1 * value[1] - x_2 * value[0], 0.0)

    def test_the_conservative_scene_keeps_its_closed_orbits(self) -> None:
        self.guard()
        self.assertGreater(
            sum(1 for line in self.lines if line.closed), 0,
            "a conservative system must draw closed ovals, not cut arcs",
        )

    def test_the_foreground_is_bolder_than_the_background_field(self) -> None:
        """A dense field must not eat the picture drawn on top of it.

        The hierarchy is stated in delivery pixels at 1440x1080: the trajectory,
        the two neighbourhoods and the axes are at least twice the field's own
        stroke, and the markers are large enough to read as points.
        """
        from manim import config

        px = config.pixel_width / config.frame_width
        self.assertGreaterEqual(single.W_ORBIT, 2.0 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(single.W_BALL, 2.0 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(single.W_AXIS, 1.5 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(2.0 * single.R_DOT * px, 18.0)
        self.assertGreaterEqual(2.0 * single.R_ORIGIN * px, 9.0)
        self.assertGreaterEqual(single.LABEL_SCALE, 0.70)
        self.assertGreaterEqual(single.OP_EPS_FILL, 0.70)
        self.assertGreaterEqual(single.OP_DELTA_FILL, 0.28)
        self.assertGreaterEqual(single.PANEL_SCALE, 0.90)

    def test_the_render_log_separates_the_guard_window_from_the_measured_one(self) -> None:
        """``field_report`` must not print the configured bounds as drawn ones."""
        self.guard()
        import contextlib
        import io
        import re

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            single.field_report(self.group, 0.0)
        text = buffer.getvalue()
        guards = re.findall(r"frame speed guard\s+([0-9.]+) \.\. ([0-9.]+)", text)
        drawn = re.findall(r"frame speed drawn\s+([0-9.]+) \.\. ([0-9.]+)", text)
        self.assertEqual(len(guards), 1, f"no single guard line in:\n{text}")
        self.assertEqual(len(drawn), 1, f"no single drawn line in:\n{text}")
        low = single.field_min_frame_speed()
        high = single.field_max_frame_speed()
        self.assertAlmostEqual(float(guards[0][0]), low, places=4)
        self.assertAlmostEqual(float(guards[0][1]), high, places=2)
        speeds = np.array([float(np.linalg.norm(self.field(point)))
                           for line in self.lines for point in line.points])
        self.assertAlmostEqual(float(drawn[0][0]), float(speeds.min()), places=4)
        self.assertAlmostEqual(float(drawn[0][1]), float(speeds.max()), places=2)
        self.assertIn("paper within reach", text)


class AsymptoticSceneFieldTests(SceneFieldCase):
    module = pair

    def test_the_scene_field_is_the_transformed_screen_system(self) -> None:
        """x' = J(u,v)(u',v') -- not the auxiliary field, not a radial stand-in."""
        self.guard()
        for line in self.lines:
            for point in line.points[::7]:
                x = np.asarray(self.axes.p2c(point), dtype=float)
                drawn = self.field(point)
                shown = np.asarray(pair.screen_rhs(0.0, x), dtype=float)
                np.testing.assert_allclose(drawn[:2], shown * pair.UNIT, rtol=0.0, atol=1.0e-12)
                self.assertLess(
                    float(np.max(np.abs(pair.displayed_rhs(0.0, x) - shown))), 1.0e-12)

    def test_the_scene_field_circulates_counter_clockwise(self) -> None:
        self.guard()
        for line in self.lines:
            for point in line.points[::7]:
                x = np.asarray(self.axes.p2c(point), dtype=float)
                value = pair.screen_rhs(0.0, x)
                self.assertGreater(x[0] * value[1] - x[1] * value[0], 0.0)

    def test_no_spiral_of_this_system_is_drawn_as_a_closed_orbit(self) -> None:
        self.guard()
        self.assertEqual([line.closed for line in self.lines].count(True), 0)

    def test_the_readable_direction_threshold_is_enforced_on_every_drawn_point(self) -> None:
        """FIELD_DIRECTION_MIN_SPEED is in screen-state units, so the frame field
        it is compared against is UNIT times it; the predicate and validate()'s
        counter-clockwise check therefore read the same threshold in the same
        units, and no ink is drawn below it.
        """
        self.guard()
        threshold = pair.FIELD_DIRECTION_MIN_SPEED * pair.UNIT
        for line in self.lines:
            speeds = np.array([np.linalg.norm(self.field(point)) for point in line.points])
            self.assertGreaterEqual(
                float(speeds.min()), threshold - 1.0e-12,
                f"a drawn point runs at state speed {float(speeds.min()) / pair.UNIT:.4f}",
            )

    def state_speed_probes(self, target: float, tolerance: float = 2.0e-3) -> list:
        """Free-of-keep-out frame points whose *state* speed sits on ``target``."""
        raw = pair.field_rhs()
        found = []
        for radius in np.arange(0.20, 1.20, 0.0025):
            for theta in np.linspace(0.0, 2.0 * math.pi, 241)[:-1]:
                state = np.array([radius * math.cos(theta), radius * math.sin(theta)])
                if abs(float(np.linalg.norm(raw(state))) - target) > tolerance:
                    continue
                point = np.asarray(self.axes.c2p(float(state[0]), float(state[1])))
                if bool(self.clear(point)):
                    found.append(point)
                    if len(found) >= 6:
                        return found
        return found

    def test_the_predicate_reads_the_direction_threshold_in_state_units(self) -> None:
        """The P1 finding: the threshold is 0.45 state units, not 0.45*UNIT.

        ``scene_may_draw`` is handed points in frame coordinates and the field it
        draws there is UNIT times the screen-state field, so a predicate that
        compares a *state* speed with the frame-unit threshold refuses every
        point between 0.45 and 0.45*UNIT state units -- the frame-speed window
        the report prints.  Two probes straddling 0.45 pin the unit: the one
        below is refused, the one above is drawn.
        """
        self.guard()
        may_draw = pair.scene_may_draw(self.axes)
        below = self.state_speed_probes(0.42)
        above = self.state_speed_probes(0.48)
        self.assertGreaterEqual(len(below), 3, f"no probe below the threshold: {below}")
        self.assertGreaterEqual(len(above), 3, f"no probe above the threshold: {above}")
        for point in below:
            self.assertFalse(may_draw(point),
                             f"the predicate accepted a point below {pair.FIELD_DIRECTION_MIN_SPEED}")
        for point in above:
            self.assertTrue(may_draw(point),
                            f"the predicate refused a point above {pair.FIELD_DIRECTION_MIN_SPEED}")

    def test_the_predicate_agrees_with_the_check_validate_applies_to_drawn_points(self) -> None:
        """One threshold, one unit, no conversion left over between the two readers.

        ``check_flow_field`` refuses a rendered layer that carries a point below
        FIELD_DIRECTION_MIN_SPEED *in state units*; the predicate has to accept
        exactly the same points, or the scene either refuses ink the render then
        demands or draws ink the render then rejects.
        """
        self.guard()
        may_draw = pair.scene_may_draw(self.axes)
        raw = pair.field_rhs()
        free = self.free_paper(181, 151)
        self.assertGreater(len(free), 1000, "the sample grid is too small to judge")
        mismatched = []
        for point in free:
            state = np.asarray(self.axes.p2c(point), dtype=float)
            allowed = float(np.linalg.norm(raw(state))) >= pair.FIELD_DIRECTION_MIN_SPEED
            if bool(may_draw(point)) != allowed:
                mismatched.append((point, float(np.linalg.norm(raw(state)))))
        self.assertEqual(
            len(mismatched), 0,
            f"{len(mismatched)} points where the predicate and the rendered check disagree, "
            f"first at state speed {mismatched[0][1]:.4f}" if mismatched else "",
        )

    def test_the_rendered_report_separates_the_guard_window_from_the_measured_one(self) -> None:
        """``check_flow_field`` must not print the configured bounds as measured ones.

        The guard is a configured pair of numbers; what the layer actually draws
        is measured off the drawn points, and it is reported separately.
        """
        self.guard()
        axes = pair.build_axes()
        group = pair.flow_field_group(axes)
        report = pair.check_flow_field(axes, group)
        low = pair.field_min_frame_speed()
        high = pair.field_max_frame_speed()
        self.assertEqual(
            report["frame speed guard [frame/aux]"], (round(low, 4), round(high, 2)))
        speeds = np.concatenate([
            np.array([np.linalg.norm(self.field(point))
                      for point in line.points]) for line in group.field_lines_data])
        self.assertEqual(
            report["frame speed drawn [frame/aux]"],
            (round(float(speeds.min()), 4), round(float(speeds.max()), 3)),
        )
        self.assertLess(report["frame speed drawn [frame/aux]"][0], high)
        self.assertIn("paper within reach", " ".join(report.keys()))

    def test_the_foreground_is_bolder_than_the_background_field(self) -> None:
        """A field that covers the paper must stay behind what the viewer reads.

        Every foreground element that carries meaning -- the axes, the two
        neighbourhoods, both trajectories, the live point, the initial-value
        markers, the labels and the live readout -- is stated here in delivery
        pixels and in widths relative to the field stroke it sits on.
        """
        from manim import config

        px = config.pixel_width / config.frame_width
        self.assertGreaterEqual(pair.TRACE_STROKE, 2.0 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(pair.EPS_STROKE, 2.0 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(pair.DELTA_STROKE, 2.0 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(pair.AXIS_STROKE, 1.5 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(pair.MARKER_STROKE, 2.0 * flow.W_FIELD_BASE)
        self.assertGreaterEqual(2.0 * pair.STATE_DOT_RADIUS * px, 18.0)
        self.assertGreaterEqual(2.0 * pair.INIT_MARKER_RADIUS * px, 14.0)
        self.assertGreaterEqual(2.0 * pair.ORIGIN_DOT_RADIUS * px, 9.0)
        self.assertGreaterEqual(pair.LABEL_SCALE, 0.70)
        self.assertGreaterEqual(pair.READOUT_SCALE, 0.72)
        self.assertGreaterEqual(pair.OP_EPS_FILL, 0.70)
        self.assertGreaterEqual(pair.OP_DELTA_FILL, 0.28)
        self.assertGreaterEqual(pair.HISTORY_OPACITY, 0.50)

    def test_the_two_initial_conditions_still_sit_inside_and_outside_delta(self) -> None:
        """The field work must not have moved the neighbourhoods it is drawn over."""
        a0 = float(np.linalg.norm(pair.TRAJ_A.xy[0]))
        b0 = float(np.linalg.norm(pair.TRAJ_B.xy[0]))
        self.assertLess(a0, pair.DELTA)
        self.assertGreater(b0, pair.DELTA)
        self.assertAlmostEqual(pair.TOTAL_RUNTIME, 47.0, places=9)
 
class SingleOrbitTimelineTests(unittest.TestCase):
    def test_real_orbit_path_has_two_returns_at_the_original_per_lap_pace(self) -> None:
        """The drawn path completes both laps; neither is compressed in video time."""
        states = np.asarray(single.ORBIT_STATES, dtype=float)
        times = np.asarray(single.ORBIT_TIMES, dtype=float)
        initial = np.array([0.6, 0.02])

        self.assertGreaterEqual(len(states), 3)
        np.testing.assert_allclose(states[0], initial, atol=1.0e-12)
        self.assertLess(float(np.linalg.norm(states[0])), single.DELTA)
        angle = np.unwrap(np.arctan2(states[:, 1], states[:, 0]))
        turns = abs(float(angle[-1] - angle[0])) / (2.0 * math.pi)
        self.assertAlmostEqual(turns, 2.0, places=2)

        returns = np.flatnonzero(np.linalg.norm(states - initial, axis=1) < 1.0e-3)
        self.assertEqual(len(returns), 3, "path must return at one lap and at its end")
        midpoint_index = int(returns[1])
        self.assertAlmostEqual(float(times[midpoint_index]), 0.5 * float(times[-1]), places=10)
        self.assertEqual(int(returns[0]), 0)
        self.assertEqual(int(returns[-1]), len(states) - 1)

        self.assertAlmostEqual(single.T_ORBIT_START, 9.0, places=12)
        self.assertAlmostEqual(single.T_ORBIT_MOVE / 2.0, 7.0, places=12)
        self.assertAlmostEqual(single.T_LABEL, 0.5, places=12)
        self.assertAlmostEqual(single.T_END_HOLD, 3.5, places=12)
        self.assertAlmostEqual(single.TOTAL_RUNTIME, 27.0, places=12)
        self.assertEqual(round(single.TOTAL_RUNTIME * 30), 810)

        for video_second, expected_index in (
            (9.0, int(returns[0])),
            (16.0, midpoint_index),
            (23.0, int(returns[-1])),
        ):
            model_time = flow.model_time_at_video_second(video_second, single.FIELD_RATE)
            fraction = flow.video_fraction_from_model_time(
                model_time, rate=single.FIELD_RATE,
                video_start=single.T_ORBIT_START, video_duration=single.T_ORBIT_MOVE,
            )
            path_index = int(round(fraction * (len(states) - 1)))
            self.assertEqual(path_index, expected_index)

    def test_single_field_clock_tracks_one_and_two_ode_periods_with_the_orbit(self) -> None:
        """Each 7-second lap must consume exactly one integrated ODE period."""
        start = flow.model_time_at_video_second(9.0, single.FIELD_RATE)
        one_lap = flow.model_time_at_video_second(16.0, single.FIELD_RATE)
        two_laps = flow.model_time_at_video_second(23.0, single.FIELD_RATE)

        self.assertAlmostEqual(one_lap - start, single.ORBIT_PERIOD, places=10)
        self.assertAlmostEqual(two_laps - start, 2.0 * single.ORBIT_PERIOD, places=10)

    def test_drawn_polyline_time_stays_within_one_orbit_sample_of_field_clock(self) -> None:
        """Uniform VMobject progress approximates, but is not exact RK4 time."""
        video_samples = np.array([10.371, 12.643, 17.251, 20.813])
        start_model_time = flow.model_time_at_video_second(
            single.T_ORBIT_START, single.FIELD_RATE
        )
        actual_clock_times = np.array([
            flow.model_time_at_video_second(second, single.FIELD_RATE)
            - start_model_time
            for second in video_samples
        ])
        fractions = np.array([
            flow.video_fraction_from_model_time(
                flow.model_time_at_video_second(second, single.FIELD_RATE),
                rate=single.FIELD_RATE,
                video_start=single.T_ORBIT_START,
                video_duration=single.T_ORBIT_MOVE,
            )
            for second in video_samples
        ])
        path_positions = fractions * (len(single.ORBIT_STATES) - 1)
        path_times = np.interp(
            path_positions,
            np.arange(len(single.ORBIT_TIMES), dtype=float),
            single.ORBIT_TIMES,
        )
        path_elapsed = path_times - single.ORBIT_TIMES[0]
        max_sample_interval = float(np.max(np.diff(single.ORBIT_TIMES)))
        max_error = float(np.max(np.abs(path_elapsed - actual_clock_times)))

        self.assertLessEqual(
            max_error,
            max_sample_interval + 1.0e-12,
            "uniform rendered polyline progress must stay within one RK4 sample",
        )
        self.assertGreater(max_error, 0.0, "document the nonuniform final event step")


class SharedModelClockTests(unittest.TestCase):
    def test_video_timeline_maps_to_shared_model_clock_and_clamped_trajectory_fraction(self) -> None:
        """One model-time value maps a video segment to a stable 0..1 trace fraction."""
        model_start = flow.model_time_at_video_second(6.0, rate=0.08)
        model_mid = flow.model_time_at_video_second(14.5, rate=0.08)
        model_end = flow.model_time_at_video_second(23.0, rate=0.08)
        self.assertAlmostEqual(model_start, 0.48)
        self.assertAlmostEqual(
            flow.video_fraction_from_model_time(model_start, rate=0.08,
                                                video_start=6.0, video_duration=17.0),
            0.0,
        )
        self.assertAlmostEqual(
            flow.video_fraction_from_model_time(model_mid, rate=0.08,
                                                video_start=6.0, video_duration=17.0),
            0.5,
        )
        self.assertAlmostEqual(
            flow.video_fraction_from_model_time(model_end, rate=0.08,
                                                video_start=6.0, video_duration=17.0),
            1.0,
        )
        self.assertEqual(
            flow.video_fraction_from_model_time(0.4, rate=0.08,
                                                video_start=6.0, video_duration=17.0),
            0.0,
        )
        self.assertEqual(
            flow.video_fraction_from_model_time(5.0, rate=0.08,
                                                video_start=6.0, video_duration=17.0),
            1.0,
        )

 

class RequestedRegressionTests(unittest.TestCase):
    def test_pair_direction_threshold_compares_like_units(self) -> None:
        axes = pair.build_axes()
        accepted = pair.scene_may_draw(axes)
        f = flow.frame_rhs(axes, pair.field_rhs())
        target = np.array([0.8, 0.3])
        state_speed = float(np.linalg.norm(pair.field_rhs()(target)))
        self.assertGreater(state_speed, pair.FIELD_DIRECTION_MIN_SPEED)
        self.assertLess(state_speed, pair.FIELD_DIRECTION_MIN_SPEED * pair.UNIT)
        frame_point = axes.c2p(*target)
        self.assertTrue(bool(accepted(frame_point)))
        self.assertAlmostEqual(float(np.linalg.norm(f(frame_point))),
                               state_speed * pair.UNIT, places=9)

    def test_single_delta_ball_is_safe_for_every_initial_value(self) -> None:
        delta, epsilon = single.DELTA, single.EPSILON
        energy_bound = math.sqrt(delta**2 + 1.5 * delta**4)
        self.assertLess(energy_bound, epsilon)
        self.assertLess(float(np.linalg.norm(single.INITIAL_STATE)), delta)
        self.assertGreater(float(np.max(single.ORBIT_RADII)), delta)
        self.assertLess(float(np.max(single.ORBIT_RADII)), epsilon)

    def test_both_scene_seed_grids_cover_full_paper(self) -> None:
        for module in (single, pair):
            axes = module.build_axes()
            group = module.flow_field_group(axes)
            samples = module.paper_sample(axes)
            coverage = flow.coverage_report(
                samples, group.field_lines_data,
                reach=1.5 * max(module.FIELD_CELL),
                blank_radius=module.field_blank_radius(),
            )
            self.assertAlmostEqual(coverage["within reach"], 1.0, places=12)
            self.assertEqual(coverage["holes beyond the blank disc"], 0)

    def test_unbudgeted_field_group_does_not_crash_during_initial_stroke(self) -> None:
        group = flow.field_group(
            lambda p: np.array([0.0, 1.0, 0.0]),
            (2.0, 2.0), (0.8, 0.8),
            lambda p: abs(p[0]) < 2.0 and abs(p[1]) < 2.0,
            mirror=False,
        )
        self.assertTrue(group.field_lines_data)



if __name__ == "__main__":  # pragma: no cover
    unittest.main()
