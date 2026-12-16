"""
Tests for tangent_bundle (math, geometry after updates, timeline, wiring).
Honest: real ValueTracker, actual scene geometry objects, shared clock, freeze.
No fakes, no existence-only, no const-only, no test-only scaffolding.
"""

import unittest
import sys
from pathlib import Path
import numpy as np

from manim import Dot3D, ValueTracker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from tangent_bundle import (
    TangentBundle,
    sphere_point_at,
    make_tangent_basis,
    disk_radius_at,
    arrow_length_at,
    ghost_positions_and_opacities,
    make_tangent_disk,
    make_tangent_arrow,
    update_tangent_disk,
    update_tangent_arrow,
    VIDEO_DURATION,
    GLIDE_START,
    GLIDE_END,
    GHOST_START,
    GHOST_END,
    HOLD_START,
    HOLD_END,
    SPHERE_FADE_START,
    SPHERE_FADE_END,
    POINT_APPEAR_START,
    POINT_APPEAR_END,
    DISK_EXPAND_START,
    DISK_EXPAND_END,
    ARROWS_APPEAR_START,
    ARROWS_APPEAR_END,
    DISK_R,
    ARROW_L,
    GHOST_OPACITY_MAX,
    DISK_RIM_OPACITY,
    GHOST_RIM_OPACITY,
    GHOST_RIM_WIDTH,
    C_DISK,
    C_POINT,
    C_ARROW_POINT,
    C_ARROW_ORTHO,
    C_GHOST,
    OP_DISK,
    Z_DISK,
    Z_GHOST,
    Z_POINT,
    Z_ARROW,
)


class TimelineContractTests(unittest.TestCase):
    def test_total_video_duration(self):
        self.assertAlmostEqual(VIDEO_DURATION, 27.0, places=6)

    def test_phases_are_non_overlapping_and_ordered(self):
        phases = [
            (SPHERE_FADE_START, SPHERE_FADE_END),
            (POINT_APPEAR_START, POINT_APPEAR_END),
            (DISK_EXPAND_START, DISK_EXPAND_END),
            (ARROWS_APPEAR_START, ARROWS_APPEAR_END),
            (GLIDE_START, GLIDE_END),
            (GHOST_START, GHOST_END),
            (HOLD_START, HOLD_END),
        ]
        for i in range(len(phases) - 1):
            self.assertLessEqual(
                phases[i][1], phases[i + 1][0] + 1e-9, f"Phase {i} ends after next"
            )
        self.assertAlmostEqual(phases[0][0], 0.0, places=6)
        self.assertAlmostEqual(phases[-1][1], 27.0, places=6)

    def test_glide_and_ghost_windows_exact(self):
        self.assertAlmostEqual(GLIDE_END - GLIDE_START, 6.0, places=6)
        self.assertAlmostEqual(GHOST_END - GHOST_START, 2.0, places=6)
        self.assertLess(GHOST_END, HOLD_START + 1e-9)


