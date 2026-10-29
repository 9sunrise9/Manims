"""Behavioural contract tests for the M01 hysteresis scene.

The model is imported from the scene module -- it is never re-implemented here.

Run from the ``m01_hysteresis/`` directory:

    python -m unittest test_m01_hysteresis -v
"""

from __future__ import annotations

import math
import unittest

import numpy as np

from m01_hysteresis import (
    B,
    HOLD_S,
    M_H,
    MOVE_END_S,
    MOVE_S,
    MOVE_START_S,
    STATIC_S,
    T_SWITCH_DOWN,
    T_SWITCH_UP,
    TOTAL_S,
    WHITE_S,
    s_of_t,
    sigma_of_t,
    t_of_s,
    u_of_t,
    y_of_t,
)


class RelayContractTests(unittest.TestCase):
    """The relay is right-continuous and two-valued -- never a single-valued map."""

    def test_upward_switch_is_right_continuous(self):
        # touching the threshold switches: at the switch instant the output is
        # already the NEW value, just before it is still the old one.
        self.assertEqual(sigma_of_t(T_SWITCH_UP), 1)
        self.assertEqual(sigma_of_t(T_SWITCH_UP - 5e-10), -1)
        self.assertAlmostEqual(y_of_t(T_SWITCH_UP), M_H)
        self.assertAlmostEqual(y_of_t(T_SWITCH_UP - 5e-10), -M_H)

    def test_downward_switch_is_right_continuous(self):
        self.assertEqual(sigma_of_t(T_SWITCH_DOWN), -1)
        self.assertEqual(sigma_of_t(T_SWITCH_DOWN - 5e-10), 1)
        self.assertAlmostEqual(y_of_t(T_SWITCH_DOWN), -M_H)
        self.assertAlmostEqual(y_of_t(T_SWITCH_DOWN - 5e-10), M_H)

    def test_switch_instants_sit_exactly_on_the_thresholds(self):
        self.assertAlmostEqual(u_of_t(T_SWITCH_UP), B)
        self.assertAlmostEqual(u_of_t(T_SWITCH_DOWN), -B)

    def test_output_only_takes_the_two_saturated_levels(self):
        samples = np.linspace(0.0, 2.0 * math.pi, 20001)
        for t in samples:
            y = y_of_t(float(t))
            self.assertIn(y, (M_H, -M_H))

    def test_output_never_passes_through_zero(self):
        # the memory band is NOT a dead zone: there is no y = 0 segment.
        samples = np.linspace(0.0, 2.0 * math.pi, 20001)
        for t in samples:
            self.assertNotAlmostEqual(y_of_t(float(t)), 0.0)

    def test_memory_is_the_expected_sign_pattern(self):
        self.assertEqual(sigma_of_t(0.0), -1)
        self.assertEqual(sigma_of_t(math.pi), 1)
        self.assertEqual(sigma_of_t(2.0 * math.pi), -1)

    def test_two_visits_of_the_same_input_give_two_outputs(self):
        t_first = math.pi / 2.0
        t_second = 3.0 * math.pi / 2.0
        self.assertAlmostEqual(u_of_t(t_first), 0.0)
        self.assertAlmostEqual(u_of_t(t_second), 0.0)
        self.assertAlmostEqual(y_of_t(t_first), -M_H)
        self.assertAlmostEqual(y_of_t(t_second), M_H)

    def test_same_input_reached_on_both_branches_gives_two_outputs(self):
        # u = 0.5 is visited twice: once on the lower branch, once on the upper.
        u_target = 0.5
        t_lower = math.acos(-u_target / (2.0 * B))
        t_upper = 2.0 * math.pi - t_lower
        self.assertAlmostEqual(u_of_t(t_lower), u_target)
        self.assertAlmostEqual(u_of_t(t_upper), u_target)
        self.assertAlmostEqual(y_of_t(t_lower), -M_H)
        self.assertAlmostEqual(y_of_t(t_upper), M_H)


class ClockContractTests(unittest.TestCase):
    """Video second -> model time: linear inside the motion, frozen outside."""

    def test_motion_segment_endpoints(self):
        self.assertAlmostEqual(t_of_s(MOVE_START_S), 0.0)
        self.assertAlmostEqual(t_of_s(MOVE_END_S), 2.0 * math.pi)

    def test_clock_is_frozen_before_and_after_the_motion(self):
        self.assertEqual(t_of_s(0.0), 0.0)
        self.assertEqual(t_of_s(STATIC_S - 1e-9), 0.0)
        self.assertEqual(t_of_s(MOVE_END_S + 1e-9), 2.0 * math.pi)
        self.assertEqual(t_of_s(TOTAL_S), 2.0 * math.pi)

    def test_clock_is_linear_inside_the_motion(self):
        midpoint = 0.5 * (MOVE_START_S + MOVE_END_S)
        self.assertAlmostEqual(t_of_s(midpoint), math.pi)
        # a quarter of the motion is a quarter of the model period
        self.assertAlmostEqual(
            t_of_s(MOVE_START_S + 0.25 * MOVE_S),
            0.5 * math.pi,
        )

    def test_switch_instants_land_on_the_frozen_keyframe_seconds(self):
        self.assertAlmostEqual(t_of_s(5.166666666666667), T_SWITCH_UP, places=9)
        self.assertAlmostEqual(t_of_s(10.666666666666666), T_SWITCH_DOWN, places=9)
        self.assertAlmostEqual(s_of_t(T_SWITCH_UP), 5.166666666666667, places=9)
        self.assertAlmostEqual(s_of_t(T_SWITCH_DOWN), 10.666666666666666, places=9)

    def test_clock_round_trips(self):
        for t in np.linspace(0.0, 2.0 * math.pi, 501):
            self.assertAlmostEqual(t_of_s(s_of_t(float(t))), float(t), places=9)

    def test_total_duration_is_fourteen_seconds(self):
        self.assertAlmostEqual(STATIC_S + MOVE_S + HOLD_S + WHITE_S, 14.0)
        self.assertAlmostEqual(TOTAL_S, 14.0)
        self.assertEqual(int(round(TOTAL_S * 30)), 420)


if __name__ == "__main__":
    unittest.main()
