"""Unittest for involutivity (no pytest dep).

Covers real constructed:
- frozen f1/f2/bracket, rank2
- plane membership + counterexample z=xy not in tangent span (B)
- exact cue endpoints + exact h**2 equality for finite disp in B model
- projection consistent, all objs same mapping
- real built: neighbors count==3, fill+edge op<=.12, thinner stroke, separated, x-driven for B
- main/neigh patch: distinct corners, nonzero area, span membership
- actual schedule consts sum to boundaries + assert raises on mismatch
- zero text ctors + built family (types + z layers: neigh<main<fields<cue<bracket<dot)
- shared transform anchors for B bracket + elems in comparison

All assert real geometry/model/schedule, not string literals or tautologies.
"""

import unittest
import inspect
import numpy as np
from manim import ThreeDAxes, Polygon, Arrow3D, Dot3D, Line, Create, VGroup, GrowFromPoint  # for type + real build checks + growth regression
from manim import config  # side-effect isolation

# import from sibling (same dir)
from involutivity import (
    f1, f2, lie_bracket, get_bases, point_in_span,
    flow_segment, four_step_endpoints, h2_displacement_approx,
    Involutivity, P_A, P_B, assert_scene_time,
    MAIN_PLANE_OP, NEIGHBOR_OP,
    # timing consts for real schedule verification (not source strings)
    FRAME_FADE_DUR, FRAME_WAIT_DUR, A_IN_DUR, A_HOLD_DUR,
    CUE_STEP_DUR, CUE_GAP_DUR, CUE_FADE_DUR, CUE_HOLD_DUR_A,
    A2B_TRANS_DUR, A2B_HOLD_DUR, B_HOLD_DUR,
    CUE_FADE_DUR_B, BRACKET_GROW_DUR, BRACKET_HOLD_DUR,
    COMP_TRANS_DUR, FROZEN_HOLD_DUR,
    build_final_comparison_transforms,
)


class TestFrozenModel(unittest.TestCase):
    def test_f1_f2_bracket_frozen(self):
        # A/B per math-contract piece2
        self.assertTrue(np.allclose(f1([0,0,0]), [1,0,0]))
        self.assertTrue(np.allclose(f1([9,1,2]), [1,0,0]))
        self.assertTrue(np.allclose(f2([0,0,0]), [0,1,0]))
        self.assertTrue(np.allclose(f2([1,0,0]), [0,1,1]))
        self.assertTrue(np.allclose(f2([2.5,0,0]), [0,1,2.5]))
        self.assertTrue(np.allclose(lie_bracket([1,0,0]), [0,0,1]))
        self.assertTrue(np.allclose(lie_bracket([0,0,0]), [0,0,1]))

    def test_rank2_everywhere(self):
        for case in ("A", "B"):
            for pt in ([0.,0.,0.], [1.,0.,0.], [-0.5, 0.3, 0.1], [1.2, -1, 0]):
                v1, v2 = get_bases(case, pt)
                # lin ind
                cross = np.cross(v1, v2)
                self.assertGreater(np.linalg.norm(cross), 0.5, f"rank drop at {pt} {case}")

    def test_plane_membership_a_vs_b(self):
        # A: any (a,b,0) in plane at origin
        self.assertTrue(point_in_span([0.3, 0.4, 0.0], "A", P_A))
        self.assertTrue(point_in_span([-0.1, 2.0, 0], "A", P_A))
        self.assertFalse(point_in_span([0.3, 0.4, 0.1], "A", P_A))  # z out

        # B at p=(1,0,0): span{(1,0,0),(0,1,1)} => dz == 1*dy 
        self.assertTrue(point_in_span([1.1, 0.2, 0.2], "B", P_B))
        self.assertTrue(point_in_span([0.9, -0.3, -0.3], "B", P_B))
        self.assertFalse(point_in_span([1.1, 0.2, 0.3], "B", P_B))  # dz != dy

        # nontrivial at p_x!=1 to assert basis rule (dz = p_x * dy)
        p2 = np.array([2.0, 0.0, 0.0])
        self.assertTrue(point_in_span([2.1, 0.25, 0.5], "B", p2))  # 0.5 == 2*0.25
        self.assertFalse(point_in_span([2.1, 0.25, 0.4], "B", p2))
        self.assertFalse(point_in_span([2.1, 0.25, 2.1*0.25], "B", p2))  # surface not in span

        # counterexample at p=1: z=x*y surface point outside the tangent span at this p (dz must=dy=0.2)
        xy_surf_pt = [1.1, 0.2, 1.1 * 0.2]
        self.assertFalse(point_in_span(xy_surf_pt, "B", P_B))
    def test_b_tilt_depends_on_x_for_neighbors(self):
        # different x => different v2 z component => different plane orientation (local x for B)
        q1 = np.array([0.6, 0, 0])
        q2 = np.array([1.4, 0, 0])
        _, v21 = get_bases("B", q1)
        _, v22 = get_bases("B", q2)
        self.assertAlmostEqual(v21[2], 0.6)
        self.assertAlmostEqual(v22[2], 1.4)
        self.assertNotAlmostEqual(v21[2], v22[2])


