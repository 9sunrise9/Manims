"""Calibration of the scene-to-raster pixel mapping.

The layout tests are only meaningful if the mapping from projected scene
points to raster pixels is the one the renderer actually uses.  This module
renders a real frame with known markers and checks the predicted raster
coordinates against the measured pixel centroids.
"""
import unittest

import numpy as np

import feedback_linearization_3d as scene
from feedback_linearization_3d import projected_to_pixels, project_to_camera

class RasterCalibrationTests(unittest.TestCase):
    """Verify ``projected_to_pixels`` against an actual rendered frame."""

    def test_projected_to_pixels_matches_the_rendered_raster(self):
        # A tiny scene that puts three coloured dots at known scene
        # positions and renders them; the test then locates their pixel
        # centroids in the decoded frame and compares them with the
        # predicted raster coordinates.
        import tempfile
        from pathlib import Path

        from manim import Circle, Dot3D, ThreeDScene, config, tempconfig

        markers = [
            (np.array([1.4, 2.2, 0.0]), "#E8004F"),
            (np.array([-2.0, 0.3, 0.5]), "#00B050"),
            (np.array([0.2, -1.6, -0.9]), "#2050FF"),
        ]

        class MarkerScene(ThreeDScene):
            def construct(self):
                self.camera.background_color = scene.WHITE
                self.set_camera_orientation(
                    phi=scene.CAMERA_PHI, theta=scene.CAMERA_THETA,
                    zoom=scene.CAMERA_ZOOM,
                    focal_distance=scene.CAMERA_FOCAL_DISTANCE,
                    frame_center=np.array(scene.CAMERA_FRAME_CENTER,
                                          dtype=float),
                )
                for point, color in markers:
                    self.add(Dot3D(point=point, radius=0.06, color=color))
                    self.add(Circle(radius=0.09, stroke_width=6,
                                    color=color).move_to(point))

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            # ``tempconfig`` restores every global it overrides, so the
            # calibration does not leak configuration into later tests.
            with tempconfig({
                    "media_dir": str(out / "media"),
                    "video_dir": str(out / "media" / "videos"),
                    "images_dir": str(out / "media" / "images"),
                    "tex_dir": str(out / "media" / "Tex"),
                    "save_last_frame": True,
                    "write_to_movie": False,
            }):
                MarkerScene().render()
            images = list((out / "media" / "images").glob("*.png"))
            self.assertTrue(images, msg="no frame was rendered")
            from PIL import Image
            frame = np.array(Image.open(images[0]).convert("RGB"))

        for point, color in markers:
            rgb = np.array([int(color[1:3], 16),
                            int(color[3:5], 16),
                            int(color[5:7], 16)])
            mask = (np.abs(frame.astype(int) - rgb).sum(axis=2) < 60)
            self.assertTrue(mask.any(),
                            msg=f"marker {color} is not in the rendered frame")
            ys, xs = np.nonzero(mask)
            centroid = np.array([xs.mean(), ys.mean()])
            # the scene point has to be mapped through the same camera the
            # scene uses, then through the raster mapping under test
            projected = project_to_camera(point[None, :])
            predicted = projected_to_pixels(projected)[0]
            error = float(np.linalg.norm(centroid - predicted))
            self.assertLess(
                error, 2.0,
                msg=(f"marker {color}: predicted {predicted.tolist()} vs "
                     f"measured centroid {centroid.tolist()} "
                     f"(error {error:.2f} px)"))


if __name__ == '__main__':
    unittest.main()