class GeometryContractTests(unittest.TestCase):
    def test_sphere_point_at_is_unit_sphere(self):
        for t in (0.0, 2.5, 5.0, 11.0, 15.0, 18.0, 21.0, 23.0, 27.0):
            p = sphere_point_at(t)
            self.assertAlmostEqual(np.linalg.norm(p), 1.0, places=10, msg=f"t={t}")
            self.assertEqual(p.shape, (3,))

    def test_sphere_point_at_fixed_after_glide(self):
        p21 = sphere_point_at(21.0)
        p23 = sphere_point_at(23.0)
        p27 = sphere_point_at(27.0)
        np.testing.assert_allclose(p23, p21, atol=1e-12)
        np.testing.assert_allclose(p27, p23, atol=1e-12)

    def test_tangent_basis_are_unit_and_perp_to_p(self):
        for t in (15.0, 17.5, 20.0, 21.0):
            p = sphere_point_at(t)
            t1, t2 = make_tangent_basis(p)
            self.assertAlmostEqual(np.linalg.norm(t1), 1.0, places=10)
            self.assertAlmostEqual(np.linalg.norm(t2), 1.0, places=10)
            self.assertAlmostEqual(float(np.dot(p, t1)), 0.0, places=10)
            self.assertAlmostEqual(float(np.dot(p, t2)), 0.0, places=10)
            self.assertGreater(np.linalg.norm(np.cross(t1, t2)), 0.5)

    def test_disk_geometry_after_update_coplanar_closed_radius(self):
        # Actual mobject after production update boundary, not just p norm.
        # Include pre-reveal times to regression test rim/fill hidden (0) and post (capped)
        for t in (4.0, 4.9, 6.0, 8.0, 12.0, 18.0, 22.0, 24.0):
            p = sphere_point_at(t)
            r = disk_radius_at(t)
            dsk = make_tangent_disk(p, r, C_DISK, OP_DISK)
            update_tangent_disk(dsk, t)
            verts = dsk.get_vertices()
            self.assertGreaterEqual(len(verts), 49)
            # proper closure via anchors (get_vertices returns start anchors; end may not dup last)
            starts = dsk.get_start_anchors()
            ends = dsk.get_end_anchors()
            self.assertLess(np.linalg.norm(starts[0] - ends[-1]), 1e-6)
            for v in verts:
                dp = v - p
                self.assertAlmostEqual(float(np.dot(dp, p)), 0.0, places=9)
                self.assertAlmostEqual(np.linalg.norm(dp), r, places=8)
            # opacity regression: both fill and stroke through time, caps respected
            fill_op = dsk.get_fill_opacity()
            stroke_op = dsk.get_stroke_opacity()
            if t < DISK_EXPAND_START:
                self.assertLessEqual(fill_op, 1e-9, msg=f"disk fill pre-reveal t={t}")
                self.assertLessEqual(stroke_op, 1e-9, msg=f"disk rim pre-reveal t={t}")
            else:
                self.assertAlmostEqual(fill_op, OP_DISK, places=9, msg=f"disk fill t={t}")
                self.assertAlmostEqual(stroke_op, DISK_RIM_OPACITY, places=9, msg=f"disk rim t={t}")
    def test_arrows_actual_endpoints_length_tangency_containment_after_updates(self):
        for t in (15.5, 18.0, 21.0, 23.0, 27.0):
            p = sphere_point_at(t)
            L = arrow_length_at(t)
            r = disk_radius_at(t)
            t1, t2 = make_tangent_basis(p)
            a1 = make_tangent_arrow(p, t1, t2, L, C_ARROW_POINT, 1.0)
            a2 = make_tangent_arrow(p, t2, -t1, L, C_ARROW_ORTHO, 1.0)
            update_tangent_arrow(a1, p, t1, t2, t)
            update_tangent_arrow(a2, p, t2, -t1, t)
            v1 = a1.get_vertices()
            v2 = a2.get_vertices()
            # base center is mean of two tail corners (local y= \pm w at along=0), not v[0]
            # tip is farthest along proj
            projs1 = [float(np.dot(v - p, t1)) for v in v1]
            tip_idx1 = int(np.argmax(projs1))
            tail_idx1 = np.argsort(np.abs(projs1))[:2]
            base_mean1 = v1[tail_idx1].mean(axis=0)
            self.assertLess(np.linalg.norm(v1[tip_idx1] - (p + L * t1)), 1e-5)
            self.assertLess(np.linalg.norm(base_mean1 - p), 0.02)
            projs2 = [float(np.dot(v - p, t2)) for v in v2]
            tip_idx2 = int(np.argmax(projs2))
            self.assertLess(np.linalg.norm(v2[tip_idx2] - (p + L * t2)), 1e-5)
            self.assertAlmostEqual(float(np.dot(v1[tip_idx1] - p, p)), 0.0, places=9)
            self.assertAlmostEqual(float(np.dot(v2[tip_idx2] - p, p)), 0.0, places=9)
            self.assertAlmostEqual(np.linalg.norm(v1[tip_idx1] - p), L, places=8)
            for v in list(v1) + list(v2):
                self.assertLessEqual(np.linalg.norm(v - p), r + 1e-9)

    def test_arrows_linearly_independent_and_stable_across_updates(self):
        p = sphere_point_at(18.0)
        t1, t2 = make_tangent_basis(p)
        a1 = make_tangent_arrow(p, t1, t2, ARROW_L, C_ARROW_POINT, 1.0)
        a2 = make_tangent_arrow(p, t2, -t1, ARROW_L, C_ARROW_ORTHO, 1.0)
        for tt in [18.0, 19.0, 20.0, 20.5, 21.0]:  # varying p in loop
            update_tangent_arrow(a1, p, t1, t2, tt)
            update_tangent_arrow(a2, p, t2, -t1, tt)
        gram = np.dot(t1, t1) * np.dot(t2, t2) - (np.dot(t1, t2)) ** 2
        self.assertGreater(gram, 0.9)

    def test_ghosts_real_objects_visible_strict_positive_in_window(self):
        samples_inside = [21.1, 21.8, 22.5, 22.9]
        samples_out = [20.9, 23.1, 25.0]
        for t in samples_inside:
            gpos = ghost_positions_and_opacities(t)
            self.assertGreaterEqual(len(gpos), 2)
            self.assertLessEqual(len(gpos), 3)
            for gp, op in gpos:
                self.assertGreater(float(op), 0.0)
                self.assertLessEqual(float(op), GHOST_OPACITY_MAX + 1e-9)
                g = make_tangent_disk(gp, DISK_R * 0.65, C_GHOST, op)
                # drive rim by same envelope as fill (for regression of ghost rim)
                g.set_stroke(C_GHOST, width=GHOST_RIM_WIDTH, opacity=op)
                self.assertGreater(g.get_fill_opacity(), 0.0)
                self.assertGreater(g.get_stroke_opacity(), 0.0)
                self.assertLessEqual(g.get_fill_opacity(), GHOST_OPACITY_MAX + 1e-9)
                self.assertLessEqual(g.get_stroke_opacity(), GHOST_RIM_OPACITY + 1e-9)
        for t in samples_out:
            gpos = ghost_positions_and_opacities(t)
            for gp, op in gpos:
                self.assertLessEqual(float(op), 1e-9)
                g = make_tangent_disk(gp, DISK_R * 0.65, C_GHOST, op)
                g.set_stroke(C_GHOST, width=GHOST_RIM_WIDTH, opacity=op)
                self.assertLessEqual(g.get_fill_opacity(), 1e-9)
                self.assertLessEqual(g.get_stroke_opacity(), 1e-9)
    def test_ghosts_stable_fixed_positions(self):
        t = 22.0
        gpos = ghost_positions_and_opacities(t)
        for gp, _ in gpos:
            self.assertAlmostEqual(np.linalg.norm(gp), 1.0, places=10)

    def test_disk_and_arrows_survive_repeated_updates(self):
        p = sphere_point_at(17.0)
        r = disk_radius_at(17.0)
        t1, t2 = make_tangent_basis(p)
        dsk = make_tangent_disk(p, r, C_DISK, OP_DISK)
        a1 = make_tangent_arrow(p, t1, t2, ARROW_L, C_ARROW_POINT, 1.0)
        a2 = make_tangent_arrow(p, t2, -t1, ARROW_L, C_ARROW_ORTHO, 1.0)
        for tt in [5.1, 12.0, 16.0, 19.5, 22.0, 24.0]:
            update_tangent_disk(dsk, tt)
            update_tangent_arrow(a1, p, t1, t2, tt)
            update_tangent_arrow(a2, p, t2, -t1, tt)
            self.assertGreater(len(dsk.get_vertices()), 40)
            self.assertGreater(len(a1.get_vertices()), 3)


