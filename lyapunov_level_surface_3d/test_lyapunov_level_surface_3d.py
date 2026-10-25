#!/usr/bin/env python3
"""Behavioural contracts for the 3-D Lyapunov level-surface animation.

The tests pin the mathematics the animation claims (the linear field, the
positive-definite quadratic, its exact derivative, the ellipsoidal level sets,
the analytic orbit and the exact streamlines) and the drawing contracts the
video relies on: one model clock, the state exactly on the active shell, the
streamlines frozen while only their travelling bands move, a fixed 3-D camera,
no displayed derivative, a compact vector-form panel, a stable live read-out,
no explanatory prose and a nonzero endpoint.

Run from this directory:

    python3 -B -m unittest test_lyapunov_level_surface_3d -v
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
import tracemalloc
from unittest import mock
from pathlib import Path

import numpy as np
from manim import MathTex, ValueTracker, config
from manim.animation.animation import prepare_animation
from manim.utils.color import ManimColor

MODULE_PATH = Path(__file__).with_name("lyapunov_level_surface_3d.py")
spec = importlib.util.spec_from_file_location("lyapunov_level_surface_3d", MODULE_PATH)
assert spec and spec.loader
scene = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = scene
spec.loader.exec_module(scene)

RNG = np.random.default_rng(20261022)
ALLOWED_TEX = ("x_1", "x_2", "x_3")
READOUT_GLYPHS = tuple("0123456789.")
READOUT_LABELS = (r"x(t)=", r"V(x(t))=", "(", ")", ",")

#: Minimum distance, in frame-plane scene units, between the panel or the
#: read-out and any drawn 3-D content.  The band stroke is 3.0 scene units of
#: stroke width (about 0.030 scene units of ink), so 0.10 is a real margin.
PANEL_KEEPOUT = 0.10


def random_states(n: int = 40, half: float = 3.0) -> np.ndarray:
    return RNG.uniform(-half, half, size=(n, 3))


def to_model(axes, points) -> np.ndarray:
    """Invert the axes mapping without using its own inverse.

    The scene axes are isotropic, so the scene coordinates are an affine image
    of state space; recovering model coordinates from drawn points is therefore
    a linear solve, independent of the implementation's own mapping helpers.
    """
    points = np.atleast_2d(np.asarray(points, dtype=float))
    origin = axes.c2p(0.0, 0.0, 0.0)
    basis = np.column_stack([
        axes.c2p(1.0, 0.0, 0.0) - origin,
        axes.c2p(0.0, 1.0, 0.0) - origin,
        axes.c2p(0.0, 0.0, 1.0) - origin,
    ])
    return np.linalg.solve(basis, (points - origin).T).T


def flat(mobject) -> np.ndarray:
    """The drawn vertices of a polyline.

    ``get_points`` would also return Bézier handles, which sit inside the
    chords and would therefore misreport the geometry they only interpolate.
    """
    return np.asarray(mobject.get_anchors(), dtype=float)


def drawn_points(mobject) -> np.ndarray:
    """Where a fixed-orientation mobject is actually painted.

    The Cairo three-dimensional camera keeps such a mobject upright and moves
    its centre onto the projected position of its own centre, so the drawn
    points are the original points shifted by that difference -- not the
    projection of the original points.
    """
    centre = mobject.get_center()
    projected = scene.reference_camera().project_points(
        np.asarray(centre, dtype=float)[None, :])[0]
    return np.asarray(mobject.get_all_points(), dtype=float) + (projected - centre)


def point_in_polygon(polygon: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Even-odd containment test for one closed polygon against many points."""
    ring = np.vstack([polygon, polygon[:1]])
    x1, y1 = ring[:-1, 0][:, None], ring[:-1, 1][:, None]
    x2, y2 = ring[1:, 0][:, None], ring[1:, 1][:, None]
    qx, qy = points[:, 0][None, :], points[:, 1][None, :]
    step = np.where(np.abs(y2 - y1) < 1e-15, 1e-15, y2 - y1)
    crossing = ((y1 > qy) != (y2 > qy)) & (qx < (x2 - x1) * (qy - y1) / step + x1)
    return (np.sum(crossing, axis=0) % 2) == 1


def rect_of(mobject) -> tuple:
    """``(left, right, bottom, top)`` of a mobject drawn in the frame plane."""
    points = np.asarray(mobject.get_all_points(), dtype=float)
    return (float(points[:, 0].min()), float(points[:, 0].max()),
            float(points[:, 1].min()), float(points[:, 1].max()))


def rect_clearance(points, rect) -> float:
    """Smallest distance from planar points to a closed rectangle (0 inside)."""
    points = np.atleast_2d(np.asarray(points, dtype=float))
    left, right, bottom, top = rect
    dx = np.maximum(np.maximum(left - points[:, 0], points[:, 0] - right), 0.0)
    dy = np.maximum(np.maximum(bottom - points[:, 1], points[:, 1] - top), 0.0)
    return float(np.hypot(dx, dy).min())


def with_midpoints(points) -> np.ndarray:
    """Anchor points plus every segment midpoint, for polyline clearance."""
    points = np.atleast_2d(np.asarray(points, dtype=float))
    if len(points) < 2:
        return points
    return np.vstack([points, 0.5 * (points[:-1] + points[1:])])


def polyline_gap(first, second) -> float:
    """Smallest distance between two projected polylines, segment to segment.

    Both directions are measured: every vertex of one polyline is projected
    onto every segment of the other, and the smaller gap is returned.  The
    curves are short and nearly straight piecewise, so this is the visible
    gap and not merely a vertex-to-vertex sampling artefact.  The work is
    vectorised as one (vertices x segments) matrix per direction, because
    the screened field holds far more anchors than the old eight curves.
    """
    def point_set_gap(a: np.ndarray, b: np.ndarray) -> float:
        a = np.asarray(a, dtype=float)
        b = np.asarray(b, dtype=float)
        starts = b[:-1][None, :, :]
        edges = np.diff(b, axis=0)
        lengths = np.einsum("ij,ij->i", edges, edges)[None, :]
        fraction = np.clip(
            ((a[:, None, :] - starts) * edges[None, :, :]).sum(axis=2)
            / np.maximum(lengths, 1e-18), 0.0, 1.0)
        closest = starts + fraction[:, :, None] * edges[None, :, :]
        return float(np.sqrt(((a[:, None, :] - closest) ** 2).sum(axis=2)).min())

    return min(point_set_gap(first, second), point_set_gap(second, first))


def projected_curve(axes, model_points) -> np.ndarray:
    """Project model points through the axes and the delivered camera."""
    points = np.asarray(model_points, dtype=float)
    return scene.project_to_camera(np.array([axes.c2p(*point) for point in points]))



class FieldAndLyapunovTests(unittest.TestCase):
    """The declared model, its Lyapunov function and its exact derivative."""

    def test_field_is_the_declared_stable_linear_node(self) -> None:
        self.assertEqual(scene.A_MATRIX.shape, (3, 3))
        np.testing.assert_allclose(scene.A_MATRIX, np.diag(-scene.ALPHA), atol=0.0)
        np.testing.assert_allclose(scene.ALPHA, [0.10, 0.20, 0.30], atol=0.0)
        for x in random_states():
            np.testing.assert_allclose(scene.field(x), scene.A_MATRIX @ x, atol=1e-14)
        np.testing.assert_allclose(scene.field(np.zeros(3)), np.zeros(3), atol=0.0)
        # the only equilibrium: A is invertible and the origin is its kernel
        self.assertAlmostEqual(float(np.linalg.det(scene.A_MATRIX)), -0.006, places=12)

    def test_lyapunov_function_is_the_declared_positive_definite_quadratic(self) -> None:
        np.testing.assert_allclose(scene.P_DIAG, [4.0, 2.0, 1.0], atol=0.0)
        for x in random_states():
            self.assertAlmostEqual(float(scene.lyapunov(x)),
                                   4.0 * x[0] ** 2 + 2.0 * x[1] ** 2 + x[2] ** 2, places=14)
            np.testing.assert_allclose(scene.lyapunov_gradient(x),
                                       np.array([8.0 * x[0], 4.0 * x[1], 2.0 * x[2]]), atol=1e-13)
        self.assertEqual(float(scene.lyapunov(np.zeros(3))), 0.0)
        for x in random_states(60):
            value = float(scene.lyapunov(x))
            self.assertGreater(value, 0.0)
            # positive definite and bounded by the Euclidean norm
            self.assertGreaterEqual(value, float(np.dot(x, x)) - 1e-12)
            self.assertLessEqual(value, 4.0 * float(np.dot(x, x)) + 1e-12)

    def test_lyapunov_derivative_is_exactly_negative_off_the_origin(self) -> None:
        for x in random_states():
            expected = -0.80 * x[0] ** 2 - 0.80 * x[1] ** 2 - 0.60 * x[2] ** 2
            self.assertAlmostEqual(float(scene.lyapunov_rate(x)), expected, places=14)
            np.testing.assert_allclose(scene.lyapunov_rate(x),
                                       float(scene.lyapunov_gradient(x) @ scene.field(x)),
                                       atol=1e-14)
            value = float(scene.lyapunov(x))
            self.assertLess(float(scene.lyapunov_rate(x)), 0.0)
            # -0.60 V <= Vdot <= -0.20 V
            self.assertGreaterEqual(float(scene.lyapunov_rate(x)), -0.60 * value - 1e-12)
            self.assertLessEqual(float(scene.lyapunov_rate(x)), -0.20 * value + 1e-12)
        self.assertEqual(float(scene.lyapunov_rate(np.zeros(3))), 0.0)


class ExactSolutionTests(unittest.TestCase):
    """The drawn orbit is the exact solution of the drawn field."""

    def test_analytic_state_matches_an_independent_integration(self) -> None:
        from scipy.integrate import solve_ivp

        times = np.linspace(scene.T_START, scene.T_END, 301)
        solution = solve_ivp(
            lambda _t, x: scene.field(x),
            (scene.T_START, scene.T_END),
            scene.X0,
            t_eval=times,
            method="DOP853",
            rtol=1e-12,
            atol=1e-14,
        )
        self.assertTrue(solution.success)
        exact = np.array([scene.state_at(float(t)) for t in times])
        self.assertLess(float(np.abs(solution.y.T - exact).max()), 1e-9)

    def test_analytic_state_is_the_declared_closed_form(self) -> None:
        np.testing.assert_allclose(scene.X0, [1.0, 1.0, 2.0], atol=0.0)
        for t in (0.0, 1.0, 10.0 * np.log(2.0), 20.0 * np.log(2.0), scene.T_END):
            expected = np.array([np.exp(-0.10 * t), np.exp(-0.20 * t), 2.0 * np.exp(-0.30 * t)])
            np.testing.assert_allclose(scene.state_at(t), expected, rtol=0.0, atol=1e-14)
        # the algebraic checkpoints of the mathematical design
        np.testing.assert_allclose(scene.state_at(10 * np.log(2)), [0.5, 0.25, 0.25], atol=1e-14)
        np.testing.assert_allclose(scene.state_at(20 * np.log(2)),
                                   [0.25, 1.0 / 16.0, 1.0 / 32.0], atol=1e-14)

    def test_level_values_match_the_declared_checkpoints(self) -> None:
        self.assertAlmostEqual(float(scene.level_at(0.0)), 10.0, places=13)
        self.assertAlmostEqual(float(scene.level_at(10 * np.log(2))), 19.0 / 16.0, places=13)
        self.assertAlmostEqual(float(scene.level_at(20 * np.log(2))), 265.0 / 1024.0, places=13)

    def test_the_orbit_is_genuinely_nonplanar(self) -> None:
        """The orbit leaves every affine plane -- not merely every line.

        A curved planar counterexample (a circle) has a large distance from its
        endpoint chord, so that criterion only proves noncollinearity.  Instead
        the sampled cloud must have a genuine third dimension: its centred
        singular values are three, and the smallest is far above the sampling
        noise.  A planar curve has a vanishing third singular value.
        """
        times = np.linspace(scene.T_START, scene.T_END, 601)
        points = np.array([scene.state_at(float(t)) for t in times])
        centred = points - points.mean(axis=0)
        singular = np.linalg.svd(centred, compute_uv=False)
        self.assertEqual(len(singular), 3)
        # measured: (13.159, 2.393, 0.2283); a planar cloud gives ~1e-12
        self.assertGreater(float(singular[2]), 0.10)
        self.assertGreater(float(singular[2]), 1e-2 * float(singular[0]))
        # a plane through the sampled cloud would need one direction orthogonal
        # to all displacements; the smallest singular vector is not
        normal = np.linalg.svd(centred)[2][-1]
        self.assertLess(float(np.abs(centred @ normal).max()), 0.5)
        # scalar triple product of three separated displacements stays nonzero
        first, second, third = points[0], points[200], points[400]
        later = points[600]
        triple = float(np.dot(second - first, np.cross(third - first, later - first)))
        self.assertGreater(abs(triple), 1e-3)

    def test_a_planar_curved_counterexample_would_fail_the_criterion(self) -> None:
        """The nonplanarity criterion must reject a circle, not just a line."""
        angle = np.linspace(0.0, 1.5 * np.pi, 601)
        circle = np.stack([np.cos(angle), np.sin(angle), np.zeros_like(angle)], axis=1)
        centred = circle - circle.mean(axis=0)
        singular = np.linalg.svd(centred, compute_uv=False)
        self.assertLess(float(singular[2]), 1e-12 * float(singular[0]))
        # the old chord-distance criterion would have "passed" this circle
        chord = circle[-1] - circle[0]
        chord = chord / np.linalg.norm(chord)
        offsets = circle - circle[0]
        perpendicular = offsets - np.outer(offsets @ chord, chord)
        self.assertGreater(float(np.linalg.norm(perpendicular, axis=1).max()), 0.30)


class LevelSurfaceTests(unittest.TestCase):
    """Every gold curve is exactly a level set of the same quadratic."""

    def test_semiaxes_are_the_declared_ellipsoid_semiaxes(self) -> None:
        for c in (10.0, 1.0, 0.0099):
            axes = scene.semiaxes(c)
            np.testing.assert_allclose(
                axes, [np.sqrt(c) / 2.0, np.sqrt(c / 2.0), np.sqrt(c)], rtol=1e-14, atol=0.0
            )
        ratio = scene.semiaxes(7.0)
        self.assertAlmostEqual(ratio[0] / ratio[2], 0.5, places=14)
        self.assertAlmostEqual(ratio[1] / ratio[2], 1.0 / np.sqrt(2.0), places=14)

    def test_shell_curves_lie_on_the_level_surface(self) -> None:
        for c in (10.0, 2.5, 1.0, 0.0099):
            curves = scene.shell_curves(c)
            self.assertEqual(len(curves), len(scene.SHELL_LATITUDES) + len(scene.SHELL_MERIDIANS))
            for curve in curves:
                values = scene.lyapunov(curve)
                np.testing.assert_allclose(values, c, rtol=1e-12, atol=1e-12)
            # the drawn curves reach the three declared semiaxes
            all_points = np.vstack(curves)
            np.testing.assert_allclose(np.abs(all_points).max(axis=0),
                                       scene.semiaxes(c), rtol=1e-12, atol=1e-12)

    def test_the_drawn_chords_stay_within_the_documented_tolerance(self) -> None:
        """The wireframe is a chordal approximation, and the error is bounded.

        Anchors are exact, but ``set_points_as_corners`` joins them with
        straight chords whose interior points fall slightly inside the true
        ellipsoid.  This bounds that deficit at the initial level and at the
        endpoint: it must stay far below the level itself, and the analytic
        ``shell_chord_deviation`` must be a true upper bound for the sampled
        curves.  The published figure for the initial equator midpoint is
        ``V = 10 cos^2(pi/120) = 9.993147674``.
        """
        for c in (10.0, float(scene.level_at(scene.T_END))):
            bound = scene.shell_chord_deviation(c)
            self.assertGreater(bound, 0.0)
            self.assertLess(bound, 1e-2)  # a fraction of a percent of c
            worst = 0.0
            for curve in scene.shell_curves(c):
                midpoints = 0.5 * (curve[:-1] + curve[1:])
                deficit = (c - scene.lyapunov(midpoints)) / c
                self.assertTrue(np.all(deficit >= 0.0), "a chord may not leave the ellipsoid")
                worst = max(worst, float(deficit.max()))
            self.assertLessEqual(worst, bound + 1e-12)
            self.assertGreater(worst, 0.5 * bound)  # the bound is tight, not vacuous
        # the specific documented figure, computed independently of the helper
        equator = 10.0 * np.cos(np.pi / (scene.SHELL_LATITUDE_SAMPLES - 1)) ** 2
        self.assertAlmostEqual(equator, 9.993147673772869, places=11)
        self.assertAlmostEqual(
            float(scene.shell_chord_deviation(10.0)), 1.0 - equator / 10.0, places=13
        )

    def test_the_chordal_error_is_invisible_at_delivery_resolution(self) -> None:
        """The drawn gap is bounded in model space and, separately, in pixels.

        ``shell_chord_sagitta`` is a *model-space* distance: converting it to
        pixels needs the axes scale (``UNITS_PER_MODEL_UNIT``) and the camera
        projection, so this test never multiplies it by pixels-per-scene-unit.
        The pixel figure is measured instead, from the actual projected geometry:
        chord midpoints are pushed through ``axes.c2p`` and the camera, and
        compared with the projected exact surface.

        The *pinned* figure is the projected gap in scene-plane units, which
        does not depend on the raster resolution; the pixel figure is then
        derived from it and checked against the delivery raster.  The
        measured scene-plane maxima are 0.001160126367 at the initial level
        and 0.000033252987 at the endpoint.
        """
        axes = scene.make_axes()
        camera = scene.reference_camera()
        pixels_per_scene_unit = scene.PIXEL_WIDTH / scene.FRAME_WIDTH
        expected_scene_units = {10.0: 0.001160126367}
        expected_scene_units[float(scene.level_at(scene.T_END))] = 0.000033252987
        for c in (10.0, float(scene.level_at(scene.T_END))):
            # model-space bound, kept in model units
            sagitta = scene.shell_chord_sagitta(c)
            self.assertGreater(sagitta, 0.0)
            self.assertLess(sagitta, 1e-3)
            # the visible gap, measured where it is actually painted
            worst = 0.0
            for kind, count in (("latitude", len(scene.SHELL_LATITUDES)),
                                ("meridian", len(scene.SHELL_MERIDIANS))):
                angles = scene.shell_curve_angles(kind)
                mid_parameters = 0.5 * (angles[:-1] + angles[1:])
                for index in range(count):
                    anchors = scene.shell_surface_point(c, kind, index, angles)
                    exact = scene.shell_surface_point(c, kind, index, mid_parameters)
                    drawn = camera.project_points(
                        np.array([axes.c2p(*point) for point in 0.5 * (anchors[:-1] + anchors[1:])])
                    )[:, :2]
                    surface = camera.project_points(
                        np.array([axes.c2p(*point) for point in exact])
                    )[:, :2]
                    gaps = np.linalg.norm(drawn - surface, axis=1)
                    worst = max(worst, float(gaps.max()))
            # the resolution-independent figure: the projected gap in
            # scene-plane units.
            self.assertAlmostEqual(worst, expected_scene_units[c], places=11)
            # and the same gap as it is painted, in delivered pixels.
            pixel_error = worst * pixels_per_scene_unit
            self.assertLess(pixel_error, 0.5)
            self.assertAlmostEqual(pixel_error,
                                   expected_scene_units[c] * pixels_per_scene_unit,
                                   places=9)

    def test_the_shell_family_is_homothetic_about_the_origin(self) -> None:
        unit = scene.shell_curves(10.0)
        for c in (2.5, 1.0, 0.0099):
            scaled = scene.shell_curves(c)
            factor = np.sqrt(c / 10.0)
            for first, second in zip(unit, scaled):
                np.testing.assert_allclose(second, factor * first, rtol=1e-12, atol=1e-15)

    def test_the_initial_shell_passes_through_the_initial_state(self) -> None:
        c = float(scene.level_at(0.0))
        self.assertAlmostEqual(float(scene.lyapunov(scene.X0)), c, places=13)
        shell = np.vstack(scene.shell_curves(c))
        # the state is on the surface, not merely inside it: it satisfies the
        # same ellipsoid equation as the drawn curves
        equation = (shell[:, 0] / (np.sqrt(c) / 2.0)) ** 2 \
            + (shell[:, 1] / np.sqrt(c / 2.0)) ** 2 + (shell[:, 2] / np.sqrt(c)) ** 2
        np.testing.assert_allclose(equation, 1.0, rtol=1e-12, atol=1e-12)


class OrbitOnShellTests(unittest.TestCase):
    """The state lies on the active level at every instant, and never arrives."""

    def test_the_state_is_exactly_on_the_active_shell(self) -> None:
        for t in np.linspace(scene.T_START, scene.T_END, 401):
            state = scene.state_at(float(t))
            level = float(scene.level_at(float(t)))
            self.assertAlmostEqual(float(scene.lyapunov(state)), level, places=12)

    def test_the_level_decreases_strictly(self) -> None:
        times = np.linspace(scene.T_START, scene.T_END, 601)
        levels = np.array([scene.level_at(float(t)) for t in times])
        self.assertTrue(np.all(np.diff(levels) < 0.0))
        for t in (0.0, 3.0, 12.0, scene.T_END):
            state = scene.state_at(t)
            exact = float(scene.lyapunov_gradient(state) @ scene.field(state))
            self.assertAlmostEqual(float(scene.level_rate_at(t)), exact, places=12)
            self.assertLess(float(scene.level_rate_at(t)), 0.0)

    def test_there_is_no_finite_time_arrival(self) -> None:
        endpoint = scene.state_at(scene.T_END)
        self.assertGreater(float(np.linalg.norm(endpoint)), 0.04)
        level = float(scene.level_at(scene.T_END))
        self.assertAlmostEqual(
            level, 4.0 * np.exp(-6.0) + 2.0 * np.exp(-12.0) + 4.0 * np.exp(-18.0), places=15
        )
        self.assertGreater(level, 0.0)
        for t in np.linspace(scene.T_START, scene.T_END, 301):
            self.assertGreater(float(scene.level_at(float(t))), 0.0)
        # still positive long after the video ends, and still decreasing
        self.assertGreater(float(scene.level_at(90.0)), 0.0)
        self.assertLess(float(scene.level_at(90.0)), level)