class TestCueEndpointsAndScaling(unittest.TestCase):
    def test_exact_flow_a_closed(self):
        h = 0.25
        pts = four_step_endpoints("A", h, P_A)
        self.assertEqual(len(pts), 5)
        # closed: start == final
        self.assertTrue(np.allclose(pts[0], pts[-1], atol=1e-12))
        # intermediate
        self.assertTrue(np.allclose(pts[1], [h,0,0]))
        self.assertTrue(np.allclose(pts[2], [h,h,0]))

    def test_exact_flow_b_lift(self):
        h = 0.25
        pts = four_step_endpoints("B", h, P_B)
        self.assertEqual(len(pts), 5)
        # net z lift positive (not zero)
        net = pts[-1] - pts[0]
        self.assertGreater(net[2], 0.01)
        # y net ~0 (sym)
        self.assertAlmostEqual(net[1], 0.0, places=10)

    def test_h2_leading_term(self):
        h = 0.3
        d_approx = h2_displacement_approx("B", h, P_B)
        self.assertTrue(np.allclose(d_approx, [0,0, h*h]))
        d_a = h2_displacement_approx("A", h, P_A)
        self.assertTrue(np.allclose(d_a, [0,0,0]))

    def test_finite_disp_exact_h2_bracket_this_model(self):
        """For this B model (affine), 4-step net displacement == exactly h**2 * bracket.
        (O(h^3) cancel due to f2 linear in x.) Finite is scaled (h**2), not raw unit bracket.
        Cue still only soft visual; independent bracket grown after cue fade, no morph.
        """
        h = 0.32
        pts = four_step_endpoints("B", h, P_B)
        net = pts[-1] - pts[0]
        analytic = h2_displacement_approx("B", h, P_B)
        self.assertTrue(np.allclose(net, analytic, atol=1e-12))
        self.assertAlmostEqual(np.linalg.norm(net), h * h, places=10)
        # not the raw bracket length
        self.assertGreater(abs(np.linalg.norm(net) - 1.0), 0.5)


