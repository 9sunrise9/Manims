"""Mathematical and scene contracts for the 3-D chart homotopy."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
from manim import ValueTracker, linear

from feedback_linearization_3d import (
    A, FEEDBACK_GAINS, H_s, H_s_inv, D_H_s,
    phi, phi_inv, D_phi, D_phi_inv, open_rhs, feedback_v, control_law,
    closed_rhs, analytic_state, analytic_z, analytic_xdot,
    lyapunov_W, lyapunov_Wdot, make_equation_panel,
    equation_panel_clearance, HIGHLIGHT_SEEDS,
    PHYSICAL_SYSTEM_TEX, CONTROL_TEX, LINEAR_SYSTEM_TEX, EQUATION_FONT_SIZE,
    WARP_HEAD_TEX, WARP_SYSTEM_TEX, WARP_CARD_RAMP,
    PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_WIDTH, FRAME_HEIGHT,
    T_ESTABLISH, T_RUN, T_WARP, T_REVEAL, T_RESET, T_REPLAY, T_FREEZE,
    T_TOTAL, T_MODEL_START, T_MODEL_END, run_rate, model_time_at,
    FeedbackLinearization3DClosedLoop,
)

RNG = np.random.default_rng(20261023)


def _leaves(mobjects):
    """Leaf mobjects (those without submobjects) below ``mobjects``."""
    if isinstance(mobjects, (list, tuple)):
        for item in mobjects:
            yield from _leaves(item)
        return
    if mobjects.submobjects:
        for sub in mobjects.submobjects:
            yield from _leaves(sub)
    else:
        yield mobjects


def _construct_dry_scene():
    """Build the scene without rendering, recording every played animation."""
    class DryScene(FeedbackLinearization3DClosedLoop):
        def __init__(self):
            super().__init__()
            self.records = []
            self.waits = []
            self.stage_history = []
            self.layer_history = []

        def play(self, *animations, **kwargs):
            from manim.animation.animation import prepare_animation
            prepared = [prepare_animation(a) for a in animations]
            for animation in prepared:
                animation.begin()
                animation.interpolate(1.)
                animation.finish()
            self.update_mobjects(0.)
            panel = self.equations
            self.records.append({
                "clock": self.design_clock.get_value(),
                "warp": self.warp.get_value(),
                "reveal": self.reveal.get_value(),
                "run_time": kwargs.get("run_time"),
                "rate_func": kwargs.get("rate_func"),
                "plant": panel.physical_block.get_fill_opacity(),
                "carried": panel.warp_block.get_fill_opacity(),
                "design": panel.linear.get_fill_opacity(),
                "s_shown": panel.s_number.get_value(),
                "t_shown": panel.t_number.get_value(),
            })

        def wait(self, duration=1., **kwargs):
            self.waits.append(duration)
            self.update_mobjects(0.)

    scene = DryScene()
    scene.construct()
    return scene


class HomotopyMathTests(unittest.TestCase):
    def test_inverse_jacobian_and_unit_determinant(self):
        for x in RNG.normal(size=(50, 3)):
            for s in (0., .23, .5, .81, 1.):
                q = H_s(x, s)
                assert_allclose(H_s_inv(q, s), x, atol=1e-12)
                h = 1e-6
                numeric = np.column_stack([(H_s(x+h*np.eye(3)[i],s)-H_s(x-h*np.eye(3)[i],s))/(2*h) for i in range(3)])
                assert_allclose(D_H_s(x,s), numeric, atol=2e-8)
                self.assertAlmostEqual(np.linalg.det(D_H_s(x,s)), 1., places=12)

    def test_homotopy_endpoints(self):
        for x in RNG.normal(size=(20,3)):
            assert_allclose(H_s(x,0), x, atol=0)
            assert_allclose(H_s(x,1), phi(x), atol=1e-14)

    def test_physical_norm_is_not_globally_exponential(self):
        # For x0=(R,0,0), z0=(R,R^2,2R^3); at pi, leading cubic/quadratic
        # terms give the exact polynomial expression stated by the contract.
        # In particular, for arbitrarily large R, |x(pi)|/|x(0)| is unbounded,
        # contradicting every uniform exponential bound C exp(-lambda t).
        R=20.
        x0=np.array([R,0.,0.])
        actual=analytic_state(np.pi,x0)[0]
        expected=np.exp(-np.pi)*(3*R+4*R**2+4*R**3)
        self.assertAlmostEqual(actual, expected, places=9)


class ControlMathTests(unittest.TestCase):
    """The brief's mathematics: the plant, the transform and the gains."""

    def test_gains_are_the_briefed_ones(self):
        self.assertEqual(tuple(FEEDBACK_GAINS), (2.0, 4.0, 3.0))
        assert_allclose(A[2], [-2.0, -4.0, -3.0], atol=0)

    def test_transform_and_inverse_differential(self):
        for x in RNG.normal(size=(40, 3)):
            z = phi(x)
            assert_allclose(phi_inv(z), x, atol=1e-13)
            h = 1e-6
            numeric = np.column_stack([
                (phi(x + h * np.eye(3)[i]) - phi(x - h * np.eye(3)[i]))
                / (2 * h) for i in range(3)])
            assert_allclose(D_phi(x), numeric, atol=2e-8)
            assert_allclose(D_phi_inv(z), np.linalg.inv(D_phi(x)), atol=1e-9)

    def test_plant_is_the_physical_system(self):
        for x in RNG.normal(size=(20, 3)):
            assert_allclose(open_rhs(x, 0.0), [x[0] ** 2 + x[1], x[2], 0.0],
                            atol=1e-15)

    def test_control_law_decomposes_into_the_two_underbraced_parts(self):
        for x in RNG.normal(size=(30, 3)):
            z1, z2, z3 = phi(x)
            compensation = -2.0 * z2 ** 2 - 2.0 * z1 * z3
            stabilization = -2.0 * z1 - 4.0 * z2 - 3.0 * z3
            self.assertAlmostEqual(control_law(x),
                                   compensation + stabilization, places=13)
            self.assertAlmostEqual(control_law(x),
                                   compensation + feedback_v(phi(x)), places=13)

    def test_closed_loop_flow_and_velocity(self):
        for x0 in HIGHLIGHT_SEEDS:
            assert_allclose(analytic_xdot(0.0, x0), closed_rhs(x0), atol=1e-10)
            assert_allclose(analytic_z(0.0, phi(x0)), phi(x0), atol=1e-15)
            for t in (0.0, 0.4, 2.0, T_MODEL_END):
                assert_allclose(analytic_z(t, phi(x0)),
                                phi(analytic_state(t, x0)), atol=1e-11)

    def test_closed_loop_matrix_and_modal_solution(self):
        for z0 in RNG.normal(size=(20, 3)):
            h = 1e-6
            numeric = (analytic_z(h, z0) - analytic_z(-h, z0)) / (2 * h)
            assert_allclose(numeric, A @ z0, atol=1e-7)

    def test_lyapunov_function_decreases(self):
        for x in RNG.normal(size=(20, 3)):
            self.assertAlmostEqual(lyapunov_Wdot(x), -2.0 * lyapunov_W(x),
                                   places=12)
            self.assertGreaterEqual(lyapunov_W(x), 0.0)