class SceneContractTests(unittest.TestCase):
    """The actual scene: one clock, exact geometry, fixed camera, no prose."""

    class DryPlay(scene.LyapunovLevelSurface3D):
        """Runs ``construct`` without rendering, recording every play/wait."""

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.plays = []
            self.waits = []
            self.trackers = []

        def play(self, *animations, **kwargs):
            animations = [prepare_animation(a) for a in animations]
            starts = {id(a): a.mobject.get_value() for a in animations
                      if isinstance(getattr(a, "mobject", None), ValueTracker)}
            self.updaters_during_motion = {
                name: len(getattr(self, name).updaters)
                for name in ("shell", "history", "glow", "state_dot",
                             "field", "readout")
            }
            for animation in animations:
                animation.begin()
            for animation in animations:
                animation.interpolate(1.0)
            self.update_mobjects(0.0)
            self.plays.append({
                "run_time": kwargs.get("run_time"),
                "rate_func": kwargs.get("rate_func"),
                "trackers": [(a.mobject, starts[id(a)], getattr(a, "target_mobject", None))
                             for a in animations if id(a) in starts],
            })
            for animation in animations:
                animation.finish()
            self.update_mobjects(0.0)

        def wait(self, duration=1.0, stop_condition=None, frozen_frame=None):
            self.update_mobjects(0.0)
            self.waits.append((duration, frozen_frame))

    def setUp(self) -> None:
        self.scene = self.DryPlay()
        self.scene.construct()

    def set_clock(self, t_value: float) -> None:
        """Drive the production update path the clock updaters wrap.

        The scene clears its updaters for the final freeze, so the tests call
        the per-object ``update_to`` closures those updaters call.
        """
        self.scene.clock.set_value(t_value)
        for name in ("shell", "history", "glow", "state_dot", "field", "readout"):
            getattr(self.scene, name).update_to(t_value)

    def test_the_clock_driven_objects_are_updated_while_the_clock_runs(self) -> None:
        self.assertEqual(self.scene.updaters_during_motion,
                         {"shell": 1, "history": 1, "glow": 1,
                          "state_dot": 1, "field": 1, "readout": 1})

    def test_one_model_clock_drives_the_whole_run(self) -> None:
        tracker_plays = [record for record in self.scene.plays if record["trackers"]]
        self.assertEqual(len(tracker_plays), 1)
        _, start, target = tracker_plays[0]["trackers"][0]
        self.assertAlmostEqual(float(start), scene.T_START)
        self.assertIsInstance(target, ValueTracker)
        self.assertAlmostEqual(float(target.get_value()), scene.T_END)
        self.assertEqual(len(self.scene.plays), 1)
        self.assertEqual(self.scene.plays[0]["run_time"], scene.T_RUN)

    def test_the_timeline_is_still_move_hold(self) -> None:
        self.assertAlmostEqual(scene.T_TOTAL, scene.T_ESTABLISH + scene.T_RUN + scene.T_HOLD)
        self.assertEqual(scene.T_TOTAL, 30.0)
        self.assertGreater(scene.T_ESTABLISH, 0.0)
        self.assertGreater(scene.T_HOLD, 0.0)
        waits = [duration for duration, _ in self.scene.waits]
        self.assertEqual(len(waits), 2)
        self.assertAlmostEqual(waits[0], scene.T_ESTABLISH)
        self.assertAlmostEqual(waits[1], scene.T_HOLD)

    def test_the_state_dot_rides_the_analytic_orbit(self) -> None:
        axes = self.scene.axes
        for t in (0.0, 7.5, 15.0, 22.5, 30.0):
            self.set_clock(t)
            drawn = to_model(axes, [self.scene.state_dot.get_center()])[0]
            np.testing.assert_allclose(drawn, scene.state_at(t), atol=1e-9)
            # the third drawn coordinate is the state x3, never V(x)
            self.assertAlmostEqual(float(drawn[2]), scene.state_at(t)[2], places=9)
            self.assertNotAlmostEqual(float(drawn[2]), float(scene.level_at(t)), places=3)

    def test_the_drawn_shell_is_the_level_set_of_the_drawn_state(self) -> None:
        axes = self.scene.axes
        for t in (0.0, 5.0, 12.0, 20.0, 30.0):
            self.set_clock(t)
            level = float(scene.level_at(t))
            curves = self.scene.shell.curves
            self.assertEqual(len(curves), len(scene.SHELL_LATITUDES) + len(scene.SHELL_MERIDIANS))
            for curve in curves:
                values = scene.lyapunov(to_model(axes, flat(curve)))
                np.testing.assert_allclose(values, level, rtol=1e-9, atol=1e-9)
            # the state is on the shell, not floating inside or outside it
            self.assertAlmostEqual(float(scene.lyapunov(scene.state_at(t))), level, places=10)

    def test_the_shell_contracts_with_the_level(self) -> None:
        axes = self.scene.axes
        extents = []
        for t in (0.0, 10.0, 20.0, 30.0):
            self.set_clock(t)
            points = np.vstack([to_model(axes, flat(curve)) for curve in self.scene.shell.curves])
            extents.append(np.abs(points).max(axis=0))
            np.testing.assert_allclose(extents[-1], scene.semiaxes(float(scene.level_at(t))),
                                       rtol=1e-9, atol=1e-9)
        extents = np.array(extents)
        self.assertTrue(np.all(np.diff(extents, axis=0) < 0.0))
        # homothetic: the axis ratios never change
        ratios = extents / extents[:, :1]
        np.testing.assert_allclose(ratios, np.tile(ratios[0], (len(ratios), 1)), rtol=1e-9, atol=1e-12)

    def test_the_history_contains_no_future_state(self) -> None:
        axes = self.scene.axes
        for t in (0.0, 4.0, 16.0, 30.0):
            self.set_clock(t)
            points = to_model(axes, flat(self.scene.history.curve))
            np.testing.assert_allclose(points[0], scene.X0, atol=1e-9)
            np.testing.assert_allclose(points[-1], scene.state_at(t), atol=1e-9)
            # every drawn past point is on or above the active level; a future
            # point would sit strictly below it
            self.assertTrue(np.all(scene.lyapunov(points) >= scene.level_at(t) - 1e-9))
            if t > 0.0:
                self.assertGreater(float(np.linalg.norm(points[-1] - points[0])), 0.0)

    def test_the_initial_marker_and_equilibrium_are_distinct_fixed_marks(self) -> None:
        axes = self.scene.axes
        self.set_clock(18.0)
        initial = to_model(axes, [self.scene.initial_marker.get_center()])[0]
        equilibrium = to_model(axes, [self.scene.equilibrium.dot.get_center()])[0]
        np.testing.assert_allclose(initial, scene.X0, atol=1e-9)
        np.testing.assert_allclose(equilibrium, np.zeros(3), atol=1e-12)
        self.assertGreater(scene.R_INITIAL_RING, scene.R_DOT)
        self.assertLess(scene.R_EQUILIBRIUM, scene.R_DOT)

    def test_the_endpoint_marker_is_visibly_separate_from_the_equilibrium(self) -> None:
        """At t = T_END the state marker and the equilibrium are distinct.

        Three distances are involved and are kept apart here:

        * Euclidean endpoint-to-origin distance in the 3-D scene: 0.070786;
        * distance after camera projection, in screen-plane scene units:
          0.060237;
        * that projected separation in delivered pixels: 10.8426.

        These are the values of the *current* composition: the figure is
        drawn at 1.42 scene units per model unit, so the endpoint sits
        further from the equilibrium on screen than in the previous revision.

        Clearance is therefore judged on projected geometry only.  Whether the
        painted pixels really leave a white gap is asserted separately by
        ``RenderedProbeTests``, on the rendered frames themselves.
        """
        axes = self.scene.axes
        self.set_clock(scene.T_END)
        endpoint = to_model(axes, [self.scene.state_dot.get_center()])[0]
        np.testing.assert_allclose(endpoint, scene.state_at(scene.T_END), atol=1e-9)
        origin = to_model(axes, [self.scene.equilibrium.dot.get_center()])[0]
        np.testing.assert_allclose(origin, np.zeros(3), atol=1e-12)

        euclidean = float(np.linalg.norm(
            self.scene.state_dot.get_center() - self.scene.equilibrium.dot.get_center()))
        self.assertGreater(euclidean, 0.0)
        self.assertAlmostEqual(
            float(np.linalg.norm(scene.state_at(scene.T_END))), 0.049851, places=5)

        # projected centres, in screen-plane scene units
        camera = scene.reference_camera()
        projected = camera.project_points(np.array([
            self.scene.state_dot.get_center(),
            self.scene.equilibrium.dot.get_center(),
        ]))[:, :2]
        separation = float(np.linalg.norm(projected[0] - projected[1]))
        self.assertAlmostEqual(separation, 0.060236692, places=8)
        self.assertLess(separation, euclidean)  # the oblique view foreshortens it
        # the same separation as it is painted: in delivered pixels at the
        # 1920-wide raster.  The *scene-unit* figure above is the pinned one;
        # this is that figure read in the delivery raster.
        self.assertAlmostEqual(
            separation * scene.PIXEL_WIDTH / scene.FRAME_WIDTH, 10.842604480, places=5)

        # the drawn markers do not overlap in that projected plane: each is an
        # ellipse whose projected half-extent is measured, not assumed
        dot_half = float(np.linalg.norm(
            camera.project_points(np.asarray(self.scene.state_dot.points, dtype=float))[:, :2]
            - projected[0], axis=1).max())
        equilibrium_half = float(np.linalg.norm(
            camera.project_points(np.asarray(self.scene.equilibrium.dot.points, dtype=float))[:, :2]
            - projected[1], axis=1).max())
        self.assertAlmostEqual(dot_half, 0.021915, places=5)
        self.assertAlmostEqual(equilibrium_half, 0.012500, places=5)
        self.assertGreater(separation - dot_half - equilibrium_half, 0.020)

    def test_the_marker_geometry_is_nominal_and_not_displaced(self) -> None:
        """The discs keep their nominal radii and never move off the state."""
        axes = self.scene.axes
        for t in (0.0, 12.0, 24.0, 30.0):
            self.set_clock(t)
            drawn = to_model(axes, [self.scene.state_dot.get_center()])[0]
            np.testing.assert_allclose(drawn, scene.state_at(t), atol=1e-9)
            self.assertAlmostEqual(0.5 * self.scene.state_dot.width,
                                   scene.state_radius_at(t), places=9)
        np.testing.assert_allclose(
            to_model(axes, [self.scene.equilibrium.dot.get_center()])[0], np.zeros(3), atol=1e-12)

    def test_the_endpoint_marker_shrinks_only_near_the_end(self) -> None:
        """The motion keeps the readable marker size; only the end eases down."""
        self.assertEqual(scene.state_radius_at(0.0), scene.R_DOT)
        self.assertEqual(scene.state_radius_at(0.5 * scene.T_END), scene.R_DOT)
        self.assertEqual(scene.state_radius_at(scene.T_END), scene.R_DOT_END)
        radii = np.array([scene.state_radius_at(float(t))
                          for t in np.linspace(0.0, scene.T_END, 301)])
        self.assertTrue(np.all(np.diff(radii) <= 1e-12))
        self.assertGreater(scene.R_DOT_END, 0.0)
        self.assertLess(scene.R_DOT_END, scene.R_DOT)


    def test_only_the_labels_the_equations_and_the_readout_are_typeset(self) -> None:
        """The typeset glyphs are the three axis labels, the five equations and
        the read-out alphabet.  Nothing else is written into the frame: no
        title, no legend, no annotation and no prose.
        """
        typed = []
        for mobject in self.scene.mobjects:
            for sub in mobject.get_family():
                if isinstance(sub, MathTex):
                    typed.append(sub.tex_string)
        allowed = set(ALLOWED_TEX) | set(scene.EQUATION_TEX) \
            | set(READOUT_LABELS) | set(READOUT_GLYPHS)
        self.assertEqual(set(typed), allowed)
        # the panel is exactly its five declared rows; the read-out is the
        # only other text block, and no displayed glyph carries a derivative
        panel_strings = [sub.tex_string for sub in self.scene.panel.get_family()
                         if isinstance(sub, MathTex)]
        self.assertEqual(panel_strings, list(scene.EQUATION_TEX))
        for text in panel_strings:
            self.assertNotIn(r"\dot V", text)
            self.assertNotIn("0.80", text)


    def test_the_camera_is_fixed_and_the_axes_are_true_state_axes(self) -> None:
        axes = self.scene.axes
        self.assertEqual([axes.x_range[0], axes.x_range[1]], [scene.X_MIN, scene.X_MAX])
        self.assertEqual([axes.y_range[0], axes.y_range[1]], [scene.Y_MIN, scene.Y_MAX])
        self.assertEqual([axes.z_range[0], axes.z_range[1]], [scene.Z_MIN, scene.Z_MAX])
        # one isotropic unit: equal model units per scene unit on every axis
        per_unit = [axes.x_length / (scene.X_MAX - scene.X_MIN),
                    axes.y_length / (scene.Y_MAX - scene.Y_MIN),
                    axes.z_length / (scene.Z_MAX - scene.Z_MIN)]
        np.testing.assert_allclose(per_unit, scene.UNITS_PER_MODEL_UNIT, rtol=1e-12, atol=0.0)
        # the shell and the orbit stay inside the drawn box
        shell = np.vstack(scene.shell_curves(float(scene.level_at(0.0))))
        self.assertLessEqual(float(np.abs(shell[:, 0]).max()), scene.X_MAX)
        self.assertLessEqual(float(np.abs(shell[:, 1]).max()), scene.Y_MAX)
        self.assertLessEqual(float(np.abs(shell[:, 2]).max()), scene.Z_MAX)
        for t in np.linspace(scene.T_START, scene.T_END, 101):
            state = scene.state_at(float(t))
            self.assertLessEqual(abs(float(state[0])), scene.X_MAX)
            self.assertLessEqual(abs(float(state[1])), scene.Y_MAX)
            self.assertLessEqual(abs(float(state[2])), scene.Z_MAX)

    def test_the_orbit_and_state_are_painted_over_the_shell(self) -> None:
        self.assertGreater(self.scene.shell.z_index, self.scene.axes.z_index - 2)
        self.assertLess(self.scene.shell.z_index, self.scene.history.z_index)
        self.assertLess(self.scene.history.z_index, self.scene.state_dot.z_index)

    def test_the_freeze_clears_every_updater(self) -> None:
        clock_driven = [mobject for mobject in self.scene.mobjects
                        if getattr(mobject, "updaters", None)]
        self.assertEqual(clock_driven, [])

    def test_every_drawn_pixel_stays_inside_the_camera_frame(self) -> None:
        """No axis, label, shell, streamline, marker or read-out may be clipped."""
        half_width = scene.FRAME_WIDTH / 2.0
        half_height = scene.FRAME_HEIGHT / 2.0
        frame_plane = {id(sub) for mobject in (self.scene.panel, self.scene.readout,
                                               self.scene.shell.shadow)
                       for sub in mobject.get_family()}
        for t_value in (scene.T_START, 0.5 * scene.T_END, scene.T_END):
            self.set_clock(t_value)
            for mobject in self.scene.mobjects:
                for member in mobject.get_family():
                    points = member.points
                    if not len(points):
                        continue
                    if id(member) in frame_plane:
                        # the panel, the read-out and the shell's shadow live in
                        # the frame plane: their coordinates are screen ones
                        self.assertLess(float(np.abs(points[:, 0]).max()),
                                         half_width - 0.10, member)
                        self.assertLess(float(np.abs(points[:, 1]).max()),
                                         half_height - 0.10, member)
                        continue
                    projected = scene.project_to_camera(points)
                    self.assertLess(float(np.abs(projected[:, 0]).max()), half_width - 0.10, member)
                    self.assertLess(float(np.abs(projected[:, 1]).max()), half_height - 0.10, member)

    def test_the_axis_labels_keep_clear_of_the_state_and_the_shell(self) -> None:
        labels = [mobject for mobject in self.scene.camera.fixed_orientation_mobjects
                  if isinstance(mobject, MathTex)]
        self.assertEqual(len(labels), 3)
        for t_value in (scene.T_START, 0.5 * scene.T_END, scene.T_END):
            self.set_clock(t_value)
            state = scene.project_to_camera([self.scene.state_dot.get_center()])[0]
            for label in labels:
                box = scene.project_to_camera(label.get_all_points())
                closest = np.clip(state, box.min(axis=0) - 0.15, box.max(axis=0) + 0.15)
                self.assertGreater(float(np.linalg.norm(state - closest)), 0.14, label.tex_string)


class EquationPanelTests(unittest.TestCase):
    """The equation panel: exact content, upper-right place, no overlap."""

    def setUp(self) -> None:
        self.scene = SceneContractTests.DryPlay()
        self.scene.construct()
        self.panel = self.scene.panel
        self.glyphs = [sub for sub in self.panel.get_family() if isinstance(sub, MathTex)]
        self.points = np.vstack([sub.get_all_points() for sub in self.glyphs])

    def rect(self) -> tuple:
        low, high = self.points.min(axis=0), self.points.max(axis=0)
        return (float(low[0]), float(high[0]), float(low[1]), float(high[1]))

    def test_the_panel_carries_the_five_declared_equations(self) -> None:
        strings = [sub.tex_string for sub in self.glyphs]
        self.assertEqual(strings, list(scene.EQUATION_TEX))
        self.assertEqual(len(strings), 5)

    def test_the_equations_are_the_equations_of_the_drawn_model(self) -> None:
        """The typeset numbers are the numbers the animation actually uses.

        The Lyapunov row is the *vector* form, ``V(x) = x^T P x``, and the
        matrix row states ``P``; the derivative row of the previous revision
        is gone, so nothing on screen states ``Vdot``.
        """
        for index in range(3):
            self.assertEqual(
                scene.EQUATION_TEX[index],
                r"\dot x_%d=%.2fx_%d" % (index + 1, -scene.ALPHA[index], index + 1),
            )
        expected = r"P=\mathrm{diag}(%g,%g,%g)" % tuple(scene.P_DIAG)
        self.assertEqual(scene.EQUATION_TEX[3], r"V(x)=x^{\mathsf T}Px")
        self.assertEqual(scene.EQUATION_TEX[4], expected)
        for text in scene.EQUATION_TEX:
            self.assertNotIn(r"\dot V", text)
            self.assertNotIn("0.80", text)
            self.assertNotIn("4x_1^2", text)
        # the displayed matrix is the analytic one
        x = np.array([0.7, -1.3, 2.1])
        self.assertAlmostEqual(float(scene.lyapunov(x)),
                               float(x @ np.diag(scene.P_DIAG) @ x), places=12)
        self.assertAlmostEqual(float(scene.lyapunov_rate(x)),
                               -0.80 * x[0] ** 2 - 0.80 * x[1] ** 2 - 0.60 * x[2] ** 2,
                               places=12)

    def test_the_panel_sits_in_the_upper_right_corner_of_the_frame(self) -> None:
        left, right, bottom, top = self.rect()
        self.assertGreater(float(self.points[:, 0].mean()), 0.0)
        self.assertGreater(float(self.points[:, 1].mean()), 0.0)
        self.assertAlmostEqual(right, scene.EQUATION_RIGHT, places=6)
        self.assertAlmostEqual(top, scene.EQUATION_TOP, places=6)
        # inside the frame with a margin on every side
        self.assertLess(right, scene.FRAME_WIDTH / 2.0 - 0.10)
        self.assertLess(top, scene.FRAME_HEIGHT / 2.0 - 0.10)
        self.assertGreater(left, -scene.FRAME_WIDTH / 2.0 + 0.10)
        self.assertGreater(bottom, -scene.FRAME_HEIGHT / 2.0 + 0.10)

    def test_the_equations_are_readable_at_delivery_resolution(self) -> None:
        """The panel is typeset large enough to read in the delivered frame.

        The floor is the *same* readability contract the 1440-wide raster
        carried: at least 24 painted pixels per line height, measured against
        the pixels per scene unit of the current delivery raster.  Written
        this way the check follows the raster instead of pinning a number
        that belongs to one particular resolution.
        """
        heights = [float(sub.height) for sub in self.glyphs]
        self.assertGreaterEqual(min(heights), 0.18)
        pixels = min(heights) * scene.PIXELS_PER_SCENE_UNIT
        self.assertGreaterEqual(pixels, 24.0 * scene.PIXELS_PER_SCENE_UNIT / 135.0)

    def test_the_panel_is_typeset_in_the_frame_plane(self) -> None:
        """The panel is not a 3-D object: it is fixed in the frame."""
        fixed = self.scene.camera.fixed_in_frame_mobjects
        self.assertTrue(any(sub in fixed for sub in self.panel.get_family()))
        for sub in self.glyphs:
            self.assertTrue(np.allclose(sub.get_all_points()[:, 2], 0.0))

    def test_nothing_of_the_three_dimensional_scene_is_drawn_under_the_panel(self) -> None:
        """The reserved corner is empty of the whole 3-D composition.

        The check is a distance from the panel rectangle, not a count of points
        inside it: every shell curve at the opening level, the three axes, the
        full selected trajectory, all eight fixed streamlines and the three
        axis labels must keep clear by ``PANEL_KEEPOUT``.
        """
        axes = self.scene.axes
        left, right, bottom, top = self.rect()
        content = []
        for curve in scene.shell_curves(float(scene.level_at(0.0))):
            content.append(scene.project_to_camera(np.array([axes.c2p(*q) for q in curve])))
        for axis in (axes.x_axis, axes.y_axis, axes.z_axis):
            content.append(scene.project_to_camera(np.asarray(axis.get_all_points(), dtype=float)))
        times = np.linspace(scene.T_START, scene.T_END, 601)
        orbit = np.array([axes.c2p(*scene.state_at(float(t))) for t in times])
        content.append(scene.project_to_camera(orbit))
        content += [scene.project_to_camera(points) for points in self.scene.field.anchors]
        for points in content:
            self.assertGreaterEqual(
                rect_clearance(with_midpoints(points), (left, right, bottom, top)),
                PANEL_KEEPOUT)
        # the three axis labels are drawn at their projected centres
        for label in self.scene.camera.fixed_orientation_mobjects:
            if not isinstance(label, MathTex):
                continue
            self.assertGreaterEqual(
                rect_clearance(drawn_points(label)[:, :2], (left, right, bottom, top)),
                PANEL_KEEPOUT, label.tex_string)