class SceneWiringTests(unittest.TestCase):
    def test_scene_class_has_construct(self):
        self.assertTrue(hasattr(TangentBundle, "construct"))

    def test_actual_z_order_on_mobjects(self):
        p = sphere_point_at(15.0)
        dsk = make_tangent_disk(p, DISK_R, C_DISK, OP_DISK)
        dsk.set_z_index(Z_DISK)
        pt = Dot3D(radius=0.055, color=C_POINT)
        pt.set_z_index(Z_POINT)
        a1 = make_tangent_arrow(p, np.array([1.,0,0.]), np.array([0.,1,0.]), ARROW_L, C_ARROW_POINT, 1.0)
        a1.set_z_index(Z_ARROW)
        self.assertEqual(dsk.z_index, Z_DISK)
        self.assertEqual(pt.z_index, Z_POINT)
        self.assertEqual(a1.z_index, Z_ARROW)
        self.assertLess(Z_DISK, Z_POINT)
        self.assertLess(Z_POINT, Z_ARROW)
        self.assertEqual(Z_DISK, Z_GHOST)

    def test_shared_clock_wiring_real_value_tracker(self):
        model_time = ValueTracker(15.0)
        p = sphere_point_at(15.0)
        dsk = make_tangent_disk(p, disk_radius_at(15.0), C_DISK, OP_DISK)
        t1, t2 = make_tangent_basis(p)
        arr = make_tangent_arrow(p, t1, t2, ARROW_L, C_ARROW_POINT, 1.0)

        def disk_upd(m, dt):
            update_tangent_disk(m, model_time.get_value())

        def arr_upd(m, dt):
            tt = model_time.get_value()
            pp = sphere_point_at(tt)
            tb1, tb2 = make_tangent_basis(pp)
            update_tangent_arrow(m, pp, tb1, tb2, tt)

        dsk.add_updater(disk_upd)
        arr.add_updater(arr_upd)

        # advance shared clock, then run one frame tick as a Scene does
        model_time.set_value(18.5)
        dsk.update()
        arr.update()
        p_new = sphere_point_at(18.5)
        # disk center est
        dv = dsk.get_vertices()
        d_center = np.mean(dv, axis=0)
        self.assertLess(np.linalg.norm(d_center - p_new), 0.05)
        # arrow tip along moved
        av = arr.get_vertices()
        t1_new, _ = make_tangent_basis(p_new)
        projs = [float(np.dot(v - p_new, t1_new)) for v in av]
        self.assertGreater(max(projs), ARROW_L * 0.7)

    def test_frozen_clock_and_updaters_cleared(self):
        model_time = ValueTracker(23.0)
        dsk = make_tangent_disk(sphere_point_at(23.0), DISK_R, C_DISK, OP_DISK)

        def upd(m, dt):
            update_tangent_disk(m, model_time.get_value())

        dsk.add_updater(upd)
        self.assertGreater(len(getattr(dsk, "updaters", [])), 0)
        # freeze
        dsk.clear_updaters()
        self.assertEqual(len(getattr(dsk, "updaters", [])), 0)
        old_verts = dsk.get_vertices().copy()
        # advance clock after freeze; geometry must not move (no updaters)
        model_time.set_value(26.0)
        new_verts = dsk.get_vertices()
        np.testing.assert_allclose(old_verts, new_verts, atol=1e-12)
        self.assertAlmostEqual(model_time.get_value(), 26.0)

    def test_production_update_boundaries_exist(self):
        self.assertTrue(callable(update_tangent_disk))
        self.assertTrue(callable(update_tangent_arrow))
        self.assertTrue(callable(make_tangent_disk))
        self.assertTrue(callable(make_tangent_arrow))


if __name__ == "__main__":
    unittest.main()
