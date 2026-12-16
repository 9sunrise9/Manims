"""Run from the repository root with python -m unittest frobenius_animations.test_math_cases."""
import unittest

import numpy as np

from frobenius_animations import math_cases as m


class TestFields(unittest.TestCase):
    def test_rank_annihilators_and_brackets(self):
        rng = np.random.default_rng(20261206)
        for p in rng.uniform(-1.4, 1.4, (32,3)):
            x,y,_ = p
            ex = np.exp(x)
            for case in ('A','B'):
                with self.subTest(case=case, point=p):
                    if case=='A':
                        X,Y,omega,bracket = m.case_a_X,m.case_a_Y,m.case_a_omega,m.case_a_bracket
                        DX = np.array([[0,0,0],[0,0,0],[0,1,0]])
                        DY = np.array([[0,0,0],[ex,0,0],[(1+x)*ex,0,0]])
                        expected = np.array([0,ex,x*ex])
                        np.testing.assert_allclose(X(p),[1,0,y])
                        np.testing.assert_allclose(Y(p),expected)
                        np.testing.assert_allclose(omega(p),[-y,-x,1])
                        transverse = 0
                    else:
                        X,Y,omega,bracket = m.case_b_X,m.case_b_Y,m.case_b_omega,m.case_b_bracket
                        DX = np.zeros((3,3))
                        DY = np.array([[0,0,0],[0,0,0],[1,0,0]])
                        expected = np.array([0,0,1])
                        np.testing.assert_allclose(X(p),[1,0,0])
                        np.testing.assert_allclose(Y(p),[0,1,x])
                        np.testing.assert_allclose(omega(p),[0,-x,1])
                        transverse = 1
                    np.testing.assert_allclose(m.numerical_jacobian(X,p),DX,atol=2e-9)
                    np.testing.assert_allclose(m.numerical_jacobian(Y,p),DY,atol=2e-9)
                    np.testing.assert_allclose(DY@X(p)-DX@Y(p),expected,atol=1e-12)
                    np.testing.assert_allclose(bracket(p),expected)
                    self.assertEqual(np.linalg.matrix_rank([X(p),Y(p)]),2)
                    np.testing.assert_allclose([omega(p)@v for v in (X(p),Y(p),bracket(p))],
                                               [0,0,transverse],atol=1e-12)


class TestExactFlows(unittest.TestCase):
    def test_four_exact_junctions_continuity_and_finite_endpoints(self):
        for h in (0.8,0.4,0.2,0.01):
            e = np.exp(h)
            for case, expected in (
                ('A',[(0,0,0),(h,0,0),(h,h*e,h*h*e),(0,h*e,0),(0,h*np.expm1(h),0)]),
                ('B',[(0,0,0),(h,0,0),(h,h,h*h),(0,h,h*h),(0,0,h*h)])):
                points = m.four_step_endpoints(case,h)
                np.testing.assert_allclose(points,expected,atol=1e-14)
                for k,start in enumerate(points[:-1]):
                    np.testing.assert_allclose(m.flow_segment(case,k,start,0),expected[k],atol=1e-14)
                    np.testing.assert_allclose(m.flow_segment(case,k,start,h),expected[k+1],atol=1e-14)

    def test_normalized_displacements_converge_to_bracket(self):
        errors = []
        for h in (0.8,0.4,0.2,0.01):
            normalized_a = m.four_step_endpoints('A',h)[-1]/h**2
            normalized_b = m.four_step_endpoints('B',h)[-1]/h**2
            np.testing.assert_allclose(normalized_a,[0,np.expm1(h)/h,0],atol=1e-12)
            np.testing.assert_allclose(normalized_b,[0,0,1],atol=1e-12)
            errors.append(np.linalg.norm(normalized_a-[0,1,0]))
        self.assertTrue(all(a>b for a,b in zip(errors,errors[1:])))
        self.assertLess(errors[-1],0.0051)

    def test_sampled_velocities_and_leaf_invariant(self):
        rng = np.random.default_rng(735)
        for case in ('A','B'):
            X,Y = (m.case_a_X,m.case_a_Y) if case=='A' else (m.case_b_X,m.case_b_Y)
            for initial in rng.uniform(-0.8,0.8,(5,3)):
                points = m.four_step_endpoints(case,0.8,initial)
                for k,start in enumerate(points[:-1]):
                    for t in np.linspace(0,0.8,7):
                        p = m.flow_segment(case,k,start,t)
                        plus = m.flow_segment(case,k,start,t+1e-6)
                        minus = m.flow_segment(case,k,start,t-1e-6)
                        velocity = (plus-minus)/2e-6
                        np.testing.assert_allclose(velocity,(X,Y)[k%2](p)*(1 if k<2 else -1),atol=2e-9)
                        if case=='A':
                            self.assertAlmostEqual(p[2]-p[0]*p[1],initial[2]-initial[0]*initial[1])
                        else:
                            self.assertAlmostEqual(velocity[2]-p[0]*velocity[1],0,places=8)


class TestSurfaces(unittest.TestCase):
    def test_coordinate_paths_match_graphs_including_first_legs(self):
        for u,v in [(-0.3,0.9),(0.6,-0.1),(1,1),(0,0.7),(0.8,0)]:
            for path in (m.path_a_x_first,m.path_a_y_first,m.path_b_x_first):
                np.testing.assert_allclose(path(u,v),[u,v,u*v],atol=1e-12)
            np.testing.assert_allclose(m.path_b_y_first(u,v),[u,v,0],atol=1e-12)
            # At fixed x=u the displacement v must use actual Y time v/e^u.
            p = np.array([u,0,0])
            np.testing.assert_allclose(m.path_a_x_first(u,v)-p,v/np.exp(u)*m.case_a_Y(p))

    def test_surface_tangencies_and_candidate_failures(self):
        for u,v in [(0.8,0.8),(-0.2,0.7),(0.1,-0.35)]:
            p = m.surface_a(u,v)
            np.testing.assert_allclose(p,[u,v,u*v])
            for tangent in m.surface_a_tangents(u,v):
                self.assertAlmostEqual(m.case_a_omega(p)@tangent,0)
            for name,surface,expected in [('I',m.candidate_surface_I,(v,0)),
                                           ('II',m.candidate_surface_II,(0,-u))]:
                w = m.case_b_omega(surface(u,v))
                su,sv = m.candidate_tangent_vectors(name,u,v)
                h = 1e-6
                np.testing.assert_allclose(su,(surface(u+h,v)-surface(u-h,v))/(2*h),atol=1e-9)
                np.testing.assert_allclose(sv,(surface(u,v+h)-surface(u,v-h))/(2*h),atol=1e-9)
                np.testing.assert_allclose([w@su,w@sv],expected,atol=1e-12)


if __name__=='__main__':
    unittest.main()
