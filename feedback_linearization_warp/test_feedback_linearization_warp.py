"""Independent math/behavior tests for feedback_linearization_warp (production only).

These tests import and exercise the production implementation (no duplicated ref_ model copies).
Coverage:
- exact model rhs (open/closed) via prod + scipy solve_ivp reference
- feedback alpha sign and cancellation (chain + finite-diff)
- Phi / Phi^{-1} roundtrips and Jacobian (analytic + FD)
- open-loop trajectories are exactly horizontal (x2 const)
- closed-loop invariants (x1dot == c, x2 == c - x1^2) analytic
- exact same trajectory images under Phi (point correspondence)
- homotopy F_s at s=0/1 and pushforward DFs @ f ; intermediate y = c - (1-s)x1^2
- continuity at feedback switch
- boundedness for chosen seeds and timeline (no blowup/clip) -- shared geo
- arrow + grid envelopes over full t/s range using shared ARROW_ANCHORS / GRID_SOURCES
- marker/trail interpolation (continuous, endpt matches marker)
- zero on-screen Text/MathTex creation (AST audit of source)
- derivative checks via chain rule and closed form

No on-screen text in scene. Use stdlib unittest. Robust exit status.
Run:
  python -m unittest test_feedback_linearization_warp -v
  OR
  /workspace/.venvs/manim/bin/python -m unittest test_feedback_linearization_warp -v
"""

import ast
import sys
import unittest

from manim import VMobject, Axes, ValueTracker, VGroup
import numpy as np
from numpy.testing import assert_allclose

from scipy.integrate import solve_ivp

# Import PRODUCTION (not copies)
from feedback_linearization_warp import (
    open_rhs, closed_rhs, alpha, phi, phi_inv, F_s, DF_s, pushforward_field,
    closed_state, c_from_state, simulate_open,
    _interp_from_samples, get_closed_trail_prefix,
    OPEN_ICS, T_MODEL_SWITCH, T_MODEL_MORPH, T_CLOSED,
    T_ESTABLISH, T_OPEN, T_FEEDBACK_HOLD, T_MORPH, T_RECALL, T_FREEZE,
    ARROW_ANCHORS, GRID_SOURCES,
    X_MIN, X_MAX, Y_MIN, Y_MAX,
    ARROW_LEN,
    LEFT_SHIFT, build_trajectory_data, make_trajectory_curve,
    make_closed_trajectory_curve, make_final_source_parabolas_and_dots,
)


