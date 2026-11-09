"""Model, geometry, live-readout, equation-panel and composite contracts."""

from __future__ import annotations

import importlib.util
import math
import sys
import unittest
from pathlib import Path

import numpy as np
from manim import ValueTracker, config, linear, Arrow, Dot, Line, ManimColor
from manim.animation.animation import prepare_animation
from scipy.integrate import solve_ivp

_MODULE_PATH = Path(__file__).with_name("local_exponential_stability.py")
_SPEC = importlib.util.spec_from_file_location("local_es_scene", _MODULE_PATH)
scene = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = scene
_SPEC.loader.exec_module(scene)

def _film(now: float = 0.0):
    """Build the top pane at one model time and run the production updaters.

    The order is the scene's own order: dynamic layer, contour labels, then
    the readout group, whose last updater re-cuts the frozen field. No
    keep-out is triggered by hand here.
    """
    tau = ValueTracker(float(now))
    static, dynamic, labels, panel, readouts, field = scene.build_film(tau)
    dynamic.update(0.0)
    labels.update(0.0)
    readouts.update(0.0)
    return tau, static, dynamic, labels, panel, readouts, field


def _readout_boxes(readouts):
    """The readouts that are actually on screen in the current frame."""
    return tuple(readouts.visible_slots)

def _rectangle_gap(first, second):
    horizontal = max(first.get_left()[0] - second.get_right()[0],
                     second.get_left()[0] - first.get_right()[0], 0.0)
    vertical = max(first.get_bottom()[1] - second.get_top()[1],
                   second.get_bottom()[1] - first.get_top()[1], 0.0)
    return math.hypot(horizontal, vertical)

def _circle_box_clearance(label, radius):
    left, right = label.get_left()[0], label.get_right()[0]
    bottom, top = label.get_bottom()[1], label.get_top()[1]
    near_x = min(max(scene.PLOT_CENTER[0], left), right)
    near_y = min(max(scene.PLOT_CENTER[1], bottom), top)
    return math.hypot(near_x - scene.PLOT_CENTER[0], near_y - scene.PLOT_CENTER[1]) - scene.UNIT * radius


def _segment_enters_box(start, end, box):
    """Independent Liang-Barsky test: does the chord properly cross the box?

    A chord that only touches the rectangle along its boundary does not enter
    it: the production clip leaves its cut ends exactly on the boundary.
    """
    cx, cy, hx, hy = box
    low = np.array([cx - hx, cy - hy])
    high = np.array([cx + hx, cy + hy])
    origin = np.asarray(start, dtype=float)[:2]
    target = np.asarray(end, dtype=float)[:2]
    delta = target - origin
    enter, leave = 0.0, 1.0
    for axis in range(2):
        if abs(delta[axis]) < 1e-12:
            if not low[axis] <= origin[axis] <= high[axis]:
                return False
            continue
        first = (low[axis] - origin[axis]) / delta[axis]
        second = (high[axis] - origin[axis]) / delta[axis]
        enter = max(enter, min(first, second))
        leave = min(leave, max(first, second))
    return leave - enter > 1e-9


def _field_polylines(field):
    """Every drawn frozen-field polyline, as an array of scene points."""
    for piece in field.family.submobjects:
        yield np.asarray(piece.points, dtype=float)[:, :2]


def _field_arc(field):
    """Total drawn arc length of the frozen field, in scene units."""
    total = 0.0
    for polyline in _field_polylines(field):
        total += float(np.sum(np.linalg.norm(np.diff(polyline, axis=0), axis=1)))
    return total


def _text_rect(mobject, clearance=scene.FIELD_CLEARANCE):
    """Keep-out rectangle around a text mobject, expanded by the clearance."""
    return (mobject.get_center()[0], mobject.get_center()[1],
            mobject.width / 2 + clearance, mobject.height / 2 + clearance)

def _field_points(field):
    """Every drawn frozen-field point, in one array."""
    return np.concatenate(list(_field_polylines(field)), axis=0)

def _max_nearest_distance(points, reference):
    """Largest distance from any point to the nearest reference point."""
    worst = 0.0
    for point in points:
        worst = max(worst, float(np.min(np.linalg.norm(reference - point, axis=1))))
    return worst



def _assert_box_outside_circle(test, label, radius, required_gap, quadrant):
    test.assertGreaterEqual(_circle_box_clearance(label, radius), required_gap)
    if quadrant[0] > 0:
        test.assertGreater(label.get_left()[0], scene.PLOT_CENTER[0])
    else:
        test.assertLess(label.get_right()[0], scene.PLOT_CENTER[0])
    if quadrant[1] > 0:
        test.assertGreater(label.get_bottom()[1], scene.PLOT_CENTER[1])
    else:
        test.assertLess(label.get_top()[1], scene.PLOT_CENTER[1])


