"""Grid, axis-coincidence, crossfade and replay contracts."""
import unittest
from unittest import mock

import numpy as np
from numpy.testing import assert_allclose
from manim import ValueTracker

import feedback_linearization_3d as scene_module
from feedback_linearization_3d import (
    AXIS_LO, AXIS_HI, AXIS_SPANS, AXIS_SAMPLES,
    NET_STEP, NET_X1_OFFSETS, NET_X2_OFFSETS, NET_X3_OFFSETS,
    NET_X1_SPAN, NET_X2_SPAN, NET_X3_SPAN, NET_SAMPLES,
    NET_COLOR, NET_WIDTH, NET_OPACITY,
    X_AXIS_COLOR, Z_AXIS_COLOR, X_AXIS_GHOST_OPACITY,
    TRAIL_COLORS, TRAIL_WIDTH, TRAIL_OPACITY,
    H_s, H_s_inv, phi, analytic_state, build_trajectory, clip_to_subject,
    chart_to_scene, scene_to_chart,
    net_sources, z_net_sources, axis_source, physical_axis_source,
    make_net, make_z_net, make_frame, make_design_frame,
    make_trajectory_curve, make_state_dot, axis_geometry,
    HIGHLIGHT_SEEDS, PIXELS_PER_SCENE_UNIT,
)


def _identity_runs(points):
    return [np.asarray(points, dtype=float)]


def _identity_reach(points, pad=2.0):
    return True


def _mapping_free():
    """Context manager that turns off screen clipping for net geometry."""
    return mock.patch.multiple(
        scene_module,
        net_visible_runs=_identity_runs,
        _could_reach_raster=_identity_reach)


def _line_points(mobject):
    """Corner points of a polyline, without the duplicated bezier anchors."""
    points = np.asarray(mobject.get_anchors(), dtype=float)
    if len(points) < 2:
        return points
    keep = np.ones(len(points), dtype=bool)
    keep[1:] = np.linalg.norm(np.diff(points, axis=0), axis=1) > 1e-12
    return points[keep]


class GridSourceTests(unittest.TestCase):
    def test_two_planes_with_the_shared_x1_axis_drawn_once(self):
        sources = net_sources()
        self.assertEqual(len(sources), 43)
        for source in sources:
            self.assertEqual(source.shape[1], 3)
            in_x2_plane = np.allclose(source[:, 1], 0.0)
            in_x3_plane = np.allclose(source[:, 2], 0.0)
            self.assertTrue(in_x2_plane or in_x3_plane)
            self.assertGreater(len(source), 100)

    def test_plane_families(self):
        sources = net_sources()
        along_x1_x2 = [s for s in sources
                       if np.allclose(s[:, 1], 0.0)
                       and np.allclose(s[:, 2], s[0, 2])]
        along_x3 = [s for s in sources
                    if np.allclose(s[:, 1], 0.0)
                    and np.allclose(s[:, 0], s[0, 0])]
        along_x1_x3 = [s for s in sources
                       if np.allclose(s[:, 2], 0.0)
                       and np.allclose(s[:, 1], s[0, 1])
                       and not np.allclose(s[:, 1], 0.0)]
        along_x2 = [s for s in sources
                    if np.allclose(s[:, 2], 0.0)
                    and np.allclose(s[:, 0], s[0, 0])]
        self.assertEqual((len(along_x1_x2), len(along_x3),
                          len(along_x1_x3), len(along_x2)),
                         (9, 13, 8, 13))

    def test_step_and_locality(self):
        self.assertEqual(NET_STEP, 1.0)
        self.assertEqual(len(NET_X1_OFFSETS), 13)
        self.assertEqual(len(NET_X3_OFFSETS), 9)
        self.assertEqual(len(NET_X2_OFFSETS), 9)
        for offsets in (NET_X1_OFFSETS, NET_X2_OFFSETS, NET_X3_OFFSETS):
            diffs = np.diff(np.asarray(offsets, dtype=float))
            assert_allclose(diffs, NET_STEP, atol=1e-12)
        self.assertEqual(NET_SAMPLES, 401)
        self.assertEqual(NET_X1_SPAN, (-6.5, 6.5))
        self.assertEqual(NET_X2_SPAN, (-4.5, 4.5))
        self.assertEqual(NET_X3_SPAN, (-4.5, 4.5))

    def test_design_grid_uses_the_same_sources(self):
        self.assertEqual(len(z_net_sources()), len(net_sources()))
        for source, design in zip(net_sources(), z_net_sources()):
            assert_allclose(source, design, atol=0)


