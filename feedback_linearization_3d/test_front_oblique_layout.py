"""Camera, layout and clipping contracts for the front-oblique 3-D view."""
import unittest
import numpy as np
from manim import DEGREES, ValueTracker

from feedback_linearization_3d import (
    AXIS_LO, AXIS_HI, AXIS_SPANS, PHYSICAL_AXIS_SPANS,
    CAMERA_PHI, CAMERA_THETA, CAMERA_ZOOM, CAMERA_FOCAL_DISTANCE,
    SCENE_SCALE, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE, FRAME_WIDTH,
    PIXELS_PER_SCENE_UNIT,
    X_AXIS_COLOR, Z_AXIS_COLOR, X_AXIS_WIDTH, Z_AXIS_WIDTH,
    X_AXIS_GHOST_OPACITY, X_DASH_COUNT, X_DASH_RATIO, Z_AXIS_Z_INDEX,
    X_AXIS_Z_INDEX, NET_OPACITY, NET_COLOR, NET_WIDTH, TRAIL_WIDTH,
    TRAIL_OPACITY, AXIS_LABEL_FONT_SIZE, EQUATION_FONT_SIZE, AXIS_LABEL_GAP,
    SUBJECT_LO, SUBJECT_HI, CHART_LO, CHART_HI,
    scene_to_chart, project_to_camera, projected_to_pixels,
    H_s, make_net, make_z_net, make_frame, make_design_frame,
    make_axis_labels, make_design_axis_labels, make_equation_panel,
    make_trajectory_curve, axis_geometry, physical_axis_source,
    label_screen_rect, rects_overlap, HIGHLIGHT_SEEDS, RESERVED_CARD_PX,
)

CAMERA_SIGNS = {
    # chart basis vector -> raster direction of one chart unit
    0: (-1.0, +1.0),   # +x1: left and down
    1: (+1.0, +1.0),   # +x2: right and down
    2: (0.0, -1.0),    # +x3: straight up
}


def _pixels(points):
    return projected_to_pixels(project_to_camera(np.atleast_2d(points)))


def _visible_lines(group):
    out = []
    for line in group:
        anchors = line.get_anchors()
        if (line.get_stroke_opacity() > 0.0 and len(anchors) >= 2
                and np.linalg.norm(anchors[-1] - anchors[0]) > 1e-9):
            out.append(line)
    return out


class CameraContractTests(unittest.TestCase):
    def test_frame_is_sixteen_by_nine(self):
        self.assertEqual((PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE),
                         (1920, 1080, 30))
        self.assertAlmostEqual(PIXEL_WIDTH / PIXEL_HEIGHT, 16.0 / 9.0,
                               places=12)
        self.assertAlmostEqual(FRAME_WIDTH, 8.0 * 16.0 / 9.0, places=12)

    def test_camera_angles_are_the_calibrated_ones(self):
        self.assertAlmostEqual(CAMERA_PHI / DEGREES, 60.0, places=9)
        self.assertAlmostEqual(CAMERA_THETA / DEGREES, 45.0, places=9)
        self.assertAlmostEqual(CAMERA_ZOOM, 1.0, places=12)
        self.assertGreater(CAMERA_FOCAL_DISTANCE, 1.0e5)

    def test_display_scale_is_uniform(self):
        self.assertTrue(np.allclose(SCENE_SCALE, SCENE_SCALE[0]))
        self.assertGreater(SCENE_SCALE[0], 0.0)

    def test_axis_directions_verify_the_briefed_signs(self):
        origin = _pixels(np.zeros(3))[0]
        for index, (want_x, want_y) in CAMERA_SIGNS.items():
            unit = np.zeros(3)
            unit[index] = 1.0
            delta = _pixels(unit)[0] - origin
            if want_x == 0.0:
                self.assertAlmostEqual(delta[0], 0.0, places=6)
            else:
                self.assertGreater(delta[0] * want_x, 0.0, index)
            self.assertGreater(delta[1] * want_y, 0.0, index)
        # x1 and x2 mirror each other; x3 is longer and vertical
        e1 = _pixels([1.0, 0.0, 0.0])[0] - origin
        e2 = _pixels([0.0, 1.0, 0.0])[0] - origin
        e3 = _pixels([0.0, 0.0, 1.0])[0] - origin
        self.assertAlmostEqual(e1[0], -e2[0], places=6)
        self.assertAlmostEqual(e1[1], e2[1], places=6)
        self.assertAlmostEqual(e3[0], 0.0, places=6)
        self.assertLess(e3[1], e1[1])

    def test_projection_is_orthographic_to_well_under_a_pixel(self):
        # The focal distance is huge: a step along x projects to the same
        # pixel length at the front and the back of the subject.
        step = np.array([1.0, 0.0, 0.0])
        front = np.array([0.0, 0.0, -3.0])
        back = np.array([0.0, 0.0, 3.0])
        near = np.linalg.norm(_pixels(front + step)[0] - _pixels(front)[0])
        far = np.linalg.norm(_pixels(back + step)[0] - _pixels(back)[0])
        self.assertLess(abs(near - far) / near, 2e-4)

    def test_axis_boxes_contain_the_sources(self):
        for index, (lo, hi) in enumerate(AXIS_SPANS):
            self.assertLessEqual(lo, AXIS_LO[index])
            self.assertGreaterEqual(hi, AXIS_HI[index])
        self.assertEqual(PHYSICAL_AXIS_SPANS, AXIS_SPANS)
        self.assertTrue(np.all(SUBJECT_LO < SUBJECT_HI))
        self.assertTrue(np.all(CHART_LO < CHART_HI))