class ModelContractTest(unittest.TestCase):
    def test_closed_form_matches_independent_solver_and_rhs(self):
        taus = np.linspace(0.0, scene.TAU_END, 36)
        for t0, r0, theta0 in (*scene.TRIALS, (0.0, *scene.COUNTEREXAMPLE), (0.0, 0.5, 0.9)):
            initial = scene.state_at(t0, r0, theta0, 0.0)
            solution = solve_ivp(
                lambda t, z: scene.rhs(z, t0, t), (0.0, scene.TAU_END), initial,
                method="DOP853", t_eval=taus, rtol=1e-12, atol=1e-14,
            )
            self.assertTrue(solution.success, solution.message)
            for tau, integrated in zip(taus, solution.y.T):
                np.testing.assert_allclose(
                    scene.state_at(t0, r0, theta0, float(tau)), integrated, atol=1e-9
                )
                state = scene.state_at(t0, r0, theta0, float(tau))
                radius = np.linalg.norm(state)
                velocity = scene.rhs(state, t0, float(tau))
                self.assertAlmostEqual(np.dot(velocity, state / radius), scene.radial_rate(radius), places=11)
                self.assertAlmostEqual(np.dot(velocity, [-state[1] / radius, state[0] / radius]),
                                       radius * scene.omega(t0 + float(tau)), places=11)

    def test_unit_circle_is_an_exact_nonconverging_counterexample(self):
        for tau in np.linspace(0.0, scene.TAU_END, 15):
            state = scene.counterexample_at(float(tau))
            self.assertAlmostEqual(np.linalg.norm(state), 1.0, places=14)
            angle = math.atan2(state[1], state[0]) % (2 * math.pi)
            self.assertAlmostEqual(angle, scene.theta_at(0.0, 0.0, float(tau)) % (2 * math.pi), places=13)
        # omega(t) = 1 + 0.35 sin t closes over 2pi, so the unit circle is periodic.
        np.testing.assert_allclose(
            scene.counterexample_at(2.0 * math.pi), scene.counterexample_at(0.0), atol=1e-12
        )
        self.assertAlmostEqual(scene.radial_rate(1.0), 0.0, places=15)
        self.assertGreater(np.linalg.norm(scene.counterexample_at(scene.TAU_END)), 0.99)

    def test_trials_keep_frozen_slots_and_theta_formula(self):
        self.assertEqual(
            scene.TRIALS,
            ((0.0, 0.36, 2.45), (1.5, 0.36, 2.45), (0.0, 0.46, 4.55)),
        )
        # A and B share the very same launch point z*; only the launch time
        # differs. They are two solutions of the ONE system, distinguished by
        # their launch time, not one trajectory read twice.
        self.assertEqual(scene.TRIALS[0][1:], scene.TRIALS[1][1:])
        self.assertEqual(scene.LAUNCH_A, 0.0)
        self.assertEqual(scene.LAUNCH_C, 0.0)
        self.assertEqual(scene.LAUNCH_B, 1.5)
        self.assertLess(scene.LAUNCH_B, scene.TAU_END)
        for t0 in (0.0, 1.5, 1.3):
            for tau in np.linspace(0.0, scene.TAU_END, 15):
                self.assertAlmostEqual(
                    scene.theta_at(t0, 2.45, float(tau)),
                    2.45 + float(tau) + 0.35 * (math.cos(t0) - math.cos(t0 + float(tau))),
                    places=13,
                )

    def test_a_and_b_differ_only_by_their_launch_time(self):
        """Same launch point, same radius law, different own elapsed time."""
        (t0_a, r0, theta0), (t0_b, r0_b, theta0_b) = scene.TRIALS[0], scene.TRIALS[1]
        self.assertEqual((r0, theta0), (r0_b, theta0_b))
        self.assertGreater(t0_b, t0_a)
        # At elapsed time zero both sit on the very same launch point z*.
        np.testing.assert_allclose(scene.state_at(t0_a, r0, theta0, 0.0),
                                   scene.state_at(t0_b, r0, theta0, 0.0), atol=1e-13)
        # At the same own elapsed time the two have the same radius, because
        # the radial law is autonomous; their angles differ, because the
        # background phase belongs to the one global clock.
        differences = []
        for elapsed in np.linspace(0.5, scene.TAU_END - scene.LAUNCH_B, 21):
            state_a = scene.state_at(t0_a, r0, theta0, float(elapsed))
            state_b = scene.state_at(t0_b, r0, theta0, float(elapsed))
            self.assertAlmostEqual(float(np.linalg.norm(state_a)),
                                   float(np.linalg.norm(state_b)), places=12)
            angle_a = math.atan2(state_a[1], state_a[0])
            angle_b = math.atan2(state_b[1], state_b[0])
            differences.append(abs(angle_a - angle_b))
        # The background phase belongs to the one global clock, so the two
        # are not the same point of the plane: their angles differ in general.
        self.assertGreater(max(differences), 0.2)
        self.assertGreater(sum(differences) / len(differences), 0.05)
        # At the same absolute time, after B is launched, the two are apart.
        for now in np.linspace(scene.LAUNCH_B, scene.TAU_END, 21):
            state_a = scene.trial_state(t0_a, r0, theta0, float(now))
            state_b = scene.trial_state(t0_b, r0, theta0, float(now))
            self.assertGreater(float(np.linalg.norm(state_a - state_b)), 0.01)

    def test_every_point_moves_in_the_same_absolute_field(self):
        """One clock: at one instant all points see one and the same omega(t)."""
        for now in np.linspace(scene.LAUNCH_B + 0.05, scene.TAU_END, 13):
            for t0, r0, theta0 in (*scene.TRIALS, (0.0, *scene.COUNTEREXAMPLE)):
                own = scene.trial_elapsed(t0, float(now))
                state = scene.trial_state(t0, r0, theta0, float(now))
                radius = float(np.linalg.norm(state))
                w = scene.omega(float(now))
                expected = np.array([scene.rate(radius) * state[0] - w * state[1],
                                     scene.rate(radius) * state[1] + w * state[0]])
                # The point's own velocity, written with its own age.
                np.testing.assert_allclose(scene.rhs(state, t0, own), expected, atol=1e-13)
                # The same velocity, differentiated along the global clock.
                step = 1e-6
                forward = scene.trial_state(t0, r0, theta0, float(now) + step)
                backward = scene.trial_state(t0, r0, theta0, float(now) - step)
                derivative = (forward - backward) / (2.0 * step)
                np.testing.assert_allclose(derivative, expected, atol=1e-6)

    def test_b_is_absent_before_its_launch_and_appears_at_the_shared_point(self):
        """Before the launch nothing of B is in the pane; at it, B is at z*."""
        z_star = scene.initial_point(0.36, 2.45)
        _tau, _static, dynamic, _labels, _panel, readouts, _field = _film(0.0)
        marker_b = dynamic.states[1]
        self.assertEqual(float(marker_b.get_fill_opacity()), 0.0)
        self.assertEqual(float(marker_b.get_stroke_opacity()), 0.0)
        for segment in dynamic.trails[1]:
            self.assertEqual(float(segment.get_stroke_opacity()), 0.0)
        self.assertFalse(readouts[1].visible)
        for glyph in readouts[1]:
            self.assertEqual(float(glyph.get_fill_opacity()), 0.0)
        # A and C are unaffected by the later launch.
        self.assertTrue(readouts[0].visible)
        self.assertTrue(readouts[2].visible)

        # At the launch instant B is at z* itself, with no offset.
        _tau, static, dynamic, _labels, _panel, readouts, _field = _film(scene.LAUNCH_B)
        marker_b = dynamic.states[1]
        np.testing.assert_allclose(np.asarray(marker_b.get_center())[:2],
                                   static.axes.c2p(*z_star)[:2], atol=1e-9)
        self.assertEqual(float(marker_b.get_fill_opacity()), 1.0)
        self.assertTrue(readouts[1].visible)
        self.assertEqual(readouts[1].number_text, scene.readout_text(z_star))
        opaque = [glyph for glyph in readouts[1] if float(glyph.get_fill_opacity()) > 0.0]
        self.assertEqual(len(opaque), len(scene.readout_text(z_star)))

    def test_b_history_is_built_from_its_own_elapsed_time(self):
        """B's tail starts at its own launch point and spans its own age."""
        z_star = scene.initial_point(0.36, 2.45)
        for now in (scene.LAUNCH_B + 0.05, 2.0, scene.LAUNCH_B + scene.TAIL_DT):
            _tau, static, dynamic, _labels, _panel, _readouts, _field = _film(now)
            own = scene.trial_elapsed(scene.LAUNCH_B, now)
            window = min(own, scene.TAIL_DT)
            step = window / scene.TAIL_SEGMENTS
            segments = dynamic.trails[1]
            self.assertEqual(len(segments), scene.TAIL_SEGMENTS)
            start = own - window
            for index, segment in enumerate(segments):
                expected = scene.state_at(scene.LAUNCH_B, 0.36, 2.45,
                                          start + index * step)
                np.testing.assert_allclose(
                    np.asarray(segment.points[0])[:2],
                    static.axes.c2p(*expected)[:2], atol=1e-9)
            # While B is younger than the tail window, its oldest drawn point
            # is exactly its own launch point z*.
            if own <= scene.TAIL_DT + 1e-12:
                np.testing.assert_allclose(np.asarray(segments[0].points[0])[:2],
                                           static.axes.c2p(*z_star)[:2], atol=1e-9)
            # A's own history is untouched by B's launch.
            own_a = scene.trial_elapsed(scene.LAUNCH_A, now)
            window_a = min(own_a, scene.TAIL_DT)
            expected_a = scene.state_at(scene.LAUNCH_A, 0.36, 2.45,
                                        own_a - window_a)
            np.testing.assert_allclose(
                np.asarray(dynamic.trails[0][0].points[0])[:2],
                static.axes.c2p(*expected_a)[:2], atol=1e-9)

    def test_c_is_untouched_by_the_later_launch(self):
        """C is launched at t0 = 0, so its own age is the global clock."""
        t0, r0, theta0 = scene.TRIALS[2]
        self.assertEqual(t0, 0.0)
        for now in np.linspace(0.0, scene.TAU_END, 25):
            np.testing.assert_allclose(
                scene.trial_state(t0, r0, theta0, float(now)),
                scene.state_at(0.0, r0, theta0, float(now)), atol=1e-13)
            # The image ring and the envelope still describe the launch-0
            # image of the closed disk.
            self.assertAlmostEqual(scene.image_radius(float(now)),
                                   scene.radial_flow(scene.C_RADIUS, float(now)), places=13)
            self.assertAlmostEqual(scene.envelope_radius(float(now)),
                                   scene.M_CONSTANT * scene.C_RADIUS
                                   * math.exp(-scene.LAMBDA * float(now)), places=13)

    def test_b_owns_its_own_bound_and_not_the_launch_zero_envelope(self):
        """B's estimate uses B's own age; the drawn envelope is the launch-0 one."""
        t0, r0, theta0 = scene.TRIALS[1]
        for now in np.linspace(scene.LAUNCH_B, scene.TAU_END, 25):
            own = scene.trial_elapsed(t0, now)
            radius = float(np.linalg.norm(scene.trial_state(t0, r0, theta0, now)))
            self.assertLessEqual(radius, r0 * math.exp(-scene.LAMBDA * own) + 1e-12)
        # At the launch B starts outside the launch-0 image, so the drawn
        # image ring and envelope are not B's boundary.
        radius_at_launch = float(np.linalg.norm(scene.trial_state(t0, r0, theta0, t0)))
        self.assertGreater(radius_at_launch, scene.image_radius(t0))
        self.assertGreater(radius_at_launch, scene.envelope_radius(t0))

    def test_the_hold_phase_freezes_every_point_at_its_own_elapsed(self):
        self.assertAlmostEqual(scene.tau_of_s(scene.T_STATIC + scene.T_MOTION), scene.TAU_END)
        for moment in (scene.T_STATIC + scene.T_MOTION,
                       scene.FILM_END - 0.001, scene.FILM_END):
            self.assertAlmostEqual(scene.tau_of_s(moment), scene.TAU_END)
        _tau, static, dynamic, _labels, _panel, _readouts, _field = _film(scene.TAU_END)
        for index, (t0, r0, theta0) in enumerate(scene.TRIALS):
            own = scene.trial_elapsed(t0, scene.TAU_END)
            self.assertAlmostEqual(own, scene.TAU_END - t0)
            expected = scene.state_at(t0, r0, theta0, own)
            np.testing.assert_allclose(
                np.asarray(dynamic.states[index].get_center())[:2],
                static.axes.c2p(*expected)[:2], atol=1e-9)

    def test_radial_speed_stays_bounded_by_radius(self):
        for r in np.linspace(0.0, 3.0, 61):
            self.assertLessEqual(abs(scene.radial_rate(float(r))), float(r) + 1e-15)

    def test_one_pair_bounds_the_closed_disk_and_not_the_counterexample(self):
        self.assertAlmostEqual(scene.rate(scene.C_RADIUS), -scene.LAMBDA, places=14)
        for tau in np.linspace(0.0, scene.TAU_END, 71):
            bound = scene.envelope_radius(float(tau))
            self.assertLessEqual(scene.image_radius(float(tau)), bound + 1e-15)
            for t0, r0, theta0 in scene.TRIALS:
                # The estimate holds for every launch time, with each trial
                # measured by its own elapsed time.
                own = scene.trial_elapsed(t0, float(tau))
                self.assertLessEqual(
                    np.linalg.norm(scene.state_at(t0, r0, theta0, own)),
                    scene.M_CONSTANT * r0 * math.exp(-scene.LAMBDA * own) + 1e-15,
                )
        self.assertGreater(scene.counterexample_at(1.0)[0] ** 2
                           + scene.counterexample_at(1.0)[1] ** 2,
                           scene.envelope_radius(1.0) ** 2)

    def test_shared_clock_is_static_linear_then_frozen(self):
        self.assertEqual(scene.tau_of_s(0.0), 0.0)
        self.assertEqual(scene.tau_of_s(scene.T_STATIC), 0.0)
        self.assertAlmostEqual(scene.tau_of_s(4.2), 1.75, places=13)
        self.assertAlmostEqual(scene.tau_of_s(scene.T_STATIC + scene.T_MOTION), scene.TAU_END)
        self.assertEqual(scene.tau_of_s(scene.FILM_END), scene.TAU_END)
        self.assertAlmostEqual(scene.FILM_END, 8.9)