class TimelineTests(unittest.TestCase):
    def test_total_and_equal_run_times(self):
        self.assertAlmostEqual(T_TOTAL,
                               T_ESTABLISH + T_RUN + T_WARP + T_REVEAL
                               + T_RESET + T_REPLAY + T_FREEZE, places=12)
        self.assertEqual(T_RUN, T_REPLAY)
        self.assertGreater(T_WARP, 0.0)
        self.assertGreater(T_REVEAL, 0.0)
        self.assertGreater(T_RESET, 0.0)

    def test_run_rate_is_linear_and_shared(self):
        for fraction in np.linspace(0.0, 1.0, 11):
            self.assertAlmostEqual(run_rate(fraction), fraction, places=15)
            self.assertAlmostEqual(model_time_at(fraction),
                                   T_MODEL_START + (T_MODEL_END - T_MODEL_START)
                                   * fraction, places=15)
        self.assertAlmostEqual(model_time_at(1.0), T_MODEL_END, places=15)
        self.assertAlmostEqual(model_time_at(0.0), T_MODEL_START, places=15)

    def test_wall_clock_seconds_per_model_second_match(self):
        self.assertAlmostEqual(T_RUN / (T_MODEL_END - T_MODEL_START),
                               T_REPLAY / (T_MODEL_END - T_MODEL_START),
                               places=12)