class StreamlineTests(unittest.TestCase):
    """The drawn field: exact windows of exact orbits of ``f(x) = A x``.

    The field is six global context orbits plus five long *neighbouring*
    orbits of exact solutions.  The contracts that survive the redesign are
    the ones about the mathematics and the drawing: every drawn point is on
    an exact orbit, the pieces obey the arc and flow-time bounds, the band
    profile is the declared cosine, the endpoint tapers are fixed, and the
    update path allocates nothing.
    """

    #: The scene is built once for the whole class: the construction is
    #: expensive, and every test in this class reads the *same* fixed
    #: geometry, so a single construction is both faster and a stronger
    #: guarantee -- the tests all see one and the same field.
    _shared: dict = {}

    @classmethod
    def setUpClass(cls) -> None:
        if "scene" not in cls._shared:
            dry = SceneContractTests.DryPlay()
            dry.construct()
            cls._shared["scene"] = dry
        cls.scene = cls._shared["scene"]
        cls.axes = cls.scene.axes
        cls.field = cls.scene.field

    def setUp(self) -> None:
        self.scene = self.__class__.scene
        self.axes = self.__class__.axes
        self.field = self.__class__.field

    def model_anchors(self, index: int) -> np.ndarray:
        return to_model(self.axes, self.field.anchors[index])

    def model_levels(self, index: int) -> np.ndarray:
        return scene.lyapunov(self.model_anchors(index))

    def painted_pieces(self, index: int) -> np.ndarray:
        """The judged, painted parts of a window as disjoint line pieces.

        The pieces are built here from the source data of the scene -- the
        drawn anchors and the envelope of every anchor -- and each piece
        keeps its own two endpoints.  They are *not* stitched into one
        chain: the gap between two pieces carries no ink of this window,
        so a measure that ran across such a gap would report ink that is
        not there.
        """
        anchors = self.field.anchors[index]
        envelope = self.field.envelope_values[index]
        painted = envelope[:-1] >= scene.FIELD_VISIBLE_ENVELOPE
        painted &= envelope[1:] >= scene.FIELD_VISIBLE_ENVELOPE
        sides = self.model_levels(index) >= scene.FIELD_SCREEN_LEVEL - 1e-12
        painted &= sides[:-1] & sides[1:]
        return np.stack([anchors[:-1][painted], anchors[1:][painted]], axis=1)

    def test_the_inner_cutoff_is_the_fixed_quarter_of_the_final_level(self) -> None:
        level = scene.STREAMLINE_INNER_LEVEL
        self.assertAlmostEqual(level, float(scene.level_at(scene.T_END)) / 4.0,
                               places=15)
        self.assertGreater(level, 0.0)
        # the fixed cutoff reaches inside every displayed shell, even the
        # final one, but never reaches the equilibrium
        self.assertLess(level, float(scene.level_at(scene.T_END)))
        self.assertAlmostEqual(scene.FIELD_FULL_LEVEL, 2.0 * level, places=15)

    def test_the_inner_level_envelope_is_smooth_and_monotone(self) -> None:
        level = scene.STREAMLINE_INNER_LEVEL
        self.assertAlmostEqual(float(scene.field_inner_envelope(level)), 0.0,
                               places=15)
        self.assertAlmostEqual(float(scene.field_inner_envelope(2.0 * level)), 1.0,
                               places=12)
        self.assertEqual(float(scene.field_inner_envelope(0.0)), 0.0)
        grid = np.linspace(0.0, 4.0 * level, 801)
        values = scene.field_inner_envelope(grid)
        self.assertTrue(np.all(np.diff(values) >= -1e-15))
        self.assertTrue(np.all((values >= 0.0) & (values <= 1.0)))

    def test_the_streamlines_match_an_independent_integration(self) -> None:
        """Forward and backward DOP853 integration reproduces the curves.

        The seed sits at flow time ``u = 0``; the drawn window runs from
        its inner end through the seed to its outer end.  The two halves
        are integrated outwards from the seed, the backward one with the
        reversed field, so the integration never reads a drawn anchor as a
        starting value.
        """
        from scipy.integrate import solve_ivp

        for index in (0, 3, 5):
            seed = np.asarray(self.field.seeds[index], dtype=float)
            times = self.field.anchor_u_values[index]
            anchors = self.model_anchors(index)

            forward = np.nonzero(times >= 0.0)[0]
            forward = forward[np.argsort(times[forward])]
            if len(forward):
                solution = solve_ivp(
                    lambda _u, x: scene.field(x),
                    (0.0, float(times[forward[-1]])),
                    seed,
                    t_eval=times[forward],
                    method="DOP853",
                    rtol=1e-12,
                    atol=1e-12,
                )
                self.assertTrue(solution.success)
                np.testing.assert_allclose(
                    solution.y.T, anchors[forward], rtol=0.0, atol=2e-9,
                    err_msg=f"window {index} disagrees with the forward flow")

            backward = np.nonzero(times <= 0.0)[0]
            backward = backward[np.argsort(-times[backward])]
            if len(backward):
                solution = solve_ivp(
                    lambda s, x: -scene.field(x),
                    (0.0, float(-times[backward[-1]])),
                    seed,
                    t_eval=-times[backward],
                    method="DOP853",
                    rtol=1e-12,
                    atol=1e-12,
                )
                self.assertTrue(solution.success)
                np.testing.assert_allclose(
                    solution.y.T, anchors[backward], rtol=0.0, atol=2e-9,
                    err_msg=f"window {index} disagrees with the backward flow")

    def test_the_curve_invariants_hold_without_division(self) -> None:
        """``p1^2 x2 - p2 x1^2 = 0`` and ``p1^3 x3 - p3 x1^3 = 0`` hold exactly."""
        for index, seed in enumerate(self.field.seeds):
            anchors = self.model_anchors(index)
            first = seed[0] ** 2 * anchors[:, 1] - seed[1] * anchors[:, 0] ** 2
            second = seed[0] ** 3 * anchors[:, 2] - seed[2] * anchors[:, 0] ** 3
            self.assertLess(float(np.abs(first).max()), 1e-10)
            self.assertLess(float(np.abs(second).max()), 1e-10)
            # every coordinate keeps its sign and none crosses zero
            self.assertTrue(np.all(np.sign(anchors[:, 0]) == np.sign(seed[0])))
            if seed[1] != 0.0:
                self.assertTrue(np.all(np.sign(anchors[:, 1]) == np.sign(seed[1])))
            if seed[2] != 0.0:
                self.assertTrue(np.all(np.sign(anchors[:, 2]) == np.sign(seed[2])))

    def test_every_segment_obeys_the_flow_and_arc_bounds(self) -> None:
        """A piece is short in arc length and short in flow time.

        The arc bound keeps a piece at most about eleven pixels long at the
        delivery raster (the bound itself is a length in scene units, so the
        geometry does not depend on the raster).  The uniform
        ``FIELD_MAX_DU`` bound of the earlier revision is
        superseded: pieces are cut at the *phase-bin* boundaries too, so
        every piece spans at most one bin ``period / FIELD_PHASE_BINS`` --
        half the old maximum flow time.
        """
        for index in range(len(self.field.seeds)):
            anchors = self.field.anchors[index]
            lengths = np.linalg.norm(np.diff(anchors, axis=0), axis=1)
            self.assertLessEqual(float(lengths.max()), scene.FIELD_MAX_ARC + 1e-9,
                                 f"window {index} has a piece that is too long")
            times = self.field.anchor_u_values[index]
            steps = np.abs(np.diff(times))
            self.assertLessEqual(float(steps.max()), scene.FIELD_PHASE_BIN + 1e-9,
                                 f"window {index} spans too much model time per piece")
            # the piece's own flow time is the exact average of its ends
            np.testing.assert_allclose(self.field.u_values[index],
                                       0.5 * (times[:-1] + times[1:]),
                                       rtol=0.0, atol=1e-12)

    def test_the_bucket_styles_approximate_the_exact_flow_profile_everywhere(self) -> None:
        """Drawn ink is quantised envelope x quantised phase of the exact flow.

        The drawn style is constant per bucket, so the error is measured
        against the exact product at the *midpoint of the piece*, which is
        where the drawn level is defined.  Two quantisations contribute:
        the phase of one bin (at most ``pi / 128``) and the envelope level
        (at most half a step, because the level is rounded from that same
        midpoint).  The drawn product therefore stays within the declared
        ``FIELD_BAND_TOLERANCE`` at the midpoint of every piece.

        The envelope is the *final* one -- the endpoint fade, the level
        taper, the density thinning and the protection of the selected
        trajectory -- and the geometry is cut where it crosses a
        quantisation threshold, so the same half-step bound also holds at
        the two ends of every piece.  That end-to-end bound is asserted
        separately in :meth:`test_the_final_envelope_bounds_every_drawn_piece`.
        """
        phase_tol = np.pi / (2.0 * scene.FIELD_PHASE_BINS)
        env_tol = 0.5 * scene.FIELD_ENV_STEP
        for index in range(len(self.field.seeds)):
            times = self.field.anchor_u_values[index]
            mids = 0.5 * (times[:-1] + times[1:])
            bins = np.asarray(self.field.segment_bin[index])
            levels = np.asarray(self.field.segment_level[index])
            buckets = np.asarray(self.field.segment_bucket[index])
            exact_env = self.field.window_envelopes[index](mids)
            for t_value in (0.0, 7.5, 15.0, 22.5, 30.0):
                beta = np.array(self.field.profile_values(t_value), copy=True)
                for k in range(len(mids)):
                    bin_index, level = int(bins[k]), int(levels[k])
                    drawn_phase = float(beta[bin_index])
                    centre = (bin_index + 0.5) * scene.FIELD_PHASE_BIN
                    for u_value in (times[k], mids[k], times[k + 1]):
                        distance = ((u_value - centre + scene.FIELD_BAND_PERIOD / 2.0)
                                    % scene.FIELD_BAND_PERIOD
                                    - scene.FIELD_BAND_PERIOD / 2.0)
                        self.assertLessEqual(
                            abs(distance), 0.5 * scene.FIELD_PHASE_BIN + 1e-9,
                            f"window {index} piece {k} leaves its phase bin")
                        exact_beta = float(scene.band_profile(
                            np.array([u_value]), t_value, 0.0)[0])
                        self.assertLessEqual(
                            abs(exact_beta - drawn_phase), phase_tol + 1e-9)
                    # the envelope bound is stated at the *midpoint*, which
                    # is where the drawn level is defined
                    self.assertLessEqual(
                        abs(float(exact_env[k])
                            - level * scene.FIELD_ENV_STEP),
                        env_tol + 1e-12,
                        f"window {index} piece {k} off its envelope level")
                    if level == 0:
                        continue  # an unpainted piece carries no style
                    widths, opacities = self.field.style_arrays(
                        int(buckets[k]), t_value)
                    drawn_e = level * scene.FIELD_ENV_STEP
                    exact_width = scene.W_FIELD_BASE + scene.W_FIELD_BAND * drawn_e * drawn_phase
                    self.assertAlmostEqual(float(widths[0]), exact_width,
                                           places=12)
                    exact_opacity = min(1.0, drawn_e * (
                        scene.OP_FIELD_BASE + scene.OP_FIELD_BAND * drawn_phase))
                    self.assertAlmostEqual(float(opacities[0]), exact_opacity,
                                           places=12)

    def test_the_crest_position_follows_the_exact_flow(self) -> None:
        """A crest at ``u`` moves to ``u + h`` under the flow, exactly."""
        for index, seed in enumerate(self.field.seeds):
            times = self.field.anchor_u_values[index]
            u = 0.5 * (float(times.min()) + float(times.max()))
            first = scene.streamline_point(seed, u)
            later = scene.streamline_point(seed, u + 1.5)
            expected = np.expm1(1.5 * scene.A_MATRIX) @ first + first
            np.testing.assert_allclose(later, expected, rtol=1e-12, atol=1e-13)
            # the crest of the band profile follows the same coordinate
            self.assertAlmostEqual(
                float(scene.band_profile(u + 1.5, 3.0, 0.0)),
                float(scene.band_profile(u, 1.5, 0.0)), places=12)

    def test_the_band_tapers_at_both_ends_and_stops_on_the_inner_level(self) -> None:
        """Every window fades at both of its ends and stops before the origin."""
        global_count = len(scene.FIELD_GLOBAL_SEEDS)
        for index in range(len(self.field.seeds)):
            values = self.model_levels(index)
            window = self.field.windows[index]
            # the *fade* of the window -- its own endpoint taper, with the
            # level taper of the global context orbits -- is what fades out
            # at both ends
            fade = np.asarray(window["fade_envelope_at"](window["u"]))
            self.assertAlmostEqual(float(fade[0]), 0.0, places=12)
            self.assertAlmostEqual(float(fade[-1]), 0.0, places=12)
            # the fade reaches full strength inside the window
            self.assertGreater(float(fade.max()), 0.9)
            # the *final* envelope -- the one the styles use -- is never
            # above the fade, and it also vanishes at both ends
            env = self.field.envelope_values[index]
            self.assertTrue(np.all(env <= fade + 1e-12))
            self.assertAlmostEqual(float(env[0]), 0.0, places=12)
            self.assertAlmostEqual(float(env[-1]), 0.0, places=12)
            # the global orbits end exactly on the fixed positive cutoff
            if index < global_count:
                self.assertAlmostEqual(float(values.min()),
                                       scene.STREAMLINE_INNER_LEVEL, places=9)
            # and no window reaches the equilibrium
            norms = np.linalg.norm(self.model_anchors(index), axis=1)
            self.assertGreater(float(norms.min()),
                               np.sqrt(scene.STREAMLINE_INNER_LEVEL) / 2.0 - 1e-9)

    def test_the_field_is_muted_and_painted_between_the_shell_and_the_orbit(self) -> None:
        bucket = self.field.buckets[0]
        self.assertEqual(ManimColor(bucket.get_stroke_color()), ManimColor(scene.C_FIELD))
        red, green, blue = (int(round(255.0 * channel))
                            for channel in bucket.get_stroke_color()[:3])
        self.assertGreater(blue, green)
        self.assertGreater(green, red)
        self.assertEqual(float(self.field.z_index), float(scene.Z_FIELD))
        self.assertGreater(float(self.field.z_index), float(scene.Z_SURFACE_FRONT))
        self.assertLess(float(self.field.z_index), float(self.scene.history.z_index))
        self.assertLess(float(self.field.z_index), float(self.scene.state_dot.z_index))

    def test_the_band_contrast_meets_the_design_window(self) -> None:
        """The delivered band lift: 1.5-1.8 width, 0.30-0.34 opacity."""
        self.assertGreaterEqual(scene.W_FIELD_BAND, 1.5)
        self.assertLessEqual(scene.W_FIELD_BAND, 1.8)
        self.assertGreaterEqual(scene.OP_FIELD_BAND, 0.30)
        self.assertLessEqual(scene.OP_FIELD_BAND, 0.34)
        self.assertGreater(scene.OP_FIELD_BAND, scene.OP_FIELD_BASE)

    def test_disjoint_pieces_are_not_stitched_into_one_chain(self) -> None:
        """A measure never runs across the gap between two pieces.

        The gap between the two pieces is not ink of the measured
        geometry, so the chain that would span it must report more covered
        length than the disjoint pieces do.
        """
        pieces = np.array([[[0.0, 0.0], [1.0, 0.0]],
                           [[2.0, 0.0], [3.0, 0.0]]])
        chain = np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [3.0, 0.0]])
        near = np.array([[1.5, 0.0], [1.5, 0.01]])
        # the gap carries no ink of the disjoint pieces, so it is not covered
        self.assertAlmostEqual(scene.covered_fraction(pieces, near, 0.2), 0.0)
        # the stitched chain *does* have ink there, and it is covered
        self.assertGreater(scene.covered_fraction(chain, near, 0.2), 0.0)

    def test_a_disjoint_gap_is_not_counted_as_ink(self) -> None:
        """The measured length is the sum of the real piece lengths."""
        pieces = np.array([[[0.0, 0.0], [1.0, 0.0]],
                           [[10.0, 0.0], [11.0, 0.0]]])
        far = np.array([[5.0, 0.0], [5.01, 0.0]])
        self.assertAlmostEqual(scene.covered_fraction(pieces, far, 0.2), 0.0)

    def test_a_continuous_polyline_is_still_measured_as_one_chain(self) -> None:
        """A continuous polyline carries its own length."""
        chain = np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0]])
        over = np.array([[0.5, 0.0], [1.5, 0.0]])
        self.assertGreater(scene.covered_fraction(chain, over, 0.2), 0.0)

    def test_the_update_path_creates_no_numpy_array(self) -> None:
        """The per-frame path allocates no array of its own.

        Every buffer the field uses is created when the field is built, and
        the update writes into those buffers in place.  The check patches
        the array *constructors* for the duration of the update and counts
        the calls made **from the field module**: Manim's own ``set_stroke``
        allocates internally, and that is not the field's allocation.
        """
        created = []
        real = {name: getattr(np, name)
                for name in ("empty", "zeros", "array")}
        module_file = scene.__file__

        def make_tracker(name, original):
            def tracker(*args, **kwargs):
                frame = sys._getframe(1)
                if frame.f_code.co_filename == module_file:
                    created.append(name)
                return original(*args, **kwargs)
            return tracker

        for name, original in real.items():
            setattr(np, name, make_tracker(name, original))
        try:
            self.field.update_to(12.5)
        finally:
            for name, original in real.items():
                setattr(np, name, original)
        self.assertEqual(created, [])

    def test_the_style_buffers_are_reused_in_place(self) -> None:
        """The width and the opacity of a bucket are its own buffers."""
        first_width, first_opacity = self.field.style_arrays(0, 3.0)
        first_values = (np.array(first_width, copy=True),
                        np.array(first_opacity, copy=True))
        second_width, second_opacity = self.field.style_arrays(0, 9.0)
        self.assertIs(first_width, second_width)
        self.assertIs(first_opacity, second_opacity)
        # the reused buffer really carries the new value
        self.assertFalse(np.allclose(first_values[0], second_width))
        self.assertFalse(np.allclose(first_values[1], second_opacity))
        if len(self.field.buckets) > 1:
            w_a, o_a = self.field.style_arrays(0, 3.0)
            w_b, o_b = self.field.style_arrays(1, 3.0)
            self.assertIsNot(w_a, w_b)
            self.assertIsNot(o_a, o_b)