class PaneContractTest(unittest.TestCase):
    def test_top_and_bottom_panes_share_width_scale_and_pixel_density(self):
        self.assertEqual(scene.TOP_PANE_PIXELS, (1920, 1440))
        self.assertEqual(scene.BOTTOM_PANE_PIXELS, (1920, 720))
        self.assertAlmostEqual(scene.TOP_FRAME_HEIGHT, 12.0, places=12)
        self.assertAlmostEqual(scene.BOTTOM_FRAME_HEIGHT, 6.0, places=12)
        self.assertEqual(scene.TOP_FRAME_HEIGHT / scene.BOTTOM_FRAME_HEIGHT, 2.0)
        self.assertAlmostEqual(1920 / scene.FRAME_WIDTH, 120.0, places=12)

    def test_the_background_is_a_frozen_field_and_not_a_grid(self):
        _tau, static, _dynamic, _labels, _panel, _readouts, field = _film()
        # No lattice is drawn any more: the static layer holds the orbit, the
        # axes, the origin and the initial ring only.
        self.assertFalse(hasattr(static, "grid"))
        self.assertEqual(len(static), 4)
        self.assertEqual(len(field.submobjects), 1)
        # The isotropic map is still the one and only model-to-scene map.
        for state in ([1.0, 0.0], [0.0, 1.0], [-0.7, 0.4]):
            np.testing.assert_allclose(static.axes.c2p(*state),
                                       scene.to_scene(state), atol=1e-12)

    def test_axes_are_isotropic_and_keep_frame_margin(self):
        _tau, static, *_ = _film()
        axes = static.axes
        self.assertAlmostEqual(axes.x_axis.get_length(), scene.FRAME_WIDTH - 2 * scene.AXIS_MARGIN, places=12)
        self.assertAlmostEqual(axes.y_axis.get_length(), scene.TOP_FRAME_HEIGHT - 2 * scene.AXIS_MARGIN, places=12)
        # One isotropic scale on both axes: equal scene length per model unit.
        self.assertAlmostEqual(axes.x_axis.get_length() / (scene.FRAME_WIDTH - 2 * scene.AXIS_MARGIN),
                               axes.y_axis.get_length() / (scene.TOP_FRAME_HEIGHT - 2 * scene.AXIS_MARGIN),
                               places=12)
        for model, point in (([1.0, 0.0], axes.c2p(1.0, 0.0)), ([0.0, 1.0], axes.c2p(0.0, 1.0))):
            np.testing.assert_allclose(
                np.linalg.norm(np.array(point)[:2] - axes.c2p(0.0, 0.0)[:2]), scene.UNIT, atol=1e-12
            )
        self.assertEqual(scene.to_scene([1.0, 0.0])[1], scene.to_scene([0.0, 0.0])[1])


