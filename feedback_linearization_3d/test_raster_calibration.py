"""Raster calibration: the measured pixel geometry of the scene."""
import unittest

import numpy as np
from numpy.testing import assert_allclose
from manim import ValueTracker

import feedback_linearization_3d as scene_module
from feedback_linearization_3d import (
    AXIS_LO, AXIS_HI, AXIS_SPANS, SCENE_SCALE, PIXEL_WIDTH, PIXEL_HEIGHT,
    FRAME_WIDTH, FRAME_HEIGHT, PIXELS_PER_SCENE_UNIT,
    CAMERA_PHI, CAMERA_THETA, CAMERA_ZOOM, EQUATION_FONT_SIZE,
    AXIS_LABEL_FONT_SIZE, AXIS_LABEL_GAP, AXIS_LABEL_SEPARATION,
    X_AXIS_COLOR, Z_AXIS_COLOR, TRAIL_COLORS,
    chart_to_scene, project_to_camera, projected_to_pixels, H_s,
    axis_geometry, physical_axis_source,
    make_equation_panel, make_axis_labels, make_design_axis_labels,
    label_screen_rect, RESERVED_CARD_PX,
)

# One chart unit, in raster pixels, for the calibrated camera.
BASIS_PX = {
    0: (-95.459, 47.730),
    1: (95.459, 47.730),
    2: (0.0, -116.913),
}

AXIS_TIPS_PX = {
    (0, 0.0): (66.49, 986.75),
    (1, 0.0): (1853.51, 986.75),
    (2, 0.0): (960.0, 62.99),
    (0, 1.0): (986.45, 212.93),
    (1, 1.0): (1853.51, 986.75),
    (2, 1.0): (960.0, 62.99),
}

EQUATION_BBOX_PX = (40.0, 30.0, 586.80, 440.70)
CARD_BBOX_PX = (26.0, 16.0, 600.80, 454.70)


def _pixels(points):
    return projected_to_pixels(project_to_camera(np.atleast_2d(points)))


class RasterCalibrationTests(unittest.TestCase):
    def test_raster_and_scene_scale(self):
        self.assertAlmostEqual(PIXELS_PER_SCENE_UNIT, 135.0, places=9)
        self.assertAlmostEqual(FRAME_WIDTH, 1920.0 / 135.0, places=9)
        self.assertAlmostEqual(FRAME_HEIGHT, 8.0, places=12)
        self.assertAlmostEqual(SCENE_SCALE[0], 1.2, places=12)
        self.assertTrue(np.allclose(SCENE_SCALE, 1.2))
        self.assertAlmostEqual(CAMERA_ZOOM, 1.0, places=12)

    def test_projected_basis_per_chart_unit(self):
        origin = _pixels(np.zeros(3))[0]
        for index, target in BASIS_PX.items():
            unit = np.zeros(3)
            unit[index] = 1.0
            delta = _pixels(unit)[0] - origin
            self.assertLess(abs(delta[0] - target[0]), 0.05, index)
            self.assertLess(abs(delta[1] - target[1]), 0.05, index)

    def test_one_chart_unit_through_the_display_scale(self):
        origin = _pixels(chart_to_scene(np.zeros(3)))[0]
        e1 = _pixels(chart_to_scene(np.array([1.0, 0.0, 0.0])))[0] - origin
        self.assertAlmostEqual(np.linalg.norm(e1), 128.07, places=2)
        e3 = _pixels(chart_to_scene(np.array([0.0, 0.0, 1.0])))[0] - origin
        self.assertAlmostEqual(np.linalg.norm(e3), 140.30, places=2)

    def test_axis_tips_land_on_the_calibrated_pixels(self):
        for (index, s), target in AXIS_TIPS_PX.items():
            geometry = axis_geometry(
                index, s, source_of=physical_axis_source,
                map_axis=lambda i, source, _s: H_s(source, _s),
                bounds=(AXIS_LO, AXIS_HI))
            px = _pixels(geometry["tip"])[0]
            self.assertLess(abs(px[0] - target[0]), 0.5, (index, s))
            self.assertLess(abs(px[1] - target[1]), 0.5, (index, s))

    def test_axis_box_bounds(self):
        assert_allclose(AXIS_LO, (-7.80, -7.80, -3.40), atol=1e-12)
        assert_allclose(AXIS_HI, (7.80, 7.80, 3.40), atol=1e-12)
        self.assertEqual(AXIS_SPANS, ((-8.2, 8.2), (-8.2, 8.2), (-4.2, 4.2)))

    def test_equation_card_pixels(self):
        panel = make_equation_panel(ValueTracker(0.0), ValueTracker(0.0),
                                    ValueTracker(0.0))
        for got, want in zip(panel.pixel_bbox, EQUATION_BBOX_PX):
            self.assertLess(abs(got - want), 0.5, (got, want))
        for got, want in zip(panel.card_pixel_bbox, CARD_BBOX_PX):
            self.assertLess(abs(got - want), 0.5, (got, want))
        width = panel.card_pixel_bbox[2] - panel.card_pixel_bbox[0]
        height = panel.card_pixel_bbox[3] - panel.card_pixel_bbox[1]
        self.assertAlmostEqual(width, 574.8, delta=0.5)
        self.assertAlmostEqual(height, 438.7, delta=0.5)
        self.assertEqual(scene_module.RESERVED_CARD_PX,
                         (panel.card_pixel_bbox,))

    def test_type_sizes_are_larger_than_the_old_film(self):
        self.assertEqual(AXIS_LABEL_FONT_SIZE, 52)
        self.assertEqual(EQUATION_FONT_SIZE, 30)
        self.assertGreater(AXIS_LABEL_GAP, 0.0)
        self.assertGreater(AXIS_LABEL_SEPARATION, 0.0)

    def test_label_colors_and_rectangles(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        x_labels = make_axis_labels(warp, reveal)
        z_labels = make_design_axis_labels(reveal)
        for label in x_labels:
            self.assertEqual(label.get_color().to_hex().upper(),
                             X_AXIS_COLOR.upper())
        for label in z_labels:
            self.assertEqual(label.get_color().to_hex().upper(),
                             Z_AXIS_COLOR.upper())
        # every label occupies a plausible raster box: tens of pixels wide
        for label in list(x_labels) + list(z_labels):
            left, right, top, bottom = label_screen_rect(label)
            self.assertGreater(right - left, 40.0)
            self.assertGreater(bottom - top, 30.0)
            self.assertLess(right - left, 200.0)

    def test_trail_palette(self):
        self.assertEqual(tuple(color.upper() for color in TRAIL_COLORS),
                         ("#C02683", "#078477", "#D08716", "#6D4AC4"))

    def test_camera_angles_in_degrees(self):
        from manim import DEGREES
        self.assertAlmostEqual(CAMERA_PHI / DEGREES, 60.0, places=9)
        self.assertAlmostEqual(CAMERA_THETA / DEGREES, 45.0, places=9)


if __name__ == "__main__":
    unittest.main()
