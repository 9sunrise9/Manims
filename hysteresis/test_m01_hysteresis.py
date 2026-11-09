"""Behavioural contract tests for the M01 hysteresis scene.

The model is imported from the scene module -- it is never re-implemented here.

Run from the ``hysteresis/`` directory:

    python -m unittest test_m01_hysteresis -v
"""

from __future__ import annotations

import math
import unittest

import numpy as np

from manim import Line, config

from m01_hysteresis import (
    B,
    FLASH_OPACITY,
    FPS,
    GRID_LABEL_CLEARANCE,
    GRID_STEP,
    HOLD_S,
    M_H,
    MARKER_OPACITY,
    M01Hysteresis,
    MOVE_END_S,
    MOVE_S,
    MOVE_START_S,
    S_SECOND_VISIT,
    SCALE,
    SCENE_Y_OFFSET,
    STATIC_S,
    T_SWITCH_DOWN,
    T_SWITCH_UP,
    TOTAL_S,
    _flash_opacity,
    s_of_t,
    sigma_of_t,
    t_of_s,
    to_scene,
    u_of_t,
    update_record_markers,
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
        self.assertAlmostEqual(STATIC_S + MOVE_S + HOLD_S, 14.0)
        self.assertAlmostEqual(TOTAL_S, 14.0)
        self.assertEqual(int(round(TOTAL_S * 30)), 420)
        # The approved ending: the hold reaches the last frame, so the end state
        # stays on screen instead of a white reset from 13.5 s.
        self.assertAlmostEqual(MOVE_END_S, 12.5)
        self.assertAlmostEqual(MOVE_END_S + HOLD_S, 14.0)


class JumpAfterimageTest(unittest.TestCase):
    """The jump afterimage is on for exactly two master frames per switch."""

    def _on_frames(self, s_switch):
        return [
            frame
            for frame in range(int(round(TOTAL_S * FPS)))
            if _flash_opacity(frame / FPS, s_switch) == FLASH_OPACITY
        ]

    def test_upward_afterimage_covers_only_frames_155_and_156(self):
        self.assertEqual(self._on_frames(s_of_t(T_SWITCH_UP)), [155, 156])

    def test_downward_afterimage_covers_only_frames_320_and_321(self):
        self.assertEqual(self._on_frames(s_of_t(T_SWITCH_DOWN)), [320, 321])

    def test_frame_gating_survives_sub_frame_tracker_jitter(self):
        s_up = s_of_t(T_SWITCH_UP)
        for offset in (-0.4 / FPS, 0.4 / FPS):
            self.assertEqual(_flash_opacity(s_up + offset, s_up), FLASH_OPACITY, msg=offset)
        for offset in (-0.6 / FPS, 1.6 / FPS):
            self.assertEqual(_flash_opacity(s_up + offset, s_up), 0.0, msg=offset)


class RecordMarkerSyncTest(unittest.TestCase):
    """Both hollow u = 0 records fade in together at the second visit."""

    class _StrokeRecorder:
        def __init__(self):
            self.opacity = None

        def set_stroke(self, opacity):
            self.opacity = opacity

    class _FixedTracker:
        def __init__(self, value):
            self._value = value

        def get_value(self):
            return self._value

    def _opacities(self, s):
        lower, upper = self._StrokeRecorder(), self._StrokeRecorder()
        update_record_markers([lower, upper], self._FixedTracker(t_of_s(s)))
        return lower.opacity, upper.opacity

    def test_both_records_share_one_opacity_at_every_second(self):
        for s in np.linspace(S_SECOND_VISIT - 0.2, S_SECOND_VISIT + 0.2, 41):
            lower, upper = self._opacities(float(s))
            self.assertEqual(lower, upper, msg=float(s))

    def test_records_are_absent_before_the_visit_and_complete_after_it(self):
        self.assertEqual(self._opacities(S_SECOND_VISIT - 0.2), (0.0, 0.0))
        self.assertEqual(
            self._opacities(S_SECOND_VISIT + 0.2), (MARKER_OPACITY, MARKER_OPACITY)
        )
        self.assertGreater(self._opacities(S_SECOND_VISIT)[0], 0.0)


class SceneMappingTest(unittest.TestCase):
    """``to_scene``: one uniform scale in u and y plus the shared vertical shift."""

    def test_same_scale_in_both_directions_and_one_offset(self):
        np.testing.assert_allclose(to_scene(0.0, 0.0), [0.0, SCENE_Y_OFFSET, 0.0])
        u_step = to_scene(1.0, 0.0)[0] - to_scene(0.0, 0.0)[0]
        y_step = to_scene(0.0, 1.0)[1] - to_scene(0.0, 0.0)[1]
        self.assertAlmostEqual(u_step, SCALE)
        self.assertAlmostEqual(y_step, SCALE)


class BackgroundGridTest(unittest.TestCase):
    """The grid is one model-unit lattice, flush with the frame, clear of glyphs."""

    @classmethod
    def setUpClass(cls) -> None:
        scene = M01Hysteresis()
        axes = scene.build_axes()
        cls.labels = [axes[2], axes[3]]
        cls.grid = scene.build_grid(cls.labels)
        cls.vertical = [
            m for m in cls.grid if abs(m.get_left()[0] - m.get_right()[0]) < 1e-9
        ]
        cls.horizontal = [
            m for m in cls.grid if abs(m.get_bottom()[1] - m.get_top()[1]) < 1e-9
        ]

    def test_every_line_sits_on_a_model_unit_lattice_of_the_shared_mapping(self):
        for line in self.vertical:
            k = line.get_center()[0] / (GRID_STEP * SCALE)
            self.assertAlmostEqual(k, round(k), msg=f"vertical line at {k}")
        for line in self.horizontal:
            k = (line.get_center()[1] - SCENE_Y_OFFSET) / (GRID_STEP * SCALE)
            self.assertAlmostEqual(k, round(k), msg=f"horizontal line at {k}")

    def test_lattice_step_is_one_model_unit_in_both_directions(self):
        # Only the two axis-aligned lattice lines are left to the axes (2 steps).
        for lines, axis in ((self.vertical, 0), (self.horizontal, 1)):
            gaps = np.diff(sorted({line.get_center()[axis] for line in lines}))
            steps = gaps / (GRID_STEP * SCALE)
            self.assertTrue(
                all(
                    abs(step - round(step)) < 1e-9 and 1 <= round(step) <= 2
                    for step in steps
                ),
                msg=f"axis {axis} steps {steps}",
            )

    def test_grid_reaches_all_four_frame_edges(self):
        half_w, half_h = config.frame_width / 2, config.frame_height / 2
        self.assertAlmostEqual(
            min(line.get_bottom()[1] for line in self.vertical), -half_h
        )
        self.assertAlmostEqual(max(line.get_top()[1] for line in self.vertical), half_h)
        self.assertAlmostEqual(
            min(line.get_left()[0] for line in self.horizontal), -half_w
        )
        self.assertAlmostEqual(
            max(line.get_right()[0] for line in self.horizontal), half_w
        )

    @staticmethod
    def _enters_clearance(line: Line, clear: tuple[float, float, float, float]) -> bool:
        """True when the axis-aligned ``line`` touches the open rectangle ``clear``.

        ``clear`` is ``(x_left, x_right, y_bottom, y_top)``.  A zero-width vertical
        line enters when its ``x`` is strictly between the box's x limits and its
        y span overlaps the box's y span; a zero-height horizontal line enters
        when its ``y`` is strictly between the box's y limits and its x span
        overlaps the box's x span.  The test uses the line's actual start/end
        points, never its (degenerate, zero-area) bounding box.
        """
        start, end = line.get_start(), line.get_end()
        if abs(start[0] - end[0]) < 1e-9:  # vertical
            lo, hi = sorted((start[1], end[1]))
            return clear[0] < start[0] < clear[1] and max(lo, clear[2]) < min(hi, clear[3])
        if abs(start[1] - end[1]) < 1e-9:  # horizontal
            lo, hi = sorted((start[0], end[0]))
            return clear[2] < start[1] < clear[3] and max(lo, clear[0]) < min(hi, clear[1])
        raise AssertionError(f"not axis aligned: {start} -> {end}")

    def _cleared_boxes(self) -> dict[int, tuple[float, float, float, float]]:
        """Cleared rectangle per label, keyed by ``id(label)``."""
        return {
            id(label): (
                label.get_left()[0] - GRID_LABEL_CLEARANCE,
                label.get_right()[0] + GRID_LABEL_CLEARANCE,
                label.get_bottom()[1] - GRID_LABEL_CLEARANCE,
                label.get_top()[1] + GRID_LABEL_CLEARANCE,
            )
            for label in self.labels
        }

    def test_clearance_detector_catches_lines_crossing_each_label(self):
        """The detector must fire on a line drawn through a real glyph's box."""
        half_w, half_h = config.frame_width / 2, config.frame_height / 2
        boxes = self._cleared_boxes()
        for label in self.labels:
            clear = boxes[id(label)]
            cx, cy = label.get_center()[0], label.get_center()[1]
            vertical = Line([cx, -half_h, 0.0], [cx, half_h, 0.0])
            horizontal = Line([-half_w, cy, 0.0], [half_w, cy, 0.0])
            self.assertTrue(self._enters_clearance(vertical, clear), msg=f"vertical at {cx}")
            self.assertTrue(
                self._enters_clearance(horizontal, clear), msg=f"horizontal at {cy}"
            )
            # Non-vacuity in the other direction: just outside the box is clear.
            outside_vertical = Line(
                [clear[1] + 0.5, -half_h, 0.0], [clear[1] + 0.5, half_h, 0.0]
            )
            outside_horizontal = Line(
                [-half_w, clear[3] + 0.5, 0.0], [half_w, clear[3] + 0.5, 0.0]
            )
            self.assertFalse(self._enters_clearance(outside_vertical, clear))
            self.assertFalse(self._enters_clearance(outside_horizontal, clear))

    def test_no_segment_enters_an_axis_name_clearance(self):
        for line in self.grid:
            for clear in self._cleared_boxes().values():
                self.assertFalse(
                    self._enters_clearance(line, clear),
                    msg=f"{line.get_start()} -> {line.get_end()} enters {clear}",
                )


class AxisFramingTest(unittest.TestCase):
    """The extended axes keep both tips and both glyphs inside the frame."""

    def test_tips_and_labels_stay_inside_the_frame(self):
        u_line, y_line, u_label, y_label = M01Hysteresis().build_axes()
        half_w, half_h = config.frame_width / 2, config.frame_height / 2
        for mob in (u_line, y_line, u_label, y_label):
            self.assertGreater(mob.get_left()[0], -half_w)
            self.assertLess(mob.get_right()[0], half_w)
            self.assertGreater(mob.get_bottom()[1], -half_h)
            self.assertLess(mob.get_top()[1], half_h)
        # The y glyph sits right of the up-arrowhead, not on top of it.
        self.assertGreater(y_label.get_left()[0], y_line.get_right()[0])


if __name__ == "__main__":
    unittest.main()