class TestFLWarpMath(unittest.TestCase):
    def test_open_loop_is_horizontal_and_rhs(self):
        """Open u=0 => dx2/dt ==0 exactly; dx1 = x2 + x1^2"""
        for x in [np.array([0.0, -0.8]), np.array([-1.3, -0.5]), np.array([0.9, -1.2])]:
            f = open_rhs(x)
            self.assertAlmostEqual(f[1], 0.0, places=12)
            self.assertAlmostEqual(f[0], x[1] + x[0]**2, places=12)

    def test_alpha_and_closed_field_sign(self):
        """alpha = -2 x1 (x2+x1^2) ; closed field (c, -2 x1 c) with c=z2"""
        x = np.array([0.4, 0.3], dtype=float)
        a = alpha(x)
        z2 = c_from_state(x)
        self.assertAlmostEqual(a, -2.0 * 0.4 * z2, places=12)
        f = closed_rhs(x)
        self.assertAlmostEqual(f[0], z2, places=12)
        self.assertAlmostEqual(f[1], -2.0 * 0.4 * z2, places=12)

    def test_phi_and_inverse_exact(self):
        """Phi global diff, roundtrip identity on literal points"""
        for x_lit in [np.array([0.,0.]), np.array([1.1, -0.6]), np.array([-0.7, 1.4]), np.array([2.0, 0.0])]:
            z = phi(x_lit)
            assert_allclose(z, np.array([x_lit[0], x_lit[1] + x_lit[0]**2]), atol=1e-12)
            x2 = phi_inv(z)
            assert_allclose(x2, x_lit, atol=1e-12)

    def test_closed_loop_invariants_analytic(self):
        """For v=0: x1dot==c, x2==c-x1^2, derivative matches field at sampled t"""
        for ic in OPEN_ICS:
            c = c_from_state(ic)
            xs = np.array([-1.1, c - (-1.1)**2 ], dtype=float)
            c = c_from_state(xs)
            for t in [0.0, 0.8, 2.3, 4.1]:
                x = closed_state(t, xs, c)
                f = closed_rhs(x)
                self.assertAlmostEqual(f[0], c, places=10)
                self.assertAlmostEqual(x[1], c - x[0]**2, places=10)
                self.assertAlmostEqual(f[1], -2.0 * x[0] * c, places=10)

    def test_open_trajectory_x2_constant(self):
        """Simulated open paths must keep x2 constant (within numeric tol)"""
        for ic in OPEN_ICS:
            xs = simulate_open(ic, T_MODEL_MORPH, n=300)
            x2s = xs[:, 1]
            assert_allclose(x2s, x2s[0], atol=5e-4)

    def test_exact_phi_maps_closed_to_horizontal(self):
        """Every point on a closed (parabola) trajectory maps to const z2 (horizontal in z)"""
        for ic in OPEN_ICS:
            c = c_from_state(ic)
            xs = np.array([-1.0, c - (-1.0)**2], dtype=float)
            c = c_from_state(xs)
            for t in np.linspace(0, 3.0, 7):
                x = closed_state(t, xs, c)
                z = phi(x)
                self.assertAlmostEqual(z[1], c, places=12)
                self.assertAlmostEqual(z[0], xs[0] + c * t, places=10)

    def test_homotopy_identity_and_phi_and_pushforward(self):
        """F_0 = id, F_1 = Phi; pushforward uses DF @ f_cl (chain rule)"""
        x = np.array([1.15, -0.35], dtype=float)
        fcl = closed_rhs(x)
        assert_allclose(F_s(x, 0.0), x, atol=1e-12)
        assert_allclose(F_s(x, 1.0), phi(x), atol=1e-12)
        for s in [0.0, 0.25, 0.5, 0.75, 1.0]:
            pushed = pushforward_field(x, s, fcl)
            if abs(s - 1.0) < 1e-9:
                z = phi(x)
                c = z[1]
                self.assertAlmostEqual(pushed[0], c, places=10)
                self.assertAlmostEqual(pushed[1], 0.0, places=10)
            if abs(s) < 1e-9:
                assert_allclose(pushed, fcl, atol=1e-10)

    def test_feedback_switch_continuity(self):
        """State at switch instant is identical for open->closed; no jump"""
        for ic in OPEN_ICS:
            xs_open = simulate_open(ic, T_MODEL_SWITCH, n=100)
            x_switch = xs_open[-1]
            c = c_from_state(x_switch)
            x_cl0 = closed_state(0.0, x_switch, c)
            assert_allclose(x_cl0, x_switch, atol=1e-12)

    def test_bounded_viewport_for_timeline(self):
        """All displayed states (open+closed segments) must lie inside declared viewport"""
        for ic in OPEN_ICS:
            xs_o = simulate_open(ic, T_MODEL_SWITCH, n=150)
            assert np.all(np.abs(xs_o[:,0]) < X_MAX + 0.02)
            assert np.all(np.abs(xs_o[:,1]) < Y_MAX + 0.02)
            xsw = xs_o[-1]
            c = c_from_state(xsw)
            for tt in np.linspace(0, T_MODEL_MORPH - T_MODEL_SWITCH, 80):
                xc = closed_state(tt, xsw, c)
                self.assertLess(abs(xc[0]), X_MAX + 0.02, f"closed x1 blow {xc}")
                self.assertLess(abs(xc[1]), Y_MAX + 0.02)

    def test_chain_rule_DPhi_and_feedback_cancellation(self):
        """DPhi @ f_open contains the 2x1 term; alpha exactly cancels it for closed"""
        x = np.array([0.85, -0.4], dtype=float)
        f_open = open_rhs(x)
        DPhi = DF_s(x, 1.0)
        dz_open = DPhi @ f_open
        z2dot_open = dz_open[1]
        self.assertAlmostEqual(z2dot_open, 2*x[0]*f_open[0] + f_open[1], places=12)
        f_cl = closed_rhs(x)
        dz_cl = DPhi @ f_cl
        self.assertAlmostEqual(dz_cl[1], 0.0, places=10)

    def test_point_correspondence_preserved_under_homotopy(self):
        """F_s image of closed parabola: y = c - (1-s)*x1^2 ; horizontal ONLY at s=1"""
        c = 0.85
        xsw = np.array([-1.4, c - (-1.4)**2])
        phys_pts = [closed_state(tt, xsw, c) for tt in np.linspace(0, 2.0, 5)]
        for s in [0.0, 0.3, 0.7, 1.0]:
            images = [F_s(p, s) for p in phys_pts]
            if abs(s - 1.0) < 1e-9:
                assert_allclose([im[1] for im in images], c, atol=1e-12)
            else:
                expected_y = [c - (1.0 - s) * p[0]**2 for p in phys_pts]
                assert_allclose([im[1] for im in images], expected_y, atol=1e-10)
            if s == 0.0:
                assert_allclose(images, phys_pts, atol=1e-12)

    def test_simulate_open_matches_scipy(self):
        """Production simulate_open matches independent scipy solve_ivp reference"""
        for ic in OPEN_ICS:
            t_end = 0.25
            xs_prod = simulate_open(ic, t_end, n=60)
            def rhs(t, x): return open_rhs(x)
            sol = solve_ivp(rhs, [0, t_end], ic, t_eval=np.linspace(0, t_end, 60),
                            rtol=1e-8, atol=1e-8)
            assert_allclose(xs_prod, sol.y.T, atol=1e-4)

    def test_finite_diff_DF_and_push(self):
        """DF_s approx by FD; pushforward consistent"""
        x = np.array([0.7, -0.3])
        s = 0.6
        f = closed_rhs(x)
        DF = DF_s(x, s)
        h = 1e-6
        for i in range(2):
            dx = np.zeros(2); dx[i] = h
            dF = (F_s(x + dx, s) - F_s(x - dx, s)) / (2*h)
            assert_allclose(dF, DF[:, i], atol=1e-5)
        pushed = pushforward_field(x, s, f)
        self.assertGreater(np.linalg.norm(pushed), 0.01)

    def test_shared_geometry_anchors_grid_fit_all_s(self):
        """Shared ARROW_ANCHORS and GRID_SOURCES + their arrow/grid envelopes fit for all s"""
        for anc in ARROW_ANCHORS:
            for s in np.linspace(0.0, 1.0, 7):
                p0 = F_s(anc, s)
                self.assertLess(abs(p0[0]), X_MAX - 0.2)
                self.assertLess(abs(p0[1]), Y_MAX - 0.2)
                for f in (open_rhs, closed_rhs):
                    pf = pushforward_field(anc, s, f(anc))
                    n = np.linalg.norm(pf)
                    if n > 1e-9:
                        p1 = p0 + (ARROW_LEN / n) * pf
                        self.assertLess(abs(p1[0]), X_MAX - 0.15)
                        self.assertLess(abs(p1[1]), Y_MAX - 0.15)
        for src in GRID_SOURCES:
            for s in np.linspace(0.0, 1.0, 5):
                for p in src:
                    mp = F_s(p, s)
                    self.assertLess(abs(mp[0]), X_MAX - 0.1)
                    self.assertLess(abs(mp[1]), Y_MAX - 0.1)

    def test_marker_trail_interp_continuous_and_endpoint_match(self):
        """Interp is continuous (not floor hop); trail endpt exactly equals marker pos at any frac"""
        samples = np.array([[0.,0.], [0.1,0.], [0.3,0.], [0.6,0.]])
        for fr in [0.0, 0.1, 0.33, 0.67, 0.999]:
            phys = _interp_from_samples(samples, fr)
            k = int(fr * (len(samples)-1))
            f = fr*(len(samples)-1) - k
            if k >= len(samples)-1:
                trail_end = samples[-1]
            else:
                trail_end = (1-f)*samples[k] + f*samples[k+1]
            assert_allclose(phys, trail_end, atol=1e-12)
        # literal closed-state fixture (independently derived; replaces invalid generic near-start bound)
        x_switch = np.array([-0.7, 0.15])
        c = 0.64
        t = 0.25
        x = closed_state(t, x_switch, c)
        self.assertAlmostEqual(x[0], -0.54, places=4)
        self.assertAlmostEqual(x[1], 0.3484, places=4)

    def test_no_text_object_creation(self):
        """AST audit: production scene creates zero Text/MathTex (no on-screen text)"""
        src_path = __file__.replace("test_feedback_linearization_warp.py",
                                    "feedback_linearization_warp.py")
        with open(src_path, "r", encoding="utf-8") as f:
            src = f.read()
        tree = ast.parse(src)
        bad = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in ("Text", "MathTex"):
                    bad.append(node.lineno)
                if isinstance(node.func, ast.Attribute) and node.func.attr in ("Text", "MathTex"):
                    bad.append(node.lineno)
        self.assertEqual(bad, [], f"Text/MathTex creations found at lines: {bad}")

    def test_zero_fill_on_production_curve_mobjects(self):
        """Regression: actual prod trail/curve/para VMobject lifecycle has fill_opacity=0 after create+set_stroke (no blobs)."""
        # use real prod helper (the one used by scene for open/closed/para); 3D points
        tr = make_trajectory_curve([(0., 0., 0.), (1., 0., 0.)], width=2.1, opacity=0.85)
        self.assertAlmostEqual(tr.get_fill_opacity(), 0.0, places=6)
        # production style/update path after opacity changes
        tr.set_stroke(opacity=0.22)
        self.assertAlmostEqual(tr.get_fill_opacity(), 0.0, places=6)
        # closed style
        cl = make_trajectory_curve([(0.,0.,0.), (0.5,0.1,0.)], width=2.6, opacity=0.0)
        cl.set_stroke(opacity=0.95)
        self.assertAlmostEqual(cl.get_fill_opacity(), 0.0, places=6)
        # para final
        pa = make_trajectory_curve([(0.,0.,0.), (1.,0.,0.)], width=2.4, opacity=0.0)
        self.assertAlmostEqual(pa.get_fill_opacity(), 0.0, places=6)
    def test_closed_trail_helper_exact_endpoint_matches_marker(self):
        """Helper + analytic end: off-grid t_since trail end == marker closed_state after Fs; open continuous."""
        ic = OPEN_ICS[0]
        xsw = simulate_open(ic, T_MODEL_SWITCH, n=10)[-1]
        c = c_from_state(xsw)  # compute from actual switch state (production invariant, not ic)
        cl_phys = np.stack([closed_state(tt, xsw, c) for tt in np.linspace(0, T_MODEL_MORPH-T_MODEL_SWITCH, 20)])
        for ts in [0.0, 0.25, 0.7, 1.4]:  # t0 + off-sample times in [0,1.4]
            states = get_closed_trail_prefix(ts, xsw, c, cl_phys)
            end = states[-1]
            marker = closed_state(ts, xsw, c)
            assert_allclose(end, marker, atol=1e-12)
            # after F_s for s=0,0.3,1 ; at s=1 y==c horizontal
            for s in [0.0, 0.3, 1.0]:
                fsy = F_s(end, s)[1]
                if abs(s - 1.0) < 1e-9:
                    self.assertAlmostEqual(fsy, c, places=10)
                else:
                    self.assertAlmostEqual(fsy, c - (1-s)*end[0]**2 , places=10)
    def test_grid_and_envelopes_fit_after_seed_grid_fix(self):
        """GRID_SOURCES + F_s all fit declared bounds over s (margin not weakened)."""
        for src in GRID_SOURCES:
            for s in np.linspace(0.0, 1.0, 5):
                for p in src:
                    mp = F_s(p, s)
                    self.assertLess(abs(mp[0]), X_MAX - 0.1)
                    self.assertLess(abs(mp[1]), Y_MAX - 0.05)  # tighter to catch

    def test_final_paired_uses_shared_model_arrays(self):
        """Final comparison dots/envelopes from shared closed_phys (same states), not unrelated."""
        data = build_trajectory_data()
        for md in data:
            phys = md["closed_phys"]
            c = md["c"]
            end_phys = phys[-1]
            # analytic invariant on real closed end
            self.assertAlmostEqual(end_phys[1], c - end_phys[0]**2, places=10)
            end_s0 = F_s(phys[-1], 0.0)
            end_s1 = F_s(phys[-1], 1.0)
            self.assertNotEqual(end_s0[1], end_s1[1])
            # same x1 from shared
            self.assertAlmostEqual(end_s0[0], end_s1[0], places=12)
            # non-overlap/bounds using shared LEFT_SHIFT (no drift)
            shifted_x = end_s0[0] - LEFT_SHIFT
            self.assertLess(abs(shifted_x), X_MAX - 0.1)
            self.assertLess(abs(end_s1[0]), X_MAX - 0.1)
            self.assertLess(abs(end_s1[1]), Y_MAX - 0.1)
            # exact same point image (pre F)
            self.assertAlmostEqual(F_s(phys[-1], 0.0)[0], end_s0[0], places=12)
    def test_timing_phase_semantics(self):
        """Production timing consts and fb hold inside budget; model vs video mapping."""
        self.assertAlmostEqual(T_MODEL_SWITCH, 0.65, places=2)
        self.assertAlmostEqual(T_CLOSED, 6.0, places=2)
        # total 32s exact: 2+6+6+10+4+4
        total = T_ESTABLISH + T_OPEN + T_CLOSED + T_MORPH + T_RECALL + T_FREEZE
        self.assertAlmostEqual(total, 32.0, places=1)

    def test_make_closed_trajectory_curve_real_updater_and_geometry(self):
        """Exercise ACTUAL closed curve factory (used by construct): real VMobject w/ updater attached.
        Tests return+add_updater, opacity 0.95/fill0, nonempty pts, endpoint match to F_s(closed_state).
        After s=1, anchors horizontal (y==c) at same endpoint. Broken wiring/opacity0 will fail.
        """
        data = build_trajectory_data()
        md = data[0]
        model_time = ValueTracker(0.0)
        warp_s = ValueTracker(0.0)
        feedback_active = ValueTracker(0.0)
        dx = X_MAX - X_MIN
        dy = Y_MAX - Y_MIN
        y_len = 6.80
        x_len = y_len * (dx / dy)
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1.0],
            y_range=[Y_MIN, Y_MAX, 1.0],
            x_length=x_len,
            y_length=y_len,
            tips=False,
        )
        curve = make_closed_trajectory_curve(axes, md, model_time, warp_s, feedback_active)
        self.assertIsInstance(curve, VMobject)
        # advance off grid into closed phase
        model_time.set_value(T_MODEL_SWITCH + 0.25)
        feedback_active.set_value(1.0)
        curve.update(0)
        self.assertGreater(len(curve.points), 1)
        self.assertAlmostEqual(curve.get_stroke_opacity(), 0.95, places=2)
        self.assertAlmostEqual(curve.get_fill_opacity(), 0.0, places=6)
        t_since = 0.25
        end_phys = closed_state(t_since, md["x_switch"], md["c"])
        expected = F_s(end_phys, warp_s.get_value())
        exp_pt = axes.c2p(*expected)
        assert_allclose(np.asarray(curve.get_end()), np.asarray(exp_pt), atol=1e-6)
        # warp to 1: horizontal at c, same endpoint
        warp_s.set_value(1.0)
        curve.update(0)
        end_phys_s1 = closed_state(t_since, md["x_switch"], md["c"])
        expected_s1 = F_s(end_phys_s1, 1.0)
        self.assertAlmostEqual(expected_s1[1], md["c"], places=8)
        exp_pt_s1 = axes.c2p(*expected_s1)
        assert_allclose(np.asarray(curve.get_end()), np.asarray(exp_pt_s1), atol=1e-6)

    def test_make_final_source_parabolas_and_dots_real_consumer_objects(self):
        """Exercise ACTUAL final builder (used by construct) on real build data: exactly 3 visible unfilled curves,
        matched shifted dots, retained Phi endpoint geometry (y==c at s=1). Missing add or opacity0 fails.
        """
        data = build_trajectory_data()
        self.assertEqual(len(data), 3)
        dx = X_MAX - X_MIN
        dy = Y_MAX - Y_MIN
        y_len = 6.80
        x_len = y_len * (dx / dy)
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1.0],
            y_range=[Y_MIN, Y_MAX, 1.0],
            x_length=x_len,
            y_length=y_len,
            tips=False,
        )
        para_copies, final_dots = make_final_source_parabolas_and_dots(axes, data)
        self.assertIsInstance(para_copies, VGroup)
        self.assertEqual(len(para_copies), 3)
        for para in para_copies:
            self.assertGreater(len(para.points), 0)
            self.assertAlmostEqual(para.get_stroke_opacity(), 0.9, places=1)
            self.assertAlmostEqual(para.get_fill_opacity(), 0.0, places=6)
        self.assertEqual(len(final_dots), 6)
        for md in data:
            phys = md["closed_phys"]
            c = md["c"]
            end0 = F_s(phys[-1], 0.0)
            shifted = (end0[0] - LEFT_SHIFT, end0[1])
            end1 = F_s(phys[-1], 1.0)
            self.assertAlmostEqual(end1[1], c, places=8)
            self.assertAlmostEqual(end0[0], end1[0], places=10)
            self.assertLess(abs(shifted[0]), X_MAX - 0.1)

if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestFLWarpMath)
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