class AxisLayoutTests(unittest.TestCase):
    def test_axis_tips_reach_the_border_inside_the_raster(self):
        wanted = {
            (0, 0.0): (66.5, 986.8), (1, 0.0): (1853.5, 986.8),
            (2, 0.0): (960.0, 63.0), (0, 1.0): (986.5, 212.9),
            (1, 1.0): (1853.5, 986.8), (2, 1.0): (960.0, 63.0),
        }
        for (index, s), target in wanted.items():
            geometry = axis_geometry(
                index, s, source_of=physical_axis_source,
                map_axis=lambda i, source, _s: H_s(source, _s),
                bounds=(AXIS_LO, AXIS_HI))
            self.assertIsNotNone(geometry)
            px = _pixels(geometry["tip"])[0]
            self.assertLess(abs(px[0] - target[0]), 3.0, (index, s))
            self.assertLess(abs(px[1] - target[1]), 3.0, (index, s))
            self.assertGreater(px[0], 20.0)
            self.assertLess(px[0], PIXEL_WIDTH - 20.0)
            self.assertGreater(px[1], 20.0)
            self.assertLess(px[1], PIXEL_HEIGHT - 20.0)

    def test_axis_tips_are_the_box_boundary_or_the_source_end(self):
        # The drawn axis is a truncation of an unbounded image: its tip must
        # always be where the image leaves the axis box, never an arbitrary
        # point, and the shaft must be continuous up to that tip.
        for index in range(3):
            for s in (0.0, 0.25, 0.5, 0.75, 1.0):
                geometry = axis_geometry(
                    index, s, source_of=physical_axis_source,
                    map_axis=lambda i, source, _s: H_s(source, _s),
                    bounds=(AXIS_LO, AXIS_HI))
                chart = scene_to_chart(geometry["tip"][None, :])[0]
                on_boundary = np.any(
                    np.isclose(chart, AXIS_LO, atol=1e-6)
                    | np.isclose(chart, AXIS_HI, atol=1e-6))
                on_source_end = np.any(
                    np.isclose(np.abs(chart), np.abs(AXIS_HI), atol=1e-6))
                self.assertTrue(on_boundary or on_source_end, (index, s))
                # the last two sampled points are adjacent on the curve
                points = geometry["points"]
                self.assertGreater(len(points), 1)
                self.assertLess(
                    np.linalg.norm(points[-1] - points[-2]),
                    0.25 * np.linalg.norm(points[-1] - points[0]) + 1e-9)

    def test_drawn_axis_geometry_stays_on_the_raster(self):
        warp = ValueTracker(0.0)
        frame = make_frame(warp)
        for s in (0.0, 0.25, 0.5, 1.0):
            warp.set_value(s)
            frame.update(0)
            for line in _visible_lines(frame):
                px = _pixels(line.get_anchors())
                self.assertGreater(px[:, 0].min(), -2.0)
                self.assertLess(px[:, 0].max(), PIXEL_WIDTH + 2.0)
                self.assertGreater(px[:, 1].min(), -2.0)
                self.assertLess(px[:, 1].max(), PIXEL_HEIGHT + 2.0)

    def test_original_axes_are_gray_dashed_images(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        frame = make_frame(warp, reveal)
        self.assertEqual(len(frame.axis_lines), 3)
        self.assertEqual(len(frame.dashed_lines), 3)
        self.assertEqual(len(frame.arrowheads), 3)
        for line in frame.dashed_lines:
            self.assertEqual(line.get_stroke_color().to_hex().upper(),
                             X_AXIS_COLOR.upper())
            self.assertAlmostEqual(line.get_stroke_width(), X_AXIS_WIDTH,
                                   places=12)
        self.assertEqual(X_DASH_COUNT, 15)
        self.assertAlmostEqual(X_DASH_RATIO, 0.62, places=12)
        # the dashes ride above the coincident solid shaft, but the heads
        # stay at the design level so the tip reads deep blue
        self.assertGreater(X_AXIS_Z_INDEX, Z_AXIS_Z_INDEX)
        for head in frame.arrowheads:
            self.assertEqual(head.z_index, Z_AXIS_Z_INDEX)

    def test_design_axes_are_solid_deep_blue(self):
        reveal = ValueTracker(0.0)
        design = make_design_frame(reveal)
        self.assertEqual(len(design.axis_lines), 3)
        self.assertEqual(design.dashed_lines, ())
        for line in design.axis_lines:
            self.assertEqual(line.get_stroke_color().to_hex().upper(),
                             Z_AXIS_COLOR.upper())
            self.assertAlmostEqual(line.get_stroke_width(), Z_AXIS_WIDTH,
                                   places=12)
        self.assertGreater(Z_AXIS_WIDTH, X_AXIS_WIDTH)

    def test_frames_crossfade_on_the_reveal_tracker(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        frame = make_frame(warp, reveal)
        design = make_design_frame(reveal)
        frame.update(0)
        design.update(0)
        self.assertAlmostEqual(frame.dashed_lines[0].get_stroke_opacity(), 1.0,
                               places=9)
        self.assertAlmostEqual(design.axis_lines[0].get_stroke_opacity(), 0.0,
                               places=9)
        reveal.set_value(1.0)
        frame.update(0)
        design.update(0)
        self.assertAlmostEqual(frame.dashed_lines[0].get_stroke_opacity(),
                               X_AXIS_GHOST_OPACITY, places=9)
        self.assertAlmostEqual(design.axis_lines[0].get_stroke_opacity(), 1.0,
                               places=9)

    def test_axis_labels_stay_inside_the_raster(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        x_labels = make_axis_labels(warp, reveal)
        z_labels = make_design_axis_labels(reveal)
        for s in (0.0, 0.5, 1.0):
            warp.set_value(s)
            x_labels.update(0)
            z_labels.update(0)
            for label in list(x_labels) + list(z_labels):
                left, right, top, bottom = label_screen_rect(label)
                self.assertGreater(left, 60.0)
                self.assertLess(right, PIXEL_WIDTH - 60.0)
                self.assertGreater(top, 60.0)
                self.assertLess(bottom, PIXEL_HEIGHT - 60.0)

    def test_coincident_axis_labels_do_not_collide(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        x_labels = make_axis_labels(warp, reveal)
        z_labels = make_design_axis_labels(reveal)
        for s in (0.0, 1.0):
            warp.set_value(s)
            x_labels.update(0)
            z_labels.update(0)
            for index in range(3):
                self.assertFalse(
                    rects_overlap(label_screen_rect(x_labels[index]),
                                  label_screen_rect(z_labels[index]), 0.0),
                    (s, index))

    def test_label_pair_sits_on_the_same_ray_on_opposite_sides(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        x_labels = make_axis_labels(warp, reveal)
        z_labels = make_design_axis_labels(reveal)
        warp.set_value(1.0)
        x_labels.update(0)
        z_labels.update(0)
        # x2/z2 and x3/z3 are exactly coincident at s = 1, so both label
        # pairs must ride the same ray, the z label further inside.
        for index in (1, 2):
            geometry = axis_geometry(
                index, 1.0, source_of=physical_axis_source,
                map_axis=lambda i, source, _s: H_s(source, _s),
                bounds=(AXIS_LO, AXIS_HI))
            tip = _pixels(geometry["tip"])[0]
            unit = np.asarray(geometry["screen_tangent"], dtype=float)
            unit_px = np.array([unit[0], -unit[1]])
            unit_px /= np.linalg.norm(unit_px)
            normal_px = np.array([-unit_px[1], unit_px[0]])
            measurements = []
            for label in (x_labels[index], z_labels[index]):
                left, right, top, bottom = label_screen_rect(label)
                centre = np.array([0.5 * (left + right), 0.5 * (top + bottom)])
                delta = centre - tip
                measurements.append((float(delta @ unit_px),
                                     float(delta @ normal_px)))
            (along_x, side_x), (along_z, side_z) = measurements
            self.assertLess(along_x, -0.5 * AXIS_LABEL_GAP * PIXELS_PER_SCENE_UNIT)
            self.assertLess(along_z, along_x)
            self.assertLess(side_x * side_z, 0.0)


class CardAndNetLayoutTests(unittest.TestCase):
    def test_card_stays_in_the_top_left_quarter(self):
        reveal = ValueTracker(0.0)
        panel = make_equation_panel(ValueTracker(0.0), reveal,
                                    ValueTracker(0.0))
        left, top, right, bottom = panel.pixel_bbox
        self.assertAlmostEqual(left, 40.0, places=6)
        self.assertAlmostEqual(top, 30.0, places=6)
        self.assertLess(right, 0.5 * PIXEL_WIDTH)
        self.assertLess(bottom, 0.45 * PIXEL_HEIGHT)
        self.assertGreater(right - left, 500.0)
        self.assertAlmostEqual(AXIS_LABEL_FONT_SIZE, 52.0, places=12)
        self.assertAlmostEqual(EQUATION_FONT_SIZE, 30.0, places=12)

    def test_net_is_masked_out_of_the_card_rectangle(self):
        reveal = ValueTracker(0.0)
        warp = ValueTracker(0.0)
        panel = make_equation_panel(warp, reveal, ValueTracker(0.0))
        left, top, right, bottom = panel.card_pixel_bbox
        net = make_net(warp, reveal)
        for s in (0.0, 0.5, 1.0):
            warp.set_value(s)
            net.update(0)
            for line in _visible_lines(net):
                px = _pixels(line.get_anchors())
                inside = ((px[:, 0] > left + 1.0) & (px[:, 0] < right - 1.0)
                          & (px[:, 1] > top + 1.0) & (px[:, 1] < bottom - 1.0))
                self.assertFalse(bool(inside.any()), s)
        self.assertEqual(len(RESERVED_CARD_PX), 1)

    def test_net_covers_the_frame_at_the_physical_endpoint(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        net = make_net(warp, reveal)
        net.update(0)
        visible = _visible_lines(net)
        self.assertEqual(len(visible), 43)
        px = _pixels(np.vstack([line.get_anchors() for line in visible]))
        self.assertLess(px[:, 0].min(), 6.0)
        self.assertGreater(px[:, 0].max(), PIXEL_WIDTH - 6.0)
        self.assertLess(px[:, 1].min(), 6.0)
        self.assertGreater(px[:, 1].max(), PIXEL_HEIGHT - 6.0)

    def test_design_net_covers_the_frame_and_is_sparse(self):
        reveal = ValueTracker(0.0)
        znet = make_z_net(reveal)
        reveal.set_value(1.0)
        znet.update(0)
        visible = _visible_lines(znet)
        self.assertEqual(len(visible), 43)
        px = _pixels(np.vstack([line.get_anchors() for line in visible]))
        self.assertLess(px[:, 0].min(), 6.0)
        self.assertGreater(px[:, 0].max(), PIXEL_WIDTH - 6.0)
        self.assertLess(px[:, 1].min(), 6.0)
        self.assertGreater(px[:, 1].max(), PIXEL_HEIGHT - 6.0)

    def test_net_style_is_thin_and_low_opacity(self):
        self.assertLessEqual(NET_WIDTH, 1.2)
        self.assertLessEqual(NET_OPACITY, 0.30)
        self.assertEqual(NET_COLOR.upper(), "#718A9B")
        self.assertGreater(TRAIL_WIDTH, 4.0)
        self.assertGreater(TRAIL_OPACITY, 0.85)

    def test_trails_stay_inside_the_subject_box(self):
        warp = ValueTracker(0.0)
        curves = [make_trajectory_curve(seed, warp)
                  for seed in HIGHLIGHT_SEEDS]
        for s in (0.0, 0.5, 1.0):
            warp.set_value(s)
            for curve in curves:
                curve.update(0)
                chart = scene_to_chart(curve.get_anchors())
                self.assertTrue(np.all(chart >= SUBJECT_LO - 1e-6), s)
                self.assertTrue(np.all(chart <= SUBJECT_HI + 1e-6), s)


if __name__ == "__main__":
    unittest.main()