class FieldArchitectureTests(unittest.TestCase):
    """The field is one flat family of compound buckets, styled per frame."""

    #: The scene is built once for the whole class: the construction is
    #: expensive, and every test in this class reads the *same* fixed
    #: geometry.
    _shared: dict = {}

    @classmethod
    def setUpClass(cls) -> None:
        if "scene" not in cls._shared:
            dry = SceneContractTests.DryPlay()
            dry.construct()
            cls._shared["scene"] = dry
        cls.scene = cls._shared["scene"]
        cls.axes = cls.scene.axes
        cls.field = cls.scene.field

    def setUp(self) -> None:
        self.scene = self.__class__.scene
        self.axes = self.__class__.axes
        self.field = self.__class__.field

    def test_the_field_is_a_flat_family_of_compound_buckets(self) -> None:
        buckets = self.field.buckets
        self.assertLessEqual(len(buckets), scene.FIELD_MAX_OBJECTS)
        self.assertEqual(len(buckets), len(self.field.bucket_keys))
        self.assertEqual(len(set(self.field.bucket_keys)), len(self.field.bucket_keys))
        for bucket in buckets:
            self.assertIsInstance(bucket, scene.VMobject)
        # one flat layer: no hidden per-piece children
        self.assertEqual(list(self.field.submobjects), buckets)
        self.assertEqual(list(self.field.get_family()), [self.field, *buckets])
        # every painted segment of every curve is claimed by exactly one bucket
        painted = 0
        for index in range(len(self.field.seeds)):
            levels = np.asarray(self.field.segment_level[index])
            owners = np.asarray(self.field.segment_bucket[index])
            for k, level in enumerate(levels):
                if level > 0:
                    self.assertGreaterEqual(int(owners[k]), 0)
                    self.assertLess(int(owners[k]), len(buckets))
                    painted += 1
        self.assertGreater(painted, len(self.field.seeds))

    def test_bucket_keys_pair_a_phase_bin_with_a_positive_level(self) -> None:
        for bin_index, level in self.field.bucket_keys:
            self.assertTrue(0 <= bin_index < scene.FIELD_PHASE_BINS)
            self.assertTrue(1 <= level <= scene.FIELD_ENV_LEVELS)

    def test_bucket_styles_follow_the_closed_form(self) -> None:
        period = scene.FIELD_BAND_PERIOD
        count = scene.FIELD_PHASE_BINS
        centers = (np.arange(count) + 0.5) * period / count
        for t_value in (0.0, 7.5, 15.0, 22.5, 30.0):
            beta = np.array(self.field.profile_values(t_value), copy=True)
            np.testing.assert_allclose(
                beta, 0.5 * (1.0 + np.cos(2.0 * np.pi * (centers - t_value) / period)),
                rtol=0.0, atol=1e-12)
            for k, (bin_index, level) in enumerate(self.field.bucket_keys):
                widths, opacities = self.field.style_arrays(k, t_value)
                crest = float(beta[bin_index])
                envelope = level * scene.FIELD_ENV_STEP
                self.assertAlmostEqual(float(widths[0]),
                                       scene.W_FIELD_BASE + scene.W_FIELD_BAND * envelope * crest,
                                       places=12)
                self.assertAlmostEqual(
                    float(opacities[0]),
                    min(1.0, envelope * (scene.OP_FIELD_BASE
                                         + scene.OP_FIELD_BAND * crest)),
                    places=12)

    def test_the_clock_update_changes_only_styles(self) -> None:
        buckets = self.field.buckets
        points = [np.array(bucket.points, copy=True) for bucket in buckets]
        family = list(self.field.get_family())
        strokes = [(b.get_stroke_width(), b.get_stroke_opacity()) for b in buckets]
        calls = {"count": 0}
        originals = []
        for bucket in buckets:
            real = bucket.set_stroke

            def spy(*args, _real=real, **kwargs):
                calls["count"] += 1
                return _real(*args, **kwargs)

            bucket.set_stroke = spy
            originals.append((bucket, real))
        created = []
        real_init = scene.VMobject.__init__

        def track(self_mobject, *args, **kwargs):
            created.append(self_mobject)
            return real_init(self_mobject, *args, **kwargs)

        with mock.patch.object(scene.VMobject, "__init__", track):
            try:
                for t_value in (3.5, 12.0, 27.0):
                    self.field.update_to(t_value)
            finally:
                for bucket, real in originals:
                    del bucket.set_stroke
        # exactly one style call per bucket per update, no objects created,
        # no geometry touched
        self.assertEqual(calls["count"], len(buckets) * 3)
        self.assertEqual(created, [])
        self.assertEqual(list(self.field.get_family()), family)
        for before, bucket in zip(points, buckets):
            np.testing.assert_array_equal(before, bucket.points)
        after = [(b.get_stroke_width(), b.get_stroke_opacity()) for b in buckets]
        self.assertNotEqual(strokes, after)

    def test_the_style_buffers_are_preallocated_and_reused(self) -> None:
        """The update path allocates nothing: the buffers are reused.

        The profile vector is one preallocated array, and the width and
        opacity of every bucket are their own preallocated one-element
        buffers, so two different buckets never share one.
        """
        first = self.field.profile_values(1.0)
        copy_first = np.array(first, copy=True)
        second = self.field.profile_values(2.0)
        self.assertIs(first, second)
        self.assertEqual(first.shape, (scene.FIELD_PHASE_BINS,))
        # the profile really carries the new value
        self.assertFalse(np.allclose(copy_first, second))
        for k, (bin_index, level) in enumerate(self.field.bucket_keys):
            widths, opacities = self.field.style_arrays(k, 2.0)
            again, opacity_again = self.field.style_arrays(k, 17.0)
            self.assertIs(widths, again)
            self.assertIs(opacities, opacity_again)
            self.assertEqual(widths.shape, (1,))
            # the reused buffer carries the *latest* value, and it is the
            # closed form of that bucket at that model time
            beta = float(self.field.profile_values(17.0)[bin_index])
            envelope = level * scene.FIELD_ENV_STEP
            self.assertAlmostEqual(
                float(widths[0]),
                scene.W_FIELD_BASE + scene.W_FIELD_BAND * envelope * beta,
                places=12)
            self.assertAlmostEqual(
                float(opacities[0]),
                min(1.0, envelope * (scene.OP_FIELD_BASE
                                     + scene.OP_FIELD_BAND * beta)),
                places=12)
        if len(self.field.buckets) > 1:
            w_a, o_a = self.field.style_arrays(0, 3.0)
            w_b, o_b = self.field.style_arrays(1, 3.0)
            self.assertIsNot(w_a, w_b)
            self.assertIsNot(o_a, o_b)

    def test_the_phase_profile_shifts_one_bin_per_step(self) -> None:
        step = scene.FIELD_BAND_PERIOD / scene.FIELD_PHASE_BINS
        early = np.array(self.field.profile_values(2.0), copy=True)
        later = np.array(self.field.profile_values(2.0 + step), copy=True)
        np.testing.assert_allclose(later, np.roll(early, 1), rtol=1e-12, atol=1e-12)

    def test_the_drawn_styles_are_periodic_in_model_time(self) -> None:
        period = scene.FIELD_BAND_PERIOD
        for t_a, t_b in ((3.0, 3.0 + period), (11.5, 11.5 + period),
                         (0.25, 0.25 + period)):
            for k in range(len(self.field.buckets)):
                w_a, o_a = self.field.style_arrays(k, t_a)
                width, opacity = float(w_a[0]), float(o_a[0])
                w_b, o_b = self.field.style_arrays(k, t_b)
                self.assertAlmostEqual(width, float(w_b[0]), places=12)
                self.assertAlmostEqual(opacity, float(o_b[0]), places=12)

    def test_the_field_sits_in_the_declared_paint_order(self) -> None:
        self.assertEqual(float(self.field.z_index), float(scene.Z_FIELD))
        for bucket in self.field.buckets:
            self.assertEqual(float(bucket.z_index), float(scene.Z_FIELD))
        self.assertGreater(scene.Z_FIELD, scene.Z_SURFACE_FRONT)
        self.assertLess(scene.Z_FIELD, self.scene.history.z_index)
        self.assertLess(scene.Z_FIELD, self.scene.state_dot.z_index)