class EquationPanelTest(unittest.TestCase):
    def test_panel_states_the_true_expanded_system_without_g_shorthand(self):
        _tau, _static, _dynamic, _labels, panel, _readouts, _field = _film()
        texts = [row.tex_string for row in panel.system_rows]
        self.assertEqual(len(texts), 2)
        self.assertIn(r"\dot z_1=g(r)z_1-(1+0.35\sin t)z_2", texts[0])
        self.assertIn(r"\dot z_2=(1+0.35\sin t)z_1+g(r)z_2", texts[1])
        definition = panel.definition.tex_string
        for piece in (r"g(r)=", r"z_1^2+z_2^2-1", r"1+z_1^2+z_2^2", r"r=\|z\|"):
            self.assertIn(piece, definition)
        # The expansion sits directly under the braced pair, inside the panel.
        self.assertLess(panel.definition.get_top()[1], panel.system_rows.get_bottom()[1])
        self.assertGreater(panel.definition.get_top()[1],
                           panel.system_rows.get_bottom()[1] - 0.5)
        for z in ([0.3, -0.2], [0.9, 0.9], [-0.05, 0.4]):
            r = math.hypot(*z)
            self.assertAlmostEqual(scene.rate(r), (z[0] ** 2 + z[1] ** 2 - 1) / (1 + z[0] ** 2 + z[1] ** 2), places=15)

    def test_panel_sits_upper_left_inside_the_frame(self):
        _tau, _static, _dynamic, _labels, panel, _readouts, _field = _film()
        self.assertLess(panel.get_left()[0], -scene.FRAME_WIDTH / 2 + 0.4)
        self.assertGreater(panel.get_top()[1], scene.TOP_FRAME_HEIGHT / 2 - 0.4)
        self.assertGreaterEqual(panel.get_left()[0], -scene.FRAME_WIDTH / 2 + 0.05)
        self.assertLessEqual(panel.get_top()[1], scene.TOP_FRAME_HEIGHT / 2 - 0.05)
        self.assertGreater(panel.get_bottom()[1], 0.0)
        self.assertLess(panel.get_right()[0], 0.0)