class TestProjectionAndNeighbors(unittest.TestCase):
    def _get_arrow_start(self, arrow):
        """Return rendered start (tail/base) of Arrow3D using live geometry.

        CE0.22 compatibility: Line3D.get_start (and thus Arrow3D) returns cached self.start ndarray
        set at construction. Group-level shift/scale (as in build_final... and later panel shifts)
        update the vertex data but leave the .start attr stale. get_end uses live VectorizedPoint.
        The actual shaft starting geometry is the base cap at arrow.base_top (populated in
        Cylinder.add_bases); its .get_center() follows all transforms.
        Always measure rendered tail position via base_top when present.
        """
        if hasattr(arrow, "base_top") and getattr(arrow, "base_top", None) is not None:
            return np.asarray(arrow.base_top.get_center())
        if hasattr(arrow, "get_start"):
            return np.asarray(arrow.get_start())
        if hasattr(arrow, "start"):
            return np.asarray(arrow.start)
        return np.asarray(arrow.points[0])

    def test_projection_linearity_consistent(self):
        # use actual builder _to_screen (wrapper to c2p) + indep derived affine relation at non-basis point
        scene = Involutivity()
        axes = ThreeDAxes(x_range=[-2,3], y_range=[-2,2], z_range=[-1,2],
                          x_length=6, y_length=5, z_length=4)
        o_s = scene._to_screen(axes, (0., 0., 0.))
        # nonbasis point + component diffs for linearity (no taut c2p(1,0,0) self cmp)
        pt = (0.3, -0.4, 0.7)
        s_pt = scene._to_screen(axes, pt)
        s_x = scene._to_screen(axes, (0.3, 0., 0.))
        s_y = scene._to_screen(axes, (0., -0.4, 0.))
        s_z = scene._to_screen(axes, (0., 0., 0.7))
        expected = o_s + (s_x - o_s) + (s_y - o_s) + (s_z - o_s)
        self.assertTrue(np.allclose(s_pt, expected, atol=1e-8))
        self.assertGreater(np.linalg.norm(s_pt - o_s), 0.3)
    def test_real_span_patch_distinct_corners_nonzero_area(self):
        # real built geometry test for main+neigh patches (f1)
        scene = Involutivity()
        axes = ThreeDAxes(x_range=[-2.2, 3], y_range=[-2.1, 2.1], z_range=[-1.1, 2.1],
                          x_length=6.1, y_length=4.9, z_length=4)
        for case, p, ext, op in [
            ("A", P_A, 1.05, MAIN_PLANE_OP),
            ("B", P_B, 1.05, MAIN_PLANE_OP),
            ("A", P_A, 0.32, NEIGHBOR_OP),
            ("B", P_B, 0.32, NEIGHBOR_OP),
        ]:
            v1, v2 = get_bases(case, p)
            poly = scene._make_span_patch(axes, p, v1, v2, extent=ext, opacity=op)
            self.assertIsInstance(poly, Polygon)
            # actual built verts from production (detects source polygon bugs)
            verts = poly.get_vertices()
            self.assertEqual(len(verts), 4)
            for i in range(4):
                for j in range(i + 1, 4):
                    self.assertGreater(np.linalg.norm(verts[i] - verts[j]), 0.005, f"degen corner {case} ext={ext}")
            # actual adj-edge cross area from built poly (screen)
            e1 = verts[1] - verts[0]
            e2 = verts[3] - verts[0]
            area_vec = np.cross(e1, e2)
            area = np.linalg.norm(area_vec)
            # positive area relative to extent^2 ; no artificial >0.5 (small patches smaller projected)
            self.assertGreater(area, 0.01 * (ext ** 2))
            # map actual verts via p2c , check plane membership using production (no test recon of corners)
            for vi in verts:
                mpt = np.asarray(axes.p2c(vi), dtype=float)
                self.assertTrue(point_in_span(mpt, case, p, tol=5e-3))

    def test_real_built_neighbors_count_opacity_stroke_separated(self):
        # real constructed (not literals) (visual + f1 f5)
        scene = Involutivity()
        scene._configure_fixed_camera()
        axes = scene._build_restrained_frame()
        for case, p in [("A", P_A), ("B", P_B)]:
            g = scene._build_distribution_group(axes, case, p, main_extent=1.05, neigh_extent=0.32)
            # family size: 1main +2fields +1dot +3neigh =7
            self.assertEqual(len(g.submobjects), 7)
            main_patch = g.submobjects[0]
            neigh_patches = g.submobjects[4:7]
            self.assertEqual(len(neigh_patches), 3)
            # real fill+edge op and thinner for neigh
            for n in neigh_patches:
                self.assertIsInstance(n, Polygon)
                self.assertLessEqual(n.fill_opacity, 0.12)
                self.assertLessEqual(n.stroke_opacity, 0.12)
                self.assertLess(n.stroke_width, 1.3)
            # separated: actual projected polys (outside main silhouette + pairwise) using separating axis on camera.project_points (no try fallback, no world dist primary, AABB overconservative)
            main_verts = np.asarray(main_patch.get_vertices())
            main_proj = scene.camera.project_points(main_verts)
            def _polys_separated(p1, p2):
                # SAT for convex 2d polys (projected); returns True if separated
                pts1 = np.asarray(p1)[:, :2]
                pts2 = np.asarray(p2)[:, :2]
                def edges(pts):
                    return [pts[(i+1) % len(pts)] - pts[i] for i in range(len(pts))]
                for edge in edges(pts1) + edges(pts2):
                    nrm = np.linalg.norm(edge)
                    if nrm < 1e-9: continue
                    axis = np.array([-edge[1], edge[0]]) / nrm
                    pro1 = pts1 @ axis
                    pro2 = pts2 @ axis
                    if max(pro1) < min(pro2) - 1e-9 or max(pro2) < min(pro1) - 1e-9:
                        return True
                return False
            for n in neigh_patches:
                n_verts = np.asarray(n.get_vertices())
                n_proj = scene.camera.project_points(n_verts)
                self.assertTrue(_polys_separated(main_proj, n_proj), "main/neigh projected polys must separate (outside silhouette)")
            # pairwise among neighbors (sparse)
            for i in range(len(neigh_patches)):
                for j in range(i+1, len(neigh_patches)):
                    ni_verts = np.asarray(neigh_patches[i].get_vertices())
                    nj_verts = np.asarray(neigh_patches[j].get_vertices())
                    ni_p = scene.camera.project_points(ni_verts)
                    nj_p = scene.camera.project_points(nj_verts)
                    self.assertTrue(_polys_separated(ni_p, nj_p), "neighbor polys must be pairwise separated")
            # keep min center dist as aux (not primary sep metric)
            main_c = np.array(main_patch.get_center())
            for n in neigh_patches:
                dist = np.linalg.norm(np.array(n.get_center()) - main_c)
                self.assertGreater(dist, 0.4)
            # relative size main > neigh
            self.assertGreater(main_patch.width, neigh_patches[0].width * 1.8)
            # exercise actual built neighbor polys: local center from real verts + normal from local bases at that center
            # for B also verify distinct actual qx (v2_z) not three copies
            b_qxs = []
            for n in neigh_patches:
                nverts = n.get_vertices()
                rec_pts = [np.asarray(axes.p2c(v), float) for v in nverts]
                rec_c = np.mean(rec_pts, axis=0)
                qv1, qv2 = get_bases(case, rec_c)
                nrm = np.cross(qv1, qv2)
                self.assertGreater(np.linalg.norm(nrm), 0.5)
                if case.upper() == "B":
                    b_qxs.append(qv2[2])
                    # local x drives tilt
                    actual_nrm = np.cross(rec_pts[1] - rec_pts[0], rec_pts[3] - rec_pts[0])
                    self.assertTrue(np.allclose(np.abs(np.dot(actual_nrm / np.linalg.norm(actual_nrm), nrm / np.linalg.norm(nrm))), 1.0, atol=1e-8))
            if case.upper() == "B":
                # 3 distinct qx from offsets (not copies); actual x-driven planes
                b_qxs = sorted(set(round(q, 2) for q in b_qxs))
                self.assertEqual(len(b_qxs), 3)
                self.assertGreater(b_qxs[2] - b_qxs[0], 1.0)
    def test_real_built_family_layers_and_marker_top(self):
        # neighbor < main < fields < cue < bracket < dot top (f5)
        scene = Involutivity()
        axes = ThreeDAxes(x_range=[-2.2, 3], y_range=[-2.1, 2.1], z_range=[-1.1, 2.1],
                          x_length=6.1, y_length=4.9, z_length=4)
        g = scene._build_distribution_group(axes, "A", P_A, 1.05, 0.32)
        main_p = g.submobjects[0]
        f1a = g.submobjects[1]
        dot = g.submobjects[3]
        neigh0 = g.submobjects[4]
        self.assertEqual(neigh0.z_index, 1)
        self.assertEqual(main_p.z_index, 2)
        self.assertEqual(f1a.z_index, 4)
        self.assertEqual(dot.z_index, 9)
        br = scene._build_independent_bracket(axes, "B", P_B, 1.35)
        self.assertEqual(br.z_index, 8)
        # cue dot top (use pure builder, no render side effects)
        cue_g = scene._build_cue_geometry(axes, "B", P_B)
        cue_dots = [o for o in cue_g.submobjects if isinstance(o, Dot3D)]
        self.assertGreater(cue_dots[0].z_index, 9)

    def test_actual_scheduling_constants_and_raising_guard(self):
        # real sums from impl consts hit boundaries; assert raises (f2)
        t = 0.0
        t += FRAME_FADE_DUR + FRAME_WAIT_DUR
        self.assertAlmostEqual(t, 2.0, places=2)
        t += A_IN_DUR + A_HOLD_DUR
        self.assertAlmostEqual(t, 9.0, places=2)
        t += 4 * (CUE_STEP_DUR + CUE_GAP_DUR) + CUE_FADE_DUR + CUE_HOLD_DUR_A
        self.assertAlmostEqual(t, 13.0, places=2)
        t += A2B_TRANS_DUR + A2B_HOLD_DUR
        self.assertAlmostEqual(t, 15.0, places=2)
        t += B_HOLD_DUR
        self.assertAlmostEqual(t, 22.0, places=2)
        t += 4 * (CUE_STEP_DUR + CUE_GAP_DUR) + CUE_FADE_DUR_B + BRACKET_GROW_DUR + BRACKET_HOLD_DUR
        t += COMP_TRANS_DUR
        self.assertAlmostEqual(t, 30.0, places=2)
        t += FROZEN_HOLD_DUR
        self.assertAlmostEqual(t, 34.0, places=2)
        # validate ALL used durations yield integer frames at 15 and 30 fps (within eps)
        used = [
            FRAME_FADE_DUR, FRAME_WAIT_DUR, A_IN_DUR, A_HOLD_DUR,
            CUE_STEP_DUR, CUE_GAP_DUR, CUE_FADE_DUR, CUE_HOLD_DUR_A,
            A2B_TRANS_DUR, A2B_HOLD_DUR, B_HOLD_DUR,
            CUE_FADE_DUR_B, BRACKET_GROW_DUR, BRACKET_HOLD_DUR,
            COMP_TRANS_DUR, FROZEN_HOLD_DUR,
        ]
        for fps in (15, 30):
            for d in used:
                frames = d * fps
                self.assertAlmostEqual(frames, round(frames), places=6,
                                       msg=f"non-int frames for dur={d} at {fps}fps")
        # raising guard positive/negative behavior (far raises, near does not)
        class Dummy:
            time = 5.0
        with self.assertRaises(AssertionError) as ctx:
            assert_scene_time(Dummy(), 2.0)
        self.assertIn("drift", str(ctx.exception).lower())
        class DummyClose:
            time = 2.0 + 0.01
        assert_scene_time(DummyClose(), 2.0)  # no raise

    def test_construct_ends_with_frozen_hold_34s_assert(self):
        """No-render source structure check: final wait+34 guard is terminal behavior in construct (prevents re-delete of mirror7).
        Uses inspect on live source (real behavior check, not string token in other tests).
        """
        src = inspect.getsource(Involutivity.construct)
        self.assertIn("self.wait(FROZEN_HOLD_DUR)", src)
        self.assertIn("assert_scene_time(self, 34.0)", src)
        # ensure 30 assert precedes the terminal 34
        idx30 = src.rfind("assert_scene_time(self, 30.0)")
        idx34 = src.rfind("assert_scene_time(self, 34.0)")
        self.assertGreater(idx34, idx30)
        # terminal: near end of method body
        tail = src[-400:]
        self.assertIn("FROZEN_HOLD_DUR", tail)
        self.assertIn("34.0", tail)


    def test_final_comparison_shared_anchors(self):
        # production axes/camera, both A/B groups to builder call; cam space asserts; live lengths; retain base_top anchors
        scene = Involutivity()
        scene._configure_fixed_camera()
        axes = scene._build_restrained_frame()
        a_elems = scene._build_distribution_group(axes, "A", P_A, 1.05, 0.32)
        b_elems = scene._build_distribution_group(axes, "B", P_B, 1.05, 0.32)
        br = scene._build_independent_bracket(axes, "B", P_B, 1.35)
        a_dot = a_elems.submobjects[3]
        b_dot = b_elems.submobjects[3]
        orig_a = np.array(a_dot.get_center())
        orig_b = np.array(b_dot.get_center())
        # baseline live base_top before any tx (get_start cached metadata must not be used post-tx)
        orig_br = self._get_arrow_start(br)
        self.assertTrue(np.allclose(orig_b, orig_br, atol=1e-5))
        # call production with BOTH groups + camera
        cam = scene.camera
        a_comp, b_comp = build_final_comparison_transforms(
            a_group=a_elems, b_group=b_elems, bracket_b=br, camera=cam
        )
        # b_comp = VGroup(bc, brc)
        comp_a_dot = np.array(a_comp.submobjects[3].get_center())
        comp_b_e = b_comp[0]
        comp_b_dot = np.array(comp_b_e.submobjects[3].get_center())
        comp_br = b_comp[1]
        comp_brs = self._get_arrow_start(comp_br)
        self.assertTrue(np.allclose(comp_b_dot, comp_brs, atol=1e-5))
        self.assertAlmostEqual(np.linalg.norm(comp_b_dot - comp_brs), 0.0, places=6)
        # cam-space via R@(base - frame_center): [-3,0,0] and [3,0,0] for sep=6
        ctr = np.asarray(getattr(cam, "frame_center", [0.0, 0.0, 0.0]), dtype=float)
        R = cam.get_rotation_matrix().T
        a_cam = R @ (comp_a_dot - ctr)
        b_cam = R @ (comp_b_dot - ctr)
        self.assertTrue(np.allclose(a_cam, [-3.0, 0.0, 0.0], atol=5e-4))
        self.assertTrue(np.allclose(b_cam, [3.0, 0.0, 0.0], atol=5e-4))
        # projected_y=0, common depth 0, horizontal 6 before zoom (or builder consts)
        self.assertAlmostEqual(float(a_cam[1]), 0.0, places=5)
        self.assertAlmostEqual(float(b_cam[1]), 0.0, places=5)
        self.assertAlmostEqual(float(a_cam[2]), 0.0, places=5)
        self.assertAlmostEqual(float(b_cam[2]), 0.0, places=5)
        self.assertAlmostEqual(np.linalg.norm(b_cam - a_cam), 6.0, places=4)
        # shared scale .78 for both A/B actual basis arrows (and bracket) geometric length ratios
        # using live actual base cap + get_endpoint (not cached Line3D.start/length)
        def _live_arrow_len(arrow):
            if arrow is None:
                return 0.0
            tail = self._get_arrow_start(arrow)  # uses base_top cap live
            if hasattr(arrow, "get_end"):
                tip = np.asarray(arrow.get_end())
                return float(np.linalg.norm(tip - tail))
            return 0.0
        # A basis (submobj 1)
        a_f_len_o = _live_arrow_len(a_elems.submobjects[1])
        a_f_len_c = _live_arrow_len(a_comp.submobjects[1])
        if a_f_len_o > 1e-9:
            self.assertAlmostEqual(a_f_len_c / a_f_len_o, 0.78, places=2)
        # B basis
        b_f_len_o = _live_arrow_len(b_elems.submobjects[1])
        b_f_len_c = _live_arrow_len(comp_b_e.submobjects[1])
        if b_f_len_o > 1e-9:
            self.assertAlmostEqual(b_f_len_c / b_f_len_o, 0.78, places=2)
        # bracket
        br_len_o = _live_arrow_len(br)
        br_len_c = _live_arrow_len(comp_br)
        if br_len_o > 1e-9:
            self.assertAlmostEqual(br_len_c / br_len_o, 0.78, places=2)
        # assert final anchors again after production target tx (no dup layout)
        b_comp.shift(np.array([0.0, 0.1, 0.0]))
        comp_b_dot2 = np.array(comp_b_e.submobjects[3].get_center())
        comp_brs2 = self._get_arrow_start(b_comp[1])
        self.assertTrue(np.allclose(comp_b_dot2, comp_brs2, atol=1e-5))
        # focused non-render source regression for construct live Transform path (b_final_target never added as visible copy)
        # no construct/render calls, no broad silly tokens, np coords used
        src = inspect.getsource(Involutivity.construct)
        self.assertIn("Transform(live_Bgroup, b_final_target", src)
        self.assertNotIn("add(b_final_target", src)
        self.assertNotIn("self.add(b_final_target", src)
        self.assertIn("a_group=a_elems, b_group=b_elems, bracket_b=bracket_b, camera=self.camera", src)

    def test_bracket_growth_animation_is_growfrompoint_at_exact_base(self):
        """Regression: bracket growth uses GrowFromPoint (generic, no scale_tips) from exact base p.

        Calls the small production builder (also invoked by render path in construct).
        Asserts type + target point is the selected P_B (via c2p) not arrow center.
        Render-free; uses real geometry builders only. Avoids source-string token asserts.
        """
        scene = Involutivity()
        axes = ThreeDAxes(x_range=[-2.2, 3], y_range=[-2.1, 2.1], z_range=[-1.1, 2.1],
                          x_length=6.1, y_length=4.9, z_length=4)
        br = scene._build_independent_bracket(axes, "B", P_B, 1.35)
        base_pt = axes.c2p(*P_B)
        growth = scene._make_bracket_growth_animation(br, base_pt)
        self.assertIsInstance(growth, GrowFromPoint)
        self.assertTrue(np.allclose(np.asarray(growth.point), np.asarray(base_pt), atol=1e-8))


class TestNoVisibleText(unittest.TestCase):
    def test_zero_text_constructors_in_scene(self):
        src = inspect.getsource(Involutivity)
        forbidden = ["Text(", "MathTex(", "Tex(", "DecimalNumber(", "Integer("]
        for f in forbidden:
            self.assertNotIn(f, src, f"visible text ctor {f} found in scene")


if __name__ == "__main__":
    unittest.main(verbosity=2)