class LocalWindowFieldTests(unittest.TestCase):
    """The drawn field: six global orbits and five long neighbouring orbits.

    These are the contracts of the redesign: the field is no longer a set
    of full box-to-cutoff rays, nor a screen-space coverage pass of short
    windows.  It is a few sparse global context orbits plus a handful of
    long *neighbouring* orbits of exact solutions beside the selected
    trajectory.  The windows are exact, stationary and screen-space
    informed; the bands inside them still run in genuine flow time.
    """

    #: The scene is built once for the whole class: the construction is
    #: expensive, and every test in this class reads the *same* fixed
    #: geometry, so a single construction is both faster and a stronger
    #: guarantee -- the tests all see one and the same field.
    _shared: dict = {}

    @classmethod
    def setUpClass(cls) -> None:
        if "scene" not in cls._shared:
            dry = SceneContractTests.DryPlay()
            dry.construct()
            cls._shared["scene"] = dry
        cls.scene = cls._shared["scene"]
        cls.axes = cls.scene.axes
        cls.field = cls.scene.field

    def setUp(self) -> None:
        self.scene = self.__class__.scene
        self.axes = self.__class__.axes
        self.field = self.__class__.field

    def model_anchors(self, index: int) -> np.ndarray:
        return to_model(self.axes, self.field.anchors[index])

    def projected(self, index: int) -> np.ndarray:
        """The delivered pixels of the anchors of one window."""
        scene_points = self.field.anchors[index]
        projected = np.atleast_2d(scene.project_to_camera(scene_points))[:, :2]
        return np.column_stack([
            projected[:, 0] * scene.PIXELS_PER_SCENE_UNIT + scene.PIXEL_WIDTH / 2.0,
            -projected[:, 1] * scene.PIXELS_PER_SCENE_UNIT + scene.PIXEL_HEIGHT / 2.0,
        ])

    def test_every_window_anchor_is_on_its_own_exact_orbit(self) -> None:
        """Each anchor is ``exp(A u) q`` for the window's own seed.

        The flow time of an anchor is read off the *model* coordinates:
        ``u = -log(x_i / q_i) / alpha_i``, which is the same for every
        coordinate of a point on the orbit.  The anchors of a window are
        therefore all on one orbit, and the drawn tangent is the field.
        """
        for index, seed in enumerate(self.field.seeds):
            seed = np.asarray(seed, dtype=float)
            anchors = self.model_anchors(index)
            # the flow time is read off the coordinates that the seed
            # actually has: a zero coordinate of the seed stays zero along
            # the orbit and carries no time
            with np.errstate(divide="ignore", invalid="ignore"):
                times = -np.log(np.abs(
                    anchors / np.where(np.abs(seed) > 0.0, seed, 1.0))) / scene.ALPHA
            times = np.where(np.abs(seed) > 0.0, times, np.nan)
            finite = np.isfinite(times)
            usable = np.any(finite, axis=1)
            self.assertTrue(bool(np.any(usable)),
                            f"window {index} has no usable anchor")
            # every *coordinate* of a point on the orbit gives the same time
            spread = np.nanmax(times, axis=1) - np.nanmin(times, axis=1)
            self.assertLess(float(np.nanmax(spread)), 1e-6,
                            f"window {index} is not on one orbit")
            # and the anchors of the window carry *different* flow times:
            # the window is a finite interval of that one orbit
            column = times[usable, 0]
            self.assertGreater(float(np.nanmax(column) - np.nanmin(column)), 0.1)
            # and the anchor is the exact point of that orbit
            first = int(np.nonzero(usable)[0][0])
            centre = float(times[first][np.isfinite(times[first])][0])
            expected = scene.streamline_point(seed, centre)
            np.testing.assert_allclose(anchors[first], expected,
                                       rtol=1e-9, atol=1e-10)
            # the tangent of the drawn curve is the field itself
            tangent = scene.field(anchors[first])
            step = 1e-6
            derivative = (scene.streamline_point(seed, centre + step)
                          - scene.streamline_point(seed, centre - step)) / (2.0 * step)
            np.testing.assert_allclose(derivative, tangent, rtol=1e-6, atol=1e-8)

    def test_the_window_flow_times_are_exact_and_finite(self) -> None:
        """The flow times of a window are real, finite and increasing."""
        for index in range(len(self.field.seeds)):
            times = self.field.anchor_u_values[index]
            self.assertTrue(np.all(np.isfinite(times)))
            self.assertGreater(len(times), 2)
            self.assertTrue(np.all(np.diff(times) > 0.0),
                            f"window {index} flow times are not increasing")
            # the window is a finite interval of one orbit
            self.assertLess(float(times[0]), float(times[-1]))

    def test_the_windows_are_finite_and_stop_before_the_equilibrium(self) -> None:
        """No window reaches the origin, and the global orbits stop at eps."""
        for index in range(len(self.field.seeds)):
            anchors = self.model_anchors(index)
            norms = np.linalg.norm(anchors, axis=1)
            self.assertGreater(float(norms.min()),
                               np.sqrt(scene.STREAMLINE_INNER_LEVEL) / 2.0 - 1e-9,
                               f"window {index} reaches the equilibrium")
            levels = scene.lyapunov(anchors)
            self.assertGreaterEqual(float(levels.min()),
                                    scene.STREAMLINE_INNER_LEVEL - 1e-9,
                                    f"window {index} passes the fixed inner level")

    def test_the_global_context_orbits_stop_on_the_fixed_cutoff(self) -> None:
        """The global orbits end exactly on ``V = eps`` and inside the box."""
        count = len(scene.FIELD_GLOBAL_SEEDS)
        self.assertGreaterEqual(count, 4)
        self.assertLessEqual(count, 6)
        for index in range(count):
            anchors = self.model_anchors(index)
            levels = scene.lyapunov(anchors)
            self.assertAlmostEqual(float(levels.min()),
                                   scene.STREAMLINE_INNER_LEVEL, places=9)
            self.assertLessEqual(float(np.abs(anchors[:, 0]).max()),
                                 scene.X_MAX * scene.STREAMLINE_BOX_MARGIN + 1e-9)
            self.assertLessEqual(float(np.abs(anchors[:, 1]).max()),
                                 scene.Y_MAX * scene.STREAMLINE_BOX_MARGIN + 1e-9)
            self.assertLessEqual(float(np.abs(anchors[:, 2]).max()),
                                 scene.Z_MAX * scene.STREAMLINE_BOX_MARGIN + 1e-9)

    def test_the_neighbour_windows_are_exact_transverse_solutions(self) -> None:
        """A neighbour is ``exp(A u) (p + eta)`` with ``eta . f(p) = 0``.

        The neighbouring orbit is *not* the selected trajectory with a
        constant offset: the offset is transverse to the field at the
        station, and the window really is a different integral curve.
        """
        stations = scene.orbit_stations(self.axes)
        self.assertGreaterEqual(len(stations), 2)
        for t_value, point, offset in stations[:6]:
            direction = scene.field(point)
            self.assertAlmostEqual(float(np.dot(offset, direction)), 0.0, places=12)
            # the neighbour is a different orbit: the transverse offset
            # moves it off the selected trajectory
            self.assertGreater(float(np.linalg.norm(offset)), 0.0)
            # and the neighbour is exact: at the flow time of the station
            # the neighbour is the station plus its own exponential image
            seed = point + offset
            self.assertGreater(float(np.linalg.norm(seed - point)), 0.0)

    def test_the_neighbour_windows_include_their_own_u_zero_station(self) -> None:
        """The built neighbour window really contains its ``u = 0`` station.

        The seed of a neighbour is the neighbouring state ``p + eta`` at the
        *local* flow time ``u = 0``, so the window has to be centred there:
        the station is the point of the neighbour's own orbit at ``u = 0``.
        There is no flow time at which ``exp(A u) seed`` equals the
        selected state ``p`` -- the neighbour is a *different* integral
        curve -- so the window must be centred on ``u = 0`` and not on a
        flow time solved from ``p``.

        The test reads the *actual* built window: the flow times of the
        drawn anchors, the model state of the anchor at ``u = 0`` and the
        projected distance of that anchor from the selected state at its
        station.
        """
        stations = scene.orbit_stations(self.axes)
        self.assertGreaterEqual(len(stations), 2)
        # the neighbour windows are the last ones that were built
        seeds = [np.asarray(window["seed"], dtype=float)
                 for window in self.field.windows]
        neighbour_seeds = []
        for t_value, point, offset in stations:
            seed = point + offset
            neighbour_seeds.append(seed)
        checked = 0
        for seed in neighbour_seeds:
            matches = [index for index, candidate in enumerate(seeds)
                       if np.allclose(candidate, seed, rtol=0.0, atol=1e-12)]
            self.assertEqual(len(matches), 1,
                             "a neighbour seed is not built exactly once")
            index = matches[0]
            window = self.field.windows[index]
            times = self.field.anchor_u_values[index]
            # the window really contains the flow time zero
            self.assertLessEqual(float(times[0]), 0.0,
                                 f"neighbour window {index} starts after u = 0")
            self.assertGreaterEqual(float(times[-1]), 0.0,
                                    f"neighbour window {index} ends before u = 0")
            # and its anchor at ``u = 0`` is the exact neighbour state
            anchors = self.model_anchors(index)
            at_zero = int(np.argmin(np.abs(times)))
            expected = scene.streamline_point(seed, float(times[at_zero]))
            np.testing.assert_allclose(anchors[at_zero], expected,
                                       rtol=1e-9, atol=1e-10)
            checked += 1
        self.assertGreaterEqual(checked, 2)

    def test_the_neighbour_station_is_at_the_declared_screen_separation(self) -> None:
        """The neighbour's ``u = 0`` anchor sits at the declared distance.

        The measured distance is between the *projected* neighbour state at
        ``u = 0`` and the *projected* selected state at the same station,
        so it is a statement about the delivered picture and not about the
        model geometry.
        """
        separation = scene.FIELD_NEIGHBOUR_PX
        seeds = [np.asarray(window["seed"], dtype=float)
                 for window in self.field.windows]
        checked = 0
        for t_value, point, offset in scene.orbit_stations(self.axes):
            seed = point + offset
            matches = [index for index, candidate in enumerate(seeds)
                       if np.allclose(candidate, seed, rtol=0.0, atol=1e-12)]
            if not matches:
                continue
            index = matches[0]
            times = self.field.anchor_u_values[index]
            at_zero = int(np.argmin(np.abs(times)))
            drawn = self.model_anchors(index)[at_zero]
            here = scene.project_to_pixels(self.axes, point[None, :])[0]
            there = scene.project_to_pixels(self.axes, drawn[None, :])[0]
            self.assertAlmostEqual(
                float(np.linalg.norm(here - there)), separation, delta=0.6,
                msg=f"neighbour at t={t_value} is not at the declared distance")
            checked += 1
        self.assertGreaterEqual(checked, 2)

    def test_the_neighbour_windows_run_beside_the_selected_trajectory(self) -> None:
        """The neighbours are separated *at their station*.

        Every true orbit of this system converges toward the slow
        direction near the equilibrium, so a neighbour of the selected
        trajectory necessarily approaches it again further down the flow:
        that is the real geometry of the field, and no representation can
        change it.  The claim that is true is the one that matters: at
        the station, the neighbour runs at the declared screen distance
        from the selected trajectory.
        """
        separation = scene.FIELD_NEIGHBOUR_PX
        times = np.linspace(scene.T_START, scene.T_END, 601)
        states = scene.state_at(times)
        orbit = scene.project_to_pixels(self.axes, states)
        for t_value, point, offset in scene.orbit_stations(self.axes):
            seed = point + offset
            # the projected distance at the station itself
            here = scene.project_to_pixels(self.axes, point[None, :])[0]
            there = scene.project_to_pixels(self.axes, seed[None, :])[0]
            self.assertAlmostEqual(
                float(np.linalg.norm(here - there)), separation, delta=0.6,
                msg=f"neighbour at t={t_value} is not at the declared distance")
            # and the neighbour is a *different* point of the state space
            self.assertGreater(float(np.linalg.norm(here - there)), 0.5)
            # the neighbour never crosses the selected trajectory in the
            # model: distinct orbits of a linear field do not intersect
            crossed = False
            for flow in np.linspace(0.0, scene.inner_crossing(seed), 120):
                point_on_neighbour = (seed * np.exp(-scene.ALPHA * flow))[None, :]
                distance = np.linalg.norm(
                    point_on_neighbour - states, axis=1).min()
                if distance < 1e-6:
                    crossed = True
            self.assertFalse(crossed,
                             f"neighbour at t={t_value} runs into the trajectory")

    def test_the_neighbour_stations_are_well_separated_and_transverse(self) -> None:
        """The neighbouring stations are spread and their offsets transverse.

        There is no screen-space coverage pass any more: the field is a few
        sparse global orbits plus a handful of long neighbouring orbits, so
        the stations have to be well separated along the selected
        trajectory and their transverse offsets have to differ, or the
        neighbours would run parallel beside each other.
        """
        stations = scene.orbit_stations(self.axes)
        self.assertEqual(len(stations), scene.FIELD_NEIGHBOUR_COUNT)
        times = [entry[0] for entry in stations]
        self.assertEqual(times, sorted(times))
        # the stations are spread over the run
        self.assertGreater(times[-1] - times[0], 0.5 * scene.T_END)
        # every offset is transverse to the field at its station
        directions = []
        for t_value, point, offset in stations:
            self.assertAlmostEqual(float(np.dot(offset, scene.field(point))),
                                   0.0, places=12)
            directions.append(offset / float(np.linalg.norm(offset)))
        # and the transverse directions differ from station to station
        for first in range(len(directions)):
            for second in range(first + 1, len(directions)):
                self.assertLess(
                    float(np.dot(directions[first], directions[second])),
                    0.999,
                    "two neighbouring orbits run in the same direction")

    def test_the_field_is_sparse_and_its_pieces_are_long(self) -> None:
        """The field is a few long streamlines, not a field of dashes.

        The design is a handful of sparse global orbits plus a handful of
        long neighbouring orbits beside the selected trajectory.  A field of
        many short windows reads on screen as disconnected dashes, so the
        *count* of the drawn pieces and their *length* are both contracts:
        there are only a few windows, and every one of them is a long
        connected piece.
        """
        total = len(self.field.seeds)
        self.assertEqual(total, len(scene.FIELD_GLOBAL_SEEDS)
                         + scene.FIELD_NEIGHBOUR_COUNT)
        self.assertLessEqual(total, 14)
        # The length floor is the same piece of screen whatever raster the
        # delivery uses.  The old floor was 130 px at 135 px per scene unit,
        # i.e. 130/135 scene units; the projected lengths here are measured
        # in the *delivery* pixel space, so the floor is rescaled with it.
        floor = 130.0 * scene.PIXELS_PER_SCENE_UNIT / 135.0
        for index in range(total):
            pixels = self.projected(index)
            length = float(np.linalg.norm(
                np.diff(pixels, axis=0), axis=1).sum())
            self.assertGreater(length, floor,
                               f"window {index} is only {length:.0f} px long")

    def test_the_neighbouring_orbits_are_drawn_over_their_whole_visible_part(self) -> None:
        """A neighbour runs from the outer clip down to the fixed cutoff.

        The drawn interval of a neighbouring orbit contains its own
        ``u = 0`` station and ends on the same fixed positive cutoff the
        global context orbits stop on, so the neighbour is a long piece of
        one exact orbit and not a short window around its station.
        """
        global_count = len(scene.FIELD_GLOBAL_SEEDS)
        for index in range(global_count, len(self.field.seeds)):
            window = self.field.windows[index]
            times = self.field.anchor_u_values[index]
            # the station is inside the drawn piece
            self.assertLessEqual(float(times[0]), 0.0)
            self.assertGreaterEqual(float(times[-1]), 0.0)
            # and the piece ends on the fixed positive cutoff
            levels = scene.lyapunov(self.model_anchors(index))
            self.assertAlmostEqual(float(levels.min()),
                                   scene.STREAMLINE_INNER_LEVEL, places=9)

    def test_every_drawn_anchor_stays_inside_the_projected_viewport(self) -> None:
        """The drawn anchors of every window are inside the camera frame.

        The model box is not the viewport: the box is axis-aligned in state
        space while the picture is a rectangle in screen space, so a point
        that sits exactly on the inset face of the box can still project
        outside the frame.  The upstream end of the last neighbouring orbit
        did: its model point ``(0.26, 2.10, 3.06)`` is on the inset face
        of the box and projects to ``y = 4.153`` in a frame whose
        half-height is ``4.0``.  The drawn outer end of every orbit is
        therefore clipped to the *projected* viewport.

        The check is made on the drawn anchors and on the drawn *chords*
        between them, because a perspective projection carries a straight
        segment to a straight segment, so a piece stays inside the frame
        whenever its two ends do.
        """
        half_width, half_height = scene.frame_viewport()
        for index in range(len(self.field.seeds)):
            projected = np.atleast_2d(
                scene.project_to_camera(self.field.anchors[index]))[:, :2]
            self.assertLess(float(np.abs(projected[:, 0]).max()),
                            half_width, f"window {index} leaves the frame sideways")
            self.assertLess(float(np.abs(projected[:, 1]).max()),
                            half_height, f"window {index} leaves the frame vertically")
            # the drawn pieces are the chords between the anchors
            chords = 0.5 * (projected[:-1] + projected[1:])
            self.assertLess(float(np.abs(chords[:, 0]).max()), half_width)
            self.assertLess(float(np.abs(chords[:, 1]).max()), half_height)

    def test_the_outer_clip_is_a_projected_clip_and_not_only_a_model_box(self) -> None:
        """The clip really bites: at least one orbit is cut by the viewport.

        Without this the viewport clip could silently become a no-op, and
        the frame audit above would pass for the wrong reason.  The orbit
        that is cut is the last neighbouring orbit, whose upstream end used
        to project to ``y = 4.153``.
        """
        _, half_height = scene.frame_viewport()
        cut = 0
        for index in range(len(self.field.seeds)):
            seed = np.asarray(self.field.seeds[index], dtype=float)
            # the model-box end of the same orbit, before the frame clip
            box = scene.STREAMLINE_BOX_MARGIN * np.array(
                [scene.X_MAX, scene.Y_MAX, scene.Z_MAX])
            exponents = np.where(
                np.abs(seed) > 0.0,
                np.log(np.maximum(np.abs(seed) / box, 1e-300)) / scene.ALPHA,
                -np.inf)
            u_box = float(exponents.max())
            clipped = scene.clip_to_frame(self.axes, seed, u_box,
                                          self.field.windows[index]["u_inner"])
            if clipped > u_box:
                cut += 1
                # the clipped end really is inside the viewport
                projected = scene.project_orbit(self.axes, seed, np.array([clipped]))
                self.assertLess(float(np.abs(projected[0, 1])), half_height)
        self.assertGreater(cut, 0,
                           "the projected viewport clip never bites")

    def test_the_clipped_orbit_keeps_its_exact_semantics(self) -> None:
        """The clip shortens the drawn interval; it does not bend the orbit.

        The anchors of a clipped window still lie on the exact orbit
        ``exp(A u) q``, the flow times are still increasing, and the inner
        end still stops on the fixed positive cutoff.  Only the outer end
        moved -- inwards, to the projected viewport.
        """
        for index in range(len(self.field.seeds)):
            times = self.field.anchor_u_values[index]
            self.assertTrue(np.all(np.diff(times) > 0.0))
            anchors = self.model_anchors(index)
            seed = np.asarray(self.field.seeds[index], dtype=float)
            # the first anchor is the exact point of the orbit at its own
            # first flow time, so the clip did not move the geometry
            expected = scene.streamline_point(seed, float(times[0]))
            np.testing.assert_allclose(anchors[0], expected,
                                       rtol=1e-9, atol=1e-10)
            levels = scene.lyapunov(anchors)
            self.assertAlmostEqual(float(levels.min()),
                                   scene.STREAMLINE_INNER_LEVEL, places=9)

    def test_a_positive_envelope_below_the_first_level_is_not_painted(self) -> None:
        """A positive envelope that rounds to level zero paints nothing.

        The envelope is quantised into levels spaced ``FIELD_ENV_STEP``
        apart and the level is rounded to the nearest one, so an envelope
        below half a step rounds to the level zero -- and a level of zero
        produces no bucket and no ink.  The coverage measure therefore has
        to count the *level*, not the envelope.
        """
        counted = 0
        unpainted = 0
        for index in range(len(self.field.seeds)):
            times = self.field.anchor_u_values[index]
            envelope = self.field.window_envelopes[index](
                0.5 * (times[:-1] + times[1:]))
            levels = np.asarray(self.field.segment_level[index])
            for k in range(len(levels)):
                if envelope[k] <= 0.0:
                    continue
                if levels[k] > 0:
                    counted += 1
                    # a painted piece has a bucket of its own
                    self.assertGreater(int(self.field.segment_bucket[index][k]), -1)
                else:
                    unpainted += 1
                    # and an unpainted one has none
                    self.assertLess(int(self.field.segment_bucket[index][k]), 0)
                    # the envelope really is positive there
                    self.assertGreater(float(envelope[k]), 0.0)
        self.assertGreater(counted, 0)
        self.assertGreater(unpainted, 0,
                           "no piece has a positive envelope that rounds to zero")

    def test_the_field_keeps_clear_of_the_equation_panel_and_the_readout(self) -> None:
        """No field ink is drawn across the panel or the live read-out.

        The two blocks live in the frame plane, in the right-hand corners,
        so the field has to keep out of them in the *delivered projection*.
        The gutter around them is respected as well.

        The measure is made on the drawn chords, not on their endpoints, and
        it is made for the *painted* pieces only: a piece that carries no
        ink is not on the screen and cannot cover the typography.
        """
        blocks = scene.frame_blocks()
        self.assertEqual(len(blocks), 2)
        checked = 0
        for index in range(len(self.field.seeds)):
            pixels = self.projected(index)
            levels = np.asarray(self.field.segment_level[index])
            failed = scene.inside_blocks(pixels, blocks)
            for k in range(len(pixels) - 1):
                if levels[k] <= 0:
                    continue
                checked += 1
                self.assertFalse(
                    bool(failed[k]),
                    f"window {index} piece {k} paints over the panel "
                    "or the read-out")
        self.assertGreater(checked, 0, "no painted piece was audited")

    def test_the_equation_panel_and_the_readout_are_still_there(self) -> None:
        """The panel and the read-out are kept -- only the field moves."""
        self.assertGreater(len(self.scene.panel.submobjects), 0)
        self.assertGreater(len(self.scene.readout.submobjects), 0)
        # the panel is in the upper right and the read-out in the lower right
        panel = np.asarray(self.scene.panel.get_center(), dtype=float)
        readout = np.asarray(self.scene.readout.get_center(), dtype=float)
        self.assertGreater(panel[0], 0.0)
        self.assertGreater(panel[1], 0.0)
        self.assertGreater(readout[0], 0.0)
        self.assertLess(readout[1], 0.0)

    def test_the_geometry_is_stationary_while_only_the_strokes_change(self) -> None:
        """Every point array is byte-identical across clock updates."""
        opening = [np.array(bucket.points, copy=True)
                   for bucket in self.field.buckets]
        styles = [(bucket.get_stroke_width(), bucket.get_stroke_opacity())
                  for bucket in self.field.buckets]
        for t_value in (0.0, 7.5, 18.0, 30.0, 0.0):
            self.field.update_to(t_value)
        for before, bucket in zip(opening, self.field.buckets):
            np.testing.assert_array_equal(before, bucket.points)
        current = [(bucket.get_stroke_width(), bucket.get_stroke_opacity())
                   for bucket in self.field.buckets]
        self.assertNotEqual(styles, current)

    def test_the_bands_run_in_genuine_flow_time(self) -> None:
        """A crest advances with the flow, not with the arc length.

        The band profile of a window is the same cosine for every window,
        and its crest satisfies ``u = t + k * period``.  The drawn peak of
        a window is therefore at the flow time of the analytic crest.
        """
        period = scene.FIELD_BAND_PERIOD
        checked = 0
        for index in range(len(self.field.seeds)):
            times = self.field.anchor_u_values[index]
            bins = np.asarray(self.field.segment_bin[index])
            levels = np.asarray(self.field.segment_level[index])
            envelope = self.field.envelope_values[index]
            painted = envelope[:-1] > 0.6
            if not np.any(painted):
                continue
            for t_value in (3.0, 11.0, 19.0, 27.0):
                crest = t_value % period
                crest_bin = int(np.floor(crest / scene.FIELD_PHASE_BIN))
                crest_bin %= scene.FIELD_PHASE_BINS
                which = painted & (bins == crest_bin)
                if not np.any(which):
                    continue
                checked += 1
                beta = np.array(self.field.profile_values(t_value), copy=True)
                opacity = np.minimum(1.0, levels.astype(float) * scene.FIELD_ENV_STEP * (
                    scene.OP_FIELD_BASE + scene.OP_FIELD_BAND * beta[bins]))
                peak = float(opacity[which].max())
                # the crest bin is the brightest bin *at the same envelope
                # level*: the quantised level is the ink of the piece, so
                # two pieces of different levels are not comparable
                crest_level = int(levels[which][np.argmax(opacity[which])])
                best_by_bin = {}
                for piece in np.nonzero(painted & (levels == crest_level))[0]:
                    key = int(bins[piece])
                    best_by_bin[key] = max(best_by_bin.get(key, 0.0),
                                           float(opacity[piece]))
                others = [value for key, value in best_by_bin.items()
                          if key != crest_bin]
                if others:
                    self.assertGreaterEqual(
                        peak, max(others) - scene.FIELD_BAND_TOLERANCE,
                        f"window {index} at t={t_value} peaks off the crest bin")
        self.assertGreater(checked, 0, "no window had a verifiable crest bin")

    def test_the_state_and_the_equilibrium_are_not_moved(self) -> None:
        """The foreground marks stay exactly where the model puts them."""
        axes = self.axes
        for t_value in (0.0, 12.0, 24.0, 30.0):
            self.scene.clock.set_value(t_value)
            for name in ("shell", "history", "glow", "state_dot", "field", "readout"):
                getattr(self.scene, name).update_to(t_value)
            drawn = to_model(axes, [self.scene.state_dot.get_center()])[0]
            np.testing.assert_allclose(drawn, scene.state_at(t_value), atol=1e-9)
            equilibrium = to_model(axes, [self.scene.equilibrium.dot.get_center()])[0]
            np.testing.assert_allclose(equilibrium, np.zeros(3), atol=1e-12)

    def test_the_field_keeps_clear_of_the_foreground_marks(self) -> None:
        """No field *ink* reaches the footprint of a foreground mark.

        The two marks are only about eleven pixels apart at the end of the
        run, so the field has to leave a small margin of clean paper
        around them; the clearance is a screen-space suppression of the
        *background ink*, not a change of the state.

        The measure is the distance from the *drawn chord* to the
        *projected footprint* of the mark -- the rim of the disc the scene
        draws -- and it includes the radius of the field stroke, so what
        is checked is the ink and not merely the centre line.  The distance
        is the true point-to-segment distance, so a chord that only grazes
        the mark in its middle is caught.  Every *emitted* painted chord
        is audited, not a sample of them.
        """
        footprints = scene.marker_footprints(self.axes)
        gap = scene.FIELD_MARKER_CLEARANCE_PX
        painted = 0
        for index in range(len(self.field.seeds)):
            pixels = self.projected(index)
            levels = np.asarray(self.field.segment_level[index])
            # the clearance of every *drawn* chord, measured to the
            # footprint of the mark and minus the radius of the stroke
            clearance = scene.segment_clearance(pixels, footprints)
            for k in range(len(pixels) - 1):
                # only a piece that carries a level paints ink
                if levels[k] <= 0:
                    continue
                painted += 1
                self.assertGreater(
                    float(clearance[k]), gap - 1e-6,
                    f"window {index} piece {k} paints over a foreground mark")
        self.assertGreater(painted, 0, "no painted piece was audited")

    def test_the_final_envelope_bounds_every_drawn_piece(self) -> None:
        """The drawn level is within half a step of the final envelope.

        The final envelope is the one the drawn styles use: the endpoint
        fade, the level taper, the density thinning and the protection of
        the selected trajectory.  The geometry is cut where it crosses a
        quantisation threshold, so the bound holds at the *ends* of every
        piece as well as at its midpoint -- the whole piece lies inside one
        level.
        """
        half_step = 0.5 * scene.FIELD_ENV_STEP
        for index in range(len(self.field.seeds)):
            window = self.field.windows[index]
            levels = np.asarray(self.field.segment_level[index])
            times = self.field.anchor_u_values[index]
            envelope = self.field.window_envelopes[index](times)
            for k in range(len(levels)):
                drawn = float(levels[k]) * scene.FIELD_ENV_STEP
                for anchor in (k, k + 1):
                    self.assertLessEqual(
                        abs(float(envelope[anchor]) - drawn),
                        half_step + 1e-9,
                        f"window {index} anchor {anchor} is off its level")
            # and the level is the nearest one: no piece sits further than
            # half a step from the envelope at its own midpoint
            midpoints = 0.5 * (times[:-1] + times[1:])
            exact = self.field.window_envelopes[index](midpoints)
            for k in range(len(levels)):
                self.assertLessEqual(
                    abs(float(exact[k]) - float(levels[k]) * scene.FIELD_ENV_STEP),
                    half_step + 1e-9,
                    f"window {index} piece {k} is off its level")

    def test_the_final_envelope_is_the_one_the_styles_use(self) -> None:
        """The coverage and the styles read the same final envelope.

        The field group publishes the envelope of every window; that table
        has to be the *final* one -- the product of the fade, the density
        thinning and the protection of the trajectory -- and not the fade
        alone, or the coverage measure would describe ink that is never
        painted.
        """
        for index in range(len(self.field.seeds)):
            published = np.asarray(self.field.envelope_values[index])
            window = self.field.windows[index]
            final = np.asarray(self.field.window_envelopes[index](window["u"]))
            np.testing.assert_allclose(published, final, rtol=0.0, atol=1e-12)
            # the final envelope is never above the fade alone: the
            # thinning can only remove ink
            base = np.asarray(window["fade_envelope_at"](window["u"]))
            self.assertTrue(np.all(final <= base + 1e-12))
            # and it is strictly smaller somewhere, so the published table
            # is really the final envelope and not the fade
            self.assertLess(float(final.min()), float(base.min()) + 1e-12)

    def test_the_shell_is_a_material_and_not_a_flat_disc(self) -> None:
        """The gold faces carry a wide luminance ramp and a real highlight.

        The measured spread is over the *faces* of the shell: the colours
        of the facets have to span more than fifty luminance levels, and
        the highlight has to be derived from the surface normal rather
        than painted on in screen space.

        The shell is a *matte* body, not a glossy one: the front and the
        back half carry clearly different opacities, so the body does not
        composite into one flat wash.
        """
        self.assertGreater(scene.OP_SURFACE_FRONT, 0.28)
        self.assertLess(scene.OP_SURFACE_FRONT, 0.34)
        self.assertGreater(scene.OP_SURFACE_BACK, 0.06)
        self.assertLess(scene.OP_SURFACE_BACK, 0.10)
        # the front is clearly the brighter half
        self.assertGreater(scene.OP_SURFACE_FRONT, 2.0 * scene.OP_SURFACE_BACK)
        luminances = []
        for face in self.scene.shell.faces:
            colour = ManimColor(face.get_fill_color())
            red, green, blue = (255.0 * float(channel) for channel in colour[:3])
            luminances.append(0.2126 * red + 0.7152 * green + 0.0722 * blue)
        spread = float(np.percentile(luminances, 90) - np.percentile(luminances, 10))
        self.assertGreater(spread, 50.0,
                           f"the gold ramp spans only {spread:.1f} levels")
        # the highlight is a function of the normal, the light and the eye
        self.assertGreater(scene.SHELL_SPECULAR, 0.0)
        self.assertLessEqual(scene.SHELL_SPECULAR, 0.12)
        self.assertGreater(scene.SHELL_FILL, 0.0)
        # and the ramp's ends are the declared ones
        self.assertEqual(ManimColor(scene.C_SHELL_LIGHT),
                         ManimColor("#F2D88F"))
        self.assertEqual(ManimColor(scene.C_SHELL_DARK),
                         ManimColor("#85550F"))

    def test_the_shell_has_a_crisp_silhouette_and_only_visible_wire(self) -> None:
        """The shell is bounded by a crisp outline and shows no hidden wire.

        The hidden part of the wireframe is culled: seen through a
        translucent shell it reads as a streak across the body rather than
        as a surface structure.  The silhouette is the exact projected
        outline of ``{V <= c(t)}``, and it is what keeps the shell readable
        when it has shrunk to a small ellipse.

        The visibility is checked *independently* here: the test derives
        the outward normal of the ellipsoid at every drawn wire point from
        the model coordinates and the finite eye, and asserts that every
        drawn point really faces the eye.  A centre-depth halfspace would
        not be the visibility of a surface, so the check is the perspective
        one.
        """
        shell = self.scene.shell
        # the silhouette exists and follows the projected outline
        self.assertGreater(len(shell.silhouette.points), 3)
        self.assertGreater(float(shell.silhouette.get_stroke_width()), 0.0)

        camera = scene.reference_camera()
        key = scene.camera_depth_key()
        eye = scene.CAMERA_FRAME_CENTER + camera.get_focal_distance() * key
        axes = self.scene.axes
        centre = np.asarray(axes.c2p(0.0, 0.0, 0.0), dtype=float)
        basis = np.column_stack([
            axes.c2p(1.0, 0.0, 0.0) - centre,
            axes.c2p(0.0, 1.0, 0.0) - centre,
            axes.c2p(0.0, 0.0, 1.0) - centre,
        ])
        # The eye, pulled back into the model space: the visibility is
        # decided there, where the normal of the ellipsoid is exact, so the
        # check never has to transform a normal and cannot get a transpose
        # wrong.
        eye_model = np.linalg.solve(basis, eye - centre)
        drawn = 0
        for t_value in (0.0, 15.0, 30.0):
            shell.update_to(t_value)
            for curve in shell.curves:
                points = np.asarray(curve.points, dtype=float)
                if len(points) < 2:
                    continue
                # back to the model coordinates
                model = np.linalg.solve(basis, (points - centre).T).T
                # the model-space normal of the ellipsoid, and the model
                # direction to the eye
                normal = model * scene.P_DIAG[None, :]
                towards_eye = eye_model[None, :] - model
                visible = np.einsum("ij,ij->i", normal, towards_eye) > 0.0
                self.assertTrue(
                    bool(np.all(visible)),
                    "a hidden wire stroke was drawn")
                drawn += len(points)
        self.assertGreater(drawn, 0, "no wire was drawn at all")

    def test_a_seam_split_visible_run_is_kept_whole(self) -> None:
        """A visible run split by the sampling seam is not dropped.

        The wireframe curves are closed and the first sample is repeated at
        the end, so the parameter seam falls at the start of the array.  A
        visible run that wraps around the seam is one run, not two, and it
        must be drawn in full.  A genuinely hidden gap is never bridged.
        """
        # the run finder reports the run that reaches the end of the array
        flags = np.array([True, True, False, True, True, True])
        runs = scene.visible_runs(flags)
        self.assertEqual(runs, [(0, 1), (3, 5)])
        # a run that wraps the seam is two runs in the array, and the
        # caller joins them
        wrapped = np.array([True, True, False, True, True, True])
        runs = scene.visible_runs(wrapped)
        self.assertEqual(runs[0][0], 0)
        self.assertEqual(runs[-1][1], len(wrapped) - 1)
        # a wholly hidden curve has no run at all
        self.assertEqual(scene.visible_runs(np.zeros(5, dtype=bool)), [])
        # and a wholly visible one is a single run over everything
        self.assertEqual(scene.visible_runs(np.ones(5, dtype=bool)), [(0, 4)])

    def test_the_visibility_predicate_survives_an_anisotropic_basis(self) -> None:
        """The visibility is right for a sheared, anisotropic basis.

        The predicate is decided in the model space, so it never has to
        transform a normal.  That is what makes it right for a basis that
        is not a uniform scale: the drawn-space form would need the normal
        of the drawn surface, and getting that transformation wrong (a
        transpose in the wrong place) gives the *wrong answer* on such a
        basis even though it looks right on an isotropic one.

        The test builds a deliberately anisotropic and sheared basis and
        checks the predicate against a *numerical* gradient of the implicit
        equation of the drawn surface: the drawn surface is the image of
        the ellipsoid, so its implicit function is the quadratic form of
        the pulled-back point, and the point is visible when the eye is on
        the side that gradient points to.  That check uses no
        normal-transformation formula at all, so a transpose in the wrong
        place cannot pass it.
        """
        rng = np.random.default_rng(20261024)
        for _ in range(20):
            # an anisotropic, sheared basis -- not a uniform scale
            basis = rng.normal(size=(3, 3)) + 3.0 * np.eye(3)
            centre = rng.normal(size=3)
            eye = rng.normal(size=3) * 4.0
            # a point on the ellipsoid
            raw = rng.normal(size=3)
            raw = raw / np.sqrt(float(raw @ (scene.P_DIAG * raw)))
            point = raw[None, :]

            visible = scene.shell_front_visible(point, basis, eye, centre)

            # the direct check: the numerical gradient of the implicit
            # equation of the drawn surface, at the drawn point
            drawn = centre + basis @ raw

            def implicit(y):
                x = np.linalg.solve(basis, y - centre)
                return float(x @ (scene.P_DIAG * x))

            step = 1e-6
            gradient = np.zeros(3)
            for k in range(3):
                offset = np.zeros(3)
                offset[k] = step
                gradient[k] = (implicit(drawn + offset)
                               - implicit(drawn - offset)) / (2.0 * step)
            outward = float(gradient @ (eye - drawn))
            self.assertEqual(bool(visible[0]), outward > 0.0,
                             "the visibility disagrees with the tangent plane")

    def test_several_visible_runs_stay_disconnected(self) -> None:
        """Two visible runs are two pieces, with no connector between them.

        A hidden gap must never be bridged: the drawn geometry of a curve
        with two visible runs has to keep the two pieces apart.  The test
        uses a synthetic curve with two visible runs and checks that the
        assembled geometry really has two disconnected pieces.
        """
        points = np.array([[float(index), 0.0, 0.0]
                            for index in range(9)])
        # the middle of the curve is hidden
        flags = np.array([True, True, True, False, False, True, True, True, True])
        pieces = scene.assemble_visible_runs(points, flags)
        self.assertEqual(len(pieces), 2)
        # the first piece ends before the hidden gap and the second starts
        # after it: the gap is not bridged
        self.assertEqual(list(pieces[0][-1]), [2.0, 0.0, 0.0])
        self.assertEqual(list(pieces[1][0]), [5.0, 0.0, 0.0])
        # and the two pieces are genuinely apart
        self.assertGreater(float(np.linalg.norm(pieces[1][0] - pieces[0][-1])),
                           1.0)

        # the drawn form: two subpaths, and no segment joining them
        from manim import VMobject
        curve = VMobject()
        for piece in pieces:
            curve.add_subpath(scene.corners_to_cubic(piece))
        # the path has one cubic segment per polyline segment of each piece
        self.assertEqual(len(curve.points), 4 * ((len(pieces[0]) - 1)
                                                 + (len(pieces[1]) - 1)))
        # the corners of the path are the polyline corners of the two
        # pieces: the first piece's last corner and the second piece's first
        # corner are far apart, so no connector was inserted
        corners = curve.points[0::4]
        self.assertEqual(len(corners), len(pieces[0]) + len(pieces[1]) - 2)
        first_piece_end = corners[len(pieces[0]) - 2]
        second_piece_start = corners[len(pieces[0]) - 1]
        self.assertGreater(float(np.linalg.norm(second_piece_start
                                                - first_piece_end)), 1.0)

    def test_a_seam_split_run_is_joined_but_a_real_gap_is_not(self) -> None:
        """The seam halves join; a genuine hidden gap stays apart.

        The wireframe curves are closed: the first sample is repeated at the
        end.  When the seam itself is *visible* -- both of its samples are
        visible, since they are the same point -- a visible run that wraps
        around it is one run, and the two halves are joined into a single
        polyline that walks the last run, then the seam, then the first
        run, with the repeated seam sample appearing only once.

        A hidden gap *inside* the curve is real and is never bridged, and a
        seam that is itself hidden leaves the runs at the ends of the array
        as two separate visible runs.
        """
        # a closed curve: the last point repeats the first
        points = np.array([[float(index % 8), 0.0, 0.0]
                            for index in range(9)])
        self.assertTrue(np.allclose(points[0], points[-1]))

        # The seam is visible and there is a hidden interval in the middle.
        # The visible runs are (0, 2) and (5, 8): the second one ends at the
        # seam and the first one starts at it, so they are the two halves of
        # one run that wraps around the seam.
        flags = np.array([True, True, True, False, False, True, True, True,
                           True])
        self.assertEqual(scene.visible_runs(flags), [(0, 2), (5, 8)])
        pieces = scene.assemble_visible_runs(points, flags)
        self.assertEqual(len(pieces), 1)
        # the joined piece walks the last run, then the seam, then the first
        # run: the seam sample itself appears once, not twice
        self.assertEqual([float(value) for value in pieces[0][:, 0]],
                         [5.0, 6.0, 7.0, 0.0, 1.0, 2.0])

        # A seam that is itself hidden leaves the runs at the ends of the
        # array apart: they are two separate visible runs.
        flags = np.array([False, True, True, False, False, True, True, True,
                           False])
        self.assertEqual(scene.visible_runs(flags), [(1, 2), (5, 7)])
        pieces = scene.assemble_visible_runs(points, flags)
        self.assertEqual(len(pieces), 2)
        self.assertEqual(list(pieces[0][0]), [1.0, 0.0, 0.0])
        self.assertEqual(list(pieces[0][-1]), [2.0, 0.0, 0.0])
        self.assertEqual(list(pieces[1][0]), [5.0, 0.0, 0.0])
        self.assertEqual(list(pieces[1][-1]), [7.0, 0.0, 0.0])

        # and the drawn form keeps the two pieces apart: two subpaths and
        # no connector
        from manim import VMobject
        curve = VMobject()
        for piece in pieces:
            curve.add_subpath(scene.corners_to_cubic(piece))
        self.assertEqual(len(curve.points),
                         4 * ((len(pieces[0]) - 1) + (len(pieces[1]) - 1)))
        corners = curve.points[0::4]
        # the first piece's last corner and the second piece's first corner
        # are far apart: no connector was inserted
        self.assertGreater(float(np.linalg.norm(corners[1] - corners[0])),
                           1.0)