class SceneSequenceTests(unittest.TestCase):
    """The four-stage timeline, as actually played."""

    @classmethod
    def setUpClass(cls):
        cls.scene = _construct_dry_scene()

    def test_stage_history(self):
        self.assertEqual(self.scene.stage_history,
                         [("physical", 0.0), ("warp", 1.0), ("reveal", 1.0),
                          ("reset", 0.0), ("linear", 1.0)])

    def test_waits_only_at_the_ends(self):
        self.assertEqual(len(self.scene.waits), 2)
        self.assertAlmostEqual(sum(self.scene.waits),
                               T_ESTABLISH + T_FREEZE, places=12)

    def test_warp_freezes_the_model_time(self):
        records = self.scene.records
        self.assertEqual(len(records), 6)
        warp_play = records[1]
        self.assertAlmostEqual(warp_play["run_time"], T_WARP, places=12)
        # clock is at the end of the physical run and stays there
        self.assertAlmostEqual(records[0]["clock"], T_MODEL_END, places=12)
        self.assertAlmostEqual(warp_play["clock"], T_MODEL_END, places=12)
        self.assertAlmostEqual(warp_play["warp"], 1.0, places=12)

    def test_physical_run_is_linear_and_full_length(self):
        first = self.scene.records[0]
        self.assertAlmostEqual(first["run_time"], T_RUN, places=12)
        self.assertIs(first["rate_func"], linear)
        self.assertAlmostEqual(first["clock"], T_MODEL_END, places=12)
        self.assertAlmostEqual(first["warp"], 0.0, places=12)

    def test_reset_rewinds_to_the_same_initial_states(self):
        records = self.scene.records
        # play 3 is the fade-out of the markers, still at the end of the run;
        # the clock is rewound between the two halves of the reset.
        self.assertAlmostEqual(records[3]["clock"], T_MODEL_END, places=12)
        self.assertAlmostEqual(records[4]["clock"], T_MODEL_START, places=12)
        self.assertAlmostEqual(records[3]["run_time"], T_RESET / 2, places=12)
        self.assertAlmostEqual(records[4]["run_time"], T_RESET / 2, places=12)

    def test_card_shows_the_three_phases_in_order(self):
        records = self.scene.records
        self.assertAlmostEqual(records[0]["plant"], 1.0, places=9)
        self.assertAlmostEqual(records[0]["carried"], 0.0, places=9)
        self.assertAlmostEqual(records[1]["plant"], 0.0, places=9)
        self.assertAlmostEqual(records[1]["carried"], 1.0, places=9)
        self.assertAlmostEqual(records[1]["design"], 0.0, places=9)
        self.assertAlmostEqual(records[1]["s_shown"], 1.0, places=6)
        self.assertAlmostEqual(records[1]["t_shown"], T_MODEL_END, places=6)
        self.assertAlmostEqual(records[2]["carried"], 0.0, places=9)
        self.assertAlmostEqual(records[2]["design"], 1.0, places=9)
        self.assertAlmostEqual(records[5]["design"], 1.0, places=9)
        self.assertAlmostEqual(records[5]["t_shown"], T_MODEL_END, places=6)

    def test_replay_is_linear_and_identical_in_length(self):
        last = self.scene.records[5]
        self.assertAlmostEqual(last["run_time"], T_REPLAY, places=12)
        self.assertIs(last["rate_func"], linear)
        self.assertAlmostEqual(last["clock"], T_MODEL_END, places=12)
        self.assertAlmostEqual(last["warp"], 1.0, places=12)
        self.assertAlmostEqual(last["reveal"], 1.0, places=12)

    def test_scene_exposes_the_documented_handles(self):
        for name in ("net", "z_net", "axis_frame", "design_axes", "paths",
                     "dots", "equations", "design_labels", "warp", "reveal",
                     "design_clock", "replay_clock"):
            self.assertTrue(hasattr(self.scene, name), name)
        self.assertIs(self.scene.design_clock, self.scene.replay_clock)
        self.assertEqual(len(self.scene.paths), len(HIGHLIGHT_SEEDS))
        self.assertEqual(len(self.scene.dots), len(HIGHLIGHT_SEEDS))


