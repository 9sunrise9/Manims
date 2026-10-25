"""Minimal mathematical and behavioral contracts for the 3D redesign."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np
from manim import DEGREES, ThreeDCamera, ThreeDScene
from numpy.testing import assert_allclose

import autonomous_coordinate_linearization_3d as scene
from autonomous_coordinate_linearization_3d.model import (
    A,
    AXIS_SPANS,
    TRAJECTORY_AMPLITUDES,
    TRAJECTORY_DIRECTIONS,
)


def load_scene_module():
    """Load ``scene.py`` through the same file-based loader the CLI uses."""
    scene_path = Path(__file__).with_name("scene.py")
    spec = importlib.util.spec_from_file_location("scene", scene_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    added_path = str(scene_path.parent.absolute())
    sys.path.insert(0, added_path)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(added_path)
    return module


def build_dry_scene(scene_module):
    """Construct the scene without rendering, recording every animation."""
    from manim.animation.animation import prepare_animation

    class DryScene(scene_module.AutonomousCoordinateLinearization3D):
        def __init__(self):
            super().__init__()
            self.records = []
            self.waits = []
            self.clock_trace = []
        def play(self, *animations, **kwargs):
            prepared = [prepare_animation(animation) for animation in animations]
            for animation in prepared:
                animation._setup_scene(self)
                animation.begin()
                animation.interpolate(1.0)
                animation.finish()
            self.update_mobjects(0.0)
            self.records.append((prepared, kwargs))
            self.clock_trace.append(float(self.clock.get_value()))

        def wait(self, duration=1.0, **kwargs):
            self.waits.append(duration)
            self.update_mobjects(0.0)

    rendered = DryScene()
    rendered.construct()
    return rendered


class ConjugationTests(unittest.TestCase):
    """The physical field is exactly conjugate to ``zdot = -z``."""

    STATES = np.array([
        [0.0, 0.0, 0.0],
        [1.0, -2.0, 3.0],
        [-0.7, 0.4, -1.2],
        [1.3, -0.8, 0.25],
    ])

    def test_matrix_is_minus_identity(self):
        assert_allclose(A, -np.eye(3), rtol=0.0, atol=0.0)

    def test_phi_and_inverse_are_mutual_on_fixed_states(self):
        expected_z = scene.phi(self.STATES)
        assert_allclose(scene.phi_inv(expected_z), self.STATES,
                        rtol=0.0, atol=1e-14)

    def test_physical_field_is_the_exact_pushforward_of_minus_identity(self):
        states = self.STATES
        lhs = np.einsum("nij,nj->ni", scene.D_phi(states),
                        scene.autonomous_rhs(states))
        rhs = -scene.phi(states)
        assert_allclose(lhs, rhs, rtol=0.0, atol=1e-12)

    def test_physical_field_matches_the_stated_closed_form(self):
        x1, x2, x3 = self.STATES.T
        expected = np.stack((-x1, -x2 + x1 ** 2,
                             -x3 + 2.0 * x1 * (x2 + x1 ** 2)), axis=-1)
        assert_allclose(scene.autonomous_rhs(self.STATES), expected,
                        rtol=0.0, atol=1e-14)


class ChartHomotopyTests(unittest.TestCase):
    """The same globally invertible H_s joins identity to Phi."""

    def test_endpoints_and_inverse_hold(self):
        states = np.array([[0.0, 0.0, 0.0], [1.0, -2.0, 3.0],
                           [-0.7, 0.4, -1.2]])
        assert_allclose(scene.H_s(states, 0.0), states, rtol=0.0, atol=0.0)
        assert_allclose(scene.H_s(states, 1.0), scene.phi(states),
                        rtol=0.0, atol=1e-14)
        for s in (0.0, 0.19, 0.5, 0.83, 1.0):
            assert_allclose(scene.H_s_inv(scene.H_s(states, s), s), states,
                            rtol=0.0, atol=2e-13)

    def test_panel_field_is_the_frozen_chart_pushforward(self):
        states = np.array([[0.0, 0.0, 0.0], [1.0, -2.0, 3.0],
                           [-0.7, 0.4, -1.2]])
        for s in (0.0, 0.19, 0.5, 0.83, 1.0):
            expected = np.einsum("nij,nj->ni", scene.D_H_s(states, s),
                                 scene.autonomous_rhs(states))
            assert_allclose(scene.panel_state_rhs(s, states), expected,
                            rtol=0.0, atol=1e-12)
        assert_allclose(scene.panel_state_rhs(1.0, states), -scene.phi(states),
                        rtol=0.0, atol=1e-12)
        assert_allclose(scene.panel_state_rhs(0.0, states),
                        scene.autonomous_rhs(states), rtol=0.0, atol=1e-12)


class ExactSolutionTests(unittest.TestCase):
    """The four orbits are the exact closed-form solution of ``zdot = -z``."""

    TIMES = (0.0, 0.37, 1.0, 2.55, 6.0)

    def test_directions_are_distinct_and_amplitudes_positive(self):
        """Every direction is its own exact ray; positive amplitudes only."""
        self.assertEqual(TRAJECTORY_DIRECTIONS.shape, (4, 3))
        for first in range(4):
            for second in range(first + 1, 4):
                cross = np.cross(TRAJECTORY_DIRECTIONS[first],
                                 TRAJECTORY_DIRECTIONS[second])
                self.assertGreater(
                    float(np.linalg.norm(cross)), 1e-12,
                    "two design directions must not share a ray")
        # Every direction must carry a non-zero z1, so every physical orbit
        # is a parabola rather than a straight line.
        self.assertTrue(np.all(np.abs(TRAJECTORY_DIRECTIONS[:, 0]) > 0.0))
        self.assertTrue(np.all(TRAJECTORY_AMPLITUDES > 0.0))

    def test_design_states_are_the_exact_radial_solution(self):
        for t in self.TIMES:
            z = np.asarray(scene.trajectory_z_states(t), dtype=float)
            expected = (TRAJECTORY_AMPLITUDES[:, None]
                        * TRAJECTORY_DIRECTIONS * np.exp(-t))
            assert_allclose(z, expected, rtol=0.0, atol=1e-14)

    def test_physical_states_are_the_inverse_images_of_the_design_states(self):
        for t in self.TIMES:
            z = np.asarray(scene.trajectory_z_states(t), dtype=float)
            x = np.asarray(scene.trajectory_x_states(t), dtype=float)
            assert_allclose(x, scene.phi_inv(z), rtol=0.0, atol=1e-13)

    def test_initial_physical_states_use_the_amplitudes(self):
        x0 = np.asarray(scene.trajectory_x_states(0.0), dtype=float)
        expected = scene.phi_inv(TRAJECTORY_AMPLITUDES[:, None]
                                 * TRAJECTORY_DIRECTIONS)
        assert_allclose(x0, expected, rtol=0.0, atol=1e-14)
        # At unit amplitude the physical starts are exact.
        unit = scene.phi_inv(TRAJECTORY_DIRECTIONS)
        assert_allclose(unit, np.array([[1.0, -2.0, 3.0],
                                        [-1.0, 0.0, 3.0],
                                        [2.0, -4.0, -2.0],
                                        [1.0, 0.0, -3.0]]),
                        rtol=0.0, atol=1e-14)

    def test_every_design_orbit_is_a_straight_ray(self):
        times = np.linspace(0.0, 6.0, 61)
        z = np.asarray(scene.trajectory_z_states(times), dtype=float)
        self.assertEqual(z.shape, (4, 61, 3))
        for index in range(4):
            deltas = np.diff(z[index], axis=0)
            crosses = np.linalg.norm(np.cross(deltas[:-1], deltas[1:]), axis=1)
            self.assertLess(float(crosses.max()), 1e-12,
                            f"design orbit {index} is not a straight ray")

    def test_design_rays_are_pairwise_distinct(self):
        directions = TRAJECTORY_AMPLITUDES[:, None] * TRAJECTORY_DIRECTIONS
        for first in range(4):
            for second in range(first + 1, 4):
                cross = np.linalg.norm(np.cross(directions[first],
                                                directions[second]))
                self.assertGreater(float(cross), 1e-12,
                                   "two design rays share a direction")

    def test_every_physical_orbit_is_curved(self):
        times = np.linspace(0.0, 6.0, 61)
        x = np.asarray(scene.trajectory_x_states(times), dtype=float)
        for index in range(4):
            deltas = np.diff(x[index], axis=0)
            crosses = np.linalg.norm(np.cross(deltas[:-1], deltas[1:]), axis=1)
            self.assertGreater(float(crosses.max()), 1e-6,
                               f"physical orbit {index} is not curved")

    def test_sampled_paths_run_over_the_full_model_time_window(self):
        samples = np.asarray(scene.trajectory_path_samples(), dtype=float)
        self.assertEqual(samples.shape, (4, 1201, 3))
        times = np.linspace(0.0, 6.0, 1201)
        expected = scene.trajectory_x_states(times)
        assert_allclose(samples, expected, rtol=0.0, atol=1e-12)

    def test_mapped_geometry_uses_one_chart(self):
        samples = np.asarray(scene.trajectory_path_samples(), dtype=float)
        for s in (0.0, 0.5, 1.0):
            mapped = np.asarray(scene.mapped_trajectories(s), dtype=float)
            assert_allclose(mapped, scene.H_s(samples, s), rtol=0.0, atol=1e-13)
            markers = np.asarray(scene.mapped_markers(s, 0.7), dtype=float)
            assert_allclose(markers,
                            scene.H_s(scene.trajectory_x_states(0.7), s),
                            rtol=0.0, atol=1e-13)
        grid = scene.mapped_grid(0.5)
        for source, mapped in zip(scene.grid_sources(), grid):
            assert_allclose(mapped, scene.H_s(source, 0.5), rtol=0.0, atol=1e-13)


class SceneShapeTests(unittest.TestCase):
    """The delivered scene keeps its declared frame, layers and timeline."""

    @classmethod
    def setUpClass(cls):
        cls.module = load_scene_module()
        cls.rendered = build_dry_scene(cls.module)

    def test_frame_is_three_by_two(self):
        module = self.module
        self.assertEqual(module.PIXEL_WIDTH, 1800)
        self.assertEqual(module.PIXEL_HEIGHT, 1200)
        self.assertEqual(module.FRAME_RATE, 30)
        # The camera frame must be 3:2 too, not just the raster.
        self.assertAlmostEqual(
            module.reference_camera().frame_width
            / module.reference_camera().frame_height,
            1800.0 / 1200.0, delta=1e-9)

    def test_the_delivered_projection_is_orthographic(self):
        """A straight design ray must project to a straight image segment."""
        module = self.module
        times = np.linspace(0.0, 6.0, 41)
        z = np.asarray(scene.trajectory_z_states(times), dtype=float)
        for index in range(4):
            pixels = module.chart_to_subpixel(z[index])
            deltas = np.diff(pixels, axis=0)
            # Collinearity of consecutive image segments: the 2-D cross
            # product of consecutive deltas must vanish.
            crosses = np.abs(deltas[:-1, 0] * deltas[1:, 1]
                             - deltas[:-1, 1] * deltas[1:, 0])
            scale = float(np.linalg.norm(deltas, axis=1).max())
            self.assertLess(
                float(crosses.max()) / max(scale * scale, 1.0), 1e-12,
                f"design ray {index} is bent by the projection")

    def test_the_projection_inverse_stays_finite(self):
        module = self.module
        points = np.array([[0.7, -0.4, 1.3], [-1.2, 0.9, -0.6]])
        pixels = module.project_to_subpixel(points)
        for point, pixel in zip(points, pixels):
            depth = module.scene_depth(point)
            lifted = module.screen_to_scene(pixel[None, :], depth)[0]
            self.assertTrue(np.all(np.isfinite(lifted)))
            assert_allclose(lifted, point, rtol=0.0, atol=1e-6)

    def test_the_display_scale_is_uniform(self):
        module = self.module
        scale = np.asarray(module.SCENE_SCALE, dtype=float)
        self.assertEqual(scale.shape, ())
        self.assertGreater(float(scale), 0.0)

    def test_the_grid_is_a_three_face_room_with_one_equal_source_step(self):
        """The background must be a regular floor plus two rear walls.

        The plane offsets, the lattice step and the line extents are
        decoupled: the lattice and the span reach far past the viewport,
        so the projected grid fills the whole frame, while the three
        faces still meet at one common corner.
        """
        sources = scene.grid_sources()
        corner = scene.GRID_PLANE_OFFSET
        low, high = scene.GRID_LOW, scene.GRID_HIGH
        levels = np.asarray(scene.GRID_INDEX_VALUES[0], dtype=float)
        self.assertEqual(len(levels), scene.GRID_LEVELS)
        # One equal step on every axis, spanning the declared source range.
        for values in scene.GRID_INDEX_VALUES:
            diffs = np.diff(np.asarray(values, dtype=float))
            assert_allclose(diffs, np.full(len(diffs), scene.GRID_STEP),
                            rtol=0.0, atol=1e-12)
            self.assertAlmostEqual(float(values[0]), low, delta=1e-9)
            self.assertAlmostEqual(float(values[-1]), high, delta=1e-9)
        # The lattice contains both the origin and the corner exactly.
        self.assertAlmostEqual(
            float(levels[np.abs(levels).argmin()]), 0.0, delta=1e-12)
        self.assertAlmostEqual(
            float(levels[np.abs(levels - corner).argmin()]), corner,
            delta=1e-12)
        # Both ends of the span reach far past the corner, so the
        # projected grid bleeds past the raster border instead of ending
        # inside the frame.
        self.assertLess(low, corner - 10.0)
        self.assertGreater(high, corner + 10.0)
        # Only the three negative faces are drawn: every line varies in
        # exactly one axis over the full source span, one fixed coordinate
        # is the plane offset, and the other fixed coordinate is a lattice
        # value.
        for source in sources:
            start, end = np.asarray(source[0]), np.asarray(source[-1])
            fixed = [axis for axis in range(3)
                     if abs(float(start[axis] - end[axis])) < 1e-12]
            self.assertEqual(len(fixed), 2,
                             "a grid line must vary in exactly one axis")
            varying = [axis for axis in range(3) if axis not in fixed][0]
            self.assertAlmostEqual(float(start[varying]), low, delta=1e-9)
            self.assertAlmostEqual(float(end[varying]), high, delta=1e-9)
            self.assertTrue(
                any(abs(float(start[axis]) - corner) < 1e-12
                    for axis in fixed),
                "every grid line must lie in one of the three faces")
            for axis in fixed:
                values = np.asarray(scene.GRID_INDEX_VALUES[axis])
                self.assertAlmostEqual(
                    float(values[np.abs(values - start[axis]).argmin()]),
                    float(start[axis]), delta=1e-12,
                    msg="a grid coordinate must be a lattice value")
        # Three faces of ``n`` lines per direction, with the three shared
        # corner lines emitted once each: ``6 n - 3`` polylines in total.
        self.assertEqual(len(sources), 6 * scene.GRID_LEVELS - 3)

    def test_the_camera_shows_three_distinct_axis_directions(self):
        """The shot must be genuinely three-dimensional, not edge-on."""
        module = self.module
        camera = module.reference_camera()
        origin = camera.points_to_subpixel_coords(None, np.zeros((1, 3)))[0]
        directions = []
        for axis in np.eye(3):
            pixel = camera.points_to_subpixel_coords(None, axis[None, :])[0]
            vector = pixel - origin
            directions.append(vector / np.linalg.norm(vector))
        for first in range(3):
            for second in range(first + 1, 3):
                cosine = abs(float(directions[first] @ directions[second]))
                separation = float(np.degrees(np.arccos(min(1.0, cosine))))
                self.assertGreater(
                    separation, 25.0,
                    "two coordinate axes must not share a screen line")
        # No tetrahedral direction may be seen end-on.
        view = camera.get_rotation_matrix()[2, :]
        view = view / np.linalg.norm(view)
        cosines = np.abs(TRAJECTORY_DIRECTIONS @ view) / np.sqrt(3.0)
        smallest = float(np.degrees(np.arccos(min(1.0, float(cosines.max())))))
        self.assertGreater(smallest, 12.0,
                           "a design ray is almost end-on to the camera")

    def test_the_opening_grid_is_static_and_deforms_only_in_the_morph(self):
        """At ``s = 0`` the chart is the identity, so the room must not move."""
        source = np.asarray(scene.grid_sources()[0], dtype=float)
        assert_allclose(np.asarray(scene.mapped_grid(0.0)[0], dtype=float),
                        source, rtol=0.0, atol=1e-14)
        module = self.module
        module.set_camera_zoom(0.0)
        opening = module.chart_to_subpixel(source)
        midpoint = module.chart_to_subpixel(scene.mapped_grid(0.5)[0])
        self.assertGreater(float(np.abs(midpoint - opening).max()), 1.0,
                           "the room must visibly deform during the morph")

    def test_no_vector_field_or_streamline_layer_is_built(self):
        """The scene must not draw a field or a streamline layer.

        The two endpoint system panels are now part of the scene, so the
        "no panel" clause no longer applies; the no-field and
        no-streamline clauses still do.
        """
        rendered = self.rendered
        names = [name.lower() for name in dir(rendered)]
        for forbidden in ("readout", "field", "streamline", "flow"):
            self.assertFalse(
                any(forbidden in name for name in names),
                f"the scene must not build a {forbidden} layer")

    def test_the_scene_draws_four_complete_paths_and_four_markers(self):
        rendered = self.rendered
        self.assertEqual(len(rendered.paths), 4)
        self.assertEqual(len(rendered.markers), 4)
        self.assertEqual(len(rendered.grid_lines), len(scene.grid_sources()))
        self.assertEqual(len(rendered.axis_lines), 3)
        self.assertEqual(len(rendered.axis_heads), 3)
        self.assertEqual(len(rendered.x_labels), 3)
        expected = np.asarray(scene.mapped_trajectories(1.0), dtype=float)
        for index, path in enumerate(rendered.paths):
            drawn = np.array(path.get_anchors())
            vertices = self.module.chart_to_scene(expected[index])
            for vertex in (vertices[0], vertices[-1]):
                self.assertLess(
                    float(np.min(np.linalg.norm(drawn - vertex, axis=1))), 1e-8,
                    f"path {index} must span the whole orbit")
        for index, marker in enumerate(rendered.markers):
            expected_center = self.module.chart_to_scene(
                np.asarray(scene.mapped_markers(1.0,
                                                self.module.T_Z_MODEL_END),
                           dtype=float)[index])
            assert_allclose(marker.get_center(), expected_center,
                            rtol=0.0, atol=1e-12)

    def test_the_model_clock_is_frozen_during_the_chart_morph(self):
        rendered = self.rendered
        self.assertEqual(len(rendered.records), 5)
        run_times = [kwargs.get("run_time") for _, kwargs in rendered.records]
        self.assertAlmostEqual(run_times[0], self.module.T_X_RUN)
        self.assertAlmostEqual(run_times[1], self.module.T_CHART_MORPH)
        self.assertAlmostEqual(run_times[2], self.module.MARKER_FADE_SECONDS)
        self.assertAlmostEqual(run_times[3], self.module.MARKER_FADE_SECONDS)
        # The morph freezes the model clock at the x-run end; the rewind to
        # 0 happens between the two fade animations, never inside a play.
        self.assertAlmostEqual(rendered.clock_trace[0],
                               self.module.T_X_END)
        self.assertAlmostEqual(rendered.clock_trace[1],
                               self.module.T_X_END)
        self.assertAlmostEqual(rendered.clock_trace[2],
                               self.module.T_X_END)

    def test_the_chart_morph_reaches_the_design_chart(self):
        self.assertAlmostEqual(float(self.rendered.chart.get_value()), 1.0)

    def test_the_z_run_starts_from_the_boundary_after_the_marker_reset(self):
        rendered = self.rendered
        self.assertAlmostEqual(float(rendered.marker_fade.get_value()), 1.0,
                               msg="the markers must be visible again")
        # The z run restarts the shared model clock from the boundary: the
        # clock is rewound to 0 between the two fade animations and the z
        # run's span is its own duration, not a continuation of the x run.
        self.assertEqual(rendered.clock_trace[3], 0.0,
                        msg="the model clock must be rewound to 0 before the "
                            "z run starts")
        self.assertAlmostEqual(rendered.clock_trace[4],
                               self.module.T_Z_MODEL_END)
        at_start = np.asarray(scene.mapped_markers(1.0, 0.0), dtype=float)
        at_end = np.asarray(
            scene.mapped_markers(1.0, self.module.T_Z_MODEL_END), dtype=float)
        for index in range(4):
            start_center = self.module.chart_to_scene(at_start[index])
            travel = float(np.linalg.norm(
                self.module.chart_to_scene(at_end[index]) - start_center))
            self.assertGreater(
                travel, 1e-6,
                f"marker {index} must still travel a visible distance")
        # The z run must show a real sweep, not a static blob: every boundary
        # start must sit a visible distance from the frame centre.
        centre = np.array([self.module.PIXEL_WIDTH / 2.0,
                           self.module.PIXEL_HEIGHT / 2.0])
        distances = [
            float(np.linalg.norm(
                self.module.chart_to_subpixel(at_start[index])[0] - centre))
            for index in range(4)
        ]
        self.assertGreater(min(distances), 40.0,
                           msg="every marker must start a visible distance "
                               "from the frame centre")

    def test_axis_spans_are_symmetric(self):
        self.assertEqual(len(AXIS_SPANS), 3)
        for index, (low, high) in enumerate(AXIS_SPANS):
            self.assertAlmostEqual(float(low), -float(high), delta=1e-9,
                                   msg=f"axis {index} must span (-L, +L)")


if __name__ == "__main__":
    unittest.main()