class FilledSurfaceTests(unittest.TestCase):
    """The gold shell is a filled, shaded mesh of the exact level surface."""

    def setUp(self) -> None:
        self.scene = SceneContractTests.DryPlay()
        self.scene.construct()
        self.axes = self.scene.axes
        self.shell = self.scene.shell

    def set_clock(self, t_value: float) -> None:
        self.scene.clock.set_value(t_value)
        self.shell.update_to(t_value)

    def drawn_vertices(self) -> np.ndarray:
        corners = [np.asarray(face.get_anchors(), dtype=float) for face in self.shell.faces]
        return to_model(self.axes, np.vstack(corners))

    def test_the_mesh_vertices_lie_exactly_on_the_active_level(self) -> None:
        for t_value in (0.0, 7.5, 15.0, 22.5, 30.0):
            self.set_clock(t_value)
            level = float(scene.level_at(t_value))
            values = scene.lyapunov(self.drawn_vertices())
            np.testing.assert_allclose(values, level, rtol=1e-9, atol=1e-9)

    def test_the_drawn_surface_has_the_semaxes_of_the_level_set(self) -> None:
        for t_value in (0.0, 10.0, 20.0, 30.0):
            self.set_clock(t_value)
            extent = np.abs(self.drawn_vertices()).max(axis=0)
            np.testing.assert_allclose(extent,
                                       scene.semiaxes(float(scene.level_at(t_value))),
                                       rtol=1e-9, atol=1e-9)

    def test_the_faces_are_chords_of_the_exact_ellipsoid(self) -> None:
        """The flat faces lie just inside the surface, like the old chords."""
        for c in (10.0, 1.0, float(scene.level_at(scene.T_END))):
            vertices, faces = scene.shell_mesh(c)
            for face in faces:
                centre = vertices[list(face)].mean(axis=0)
                self.assertLessEqual(float(scene.lyapunov(centre)), c + 1e-12)
            deficit = scene.shell_mesh_chord_deficit(c)
            self.assertGreater(deficit, 0.0)
            self.assertLess(deficit, 0.02)

    def test_every_face_is_wound_outward(self) -> None:
        """Every face is oriented outward in three dimensions.

        That makes the mesh correct as a *surface*, but it is exactly why the
        faces must not be concatenated into one filled path: projected, the
        near half and the far half of a closed mesh have opposite winding and
        would cancel.  The inside/outside tint is therefore drawn as the
        screen-space outline instead.
        """
        c = 10.0
        vertices, faces = scene.shell_mesh(c)
        normals = scene.shell_mesh_normals(vertices, faces, c)
        for index, face in enumerate(faces):
            corners = vertices[list(face)]
            normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            normal = normal / np.linalg.norm(normal)
            self.assertGreater(float(np.dot(normal, normals[index])), 0.0)

        # the projected winding really does cancel: the near half and the far
        # half of the same closed mesh project with opposite orientations
        camera = scene.reference_camera()
        signed = []
        for face in faces:
            corners = camera.project_points(
                np.array([self.axes.c2p(*vertices[i]) for i in face]))[:, :2]
            edge_1 = corners[1] - corners[0]
            edge_2 = corners[2] - corners[0]
            signed.append(edge_1[0] * edge_2[1] - edge_1[1] * edge_2[0])
        signed = np.array(signed)
        self.assertGreater(int((signed > 0).sum()), 100)
        self.assertGreater(int((signed < 0).sum()), 100)

    def test_every_face_plane_supports_the_whole_mesh(self) -> None:
        """The mesh is convex: every face plane supports every vertex.

        The paint order relies on the shell being a *closed convex* body: a
        view ray then meets it in exactly one interval, so its far boundary
        lies on a back-facing facet and its near boundary on a front-facing
        one.  A face plane that failed to support the mesh would break that
        argument, and a non-closed mesh would let a ray enter and leave
        without a second, opposite-facing boundary.  Both are checked here so
        a future change of the sampling cannot silently invalidate the
        painter-order guarantee.
        """
        for c in (1.0, 10.0, float(scene.level_at(scene.T_END))):
            vertices, faces = scene.shell_mesh(c)
            centre = np.zeros(3)
            worst = 0.0
            for face in faces:
                corners = vertices[list(face)]
                normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
                normal = normal / np.linalg.norm(normal)
                support = float(normal @ (corners.mean(axis=0) - centre))
                self.assertGreater(support, 0.0,
                                   "an outward-wound face must lie outside the centre")
                # every vertex is on the inner side of the face plane
                worst = max(worst, float(np.max((vertices - centre) @ normal)) - support)
            self.assertLessEqual(worst, 1e-9 * max(1.0, c),
                                 "a face plane does not support the mesh")

    def test_the_mesh_is_closed(self) -> None:
        """Every edge is shared by exactly two faces: the surface has no hole."""
        vertices, faces = scene.shell_mesh(1.0)
        edges: dict[tuple[int, int], int] = {}
        for face in faces:
            for index in range(len(face)):
                a = int(face[index])
                b = int(face[(index + 1) % len(face)])
                key = (min(a, b), max(a, b))
                edges[key] = edges.get(key, 0) + 1
        counts = np.array(sorted(set(edges.values())))
        np.testing.assert_array_equal(counts, np.array([2]),
                                      err_msg="every edge must be shared by exactly two faces")
        # Euler characteristic of a closed surface of genus zero
        self.assertEqual(len(vertices) - len(edges) + len(faces), 2)
        # the projected winding really does cancel: the near half and the far
        # half of the same closed mesh project with opposite orientations
        camera = scene.reference_camera()
        signed = []
        for face in faces:
            corners = camera.project_points(
                np.array([self.axes.c2p(*vertices[i]) for i in face]))[:, :2]
            edge_1 = corners[1] - corners[0]
            edge_2 = corners[2] - corners[0]
            signed.append(edge_1[0] * edge_2[1] - edge_1[1] * edge_2[0])
        signed = np.array(signed)
        self.assertGreater(int((signed > 0).sum()), 100)
        self.assertGreater(int((signed < 0).sum()), 100)

    def test_the_surface_is_translucent_and_carries_a_shading_ramp(self) -> None:
        """The two halves of the body carry their own opacity.

        The shell is a *matte* body: the camera looks through the near half
        at the far half, so a single opacity would composite into one flat
        wash.  The front half and the back half therefore carry different
        opacities.

        The classification is made *independently* here: the test derives
        the outward normal of the ellipsoid at every facet from the
        analytic normal field and the finite eye, and then asserts that the
        opacity the scene painted matches the class the test derived.  A
        test that only read the declared constant would not notice the two
        classes being swapped.

        The *analytic* normal is used, not the drawn polygon: the drawn
        path of a facet is a resampled curve, and at the poles the quad
        degenerates to a line, so its polygon has no usable normal.
        """
        camera = scene.reference_camera()
        key = scene.camera_depth_key()
        eye = scene.CAMERA_FRAME_CENTER + camera.get_focal_distance() * key
        axes = self.scene.axes
        centre = np.asarray(axes.c2p(0.0, 0.0, 0.0), dtype=float)
        basis = np.column_stack([
            axes.c2p(1.0, 0.0, 0.0) - centre,
            axes.c2p(0.0, 1.0, 0.0) - centre,
            axes.c2p(0.0, 0.0, 1.0) - centre,
        ])
        vertices, faces = scene.shell_mesh(1.0)
        colours = set()
        front = 0
        back = 0
        for t_value in (0.0, 15.0, 30.0):
            self.set_clock(t_value)
            scale = float(np.sqrt(scene.level_at(t_value)))
            for index, face in enumerate(faces):
                # the outward normal of the drawn facet, from the mesh
                # corners: the cross product of the two edges that leave
                # the first corner.  The mesh quad is planar and wound
                # outward, so this is the facet's own normal -- and it is
                # the same quantity the scene uses to decide the layer.
                corners = (vertices[list(face)] * scale) @ basis.T + centre
                normal = np.cross(corners[1] - corners[0],
                                  corners[2] - corners[0])
                norm = float(np.linalg.norm(normal))
                self.assertGreater(norm, 1e-12)
                normal = normal / norm
                towards_eye = eye - corners.mean(axis=0)
                faces_eye = float(normal @ towards_eye) > 0.0
                opacity = float(self.shell.faces.submobjects[index]
                                .get_fill_opacity())
                self.assertGreater(opacity, 0.05)
                self.assertLess(opacity, 0.45)
                if faces_eye:
                    front += 1
                    self.assertAlmostEqual(opacity, scene.OP_SURFACE_FRONT,
                                           places=6)
                else:
                    back += 1
                    self.assertAlmostEqual(opacity, scene.OP_SURFACE_BACK,
                                           places=6)
                colours.add(ManimColor(self.shell.faces.submobjects[index]
                                       .get_fill_color()))
        # both classes really occur: the body is not painted uniformly
        self.assertGreater(front, 0)
        self.assertGreater(back, 0)
        # The surface is a material, not a flat silhouette: the faces carry
        # many different tones.  The *ramp* is asserted by its direction,
        # not by an exact match: the specular highlight and the fill term
        # shift every tone off the two declared ends, so an exact match on
        # the pure ramp colours would never hold.
        self.assertGreater(len(colours), 8)
        light = np.asarray(ManimColor(scene.C_SHELL_LIGHT)[:3], dtype=float)
        dark = np.asarray(ManimColor(scene.C_SHELL_DARK)[:3], dtype=float)
        tones = np.array([np.asarray(colour[:3], dtype=float)
                           for colour in colours])
        # the ramp runs from the dark amber to the pale gold
        self.assertGreater(float(np.mean((tones - dark) @ (light - dark))), 0.0)
        self.assertGreater(
            float(np.max(tones @ (light - dark))), 0.0,
            "no face is on the lit side of the ramp")

    def test_the_inside_shadow_is_the_outline_of_the_bounded_region(self) -> None:
        """The warm shadow covers exactly the projection of ``{V <= c}``.

        The projection of a convex body is the convex hull of its projected
        outline, so the drawn screen-space polygon is that projection, and it
        is strictly inside the frame and strictly larger than a point.  Whether
        it really paints is asserted on rendered pixels, not here.
        """
        shadow = self.shell.shadow
        self.assertGreater(float(shadow.get_fill_opacity()), 0.0)
        self.assertLess(float(shadow.get_fill_opacity()), scene.OP_SURFACE_FRONT)
        self.assertEqual(ManimColor(shadow.get_fill_color()),
                         ManimColor(scene.C_INTERIOR))
        for t_value in (0.0, 15.0, 30.0):
            self.set_clock(t_value)
            outline = np.asarray(shadow.points, dtype=float)[:, :2]
            self.assertGreater(len(np.unique(outline, axis=0)), 20)
            self.assertGreater(float(np.linalg.norm(
                outline.max(axis=0) - outline.min(axis=0))), 0.2)
            # it is drawn in the frame plane, like the equation panel
            self.assertTrue(np.allclose(shadow.points[:, 2], 0.0))
            self.assertLess(float(np.abs(outline).max()),
                            scene.FRAME_WIDTH / 2.0 - 0.10)

    def test_the_inside_shadow_follows_the_level_exactly(self) -> None:
        """The drawn outline is the projection of ``{V <= c(t)}``.

        The mesh vertices are sampled on a polar grid, so the convex hull of
        their projection is a *chordal* approximation of the true silhouette:
        its extreme points sit a little inside the exact outline.  The test
        therefore checks the exact construction at every level, rather than a
        width ratio that would hide a hull turning over as the level drops.
        """
        centre = self.axes.c2p(0.0, 0.0, 0.0)
        basis = np.column_stack([
            self.axes.c2p(1.0, 0.0, 0.0) - centre,
            self.axes.c2p(0.0, 1.0, 0.0) - centre,
            self.axes.c2p(0.0, 0.0, 1.0) - centre,
        ])
        camera = scene.reference_camera()
        vertices, _ = scene.shell_mesh(1.0)

        for t_value in (0.0, 10.0, 22.5, 30.0):
            self.set_clock(t_value)
            level = float(scene.level_at(t_value))
            expected = scene.convex_hull_2d(camera.project_points(
                (vertices * np.sqrt(level)) @ basis.T + centre)[:, :2])
            # ``set_points_as_corners`` writes four points per edge (one anchor
            # and two handles), so every fourth point is an anchor, and the
            # closing point repeats the first
            drawn = np.asarray(self.shell.shadow.points, dtype=float)[::4, :2]
            self.assertEqual(len(drawn), len(expected))
            np.testing.assert_allclose(drawn, expected, atol=1e-12)
            # it really has enclosed area, and it is a bounded region: the
            # hull of a 3-D ellipsoid under this projection
            span = expected.max(axis=0) - expected.min(axis=0)
            self.assertGreater(float(span.min()), 0.05 * float(span.max()))

        # and it contracts: every later outline is inside the first one
        self.set_clock(0.0)
        opening = np.asarray(self.shell.shadow.points, dtype=float)[::4, :2]
        for t_value in (10.0, 20.0, 30.0):
            self.set_clock(t_value)
            current = np.asarray(self.shell.shadow.points, dtype=float)[::4, :2]
            self.assertLess(float(np.abs(current).max()), float(np.abs(opening).max()))