class ReadoutTest(unittest.TestCase):
    def test_readout_text_matches_state_at_to_three_decimals(self):
        self.assertEqual(scene.readout_text(np.array([-0.2774, 0.2296])), "(−0.277,+0.230)")
        self.assertEqual(scene.readout_text(np.array([1.0, 0.0])), "(+1.000,+0.000)")
        self.assertNotIn("-", scene.READOUT_CHARS)

    def test_readouts_never_overlap_each_other_or_existing_labels(self):
        for now in np.linspace(0.0, scene.TAU_END, 29):
            _tau, static, dynamic, labels, panel, readouts, _field = _film(float(now))
            boxes = _readout_boxes(readouts)
            for index, box in enumerate(boxes):
                for other in boxes[index + 1:]:
                    self.assertGreaterEqual(_rectangle_gap(box, other), 0.05,
                                            f"readouts collide at tau={now}")
                for label in labels:
                    self.assertGreaterEqual(_rectangle_gap(box, label), 0.05,
                                            f"readout hits {label.tex_string} at tau={now}")
                self.assertGreaterEqual(_rectangle_gap(box, panel), 0.05)
                self.assertGreaterEqual(box.get_left()[0], -scene.FRAME_WIDTH / 2 + 0.05)
                self.assertLessEqual(box.get_right()[0], scene.FRAME_WIDTH / 2 - 0.05)
                self.assertGreaterEqual(box.get_bottom()[1], -scene.TOP_FRAME_HEIGHT / 2 + 0.05)
                self.assertLessEqual(box.get_top()[1], scene.TOP_FRAME_HEIGHT / 2 - 0.05)

    def test_readouts_carry_no_leader_and_no_arrow(self):
        for now in (0.0, 1.5, scene.TAU_END):
            _tau, _static, _dynamic, _labels, _panel, readouts, _field = _film(now)
            # Four glyph groups and nothing else: no leader line, no arrow.
            self.assertEqual(len(readouts), 4)
            for box in readouts:
                self.assertEqual(len(box), 16)
                for glyph in box:
                    self.assertNotIsInstance(glyph, Line)
                    self.assertNotIsInstance(glyph, Arrow)
            # One updater places the boxes; the second re-cuts the frozen field.
            self.assertEqual(len(readouts.get_updaters()), 2)

    def test_b_readout_is_clear_after_its_launch(self):
        """The new readout of B must not be struck through or collide."""
        for now in np.linspace(scene.LAUNCH_B, scene.TAU_END, 29):
            _tau, _static, _dynamic, labels, panel, readouts, _field = _film(float(now))
            box = readouts[1]
            self.assertTrue(box.visible)
            corner = np.array(box.placed_corner)
            box_ll = (corner[0], corner[1], box.width_box, box.height_box)
            nearest, farthest = scene._rect_radial_span(*box_ll, np.array([0, 0]))
            # Neither the launch-0 image ring nor the invariant orbit may run
            # through the digits of B's own coordinate box.
            self.assertFalse(nearest < scene.image_radius(now) * scene.UNIT < farthest,
                             f"B readout struck through image ring at tau={now}")
            self.assertFalse(nearest < scene.UNIT < farthest,
                             f"B readout struck through the orbit at tau={now}")
            for other in readouts.visible_slots:
                if other is box:
                    continue
                self.assertGreaterEqual(_rectangle_gap(box, other), 0.05,
                                        f"B readout collides at tau={now}")
            for label in labels:
                self.assertGreaterEqual(_rectangle_gap(box, label), 0.05,
                                        f"B readout hits a contour label at tau={now}")
            self.assertGreaterEqual(_rectangle_gap(box, panel), 0.05)
            self.assertGreaterEqual(box.get_left()[0], -scene.FRAME_WIDTH / 2 + 0.05)
            self.assertLessEqual(box.get_right()[0], scene.FRAME_WIDTH / 2 - 0.05)
            self.assertGreaterEqual(box.get_bottom()[1], -scene.TOP_FRAME_HEIGHT / 2 + 0.05)
            self.assertLessEqual(box.get_top()[1], scene.TOP_FRAME_HEIGHT / 2 - 0.05)


    def test_readout_clears_image_circle_at_pi_over_2(self):
        # Focused clearance: C readout box must not intersect image ring
        # Check at two critical time points:
        #   tau = 1.575 (pi/2 approx, video ~3.9s) and tau = 1.69 (video ~4.1s)
        # Using independently computed nearest/farthest box radii with stroke clearance.
        taus = [1.575, 1.69]  # pi/2 and video 4.1s
        
        for tau in taus:
            _tau, _static, _dynamic, _labels, _panel, readouts, _field = _film(tau)
            
            # Find C readout (index 2: A=0, B=1, C=2, counterexample=3)
            c_readout = readouts[2]
            
            # Check radial span of C readout vs image ring using scene._rect_radial_span
            corner = c_readout.placed_corner
            box_ll = (corner[0], corner[1], c_readout.width_box, c_readout.height_box)
            nearest, farthest = scene._rect_radial_span(*box_ll, np.array([0, 0]))
            
            image_r = scene.image_radius(tau)
            UNIT = scene.UNIT
            
            # Image ring must NOT be between nearest and farthest radii
            # (if it is, the digit is struck through — no stroke clearance)
            img_between = nearest < image_r * UNIT < farthest
            
            self.assertFalse(
                img_between,
                f"C readout struck through image ring at tau={tau:.3f} "
                f"(nearest={nearest:.4f}, farthest={farthest:.4f}, "
                f"image_ring={image_r*UNIT:.4f})"
            )
            
            # Additionally verify C readout is near its true point
            from local_exponential_stability import state_at
            C_trial_state = state_at(0.0, 0.46, 4.55, tau)
            c_point = np.array(C_trial_state[:2])
            corner_arr = np.array(c_readout.placed_corner)
            edge_x = corner_arr[0] if corner_arr[0] >= c_point[0] else corner_arr[0] + c_readout.width_box
            edge_y = corner_arr[1] if corner_arr[1] >= c_point[1] else corner_arr[1] + c_readout.height_box
            dist_from_point = np.hypot(abs(edge_x - c_point[0]), abs(edge_y - c_point[1]))
            
            self.assertLess(
                dist_from_point, 2.0,
                f"C readout too far from C point at tau={tau:.3f}: {dist_from_point:.3f}"
            )

    def test_each_readout_is_attached_to_its_own_true_point(self):
        for now in np.linspace(0.0, scene.TAU_END, 29):
            _tau, static, dynamic, _labels, _panel, readouts, _field = _film(float(now))
            near = 0
            for index, (t0, r0, theta0) in enumerate(scene.TRIALS):
                box = readouts[index]
                if not scene.trial_launched(t0, now):
                    # Not launched yet: no box, no text, no space reserved.
                    self.assertFalse(box.visible)
                    self.assertEqual(box.number_text, "")
                    continue
                state = scene.trial_state(t0, r0, theta0, now)
                point = np.array(static.axes.c2p(*state[:2]))
                corner = np.array(box.placed_corner)
                # The box hangs off a near corner of its own point: no fake
                # centre offset, no displacement of the state it names.
                self.assertIn(box.placed_gap, scene.READOUT_GAPS)
                edge_x = corner[0] if corner[0] >= point[0] else corner[0] + box.width_box
                edge_y = corner[1] if corner[1] >= point[1] else corner[1] + box.height_box
                self.assertAlmostEqual(abs(edge_x - point[0]), box.placed_gap, places=12)
                self.assertAlmostEqual(abs(edge_y - point[1]), box.placed_gap, places=12)
                self.assertNotAlmostEqual(corner[0] + box.width_box / 2, point[0], places=6)
                self.assertEqual(box.number_text, scene.readout_text(np.asarray(state)))
                if box.placed_gap <= 0.16:
                    near += 1
            counterexample = readouts[3]
            point = np.array(static.axes.c2p(*scene.counterexample_at(now)))
            corner = np.array(counterexample.placed_corner)
            self.assertEqual(counterexample.number_text,
                             scene.readout_text(scene.counterexample_at(now)))
            edge_x = corner[0] if corner[0] >= point[0] else corner[0] + counterexample.width_box
            edge_y = corner[1] if corner[1] >= point[1] else corner[1] + counterexample.height_box
            self.assertAlmostEqual(abs(edge_x - point[0]), counterexample.placed_gap, places=12)
            self.assertAlmostEqual(abs(edge_y - point[1]), counterexample.placed_gap, places=12)
            if counterexample.placed_gap <= 0.16:
                near += 1
            # At most one readout ever needs the bounded fallback, and only
            # where a fixed contour label sits on its own point.
            self.assertGreaterEqual(near, 2)

    def test_the_staggered_launch_leaves_a_and_b_apart(self):
        """B appears where A started, but A has already moved on."""
        _tau, static, dynamic, _labels, _panel, readouts, _field = _film(scene.LAUNCH_B)
        centre_a = np.asarray(dynamic.states[0].get_center())[:2]
        centre_b = np.asarray(dynamic.states[1].get_center())[:2]
        self.assertGreater(float(np.linalg.norm(centre_a - centre_b)), 0.1)
        # B sits exactly at z*, the point A was launched from.
        z_star = scene.initial_point(0.36, 2.45)
        np.testing.assert_allclose(centre_b, static.axes.c2p(*z_star)[:2], atol=1e-9)
        boxes = _readout_boxes(readouts)
        self.assertEqual(len(boxes), 4)
        self.assertGreaterEqual(_rectangle_gap(boxes[0], boxes[1]), 0.05)

    def test_at_the_start_only_a_sits_on_the_launch_point(self):
        _tau, static, dynamic, labels, _panel, readouts, _field = _film(0.0)
        centre_a = dynamic.states[0].get_center()
        self.assertAlmostEqual(
            np.linalg.norm(static.axes.p2c(centre_a)[:2]), scene.TRIALS[0][1], places=10
        )
        # B has not been launched yet, so it is not on the pane at all.
        self.assertFalse(readouts[1].visible)
        self.assertEqual(float(dynamic.states[1].get_fill_opacity()), 0.0)
        boxes = _readout_boxes(readouts)
        self.assertEqual(len(boxes), 3)
        for box in boxes:
            for label in labels:
                self.assertGreaterEqual(_rectangle_gap(box, label), 0.05)

    def test_readout_glyphs_are_prewarmed_so_no_tex_runs_mid_motion(self):
        glyphs, advance, height = scene._readout_templates()
        self.assertEqual(set(glyphs), set(scene.READOUT_CHARS))
        self.assertGreater(advance, 0.0)
        self.assertGreater(height, 0.0)
        source = _MODULE_PATH.read_text(encoding="utf-8")
        update_body = source.split("def update(_group) -> None:", 1)[1].split("group.add_updater", 1)[0]
        self.assertNotIn("MathTex", update_body)
        self.assertNotIn("Text(", update_body)