class GridMappingTests(unittest.TestCase):
    def test_physical_grid_is_the_homotopy_image_of_the_sources(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        with _mapping_free():
            net = make_net(warp, reveal)
            for s in (0.0, 0.37, 0.8, 1.0):
                warp.set_value(s)
                net.update(0)
                for line, source in zip(net, net.source_lines):
                    assert_allclose(_line_points(line),
                                    chart_to_scene(H_s(source, s)),
                                    atol=1e-12)

    def test_design_grid_is_straight(self):
        reveal = ValueTracker(0.0)
        with _mapping_free():
            znet = make_z_net(reveal)
            reveal.set_value(1.0)
            znet.update(0)
            for line, source in zip(znet, znet.source_lines):
                assert_allclose(_line_points(line), chart_to_scene(source),
                                atol=1e-12)

    def test_source_planes_are_orthogonal_at_the_physical_endpoint(self):
        sources = net_sources()
        warp = ValueTracker(0.0)
        with _mapping_free():
            net = make_net(warp, ValueTracker(0.0))
            net.update(0)
        along_x1 = [line for line, source in zip(net, sources)
                    if np.allclose(source[:, 1], 0.0)
                    and np.allclose(source[:, 2], 0.0)]
        along_x3 = [line for line, source in zip(net, sources)
                    if np.allclose(source[:, 1], 0.0)
                    and np.allclose(source[:, 0], 0.0)]
        along_x2 = [line for line, source in zip(net, sources)
                    if np.allclose(source[:, 2], 0.0)
                    and np.allclose(source[:, 0], 0.0)]
        self.assertEqual((len(along_x1), len(along_x3), len(along_x2)),
                         (1, 1, 1))
        for first, second in ((along_x1[0], along_x3[0]),
                              (along_x1[0], along_x2[0])):
            a = _line_points(first)
            b = _line_points(second)
            tangent_a = a[-1] - a[0]
            tangent_b = b[-1] - b[0]
            cosine = float(tangent_a @ tangent_b) / float(
                np.linalg.norm(tangent_a) * np.linalg.norm(tangent_b))
            self.assertAlmostEqual(cosine, 0.0, places=12)

    def test_grid_style(self):
        self.assertEqual(NET_COLOR.upper(), "#718A9B")
        self.assertLessEqual(NET_WIDTH, 1.2)
        self.assertLessEqual(NET_OPACITY, 0.30)
        reveal = ValueTracker(0.0)
        znet = make_z_net(reveal)
        for line in znet:
            self.assertEqual(line.get_stroke_color().to_hex().upper(),
                             NET_COLOR.upper())


class CrossfadeTests(unittest.TestCase):
    def test_warped_mesh_fades_out_as_the_design_mesh_fades_in(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        net = make_net(warp, reveal)
        znet = make_z_net(reveal)
        for factor, want_net, want_z in ((0.0, NET_OPACITY, 0.0),
                                         (0.5, NET_OPACITY / 2,
                                          NET_OPACITY / 2),
                                         (1.0, 0.0, NET_OPACITY)):
            reveal.set_value(factor)
            net.update(0)
            znet.update(0)
            visible_net = [line for line in net
                           if line.get_stroke_opacity() > 0.0]
            visible_z = [line for line in znet
                         if line.get_stroke_opacity() > 0.0]
            if want_net > 0.0:
                for line in visible_net:
                    self.assertAlmostEqual(line.get_stroke_opacity(),
                                           want_net, places=9)
            else:
                self.assertEqual(visible_net, [])
            if want_z > 0.0:
                for line in visible_z:
                    self.assertAlmostEqual(line.get_stroke_opacity(),
                                           want_z, places=9)
            else:
                self.assertEqual(visible_z, [])


class AxisCoincidenceTests(unittest.TestCase):
    def test_axes_are_the_same_source_line(self):
        for index in range(3):
            assert_allclose(axis_source(index),
                            physical_axis_source(index), atol=0)
            self.assertEqual(axis_source(index).shape, (AXIS_SAMPLES, 3))

    def test_x2_and_x3_coincide_exactly_with_their_design_axes_at_s1(self):
        warp = ValueTracker(1.0)
        reveal = ValueTracker(0.0)
        frame = make_frame(warp, reveal)
        design = make_design_frame(reveal)
        frame.update(0)
        design.update(0)
        for index in (1, 2):
            assert_allclose(_line_points(frame.axis_lines[index]),
                            _line_points(design.axis_lines[index]),
                            atol=1e-12)
            # no geometric offset: both heads sit on the same tip
            assert_allclose(
                frame.arrowheads[index].get_center(),
                design.arrowheads[index].get_center(), atol=1e-9)

    def test_transported_x1_axis_is_not_the_straight_design_axis(self):
        warp = ValueTracker(1.0)
        reveal = ValueTracker(0.0)
        frame = make_frame(warp, reveal)
        design = make_design_frame(reveal)
        frame.update(0)
        design.update(0)
        self.assertFalse(np.allclose(_line_points(frame.axis_lines[0]),
                                     _line_points(design.axis_lines[0]),
                                     atol=1e-3))
        geometry = axis_geometry(
            0, 1.0, source_of=physical_axis_source,
            map_axis=lambda i, source, _s: H_s(source, _s),
            bounds=(AXIS_LO, AXIS_HI))
        chart = scene_to_chart(geometry["tip"][None, :])[0]
        self.assertAlmostEqual(chart[2], AXIS_HI[2], places=6)


class TrailTests(unittest.TestCase):
    def test_four_distinct_thick_colored_trails(self):
        self.assertEqual(len(TRAIL_COLORS), 4)
        self.assertEqual(len(set(color.upper() for color in TRAIL_COLORS)), 4)
        self.assertGreater(TRAIL_WIDTH, 4.0)
        self.assertGreater(TRAIL_OPACITY, 0.85)
        warp = ValueTracker(0.0)
        curves = [make_trajectory_curve(seed, warp, color)
                  for seed, color in zip(HIGHLIGHT_SEEDS, TRAIL_COLORS)]
        for curve, color in zip(curves, TRAIL_COLORS):
            self.assertEqual(curve.get_stroke_color().to_hex().upper(),
                             color.upper())
            self.assertAlmostEqual(curve.get_stroke_width(), TRAIL_WIDTH,
                                   places=12)
            self.assertAlmostEqual(curve.get_stroke_opacity(), TRAIL_OPACITY,
                                   places=9)

    def test_trail_is_the_homotopy_image_of_the_physical_solution(self):
        warp = ValueTracker(0.0)
        for seed in HIGHLIGHT_SEEDS:
            curve = make_trajectory_curve(seed, warp)
            points = build_trajectory(seed)["points_arc"]
            for s in (0.0, 0.5, 1.0):
                warp.set_value(s)
                curve.update(0)
                expected = clip_to_subject(H_s(points, s))
                self.assertIsNotNone(expected)
                assert_allclose(_line_points(curve),
                                chart_to_scene(expected), atol=1e-12)

    def test_state_markers_follow_the_same_clock_and_colors(self):
        warp = ValueTracker(0.0)
        clock = ValueTracker(0.0)
        for seed, color in zip(HIGHLIGHT_SEEDS, TRAIL_COLORS):
            dot = make_state_dot(seed, clock, warp, color)
            self.assertEqual(dot.get_color().to_hex().upper(), color.upper())
            for t in (0.0, 1.0, 4.0, 8.0):
                for s in (0.0, 0.5, 1.0):
                    clock.set_value(t)
                    warp.set_value(s)
                    dot.update(0)
                    expected = chart_to_scene(
                        H_s(analytic_state(t, seed), s))
                    assert_allclose(dot.get_center(), expected, atol=1e-12)

    def test_replay_starts_from_the_same_initial_states(self):
        for seed in HIGHLIGHT_SEEDS:
            warp = ValueTracker(0.0)
            clock = ValueTracker(0.0)
            dot = make_state_dot(seed, clock, warp)
            dot.update(0)
            assert_allclose(dot.get_center(), chart_to_scene(seed), atol=1e-12)
            warp.set_value(1.0)
            dot.update(0)
            assert_allclose(dot.get_center(), chart_to_scene(phi(seed)),
                            atol=1e-12)


class ReplayIdentityTests(unittest.TestCase):
    def test_linear_replay_is_the_design_chart_solution(self):
        for seed in HIGHLIGHT_SEEDS:
            z0 = phi(seed)
            for t in (0.0, 0.5, 2.0, 8.0):
                z = scene_module.analytic_z(t, z0)
                state = analytic_state(t, seed)
                assert_allclose(phi(state), z, atol=1e-11)
                # the chart point drawn in the z phase
                assert_allclose(chart_to_scene(z),
                                chart_to_scene(phi(state)), atol=1e-11)

    def test_homotopy_endpoint_is_the_design_chart(self):
        warp = ValueTracker(1.0)
        for seed in HIGHLIGHT_SEEDS:
            curve = make_trajectory_curve(seed, warp)
            curve.update(0)
            chart = scene_to_chart(_line_points(curve))
            self.assertTrue(np.all(chart >= AXIS_LO - 1e-6))
            self.assertTrue(np.all(chart <= AXIS_HI + 1e-6))
            # each drawn point is the image of a physical solution point
            points = build_trajectory(seed)["points_arc"]
            for q in chart[::25]:
                residual = np.linalg.norm(phi(points) - q, axis=1)
                self.assertLess(residual.min(), 1e-6)


if __name__ == "__main__":
    unittest.main()