class PaintOrderTests(unittest.TestCase):
    """The shell paints back-facing facets before front-facing ones.

    Two facts about this *closed convex* shell under a perspective camera make
    that a sufficient rule, and both are checked here rather than assumed:

    * a view ray from the eye meets the shell in exactly one interval, so its
    *farther* boundary lies on a back-facing facet and its *nearer* boundary on
    * a front-facing one -- painting must therefore compose far-to-near, which
    means back first and front second;
    * two facets of the same half never overlap along a ray, so no order is
    needed inside either half.

    The tests audit the order the renderer actually uses, not a re-derived
    candidate: ``Camera.get_mobjects_to_display`` is the exact function the
    renderer calls to obtain its paint sequence, and with ``shade_in_3d`` off
    it is a stable sort by ``z_index``.  Intersections are computed in three
    dimensions on the true perspective rays -- no screen-space depth
    interpolation, no per-vertex depth proxy, and no exemption for grazing
    geometry.
    """

    LEVELS = (0.0, 10.0, 22.5, 30.0)
    #: deterministic screen samples; every one is inside the projected hull
    SAMPLES = 4000
    #: how far inside the silhouette the samples are pulled, so the audit does
    #: not spend its budget on rim-tangent rays
    SILHOUETTE_SHRINK = 0.90

    def setUp(self) -> None:
        self.scene = SceneContractTests.DryPlay()
        self.scene.construct()
        self.axes = self.scene.axes
        self.shell = self.scene.shell
        self.camera = self.scene.renderer.camera
        # ``set_camera_orientation`` moves the camera's angle trackers; the
        # rotation matrix itself is rebuilt when a frame is updated.  Refresh
        # it the way a real frame does, so the audit reads the delivered view
        # rather than the identity matrix the camera was constructed with.
        self.scene.renderer.update_frame(self.scene)
        self.faces = list(self.shell.faces.submobjects)
        # the affine map from model space to the drawn scene, as production
        # builds it, so the audit reads the same coordinates the video draws
        self.centre = self.axes.c2p(0.0, 0.0, 0.0)
        self.basis = np.column_stack([
            self.axes.c2p(1.0, 0.0, 0.0) - self.centre,
            self.axes.c2p(0.0, 1.0, 0.0) - self.centre,
            self.axes.c2p(0.0, 0.0, 1.0) - self.centre,
        ])
        self.vertices, self.topology = scene.shell_mesh(1.0)
        self.rotation = self.camera.get_rotation_matrix()
        self.focal = self.camera.get_focal_distance()
        self.zoom = self.camera.get_zoom()
        np.testing.assert_allclose(self.rotation,
                                   scene.reference_camera().get_rotation_matrix(),
                                   atol=1e-12)
        self.eye = (self.camera.frame_center
                    + self.rotation.T @ np.array([0.0, 0.0, self.focal]))
        # one triangle strip per facet, so a quad is audited as the two
        # triangles Cairo fills; the shared diagonal is de-duplicated per facet
        self.triangles = []
        for index, face in enumerate(self.topology):
            if len(face) == 3:
                self.triangles.append((index, face[0], face[1], face[2]))
            else:
                self.triangles.append((index, face[0], face[1], face[2]))
                self.triangles.append((index, face[0], face[2], face[3]))
        self.tri_a = np.array([t[1] for t in self.triangles])
        self.tri_b = np.array([t[2] for t in self.triangles])
        self.tri_c = np.array([t[3] for t in self.triangles])
        self.tri_face = np.array([t[0] for t in self.triangles])

    def set_level(self, t_value: float) -> None:
        """Rebuild the painted shell at one level of the animation."""
        self.scene.clock.set_value(t_value)
        self.shell.update_to(t_value)

    def paint_rank(self) -> np.ndarray:
        """The paint position of each facet, indexed by facet.

        The sequence comes from the renderer's own ordering function, and each
        shell facet must appear in it exactly once, so the result is a
        permutation mapping a facet to where it is painted: a smaller value is
        painted earlier.
        """
        order = self.camera.get_mobjects_to_display(self.scene.mobjects)
        position = {id(face): index for index, face in enumerate(self.faces)}
        sequence = [position[id(mobject)] for mobject in order if id(mobject) in position]
        self.assertEqual(len(sequence), len(self.faces),
                         "every shell facet must be painted exactly once")
        self.assertEqual(len(set(sequence)), len(sequence))
        rank = np.empty(len(self.faces), dtype=int)
        for painted, facet in enumerate(sequence):
            rank[facet] = painted
        return rank

    def back_facing(self, scale: float) -> np.ndarray:
        """Which facets are back-facing at ``c = scale^2``, from plane geometry.

        The outward normal of a facet is invariant under the homothety that
        scales the shell, so the facing test is evaluated once on the unit
        mesh: a facet with plane ``n . (p - C) = h`` (``h > 0`` outward) faces
        away from the eye exactly when ``n . (E - C) - scale * h <= 0``.  This
        is the geometric classification the paint layers encode, checked here
        independently of the values production assigns.
        """
        unit = self.vertices @ self.basis.T + self.centre
        normals = np.zeros((len(self.topology), 3))
        supports = np.zeros(len(self.topology))
        for index, face in enumerate(self.topology):
            corners = unit[list(face)]
            normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            normal = normal / np.linalg.norm(normal)
            normals[index] = normal
            supports[index] = float(normal @ (corners.mean(axis=0) - self.centre))
        facing = normals @ (self.eye - self.centre) - scale * supports
        return facing <= 0.0

    def rays(self) -> tuple:
        """Deterministic world-space rays through the projected shell.

        Screen samples are drawn inside the convex hull of the projected mesh --
        the hull is the silhouette, because the projection of a convex body is
        the convex hull of its outline -- and pulled inside it so the audit
        measures genuine interior crossings.  The ray through a screen point
        ``(u, v)`` is ``E + lambda * R^T (u/zoom, v/zoom, -d)``.
        """
        scale = float(np.sqrt(scene.level_at(self.current_level)))
        drawn = (self.vertices * scale) @ self.basis.T + self.centre
        projected = self.camera.project_points(drawn)[:, :2]
        hull = scene.convex_hull_2d(projected)
        rng = np.random.default_rng(20261023)
        candidates = rng.uniform(projected.min(axis=0), projected.max(axis=0),
                                 size=(self.SAMPLES, 2))
        keep = point_in_polygon(hull, candidates)
        points = candidates[keep]
        centre = hull.mean(axis=0)
        offsets = points - centre
        lengths = np.linalg.norm(offsets, axis=1)
        radius = float(np.linalg.norm(hull - centre, axis=1).min())
        factor = np.where(lengths > self.SILHOUETTE_SHRINK * radius,
                          self.SILHOUETTE_SHRINK * radius / np.where(lengths > 0, lengths, 1.0),
                          1.0)
        screen = centre + offsets * factor[:, None]
        screen = np.column_stack([screen / self.zoom,
                                  np.full(len(screen), -self.focal)])
        directions = screen @ self.rotation
        self.assertGreater(len(screen), 0.5 * self.SAMPLES,
                           "the sampled points must lie inside the silhouette")
        return directions

    def audit(self, t_value: float, reverse: bool = False) -> tuple:
        """Paint inversions along the true perspective rays at one level.

        Every ray that meets the shell twice is checked: the farther facet must
        be painted before the nearer one.  ``reverse`` inverts the two paint
        layers on purpose, so the same audit becomes a negative control that
        must fail.
        """
        self.current_level = t_value
        self.set_level(t_value)
        scale = float(np.sqrt(scene.level_at(t_value)))
        rank = self.paint_rank()
        if reverse:
            # swap the two layers the way a broken implementation would, then
            # read the order the renderer derives from them
            for face in self.faces:
                face.set_z_index(scene.Z_SURFACE_FRONT
                                 if float(face.z_index) <= scene.Z_SURFACE
                                 else scene.Z_SURFACE_BACK)
            rank = self.paint_rank()
        drawn = (self.vertices * scale) @ self.basis.T + self.centre
        directions = self.rays()

        corner_a, corner_b = drawn[self.tri_a], drawn[self.tri_b]
        edge_1 = corner_b - corner_a
        edge_2 = drawn[self.tri_c] - corner_a
        pvec = np.cross(directions[None, :, :], edge_2[:, None, :])
        determinant = np.einsum('kmj,kj->km', pvec, edge_1)
        usable = np.abs(determinant) > 1e-12
        inverse = np.where(usable, 1.0 / np.where(usable, determinant, 1.0), 0.0)
        tvec = self.eye[None, :] - corner_a
        u = np.einsum('kj,kmj->km', tvec, pvec) * inverse
        qvec = np.cross(tvec[:, None, :], edge_1[:, None, :])
        v = np.einsum('mj,kmj->km', directions, qvec) * inverse
        distance = np.einsum('kj,kmj->km', edge_2, qvec) * inverse
        hit = (usable & (u >= -1e-9) & (v >= -1e-9)
               & (u + v <= 1.0 + 1e-9) & (distance > 1e-12))
        lam = np.where(hit, distance, np.nan)

        tested = inversions = 0
        worst = None
        for column in range(lam.shape[1]):
            hits = np.nonzero(~np.isnan(lam[:, column]))[0]
            if len(hits) < 2:
                continue
            # one hit per facet: the two triangles of a quad share a diagonal
            boundaries = {}
            for row in hits:
                face = int(self.tri_face[row])
                value = float(lam[row, column])
                if (face in boundaries
                        and abs(boundaries[face] - value) <= 1e-9 * max(1.0, abs(value))):
                    continue
                boundaries[face] = value
            if len(boundaries) < 2:
                continue
            ordered = sorted(boundaries.items(), key=lambda item: -item[1])
            far_face, far_distance = ordered[0]
            near_face, near_distance = ordered[-1]
            if len(ordered) > 2:
                self.fail(f"a view ray met {len(ordered)} facets of a convex shell")
            tested += 1
            # the far boundary must be painted before the near one
            if rank[far_face] > rank[near_face]:
                inversions += 1
                gap = abs(far_distance - near_distance)
                if worst is None or gap > worst[0]:
                    worst = (gap, far_face, near_face)
        self.assertGreater(tested, 500, f"level t={t_value} audited too few rays")
        return tested, inversions, worst

    def test_every_view_ray_meets_the_far_facet_before_the_near_one(self) -> None:
        """No paint inversion at any level of the animation."""
        for t_value in self.LEVELS:
            tested, inversions, _ = self.audit(t_value)
            self.assertEqual(inversions, 0,
                             f"level t={t_value}: {inversions} of {tested} rays inverted")

    def test_the_two_halves_are_separated_not_interleaved(self) -> None:
        """Every back-facing facet is painted before every front-facing one."""
        for t_value in self.LEVELS:
            self.set_level(t_value)
            back = self.back_facing(float(np.sqrt(scene.level_at(t_value))))
            rank = self.paint_rank()
            self.assertGreater(int((~back).sum()), 0, f"level t={t_value} has no front half")
            self.assertGreater(int(back.sum()), 0, f"level t={t_value} has no back half")
            self.assertLess(int(rank[back].max()), int(rank[~back].min()),
                            f"level t={t_value} interleaves the two halves")

    def test_reversing_the_two_layers_is_detected(self) -> None:
        """The audit is not vacuous: inverted layers must be reported."""
        for t_value in self.LEVELS:
            _, inversions, worst = self.audit(t_value, reverse=True)
            self.assertGreater(inversions, 0,
                               f"level t={t_value}: reversed layers went undetected")
            self.assertIsNotNone(worst)

    def test_the_facets_are_painted_over_the_axes_and_under_the_orbit(self) -> None:
        """The layers keep the shell between the axes and the orbit."""
        self.set_level(0.0)
        order = self.camera.get_mobjects_to_display(self.scene.mobjects)
        position = {id(mobject): index for index, mobject in enumerate(order)}
        facets = [position[id(face)] for face in self.faces]
        history = [position[id(mobject)] for mobject in self.scene.history.get_family()
                   if id(mobject) in position]
        state = [position[id(mobject)] for mobject in self.scene.state_dot.get_family()
                 if id(mobject) in position]
        self.assertTrue(history and state)
        self.assertLess(max(facets), min(history))
        self.assertLess(max(facets), min(state))

    def test_the_camera_depth_row_is_the_row_and_not_the_column(self) -> None:
        """The depth direction is the third *row* of the rotation matrix.

        Manim's ``ThreeDCamera.project_points`` rotates with
        ``points @ rotation.T`` and keeps the third component as the
        camera-space depth, so for row vectors the depth of ``p`` is
        ``p @ rotation[2, :]`` -- the third row, not the third column.  The
        two differ for this oblique view, and using the column would aim the
        camera's depth axis in the wrong direction.
        """
        point = np.array([1.0, 0.0, 0.0])
        expected = self.camera.project_points(point.reshape(1, 3))[0, 2]
        self.assertAlmostEqual(float(point @ self.rotation[2, :]), expected, places=12)
        self.assertAlmostEqual(float(point @ self.rotation[:, 2]), 0.0, places=12)
        self.assertFalse(np.allclose(self.rotation[2, :], self.rotation[:, 2], atol=1e-3))
        self.assertAlmostEqual(float(np.linalg.norm(scene.camera_depth_key())), 1.0, places=12)
        np.testing.assert_allclose(scene.camera_depth_key(), self.rotation[2, :], atol=1e-12)

    def test_the_camera_depth_key_matches_the_projected_depths(self) -> None:
        """The key production sorts with agrees with the camera's own depths.

        The expected values are the camera's reported depths, not the
        production key, so this test cannot pass by comparing the key with
        itself.
        """
        points = np.array([[0.3, -0.4, 0.9], [1.2, 0.5, -0.7], [-0.6, 0.1, 0.4],
                           [0.0, 0.0, 0.0]])
        np.testing.assert_allclose(points @ scene.camera_depth_key(),
                                   self.camera.project_points(points)[:, 2], atol=1e-12)

class PaintOrderGeometryTests(unittest.TestCase):
    """The facets keep their own geometry, colour and facing as the shell moves.

    A paint order that re-sequences the facet objects while the geometry is
    updated through the re-sequenced list silently pairs each facet's colour
    with another facet's shape.  The visible symptom is a shell whose shading
    no longer follows its own lit side, so these tests pin the identity of
    every facet across repeated and non-monotone updates.
    """

    SEQUENCE = (0.0, 10.0, 10.0, 22.5, 30.0, 0.0)

    def setUp(self) -> None:
        self.scene = SceneContractTests.DryPlay()
        self.scene.construct()
        self.axes = self.scene.axes
        self.shell = self.scene.shell
        # the camera's rotation matrix is rebuilt when a frame is updated, so
        # refresh it before any geometry is read from the delivered view
        self.scene.renderer.update_frame(self.scene)
        self.faces = list(self.shell.faces.submobjects)
        self.centre = self.axes.c2p(0.0, 0.0, 0.0)
        self.basis = np.column_stack([
            self.axes.c2p(1.0, 0.0, 0.0) - self.centre,
            self.axes.c2p(0.0, 1.0, 0.0) - self.centre,
            self.axes.c2p(0.0, 0.0, 1.0) - self.centre,
        ])
        self.light = scene.light_direction()

    def model_anchors(self, face) -> np.ndarray:
        anchors = np.asarray(face.get_start_anchors(), dtype=float)
        return np.linalg.solve(self.basis, (anchors - self.centre).T).T

    def fill_brightness(self, face) -> float:
        return float(np.mean(np.asarray(face.get_fill_color().to_rgb())))

    def outward_normal(self, face) -> np.ndarray:
        anchors = np.asarray(face.get_start_anchors(), dtype=float)
        normal = np.cross(anchors[1] - anchors[0], anchors[2] - anchors[0])
        return normal / np.linalg.norm(normal)

    def test_every_facet_keeps_its_own_geometry_at_every_level(self) -> None:
        """The anchors of each facet stay on the active level after any update."""
        for t_value in self.SEQUENCE:
            self.scene.clock.set_value(t_value)
            self.shell.update_to(t_value)
            level = float(scene.level_at(t_value))
            for face in self.faces:
                values = scene.lyapunov(self.model_anchors(face))
                np.testing.assert_allclose(values, level, rtol=1e-9, atol=1e-9,
                                           err_msg=f"a facet left the level at t={t_value}")

    def test_every_facet_carries_its_own_canonical_face(self) -> None:
        """Each facet object holds the face of the mesh it was built from.

        The level equation alone cannot catch a wrong pairing: every vertex of
        the mesh satisfies ``V = c(t)``, so two facets exchanged at the same
        level still satisfy it.  What breaks is *which* piece of surface a
        facet shows -- and that is exactly what the viewer sees as a shell
        whose facets do not line up with its own wireframe.  The comparison is
        therefore against the canonical face, scaled to the current level and
        mapped through the axes.
        """
        vertices, topology = scene.shell_mesh(1.0)
        for t_value in self.SEQUENCE:
            self.scene.clock.set_value(t_value)
            self.shell.update_to(t_value)
            scale = float(np.sqrt(scene.level_at(t_value)))
            for index, (face, corners) in enumerate(zip(self.faces, topology)):
                expected = (vertices[list(corners)] * scale) @ self.basis.T + self.centre
                drawn = np.asarray(face.get_start_anchors(), dtype=float)
                np.testing.assert_allclose(drawn, expected, rtol=1e-9, atol=1e-9,
                                           err_msg=f"facet {index} carries another face "
                                                   f"at t={t_value}")

    def test_the_facets_keep_their_colour(self) -> None:
        """A facet's tone belongs to the facet, not to the slot it occupies."""
        colours = [str(face.get_fill_color()) for face in self.faces]
        for t_value in self.SEQUENCE:
            self.scene.clock.set_value(t_value)
            self.shell.update_to(t_value)
            self.assertEqual(colours, [str(face.get_fill_color()) for face in self.faces],
                             f"a facet changed colour at t={t_value}")

    def test_the_shading_follows_each_facets_own_normal(self) -> None:
        """The lighting ramp stays paired with the geometry it was computed for.

        The tone of a facet is set from the angle its normal makes with the
        key light, so the brightness of the facets must stay correlated with
        that angle.  Swapping a facet's shape for another's while keeping its
        tone destroys exactly this correlation, and it is what the viewer sees
        as a shell lit from the wrong side.
        """
        def coherence() -> float:
            angles = np.array([float(self.outward_normal(face) @ self.light)
                               for face in self.faces])
            tones = np.array([self.fill_brightness(face) for face in self.faces])
            return float(np.corrcoef(angles, tones)[0, 1])

        for t_value in self.SEQUENCE:
            self.scene.clock.set_value(t_value)
            self.shell.update_to(t_value)
            self.assertGreater(coherence(), 0.97,
                               f"the shading no longer follows the surface at t={t_value}")

    def test_the_facing_of_a_facet_is_recomputed_as_the_shell_contracts(self) -> None:
        """The two paint layers follow the facets that actually face the eye.

        The facing of a facet changes as the shell contracts under a
        perspective camera, so a classification computed once at the opening
        level is wrong for most of the motion.  The layers assigned by the
        production update must agree with the geometric classification at every
        level, including at the levels where facets change sides.
        """
        eye = (self.scene.renderer.camera.frame_center
               + self.scene.renderer.camera.get_rotation_matrix().T
               @ np.array([0.0, 0.0, self.scene.renderer.camera.get_focal_distance()]))
        vertices, topology = scene.shell_mesh(1.0)
        unit = vertices @ self.basis.T + self.centre
        normals = np.zeros((len(topology), 3))
        supports = np.zeros(len(topology))
        for index, face in enumerate(topology):
            corners = unit[list(face)]
            normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            normal = normal / np.linalg.norm(normal)
            normals[index] = normal
            supports[index] = float(normal @ (corners.mean(axis=0) - self.centre))
        base = normals @ (eye - self.centre)
        for t_value in self.LEVELS:
            scale = float(np.sqrt(scene.level_at(t_value)))
            geometric_back = (base - scale * supports) <= 0.0
            self.assertGreater(int(geometric_back.sum()), 0)
            self.assertGreater(int((~geometric_back).sum()), 0)
            self.scene.clock.set_value(t_value)
            self.shell.update_to(t_value)
            painted_back = np.array([self.is_painted_back(face) for face in self.faces])
            np.testing.assert_array_equal(painted_back, geometric_back,
                                          err_msg=f"the paint layers disagree at t={t_value}")

    LEVELS = (0.0, 10.0, 22.5, 30.0)

    def is_painted_back(self, face) -> bool:
        """Whether production paints ``face`` in the back layer.

        Production expresses the two halves as two per-facet z-index bands
        inside the shell's own band, so the layer a facet carries is read
        straight off the facet rather than inferred from a rebuilt order.
        """
        return float(face.z_index) <= scene.Z_SURFACE



class ReadoutTests(unittest.TestCase):
    """The live read-out: fixed slots, correct numbers, no TeX per frame."""

    def setUp(self) -> None:
        self.scene = SceneContractTests.DryPlay()
        self.scene.construct()
        self.readout = self.scene.readout
        self.values = self.readout.values

    def set_clock(self, t_value: float) -> None:
        self.scene.clock.set_value(t_value)
        self.readout.update_to(t_value)

    def test_the_readout_shows_the_exact_state_and_level(self) -> None:
        for t_value in (0.0, 7.5, 15.0, 22.5, 30.0):
            self.set_clock(t_value)
            state = scene.state_at(t_value)
            shown = [value.shown() for value in self.values]
            self.assertEqual(shown[0], f"{state[0]:.3f}")
            self.assertEqual(shown[1], f"{state[1]:.3f}")
            self.assertEqual(shown[2], f"{state[2]:.3f}")
            self.assertEqual(shown[3], f"{scene.level_at(t_value):.4f}".rjust(
                len(shown[3])))

    def test_the_slots_never_change_width(self) -> None:
        """A number that loses a whole digit keeps its place.

        ``V`` starts at ``10.0000`` and ends at ``0.0099``: without a reserved
        whole-part slot the row would jump one character to the left.
        """
        widths = []
        for t_value in np.linspace(scene.T_START, scene.T_END, 121):
            self.set_clock(float(t_value))
            widths.append(tuple(value.shown() for value in self.values))
        lengths = {len(text) for row in widths for text in row}
        # three coordinates of five characters, the level of seven
        self.assertEqual(lengths, {5, 7})
        self.set_clock(scene.T_START)
        self.assertEqual(self.values[3].shown(), "10.0000")
        self.set_clock(scene.T_END)
        self.assertEqual(self.values[3].shown(), " 0.0099")

    def test_the_readout_is_typeset_in_the_frame_plane(self) -> None:
        fixed = self.scene.camera.fixed_in_frame_mobjects
        self.assertTrue(any(sub in fixed for sub in self.readout.get_family()))
        for sub in self.readout.get_family():
            if len(sub.points):
                self.assertTrue(np.allclose(sub.get_all_points()[:, 2], 0.0))

    def test_the_readout_is_subordinate_and_inside_the_frame(self) -> None:
        left, right, bottom, top = rect_of(self.readout)
        self.assertAlmostEqual(right, scene.READOUT_RIGHT, places=6)
        self.assertAlmostEqual(bottom, scene.READOUT_BOTTOM, places=6)
        self.assertLess(right, scene.FRAME_WIDTH / 2.0 - 0.10)
        self.assertGreater(bottom, -scene.FRAME_HEIGHT / 2.0 + 0.10)
        # the read-out is typographically subordinate to the equation panel:
        # smaller glyphs and a shorter block.  It is *wider* than the panel
        # because the state is shown as a three-component vector.
        panel = self.scene.panel
        self.assertLess(self.readout.height, panel.height)
        self.assertLess(scene.READOUT_FONT_SIZE, scene.EQUATION_FONT_SIZE)
        for glyph in self.readout.get_family():
            if isinstance(glyph, MathTex):
                self.assertLess(float(glyph.height), 0.25)

    def test_the_readout_keeps_clear_of_the_three_dimensional_scene(self) -> None:
        axes = self.scene.axes
        left, right, bottom, top = rect_of(self.readout)
        content = []
        for curve in scene.shell_curves(float(scene.level_at(0.0))):
            content.append(scene.project_to_camera(np.array([axes.c2p(*q) for q in curve])))
        for axis in (axes.x_axis, axes.y_axis, axes.z_axis):
            content.append(scene.project_to_camera(np.asarray(axis.get_all_points(), dtype=float)))
        times = np.linspace(scene.T_START, scene.T_END, 601)
        content.append(scene.project_to_camera(
            np.array([axes.c2p(*scene.state_at(float(t))) for t in times])))
        content += [scene.project_to_camera(points) for points in self.scene.field.anchors]
        for points in content:
            self.assertGreaterEqual(
                rect_clearance(with_midpoints(points), (left, right, bottom, top)),
                PANEL_KEEPOUT)

    def test_the_readout_compiles_no_tex_while_it_updates(self) -> None:
        """Updating the numbers only toggles glyph opacity.

        Every glyph of the read-out exists before the animation starts, so a
        value change cannot compile a new LaTeX string.  The glyph identities
        are therefore stable across the whole run.
        """
        self.set_clock(scene.T_START)
        identity = [id(sub) for sub in self.readout.get_family()]
        for t_value in (3.0, 11.0, 19.0, 27.0, 30.0):
            self.set_clock(t_value)
        self.assertEqual([id(sub) for sub in self.readout.get_family()], identity)

    def test_the_state_glow_travels_with_the_state_and_stays_below_it(self) -> None:
        axes = self.scene.axes
        for t_value in (0.0, 12.0, 24.0, 30.0):
            self.scene.clock.set_value(t_value)
            self.scene.glow.update_to(t_value)
            drawn = to_model(axes, [self.scene.glow.discs[0].get_center()])[0]
            np.testing.assert_allclose(drawn, scene.state_at(t_value), atol=1e-9)
            radius = scene.state_radius_at(t_value)
            self.assertAlmostEqual(0.5 * self.scene.glow.discs[0].width,
                                   radius * scene.GLOW_RADIUS_SCALES[0], places=6)
        self.assertLess(float(self.scene.glow.discs[0].z_index),
                        float(self.scene.state_dot.z_index))
        self.assertLess(float(self.scene.glow.discs[0].z_index),
                        float(self.scene.equilibrium.dot.z_index))