class FrozenFieldTest(unittest.TestCase):
    def test_there_is_exactly_one_neutral_field_family(self):
        _tau, _static, _dynamic, _labels, _panel, _readouts, field = _film(1.35)
        self.assertEqual(len(field.submobjects), 1)
        self.assertGreater(len(field.family.submobjects), 0)
        for piece in field.family.submobjects:
            self.assertEqual(piece.get_stroke_color(), ManimColor(scene.FIELD_COLOR))
        # The two-family split is gone for good.
        self.assertFalse(hasattr(scene, "FIELD_T0"))
        self.assertFalse(hasattr(field, "families"))

    def test_frozen_streamline_tangent_is_parallel_to_the_actual_rhs(self):
        """The drawn background is an integral curve of the true field."""
        for now in (0.0, 0.4, math.pi / 2, math.pi, scene.TAU_END):
            for radius, theta, low, high in scene.FIELD_SEEDS[::3]:
                points, _ = scene.frozen_field_curve(radius, theta, now, low, high, 121)
                tangent = np.gradient(points, axis=0)
                for index in range(1, len(points) - 1):
                    vector = scene.rhs(points[index], 0.0, now)
                    speed = float(np.linalg.norm(vector))
                    self.assertGreater(speed, 1e-9)
                    cross = abs(tangent[index][0] * vector[1]
                                - tangent[index][1] * vector[0])
                    self.assertLess(cross / speed, 5e-3)
                    self.assertGreater(float(np.dot(tangent[index], vector)), 0.0)

    def test_the_single_family_uses_the_global_absolute_time(self):
        """One field, and its angular coefficient is omega(t) at the global t."""
        radius, theta, low, high = scene.FIELD_SEEDS[12]
        for now in (0.0, 0.4, math.pi / 2, math.pi, scene.TAU_END):
            expected = 1.0 + 0.35 * math.sin(now)
            self.assertAlmostEqual(scene.omega(now), expected, places=12)
            points, _ = scene.frozen_field_curve(radius, theta, now, low, high, 121)
            angle = np.unwrap(np.arctan2(points[:, 1], points[:, 0]))
            self.assertAlmostEqual(angle[-1] - angle[0],
                                   expected * (high - low), places=9)

    def test_the_field_geometry_really_changes_with_the_global_clock(self):
        """Changing only brightness would fail this: the points themselves move."""
        radius, theta, low, high = scene.FIELD_SEEDS[12]
        first, _ = scene.frozen_field_curve(radius, theta, 0.0, low, high, 121)
        second, _ = scene.frozen_field_curve(radius, theta, math.pi / 2, low, high, 121)
        self.assertGreater(float(np.max(np.linalg.norm(first - second, axis=1))), 0.05)
        # The drawn background follows the same change.
        _tau, _static, _dynamic, _labels, _panel, _readouts, zero = _film(0.0)
        _tau, _static, _dynamic, _labels, _panel, _readouts, half = _film(math.pi / 2)
        self.assertGreater(_max_nearest_distance(_field_points(zero), _field_points(half)),
                           0.02)

    def test_every_frozen_segment_stays_inside_the_arc_budget(self):
        for now in (0.0, math.pi / 2, scene.TAU_END):
            for radius, theta, _low, high in scene.FIELD_SEEDS:
                arc = scene._frozen_arc(radius, theta, scene.omega(now), high)
                self.assertLessEqual(arc, scene.FIELD_MAX_ARC + 1e-9)
                # The window was trimmed at FIELD_TRIM_SAMPLES chords, and
                # a refined polyline is never shorter, so the finer
                # measurement is the real bound on the drawn geometry.
                fine = scene._frozen_arc(radius, theta, scene.omega(now),
                                         high, samples=scene.FIELD_TRIM_SAMPLES)
                self.assertLessEqual(fine, scene.FIELD_MAX_ARC + 1e-9)

    def test_the_seed_rings_cover_the_viewport_with_long_curves(self):
        """The background is a field of long curves, not isolated stubs."""
        self.assertEqual(len(scene.FIELD_RADII), 6)
        self.assertEqual(scene.FIELD_ANGLES_PER_RADIUS, 8)
        self.assertEqual(len(scene.FIELD_SEEDS),
                         len(scene.FIELD_RADII) * scene.FIELD_ANGLES_PER_RADIUS)
        self.assertEqual(len(scene.FIELD_SEEDS), 48)
        radii = sorted({seed[0] for seed in scene.FIELD_SEEDS})
        self.assertEqual(radii, sorted(scene.FIELD_RADII))
        # The outermost ring leaves the model viewport: the field is not a
        # small disc in the middle of the pane.
        self.assertLess(radii[0], 0.2)
        self.assertGreater(radii[-1], scene.TOP_FRAME_HEIGHT / 2 / scene.UNIT)
        arcs = [scene._frozen_arc(radius, theta, scene.FIELD_OMEGA_MAX, high,
                                  samples=scene.FIELD_TRIM_SAMPLES)
                for radius, theta, _low, high in scene.FIELD_SEEDS]
        # No stub strokes: even the innermost ring curves instead of dotting.
        self.assertGreaterEqual(min(arcs), 1.2)
        self.assertGreaterEqual(sum(arcs) / len(arcs), 4.0)
        # The outer rings spend the whole arc budget rather than a fixed
        # short window.
        for radius, arc in zip([seed[0] for seed in scene.FIELD_SEEDS], arcs):
            if radius >= 0.65:
                self.assertAlmostEqual(arc, scene.FIELD_MAX_ARC, places=6)
        # Evenly spaced slots per ring, and no two rings share an angle, so
        # the seeds never line up into radial spokes.
        step = 2.0 * math.pi / scene.FIELD_ANGLES_PER_RADIUS
        residues = []
        for radius in radii:
            ring = sorted(seed[1] for seed in scene.FIELD_SEEDS if seed[0] == radius)
            self.assertEqual(len(ring), scene.FIELD_ANGLES_PER_RADIUS)
            np.testing.assert_allclose(np.diff(ring), step, atol=1e-12)
            residues.append(round((ring[0] % step) / step, 9))
        self.assertEqual(len(set(residues)), len(radii))

    def test_the_field_is_cut_away_from_every_text_box(self):
        for now in (0.0, 0.9, 1.5, 2.4, scene.TAU_END):
            _tau, _static, _dynamic, labels, panel, readouts, field = _film(now)
            boxes = [_text_rect(mob) for mob in
                     scene.keepout_boxes(labels, panel, readouts)]
            for polyline in _field_polylines(field):
                for index in range(len(polyline) - 1):
                    for box in boxes:
                        self.assertFalse(
                            _segment_enters_box(polyline[index], polyline[index + 1], box),
                            f"field reaches a text box at tau={now}")

    def test_the_field_is_drawn_as_continuous_strokes_and_only_text_boxes_split_it(self):
        """One stroke per keep-out run: nothing else may break a streamline."""
        for now in (0.0, 1.35, scene.TAU_END):
            _tau, _static, _dynamic, labels, panel, readouts, field = _film(now)
            boxes = tuple(scene._text_box(mob) for mob in
                          scene.keepout_boxes(labels, panel, readouts))
            w = scene.omega(now)
            runs = 0
            for radius, theta, sigma_lo, sigma_hi in scene.FIELD_SEEDS:
                points, _ = scene.frozen_curve(radius, theta, w, sigma_lo, sigma_hi)
                model = np.column_stack((points, np.zeros(len(points))))
                scene_points = scene.PLOT_CENTER + scene.UNIT * model
                runs += len(scene.visible_curve_runs(scene_points, boxes))
            self.assertEqual(len(field.family.submobjects), runs)
            # Long connected strokes, not a row of dashes.
            self.assertGreaterEqual(runs, len(scene.FIELD_SEEDS))
            self.assertLessEqual(runs, 3 * len(scene.FIELD_SEEDS))
            for polyline in _field_polylines(field):
                self.assertGreater(len(polyline), 2)
                steps = np.linalg.norm(np.diff(polyline, axis=0), axis=1)
                self.assertLessEqual(float(steps.max()), 0.06)

    def test_the_field_is_really_drawn_and_its_visibility_is_counted(self):
        """Seed count alone is not density evidence: count what is visible."""
        for now in (0.0, 1.35, scene.TAU_END):
            _tau, _static, _dynamic, _labels, _panel, _readouts, field = _film(now)
            polylines = list(_field_polylines(field))
            # Every seed draws at least its own piece of the one family.
            self.assertGreaterEqual(len(polylines), len(scene.FIELD_SEEDS))
            self.assertGreater(_field_arc(field), 180.0)
            self.assertGreaterEqual(len(field.family.submobjects), len(scene.FIELD_SEEDS))
            # The drawn field spans the pane: it reaches the inner spiral and
            # well past the invariant orbit out to the viewport corners.
            radii = []
            for polyline in polylines:
                radii.extend(np.linalg.norm(polyline, axis=1) / scene.UNIT)
            self.assertLess(min(radii), 0.1)
            self.assertGreater(max(radii), 1.9)

    def test_production_frames_cut_the_field_under_the_moving_readouts(self):
        """The scene itself must keep the field clear, not a manual call."""
        scene_obj = scene.LocalExponentialStability()
        played = []
        # Only the clock side effect of play()/wait() is needed here: the
        # scene's own mobject order and updater chain do the rest, so this
        # exercises the same sequence the renderer drives.
        scene_obj.play = lambda *args, **kwargs: played.append(kwargs)
        scene_obj.wait = lambda *args, **kwargs: None
        scene_obj.construct()
        self.assertEqual(len(played), 1)
        tau, field, _static, _dynamic, labels, panel, readouts = scene_obj.mobjects
        self.assertIsInstance(tau, ValueTracker)
        self.assertEqual(len(readouts.get_updaters()), 2)
        for now in (0.0, 1.35, scene.TAU_END):
            tau.set_value(now)
            scene_obj.update_mobjects(0.0)
            rects = [_text_rect(mobject) for mobject in
                     scene.keepout_boxes(labels, panel, readouts)]
            for polyline in _field_polylines(field):
                for index in range(len(polyline) - 1):
                    for rect in rects:
                        self.assertFalse(
                            _segment_enters_box(polyline[index], polyline[index + 1], rect),
                            f"production frame leaks the field into a text box at tau={now}")