class EquationContractTests(unittest.TestCase):
    def test_physical_phase_text(self):
        self.assertIn(r"\dot x_1 = x_1^2+x_2", PHYSICAL_SYSTEM_TEX)
        self.assertIn(r"\dot x_2 = x_3", PHYSICAL_SYSTEM_TEX)
        self.assertIn(r"\dot x_3 = u", PHYSICAL_SYSTEM_TEX)
        self.assertIn(r"\underbrace{-2z_2^2-2z_1z_3}"
                      r"_{\text{compensation}}", CONTROL_TEX)
        self.assertIn(r"\underbrace{-2z_1-4z_2-3z_3}"
                      r"_{\text{stabilization}}", CONTROL_TEX)

    def test_linear_phase_text(self):
        self.assertIn(r"\dot z_1 = z_2", LINEAR_SYSTEM_TEX)
        self.assertIn(r"\dot z_2 = z_3", LINEAR_SYSTEM_TEX)
        self.assertIn(r"\dot z_3 = -2z_1-4z_2-3z_3", LINEAR_SYSTEM_TEX)

    def test_warp_phase_text(self):
        self.assertEqual(WARP_HEAD_TEX, r"q=H_s(x)")
        self.assertIn(r"q_1 = x_1", WARP_SYSTEM_TEX)
        self.assertIn(r"q_2 = x_2+s\,x_1^2", WARP_SYSTEM_TEX)
        self.assertIn(r"q_3 = x_3+2s\,x_1\left(x_2+x_1^2\right)",
                      WARP_SYSTEM_TEX)
        self.assertGreater(WARP_CARD_RAMP, 0.0)
        self.assertLess(WARP_CARD_RAMP, 0.5)

    def test_card_geometry_and_clearance(self):
        reveal = ValueTracker(0.0)
        panel = make_equation_panel(ValueTracker(0.0), reveal,
                                    ValueTracker(0.0))
        self.assertEqual(panel.physical_tex, PHYSICAL_SYSTEM_TEX)
        self.assertEqual(panel.control_tex, CONTROL_TEX)
        self.assertEqual(panel.linear_tex, LINEAR_SYSTEM_TEX)
        self.assertAlmostEqual(EQUATION_FONT_SIZE, 30.0, places=12)
        left, top, right, bottom = panel.pixel_bbox
        self.assertGreaterEqual(left, 20)
        self.assertGreaterEqual(top, 20)
        self.assertLessEqual(right, PIXEL_WIDTH - 20)
        self.assertLessEqual(bottom, PIXEL_HEIGHT - 20)
        self.assertGreater(right - left, 500)   # larger equations, as briefed
        self.assertTrue(equation_panel_clearance(panel, samples=5))

    def test_card_carries_three_distinct_phases(self):
        warp = ValueTracker(0.0)
        reveal = ValueTracker(0.0)
        clock = ValueTracker(T_MODEL_END)
        panel = make_equation_panel(warp, reveal, clock)
        card_box = panel.card_pixel_bbox
        panel.update(0)
        self.assertAlmostEqual(panel.physical_block.get_fill_opacity(), 1.0,
                               places=12)
        self.assertAlmostEqual(panel.warp_block.get_fill_opacity(), 0.0,
                               places=12)
        self.assertAlmostEqual(panel.linear.get_fill_opacity(), 0.0, places=12)
        warp.set_value(WARP_CARD_RAMP * 0.5)
        panel.update(0)
        self.assertAlmostEqual(panel.physical_block.get_fill_opacity(), 0.5,
                               places=12)
        self.assertAlmostEqual(panel.warp_block.get_fill_opacity(), 0.5,
                               places=12)
        self.assertAlmostEqual(panel.linear.get_fill_opacity(), 0.0, places=12)
        warp.set_value(0.5)
        panel.update(0)
        self.assertAlmostEqual(panel.physical_block.get_fill_opacity(), 0.0,
                               places=12)
        self.assertAlmostEqual(panel.warp_block.get_fill_opacity(), 1.0,
                               places=12)
        self.assertAlmostEqual(panel.s_number.get_value(), 0.5, places=6)
        self.assertAlmostEqual(panel.t_number.get_value(), T_MODEL_END,
                               places=6)
        reveal.set_value(1.0)
        panel.update(0)
        self.assertAlmostEqual(panel.warp_block.get_fill_opacity(), 0.0,
                               places=12)
        self.assertAlmostEqual(panel.linear.get_fill_opacity(), 1.0, places=12)
        # one card, unchanged by any phase switch
        self.assertEqual(panel.card.get_fill_color().to_hex().lower(),
                         "#ffffff")
        self.assertAlmostEqual(float(panel.card.get_fill_opacity()), 1.0,
                               places=12)
        self.assertEqual(panel.card_pixel_bbox, card_box)
        # every block is printed inside the card (frame coordinates)
        for block in (panel.physical_block, panel.warp_block, panel.linear):
            left_px = (block.get_left()[0] + FRAME_WIDTH / 2) * 135.0
            right_px = (block.get_right()[0] + FRAME_WIDTH / 2) * 135.0
            top_px = (FRAME_HEIGHT / 2 - block.get_top()[1]) * 135.0
            bottom_px = (FRAME_HEIGHT / 2 - block.get_bottom()[1]) * 135.0
            self.assertGreaterEqual(left_px, card_box[0] - 1e-6)
            self.assertLessEqual(right_px, card_box[2] + 1e-6)
            self.assertGreaterEqual(top_px, card_box[1] - 1e-6)
            self.assertLessEqual(bottom_px, card_box[3] + 1e-6)


if __name__ == "__main__":
    unittest.main()