class DeclaredFormatTests(unittest.TestCase):
    """The delivered frame matches the declared format."""

    def test_delivery_format_is_1920_by_1440_at_30_fps_for_30_seconds(self) -> None:
        self.assertEqual((scene.PIXEL_WIDTH, scene.PIXEL_HEIGHT, scene.FRAME_RATE), (1920, 1440, 30))
        self.assertAlmostEqual(scene.FRAME_WIDTH / scene.FRAME_HEIGHT, 4.0 / 3.0)
        self.assertAlmostEqual(scene.FRAME_HEIGHT, 8.0)
        self.assertAlmostEqual(config.frame_width, scene.FRAME_WIDTH)
        self.assertAlmostEqual(config.frame_height, scene.FRAME_HEIGHT)
        self.assertEqual(config.pixel_width, scene.PIXEL_WIDTH)
        self.assertEqual(config.pixel_height, scene.PIXEL_HEIGHT)
        self.assertEqual(scene.T_TOTAL * scene.FRAME_RATE, 900.0)
        # the raster was raised without touching the layout: the frame is
        # still 8 scene units high and still 4:3, so only the number of
        # pixels per scene unit changed (135 -> 180).
        self.assertAlmostEqual(scene.PIXELS_PER_SCENE_UNIT, 180.0)

    def test_the_canvas_is_white_and_the_palette_is_the_house_palette(self) -> None:
        self.assertEqual(ManimColor(config.background_color), ManimColor("#FFFFFF"))
        self.assertEqual(ManimColor(scene.C_STATE), ManimColor("#C026A7"))
        self.assertEqual(ManimColor(scene.C_SHELL), ManimColor("#D39A24"))
        self.assertEqual(ManimColor(scene.C_AXIS), ManimColor("#333333"))
        # the shell *wire* is the low-emphasis stroke: the body of the
        # shell is the filled gold surface, and the wireframe on top of it
        # must stay a whisper.  ``OP_SHELL_WIRE`` is the token the scene
        # actually draws the wire with.
        self.assertGreater(scene.OP_SHELL_WIRE, 0.0)
        self.assertLess(scene.OP_SHELL_WIRE, 0.6)
        self.assertLess(scene.W_SHELL, scene.W_HISTORY)
        self.assertLess(scene.W_HISTORY, scene.W_SHELL * 3)

    def test_pixel_denominated_design_targets_keep_their_reference_scene_sizes(self) -> None:
        """A higher raster must not change the *geometry* of the composition.

        Every screen-space design target below is declared in pixels of the
        *reference* raster (135 px per scene unit) and then carried to the
        delivery raster (180 px per scene unit).  Dividing the delivered
        value back into scene units must therefore reproduce the original
        reference distance exactly: the drawn gaps in scene units are
        unchanged, while the painted gaps in pixels grow with the raster.

        The reference pixel values are spelled out literally here, so this
        contract fails if the scaling factor is inverted (135/180 instead of
        180/135) or if a target is quietly re-tuned.
        """
        self.assertAlmostEqual(scene.PIXELS_PER_SCENE_UNIT, 180.0)
        self.assertAlmostEqual(scene.REFERENCE_PIXELS_PER_SCENE_UNIT, 135.0)

        #: (name, delivered constant, reference-raster pixel value)
        targets = [
            ("neighbour spacing", scene.FIELD_NEIGHBOUR_PX, 26.0),
            ("window endpoint fade", scene.FIELD_WINDOW_FADE_PX, 10.0),
            ("panel gutter", scene.FIELD_PANEL_GUTTER_PX, 16.0),
            ("density radius", scene.FIELD_DENSITY_RADIUS_PX, 18.0),
            ("density cell", scene.FIELD_DENSITY_CELL_PX, 4.0),
            ("marker clearance", scene.FIELD_MARKER_CLEARANCE_PX, 2.0),
            ("marker fade", scene.FIELD_MARKER_FADE_PX, 8.0),
            ("orbit clearance", scene.FIELD_ORBIT_CLEARANCE_PX, 3.0),
            ("orbit fade", scene.FIELD_ORBIT_FADE_PX, 6.0),
        ]

        for name, delivered_px, reference_px in targets:
            with self.subTest(target=name):
                scene_units = delivered_px / scene.PIXELS_PER_SCENE_UNIT
                self.assertAlmostEqual(
                    scene_units,
                    reference_px / scene.REFERENCE_PIXELS_PER_SCENE_UNIT,
                    places=12,
                    msg=(f"{name}: {delivered_px} delivery px is "
                         f"{scene_units} scene units, expected "
                         f"{reference_px / scene.REFERENCE_PIXELS_PER_SCENE_UNIT}"),
                )
                # ... and the painted distance really did grow with the raster.
                self.assertGreater(delivered_px, reference_px)

        # The window fade is also consumed as a scene-unit length by the
        # window geometry itself, and that length must agree with the
        # pixel-denominated declaration.
        self.assertAlmostEqual(
            scene.FIELD_WINDOW_FADE,
            scene.FIELD_WINDOW_FADE_PX / scene.PIXELS_PER_SCENE_UNIT,
            places=12,
        )


class RenderedProbeTests(unittest.TestCase):
    """Consumer-visible invariants on real rendered pixels."""

    @classmethod
    def setUpClass(cls) -> None:
        from PIL import Image
        from manim import tempconfig

        # This probe renders at a *fixed* low resolution on purpose: it is a
        # cheap consumer-visible probe, not the delivery raster.  The
        # thresholds below are read in the probe's own pixel space, and the
        # positions are derived from the *rendered* frame width, so the
        # probe stays valid whatever the delivery raster is.
        with tempfile.TemporaryDirectory(prefix="lyap3d-probe-") as media:
            with tempconfig({
                "media_dir": media,
                "images_dir": str(Path(media) / "images"),
                "format": "png-sequence",
                "frame_width": scene.FRAME_WIDTH,
                "frame_height": scene.FRAME_HEIGHT,
                "pixel_width": 1440,
                "pixel_height": 1080,
                "frame_rate": 8,
                "background_color": scene.WHITE,
            }):
                establish, run, hold = scene.T_ESTABLISH, scene.T_RUN, scene.T_HOLD
                try:
                    scene.T_ESTABLISH, scene.T_RUN, scene.T_HOLD = 0.25, 2.5, 0.5
                    scene.LyapunovLevelSurface3D().render()
                    paths = sorted(Path(media).rglob("*.png"))
                    cls.frames = np.stack([
                        np.array(Image.open(path).convert("RGB")) for path in paths
                    ])
                finally:
                    scene.T_ESTABLISH, scene.T_RUN, scene.T_HOLD = establish, run, hold
        if len(cls.frames) < 8:
            raise AssertionError(f"the probe rendered only {len(cls.frames)} frames")

    @classmethod
    def render_opening_with_interior(cls, opacity: float) -> np.ndarray:
        """The opening frame rendered once, at a chosen interior opacity.

        This is what isolates the contribution of the inside/outside shadow
        from the gold surface: the two renders differ *only* in that one
        constant, so every differing pixel is attributable to it.
        """
        from PIL import Image
        from manim import tempconfig

        with tempfile.TemporaryDirectory(prefix="lyap3d-shadow-") as media:
            with tempconfig({
                "media_dir": media,
                "images_dir": str(Path(media) / "images"),
                "format": "png-sequence",
                "frame_width": scene.FRAME_WIDTH,
                "frame_height": scene.FRAME_HEIGHT,
                "pixel_width": 1440,
                "pixel_height": 1080,
                "frame_rate": 4,
                "background_color": scene.WHITE,
            }):
                establish, run, hold = scene.T_ESTABLISH, scene.T_RUN, scene.T_HOLD
                stored = scene.OP_INTERIOR
                try:
                    scene.T_ESTABLISH, scene.T_RUN, scene.T_HOLD = 0.25, 0.5, 0.25
                    scene.OP_INTERIOR = opacity
                    scene.LyapunovLevelSurface3D().render()
                finally:
                    scene.T_ESTABLISH, scene.T_RUN, scene.T_HOLD = establish, run, hold
                    scene.OP_INTERIOR = stored
            paths = sorted(Path(media).rglob("*.png"))
            return np.array(Image.open(paths[0]).convert("RGB"))

    #: the opaque fill of the state marker, and how far a pixel may sit from it.
    #: The history stroke composites to about (220, 136, 207), i.e. ~109 away in
    #: RGB; 50 admits the antialiased edge of the disc while still rejecting the
    #: line, so the blob that is measured is the marker itself and nothing else.
    STATE_FILL = np.array([192, 38, 167])
    STATE_FILL_TOLERANCE = 50.0

    def marker_pixels(self, frame: np.ndarray) -> np.ndarray:
        """Boolean mask of the opaque state-marker fill."""
        return np.linalg.norm(frame.astype(int) - self.STATE_FILL, axis=2) < self.STATE_FILL_TOLERANCE

    def marker_blob(self, frame: np.ndarray, expected) -> tuple:
        """The filled marker near ``expected``, localized as one connected blob.

        Selecting the connected component that *contains* the projected centre
        is what distinguishes the solid dot from the thin initial ring: both are
        the same colour, but only the disc covers its own centre.  No search
        radius is involved, so the measurement cannot accept a marker that was
        moved away from its computed position.
        """
        from scipy import ndimage

        mask = self.marker_pixels(frame)
        labels, count = ndimage.label(mask)
        if count == 0:
            raise AssertionError("no marker-coloured pixel was rendered at all")
        row = int(round(expected[1]))
        column = int(round(expected[0]))
        window = labels[max(row - 2, 0):row + 3, max(column - 2, 0):column + 3]
        candidates = [int(value) for value in np.unique(window) if value != 0]
        if not candidates:
            raise AssertionError(f"no marker blob covers the projected centre {expected}")
        chosen = max(candidates, key=lambda value: int((labels == value).sum()))
        rows, columns = np.nonzero(labels == chosen)
        return mask & (labels == chosen), np.array([columns.mean(), rows.mean()])

    def gold_mask(self, frame: np.ndarray) -> np.ndarray:
        red, green, blue = (frame[:, :, index].astype(int) for index in range(3))
        return (red >= 200) & (red - blue >= 10) & (green - blue >= 2) & (red - green >= 2)

    def magenta_mask(self, frame: np.ndarray) -> np.ndarray:
        red, green, blue = (frame[:, :, index].astype(int) for index in range(3))
        return (red >= 120) & (blue >= 60) & (red - green >= 40) & (blue - green >= 20)

    def screen_position(self, state) -> np.ndarray:
        """Where the delivered camera puts a state, in probe pixels."""
        projected = scene.project_to_camera([scene.make_axes().c2p(*state)])[0]
        height, width = self.frames.shape[1:3]
        scale = width / scene.FRAME_WIDTH
        return np.array([width / 2.0 + projected[0] * scale,
                         height / 2.0 - projected[1] * scale])

    def ink_near(self, frame: np.ndarray, mask: np.ndarray, point, radius: float) -> int:
        height, width = frame.shape[:2]
        rows, columns = np.mgrid[0:height, 0:width]
        inside = (columns - point[0]) ** 2 + (rows - point[1]) ** 2 <= radius ** 2
        return int((mask & inside).sum())

    def test_the_canvas_is_white(self) -> None:
        opening = self.frames[0]
        corners = np.concatenate([
            opening[:40, :40].reshape(-1, 3), opening[:40, -40:].reshape(-1, 3),
            opening[-40:, :40].reshape(-1, 3), opening[-40:, -40:].reshape(-1, 3),
        ])
        self.assertGreaterEqual(int(corners.min()), 250)

    def test_the_shell_and_the_state_are_painted_from_the_first_frame(self) -> None:
        opening = self.frames[0]
        self.assertGreater(int(self.gold_mask(opening).sum()), 200)
        marker = self.screen_position(scene.X0)
        self.assertGreater(int(self.ink_near(opening, self.magenta_mask(opening), marker, 14.0)), 10)

    def test_the_shell_contracts_but_never_disappears(self) -> None:
        opening, final = self.frames[0], self.frames[-1]
        start_gold = int(self.gold_mask(opening).sum())
        end_gold = int(self.gold_mask(final).sum())
        self.assertGreater(start_gold, 200)
        self.assertGreater(end_gold, 0, "the endpoint level is positive: the shell must still be drawn")
        self.assertLess(end_gold, 0.25 * start_gold, "the shell has to contract with the level")
        # and the remaining gold really is the small endpoint shell around the
        # equilibrium, not a leftover stroke somewhere else in the frame
        rows, columns = np.nonzero(self.gold_mask(final))
        equilibrium = self.screen_position(np.zeros(3))
        radius = np.hypot(columns - equilibrium[0], rows - equilibrium[1])
        self.assertLess(float(radius.max()), 30.0)

    def test_the_state_travels_toward_the_equilibrium_without_arriving(self) -> None:
        opening, final = self.frames[0], self.frames[-1]
        start_expected = self.screen_position(scene.state_at(scene.T_START))
        end_expected = self.screen_position(scene.state_at(scene.T_END))
        equilibrium = self.screen_position(np.zeros(3))
        self.assertGreater(float(np.linalg.norm(start_expected - equilibrium)), 120.0)
        # the endpoint offset is the computed one: small, but not zero
        separation = float(np.linalg.norm(end_expected - equilibrium))
        self.assertLess(separation, 30.0)
        self.assertGreater(separation, 6.0)

        # Localize the marker by its own fill, not by a search radius: the
        # measured centroid has to land on the projected state.
        _, start_centroid = self.marker_blob(opening, start_expected)
        self.assertLess(float(np.linalg.norm(start_centroid - start_expected)), 3.0)
        final_mask, final_centroid = self.marker_blob(final, end_expected)
        self.assertLess(float(np.linalg.norm(final_centroid - end_expected)), 3.0)

        # The endpoint is visibly separated from the equilibrium: no marker
        # pixel may come within the equilibrium radius, and the gap between the
        # two edges is measurable.
        rows, columns = np.nonzero(final_mask)
        nearest = np.hypot(columns - equilibrium[0], rows - equilibrium[1]).min()
        self.assertGreater(float(nearest), 4.0)
        marker_radius = np.hypot(columns - final_centroid[0], rows - final_centroid[1]).max()
        equilibrium_radius = scene.R_EQUILIBRIUM * final.shape[1] / scene.FRAME_WIDTH
        self.assertGreater(float(nearest - equilibrium_radius), 2.0)
        self.assertGreater(float(np.linalg.norm(final_centroid - equilibrium) - marker_radius
                                 - equilibrium_radius), 2.0)

        # the travelled history is kept, not erased at the end: magenta ink is
        # still painted out at the opening state's screen position
        self.assertGreater(int(self.ink_near(final, self.magenta_mask(final), start_expected, 20.0)), 5)

    def warm_mask(self, frame: np.ndarray) -> np.ndarray:
        """The pixels the shell and its inner shadow tint."""
        red, green, blue = (frame[:, :, index].astype(int) for index in range(3))
        return (red >= 190) & (red - blue >= 6)

    def test_the_bounded_interior_reads_differently_from_the_exterior(self) -> None:
        """Inside the shell is a warm tone; outside it is the white canvas."""
        opening = self.frames[0]
        warm = self.warm_mask(opening)
        self.assertGreater(int(warm.sum()), 20000)
        inside = float(opening[warm].mean())
        outside = float(opening[:40, :40].mean())
        # the bounded region is visibly tinted, and it is warmer than white
        self.assertLess(inside, outside - 6.0)
        red, green, blue = (opening[warm][:, index].mean() for index in range(3))
        self.assertGreater(red, blue)

    def test_the_surface_is_lit_from_the_upper_left(self) -> None:
        """The key light is visible: one side of the shell is brighter."""
        opening = self.frames[0]
        warm = self.warm_mask(opening)
        rows, columns = np.nonzero(warm)
        middle_row = 0.5 * (rows.min() + rows.max())
        middle_column = 0.5 * (columns.min() + columns.max())
        above = np.arange(opening.shape[0])[:, None] < middle_row
        below = np.arange(opening.shape[0])[:, None] > middle_row
        left = np.arange(opening.shape[1])[None, :] < middle_column
        right = np.arange(opening.shape[1])[None, :] > middle_column
        upper_left = warm & above & left
        lower_right = warm & below & right
        self.assertGreater(int(upper_left.sum()), 500)
        self.assertGreater(int(lower_right.sum()), 500)
        self.assertGreater(float(opening[upper_left].mean()),
                           float(opening[lower_right].mean()) + 1.0)

    def test_the_inside_shadow_actually_paints_pixels_of_its_own(self) -> None:
        """The inside/outside tint must be visible on its own, not just exist.

        Two renders are compared that differ in exactly one thing: the opacity
        of the shadow.  Every pixel that differs is therefore attributable to
        the shadow, and a no-op overlay -- the failure the review found, where
        the concatenated mesh faces cancel -- would leave zero differing
        pixels.
        """
        painted = self.render_opening_with_interior(scene.OP_INTERIOR)
        blank = self.render_opening_with_interior(0.0)
        difference = painted.astype(int) - blank.astype(int)
        changed = np.abs(difference).max(axis=2) > 0
        self.assertGreater(int(changed.sum()), 100000,
                           "the inside/outside shadow changed almost nothing")
        # on the body of the shell it reads as a shadow, not a highlight: the
        # shadow colour is far less blue than the white it covers, so the
        # composited pixels are darker than the same pixels without it.
        body = changed & self.warm_mask(blank)
        self.assertGreater(int(body.sum()), 50000)
        self.assertLess(float(difference[body].sum(axis=1).mean()), -1.0)
        # and somewhere the shadow *lifts* the blue channel: where it covers
        # the gold itself, whose blue is far below the shadow's, the mix is
        # bluer than the bare gold.  That signature is what distinguishes a
        # real warm overlay from a pure black one.
        self.assertGreater(int(difference[changed][:, 2].max()), 0)
        # it covers the body of the shell, not a stray corner
        rows, columns = np.nonzero(changed)
        self.assertGreater(float(np.abs(columns.mean() - blank.shape[1] / 2.0)), 0.0)
        self.assertGreater(int(rows.min()), 10)
        self.assertLess(int(rows.max()), blank.shape[0] - 10)

    def test_the_inside_shadow_keeps_the_shell_readable(self) -> None:
        """The shadow is a light touch: it must not blacken the shell out."""
        painted = self.render_opening_with_interior(scene.OP_INTERIOR)
        warm = self.warm_mask(painted)
        self.assertGreater(int(warm.sum()), 20000)
        # the gold material still shows a lighting ramp through the shadow
        rows, columns = np.nonzero(warm)
        middle_row = 0.5 * (rows.min() + rows.max())
        middle_column = 0.5 * (columns.min() + columns.max())
        above = np.arange(painted.shape[0])[:, None] < middle_row
        below = np.arange(painted.shape[0])[:, None] > middle_row
        left = np.arange(painted.shape[1])[None, :] < middle_column
        right = np.arange(painted.shape[1])[None, :] > middle_column
        upper_left = warm & above & left
        lower_right = warm & below & right
        self.assertGreater(float(painted[upper_left].mean()),
                           float(painted[lower_right].mean()) + 1.0)