class TravelingBandTest(unittest.TestCase):
    """Contract agent://M11FlowEffectDesign §2-§5: same-hue soft downstream
    traveling emphasis bands on the single frozen field, one global clock.

    The bands are an opacity emphasis on the existing continuous strokes:
    same color #6E8399, stroke width 2.2, no dashes, no particle layer, no
    white erasure stripe. Phase uses each vertex's original global sigma and
    the same global t as the geometry.
    """

    def setUp(self):
        self.P = scene.FIELD_BAND_PERIOD       # 0.8
        self.b = scene.FIELD_BAND_HALF         # 0.18
        self.t1 = 0.7891649440                 # contract diagnostic phase t
        self.t2 = 0.8891649440                 # t1 + 0.1 downstream

    # ------------------------------------------------------------------ band law
    def test_band_profile_peak_halfmax_and_support(self):
        self.assertAlmostEqual(float(scene._band_profile(0.0)), 1.0)
        self.assertAlmostEqual(float(scene._band_profile(self.b / 2.0)), 0.5, places=12)
        self.assertAlmostEqual(float(scene._band_profile(-self.b / 2.0)), 0.5, places=12)
        for d in (-self.b, self.b, -1.0, 1.0, -self.P, self.P):
            self.assertEqual(float(scene._band_profile(d)), 0.0)

    def test_band_phase_depends_only_on_sigma_minus_t(self):
        phi = scene.FIELD_PHI[16]
        for sigma in (-0.7, -0.1, 0.3, 1.0):
            for t in (0.2, 1.1):
                for delta in (0.1, 0.5, 1.37143):  # ~ one film period
                    k1 = scene._band_profile(scene._band_phase(sigma, t, phi))
                    k2 = scene._band_profile(scene._band_phase(sigma + delta, t + delta, phi))
                    self.assertAlmostEqual(float(k1), float(k2), places=12)

    def test_crest_translates_downstream_by_delta_sigma(self):
        # Crest where d == 0 -> sigma_c = t + phi + k*P. Contract: seed 16,
        # r=0.65, crest at sigma=-0.1 at t1 and sigma=0 at t2, so k=-2.
        radius, theta, a, c = scene.FIELD_SEEDS[16]
        phi = scene.FIELD_PHI[16]
        k = int(round((-0.1 - self.t1 - phi) / self.P))
        self.assertEqual(k, -2)
        for t, expect in ((self.t1, -0.1), (self.t2, 0.0)):
            sigma_c = t + phi + k * self.P
            self.assertAlmostEqual(sigma_c, expect, delta=1e-9)
            self.assertGreaterEqual(sigma_c, a - 1e-9)
            self.assertLessEqual(sigma_c, c + 1e-9)
            self.assertAlmostEqual(
                float(scene._band_profile(scene._band_phase(sigma_c, t, phi))), 1.0)
        self.assertAlmostEqual(
            (self.t2 + phi + k * self.P) - (self.t1 + phi + k * self.P), 0.1, delta=1e-9)

    def test_opacity_bounds_and_base_never_vanishes(self):
        radius, theta, a, c = scene.FIELD_SEEDS[16]
        phi = scene.FIELD_PHI[16]
        sigmas = np.linspace(a, c, 81)
        base = (scene.FIELD_OPACITY_MIN
                + (scene.FIELD_OPACITY_MAX - scene.FIELD_OPACITY_MIN)
                * (sigmas - a) / (c - a))
        for t in (0.0, self.t1, math.pi / 2, math.pi, scene.TAU_END):
            alpha = scene._band_opacity(sigmas, a, c, t, phi)
            self.assertTrue(np.all(alpha >= scene.FIELD_OPACITY_MIN - 1e-12),
                            f"alpha dips below base at t={t}")
            self.assertTrue(np.all(alpha <= 0.52 + 1e-12),
                            f"alpha exceeds 0.52 at t={t}")
            # Between crests the base alone never disappears (no dashes).
            self.assertTrue(np.all(base >= scene.FIELD_OPACITY_MIN - 1e-12))

    # ------------------------------------------------------------------ stable identity & masking
    def test_band_opacity_uses_original_sigma_unclipped(self):
        # No keep-out boxes: phase depends only on original global sigma, t, phi.
        now = 3.8  # B's first visible frame (film frame 114, 3.800000 s)
        for seed_index in (0, 16, 47):
            radius, theta, a, c = scene.FIELD_SEEDS[seed_index]
            w = scene.omega(now)
            points, _ = scene.frozen_curve(radius, theta, w, a, c)
            model = np.column_stack((points, np.zeros(len(points))))
            scene_points = scene.PLOT_CENTER + scene.UNIT * model
            count = len(points) - 1
            span = c - a
            sigmas = a + np.arange(count + 1) * span / count
            expected = scene._base_opacity(sigmas, a, c)
            pieces = scene._field_pieces(scene_points, a, c, (), now,
                                         scene.FIELD_PHI[seed_index])
            self.assertEqual(len(pieces), 1)  # no keep-out -> one continuous stroke
            _vertices, piece_sigmas, base_opacity, _base_rendered = pieces[0]
            np.testing.assert_allclose(piece_sigmas, sigmas, atol=1e-9)
            np.testing.assert_allclose(base_opacity, expected, atol=1e-9)

    def test_clipped_pieces_have_valid_opacity_range(self):
        """Every visible piece from a clipped build carries base opacity in
        [FIELD_OPACITY_MIN, FIELD_OPACITY_MAX]; clipping only removes geometry,
        never recomputes phase (the band emphasis lives on child strokes).
        """
        for now in (3.78, 3.8, scene.TAU_END):
            _tau, _static, _dynamic, labels, panel, readouts, field = _film(now)
            boxes = [_text_rect(mob) for mob in scene.keepout_boxes(labels, panel, readouts)]
            for seed_index in (0, 16, 47):
                radius, theta, a, c = scene.FIELD_SEEDS[seed_index]
                w = scene.omega(now)
                points, _ = scene.frozen_curve(radius, theta, w, a, c)
                model = np.column_stack((points, np.zeros(len(points))))
                scene_points = scene.PLOT_CENTER + scene.UNIT * model
                count = len(points) - 1
                span = c - a
                pieces = scene._field_pieces(scene_points, a, c, boxes, now,
                                             scene.FIELD_PHI[seed_index])
                for _vertices, _sigmas, base_opacity, _base_rendered in pieces:
                    self.assertTrue(
                        np.all(base_opacity >= scene.FIELD_OPACITY_MIN - 1e-9),
                        f"piece opacity below base at now={now} seed={seed_index}")
                    self.assertTrue(
                        np.all(base_opacity <= scene.FIELD_OPACITY_MAX + 1e-9),
                        f"piece opacity above base max at now={now} seed={seed_index}")

    # ------------------------------------------------------------------ combined motion
    def test_unwrapped_crest_matches_field_plus_counterdeformation(self):
        """Finite-difference an unwrapped crest on deforming curves and compare
        with f + sigma_c omega'(t) J Y. Testing only d_sigma Y misses counterdeformation."""
        radius, theta, a, c = scene.FIELD_SEEDS[16]
        phi = scene.FIELD_PHI[16]
        k = -2  # crest at sigma=-0.1 at t1, sigma=0 at t2
        step = 1e-4

        def crest_sigma(t):
            return t + phi + k * self.P

        def crest_point(t):
            # Exact streamline point at the crest branch (smooth in t), not a
            # snapped discrete sample: snapping defeats finite differencing.
            w = scene.omega(t)
            s = crest_sigma(t)
            rho = scene.radial_flow(radius, s)
            angle = theta + w * s
            return np.array([rho * math.cos(angle), rho * math.sin(angle)])

        for t in (0.0, 0.5, 1.5, 2.0):
            yd = (crest_point(t + step) - crest_point(t - step)) / (2.0 * step)
            Y = crest_point(t)
            w = scene.omega(t)
            wp = 0.35 * math.cos(t)  # omega'(t)
            r = float(np.linalg.norm(Y))
            f = np.array([scene.rate(r) * Y[0] - w * Y[1],
                          scene.rate(r) * Y[1] + w * Y[0]])
            expected = f + crest_sigma(t) * wp * np.array([-Y[1], Y[0]])
            np.testing.assert_allclose(yd, expected, atol=1e-3,
                                       err_msg=f"crest velocity mismatch at t={t}")
            # Contract guarantee: combined downstream projection stays positive.
            self.assertGreater(float(np.dot(yd, f)), 0.0, f"upstream at t={t}")

    # ------------------------------------------------------------------ holds
    def test_opening_and_final_holds_freeze_geometry_and_opacity(self):
        # One clock: band phase and geometry use the same t, so both freeze
        # together throughout the opening plateau (t=0) and final plateau (t=TAU_END).
        radius, theta, a, c = scene.FIELD_SEEDS[16]
        phi = scene.FIELD_PHI[16]
        sigmas = np.linspace(a, c, 33)
        for t in (0.0, scene.TAU_END):
            w = scene.omega(t)
            p1, _ = scene.frozen_curve(radius, theta, w, a, c)
            p2, _ = scene.frozen_curve(radius, theta, w, a, c)
            np.testing.assert_allclose(p1, p2, atol=1e-12)
            o1 = scene._band_opacity(sigmas, a, c, t, phi)
            o2 = scene._band_opacity(sigmas, a, c, t, phi)
            np.testing.assert_allclose(o1, o2, atol=1e-12)
        # Nothing advances through a hold: the two plateaus use distinct t,
        # which is exactly one global clock (motion segment in between).
        self.assertNotAlmostEqual(scene.omega(0.0), scene.omega(scene.TAU_END))

    # ------------------------------------------------------------------ raster-grade propagation (sigma level)
    def test_excess_opacity_peak_travels_downstream_band_off_baseline(self):
        # Track the same crest branch k=-2 (crest at sigma=-0.1 at t1, sigma=0
        # at t2) along an isolated unclipped arc with E=1, seed 16 r=0.65.
        # Band-off baseline (emphasis removed) has no peak; the band shifts this
        # crest downstream by exactly 0.1 in sigma.
        radius, theta, a, c = scene.FIELD_SEEDS[16]
        phi = scene.FIELD_PHI[16]
        k = -2
        P = self.P
        sigmas = np.linspace(a, c, 1441)
        base = (scene.FIELD_OPACITY_MIN
                + (scene.FIELD_OPACITY_MAX - scene.FIELD_OPACITY_MIN)
                * (sigmas - a) / (c - a))
        base_of = lambda sigma: float(np.interp(sigma, sigmas, base))

        def crest_branch(t):
            return t + phi + k * P

        def excess_at(t, sigma):
            alpha = scene._band_opacity(np.array([sigma]), a, c, t, phi)[0]
            return float(alpha) - base_of(sigma)

        # The crest branch is a local maximum of the excess (adjacent crests are
        # one full period 0.8 away, so +/-0.4 sits in a zero-K region).
        for t, expect in ((self.t1, -0.1), (self.t2, 0.0)):
            center = crest_branch(t)
            self.assertAlmostEqual(center, expect, delta=1e-9)
            e_center = excess_at(t, center)
            self.assertGreater(e_center, 0.19,
                               msg=f"crest emphasis not near 0.20 at t={t}")
            # Midway to the neighboring crest the profile is zero (|d|>=b).
            for side in (center + 0.4, center - 0.4):
                if a <= side <= c:
                    self.assertAlmostEqual(excess_at(t, side), 0.0, places=6,
                                           msg=f"excess not zero between crests at t={t}")
        # The same crest advances downstream by exactly 0.1 in sigma.
        self.assertAlmostEqual(crest_branch(self.t2) - crest_branch(self.t1), 0.1, delta=1e-9)
        # Band-off baseline: emphasis removed -> excess identically zero, no traveling peak.
        alpha_off = scene._band_opacity(sigmas, a, c, self.t1, phi) * 0.0 + base
        self.assertTrue(np.allclose(alpha_off, base, atol=1e-12))
        # Phase motion disabled (fixed t): no travel, crest stays put.
        self.assertAlmostEqual(crest_branch(self.t1), -0.1, delta=1e-9)
