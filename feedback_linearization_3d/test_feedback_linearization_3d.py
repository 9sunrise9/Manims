"""Mathematical and scene contracts for the 3-D chart homotopy."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
from manim import ManimColor, MathTex, ValueTracker, VGroup
import feedback_linearization_3d as scene_module
from feedback_linearization_3d import (
    A, H_s, H_s_inv, D_H_s,
    phi, phi_inv, D_phi, closed_rhs, analytic_state, analytic_z,
    make_net, make_frame, make_design_frame, make_axis_labels, clip_to_axis,
    make_design_axis_labels, net_sources, axis_source, physical_axis_source,
    chart_to_scene, PHYSICAL_AXIS_SPANS, AXIS_SPANS,
    project_to_camera, HIGHLIGHT_SEEDS, clip_to_subject,
    inside_subject, projected_to_pixels, stroke_padding_px,
    radius_padding_px, RASTER_CLEARANCE_PX,
    make_trajectory_curve, make_state_dot,
    AXIS_WIDTH, AXES_COLOR, Z_AXIS_COLORS, PATH_WIDTH, PATH_OPACITY,
    NET_WIDTH, NET_OPACITY, DOT_RADIUS, ORIGIN_RADIUS, build_trajectory,
    NET_COLOR, PATH_COLOR, FeedbackLinearization3DClosedLoop, smooth_rate,
    T_ESTABLISH, T_RUN, T_MORPH, T_REPLAY_HANDOFF, T_REPLAY,
    T_FREEZE, T_TOTAL, T_MODEL_START, T_MODEL_END, PIXEL_WIDTH, PIXEL_HEIGHT,
    FRAME_WIDTH, FRAME_HEIGHT, Z_DASH_COUNT, Z_DASH_RATIO,
    DESIGN_AXIS_Z_INDEX, AXIS_LABEL_FONT_SIZE,
    label_screen_rect, rects_overlap,
    axis_geometry, axis_visible_interval, AXIS_LO, AXIS_HI,
    AXIS_TIP_LENGTH_PX, AXIS_TIP_BASE_PX, D_H_s,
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


def _on_polyline(point, polyline, tol):
    """Whether ``point`` lies on the given polyline within ``tol``."""
    point = np.asarray(point, dtype=float)
    polyline = np.asarray(polyline, dtype=float)
    if np.min(np.linalg.norm(polyline - point, axis=1)) <= tol:
        return True
    for a, b in zip(polyline[:-1], polyline[1:]):
        ab = b - a
        length2 = float(np.dot(ab, ab))
        if length2 < 1e-18:
            continue
        t = float(np.dot(point - a, ab)) / length2
        if t < 0.0 or t > 1.0:
            continue
        if float(np.linalg.norm(a + t * ab - point)) <= tol:
            return True
    return False


def _luminance(rgb):
    """Relative luminance of an RGB triple in [0, 1]."""
    rgb = np.asarray(rgb, dtype=float)
    return float(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])


def _saturation(rgb):
    """Chroma of an RGB triple in [0, 1]."""
    rgb = np.asarray(rgb, dtype=float)
    return float((rgb.max() - rgb.min()) / max(rgb.max(), 1e-9))

def _luminance(rgb):
    """Relative luminance of an RGB triple in [0, 1]."""
    rgb = np.asarray(rgb, dtype=float)
    return float(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])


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
            entries = []
            for animation in prepared:
                animation.begin()
                mob = animation.mobject
                if isinstance(mob, ValueTracker):
                    entries.append((mob, mob.get_value(),
                                    animation.target_mobject.get_value()))
                animation.interpolate(1.)
                animation.finish()
            self.update_mobjects(0.)
            self.records.append((prepared, kwargs))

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
        self.assertGreater(actual/np.linalg.norm(x0),50.)


class GeometryAndTimelineTests(unittest.TestCase):
    def test_physical_axes_and_grid_are_warped_by_same_map(self):
        warp=ValueTracker(.5)
        frame=make_frame(warp); net=make_net(warp)
        frame.update(0); net.update(0)
        for line,source in zip(net,net.source_lines):
            anchors=line.get_anchors()
            # Interior vertices map from source samples; values are chart-to-scene transformed.
            mapped=chart_to_scene(H_s(source,.5))
            if np.allclose(anchors, 0.):
                continue
            # Screen-space clipping may interpolate a boundary point, so the
            # drawn anchors are allowed to sit anywhere *on* the transported
            # source polyline rather than exactly on a sample.
            for anchor in anchors:
                self.assertTrue(_on_polyline(anchor, mapped, tol=1e-6))
        frame = make_frame(warp)
        frame.update(0)
        for index, line in enumerate(frame.axis_lines):
            # The drawn axis is the H_s image of the *visible* part of the
            # source line, sampled uniformly over the visible interval.
            geometry = axis_geometry(index, .5, source_of=physical_axis_source,
                                     map_axis=lambda i, src, _s: H_s(src, _s),
                                     bounds=(AXIS_LO, AXIS_HI))
            expected = geometry["points"]
            anchors = line.get_anchors()
            for anchor in anchors:
                self.assertTrue(
                    np.min(np.linalg.norm(expected - anchor, axis=1)) < 1e-8)
        self.assertGreater(sum(not np.allclose(line.get_anchors(),0.) for line in net),0)
        physical_x1=H_s(physical_axis_source(0),1.)
        assert_allclose(physical_x1[:,1],physical_x1[:,0]**2,atol=1e-12)
        assert_allclose(physical_x1[:,2],2*physical_x1[:,0]**3,atol=1e-12)

    def test_morph_freezes_model_clock_and_has_16_9_output(self):
        self.assertAlmostEqual(PIXEL_WIDTH/PIXEL_HEIGHT,16/9)
        self.assertAlmostEqual(FRAME_WIDTH/FRAME_HEIGHT,16/9)
        self.assertEqual(T_TOTAL,T_ESTABLISH+T_RUN+T_MORPH+T_REPLAY_HANDOFF+T_REPLAY+T_FREEZE)
        self.assertEqual(T_MODEL_END,8.)
        self.assertGreater(T_MORPH,0.)

    def test_highlighted_paths_stay_inside_the_chart_box(self):
        """The four highlighted trajectories never leave the drawing box."""
        for s in np.linspace(0., 1., 11):
            for seed in HIGHLIGHT_SEEDS:
                mapped = H_s(build_trajectory(seed)["points"], s)
                self.assertTrue(np.all(inside_subject(mapped)),
                                msg=f"highlighted path leaves chart bounds at s={s}")


    def test_arrowheads_are_visible_and_follow_scaled_axis_tips(self):
        warp=ValueTracker(.37)
        frame=make_frame(warp)
        frame.update(0)
        self.assertEqual(len(frame.axis_lines),3)
        self.assertEqual(len(frame.arrowheads),3)
        for i,(line,head) in enumerate(zip(frame.axis_lines,frame.arrowheads)):
            geometry = axis_geometry(i, .37, source_of=physical_axis_source,
                                     map_axis=lambda j, src, _s: H_s(src, _s),
                                     bounds=(AXIS_LO, AXIS_HI))
            expected_tip = geometry["tip"]
            assert_allclose(head.get_anchors()[0], expected_tip, atol=1e-10)
            line_anchors=line.get_anchors()
            arrow_anchors=head.get_anchors()
            tangent=line_anchors[-1]-line_anchors[-2]
            arrow_axis=arrow_anchors[0]-np.mean(arrow_anchors[1:4],axis=0)
            self.assertGreater(float(np.dot(tangent,arrow_axis)),0.)

        scene=self._construct_dry_scene()
        self.assertIn(scene.axis_frame,scene.mobjects)
        for index,head in enumerate(scene.axis_frame.arrowheads):
            self.assertIn(head,scene.axis_frame.submobjects)
            geometry = axis_geometry(index, 0., source_of=physical_axis_source,
                                     map_axis=lambda j, src, _s: H_s(src, _s),
                                     bounds=(AXIS_LO, AXIS_HI))
            assert_allclose(head.get_anchors()[0], geometry["tip"],
                            atol=1e-10)

    def _construct_dry_scene(self):
        return _construct_dry_scene()

    def test_scene_runs_design_morph_then_physical_replay(self):
        rendered = self._construct_dry_scene()
        self.assertEqual(len(rendered.records), 5)
        design, morph, handoff, fade_in, replay = rendered.records
        self.assertIs(design[0][0].mobject, rendered.design_clock)
        self.assertIs(morph[0][0].mobject, rendered.warp)
        self.assertAlmostEqual(morph[0][0].mobject.get_value(), 0.)
        self.assertAlmostEqual(morph[1]["run_time"], T_MORPH)
        self.assertIs(morph[1]["rate_func"], smooth_rate)
        self.assertIs(replay[0][0].mobject, rendered.replay_clock)
        self.assertAlmostEqual(replay[0][0].mobject.get_value(), T_MODEL_END)
        self.assertEqual([phase for phase, _ in rendered.stage_history],
                         ["design", "morph", "physical"])
        self.assertAlmostEqual(sum(rendered.waits), T_ESTABLISH+T_FREEZE)


class AxisDirectionAndContinuityTests(unittest.TestCase):
    """Regressions for the two axis defects seen during the chart morph.

    * the ``x_2`` arrowhead pointed the wrong way and was drawn as a 3-D
      cone whose orientation flipped in mid-morph;
    * the axes and their labels jittered, because the visible end of an
      axis was the last *sample* that happened to fall inside the clip
      box, and the label was clipped to a *different* box than the axis.
    """

    #: chart parameters sampled across the morph
    SAMPLES = np.linspace(0.0, 1.0, 41)

    def _geometry(self, index, s):
        return axis_geometry(index, s, source_of=physical_axis_source,
                             map_axis=lambda i, src, _s: H_s(src, _s),
                             bounds=(AXIS_LO, AXIS_HI))

    def _tip_pixels(self, index, s):
        geometry = self._geometry(index, s)
        self.assertIsNotNone(geometry)
        return projected_to_pixels(
            project_to_camera(geometry["tip"][None, :]))[0]

    def test_x2_arrowhead_points_along_the_positive_source_direction(self):
        """The ``x_2`` head points along ``D H_s e_2``, not against it.

        This is the *source-positive* semantics of the axis: the head sits
        at the positive end of the source segment and points the way the
        transported axis actually runs.  The old 3-D cone construction
        produced a head whose orientation depended on the camera, and on
        the receding ``x_2`` axis its helper vector switched branch
        mid-morph, which is what put the arrow on the wrong end.
        """
        for s in self.SAMPLES:
            geometry = self._geometry(1, s)
            self.assertIsNotNone(geometry)
            # the analytic transported direction of the x_2 axis
            source = np.zeros(3)
            source[1] = geometry["t_hi"]
            transported = D_H_s(source, s) @ np.array([0.0, 1.0, 0.0])
            tip_screen = project_to_camera(geometry["tip"][None, :])[0]
            back_screen = project_to_camera(
                (geometry["tip"] - transported * 1e-3)[None, :])[0]
            expected = tip_screen - back_screen
            expected /= np.linalg.norm(expected)
            agreement = float(np.dot(expected, geometry["screen_tangent"]))
            self.assertGreater(agreement, 1.0 - 1e-9,
                               msg=(f"x2 head at s={s} points along "
                                    f"{geometry['screen_tangent']} but the "
                                    f"transported +x2 direction projects to "
                                    f"{expected}"))

    def test_x2_arrowhead_is_drawn_at_the_positive_source_end(self):
        """The head sits at the *positive* end of the source segment."""
        for s in self.SAMPLES:
            geometry = self._geometry(1, s)
            self.assertIsNotNone(geometry)
            self.assertGreater(geometry["t_hi"], 0.0,
                               msg=f"x2 visible end is not source-positive "
                                   f"at s={s}")
            # the drawn head's apex is the tip, and the base lies behind it
            warp = ValueTracker(s)
            frame = make_frame(warp)
            frame.update(0)
            anchors = np.array(frame.arrowheads[1].get_anchors())
            apex = anchors[0]
            base_centre = np.mean(anchors[1:3], axis=0)
            assert_allclose(apex, geometry["tip"], atol=1e-10)
            tip_screen = project_to_camera(apex[None, :])[0]
            base_screen = project_to_camera(base_centre[None, :])[0]
            # the base is behind the apex along the head direction
            projection = float(np.dot(base_screen - tip_screen,
                                      geometry["screen_tangent"]))
            self.assertLess(projection, 0.0,
                            msg=f"x2 head base is not behind the apex at s={s}")

    def test_axis_head_has_a_visible_triangular_screen_shape(self):
        """The head is a screen-facing triangle, not a foreshortened cone.

        The old cone had its base ring in a plane perpendicular to the
        transported tangent, so on the receding ``x_2`` axis the ring
        projected almost onto the apex and the head read as a blob.  The
        screen-space head keeps a constant projected length and width.
        """
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp = ValueTracker(s)
            frame = make_frame(warp)
            frame.update(0)
            for index, head in enumerate(frame.arrowheads):
                # ``set_points_as_corners`` duplicates each corner as a
                # Bezier anchor, so the distinct corners are taken first.
                anchors = np.array(head.get_anchors())
                corners = np.unique(np.round(anchors, 9), axis=0)
                self.assertEqual(len(corners), 3)
                px = projected_to_pixels(project_to_camera(corners))
                # the apex is the corner that sits at the axis tip
                tip = self._geometry(index, s)["tip"]
                tip_px = projected_to_pixels(
                    project_to_camera(tip[None, :]))[0]
                apex_index = int(np.argmin(np.linalg.norm(px - tip_px, axis=1)))
                apex = px[apex_index]
                base = np.array([px[i] for i in range(3) if i != apex_index])
                length = float(np.linalg.norm(
                    np.mean(base, axis=0) - apex))
                width = float(np.linalg.norm(base[0] - base[1]))
                self.assertGreater(length, AXIS_TIP_LENGTH_PX * 0.8,
                                   msg=f"axis {index} head is collapsed at s={s}")
                self.assertGreater(width, AXIS_TIP_BASE_PX * 0.8,
                                   msg=f"axis {index} head is a sliver at s={s}")

    def test_axis_end_moves_continuously_through_the_morph(self):
        """No axis end jumps a whole clip sample.

        The visible end of an axis is a *root* of the clip-box constraint,
        so it moves smoothly with the chart parameter.  Sampling the clipped
        points instead made the end jump one sample -- over 100 raster
        pixels on the receding ``x_2`` axis -- whenever the boundary
        crossed a sample, and that jump moved the head and the label with
        it.

        The check is on the *second* difference of the tip trajectory: a
        genuine snap shows up as one isolated step whose neighbours are
        tiny, so the second difference spikes.  Smooth acceleration at the
        ends of the morph has comparable neighbours and is not a snap.
        """
        frames = int(round(T_MORPH * 30))
        morph_s = [smooth_rate((k + 1) / frames) for k in range(frames)]
        for index in range(3):
            points = [self._tip_pixels(index, s) for s in morph_s]
            steps = np.array([np.linalg.norm(points[k + 1] - points[k])
                               for k in range(len(points) - 1)])
            second = np.abs(np.diff(steps))
            # a snap would be an isolated step far larger than its
            # neighbours; the second difference is the sharpest detector
            self.assertLess(float(second.max()), 40.0,
                            msg=(f"axis {index} end snaps during the morph: "
                                 f"largest step change {second.max():.1f} px "
                                 f"at frame {int(np.argmax(second))}"))

    def test_axis_end_is_continuous_across_the_sample_cutoff(self):
        """The end is continuous where the old code snapped.

        On the ``x_2`` axis the old sampled clip switched from eleven to
        nine surviving samples near ``s = 0.29`` and back near
        ``s = 0.71``; that is exactly where the tip jumped by more than a
        hundred pixels.  Here the tip is checked on both sides of those
        two parameters and must move by a small, bounded amount.
        """
        for boundary in (0.29, 0.71):
            before = self._tip_pixels(1, boundary - 1e-4)
            after = self._tip_pixels(1, boundary + 1e-4)
            step = float(np.linalg.norm(after - before))
            self.assertLess(step, 2.0,
                            msg=(f"x2 end jumps {step:.1f} px across the "
                                 f"sample cutoff at s={boundary}"))

    def test_axis_and_label_share_one_tip(self):
        """The label rides the very tip the arrowhead is drawn on.

        The axis was clipped to the axis box while the label anchor was
        clipped to the narrower subject box, so at ``s=0`` the ``x_2``
        arrowhead and the ``x_2`` label were 217 raster pixels apart.
        Both now read the same :func:`axis_geometry`.
        """
        warp = ValueTracker(0.0)
        frame = make_frame(warp)
        labels = make_axis_labels(warp)
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp.set_value(s)
            frame.update(0)
            labels.update(0)
            for index in range(3):
                geometry = self._geometry(index, s)
                anchors = np.array(frame.arrowheads[index].get_anchors())
                assert_allclose(anchors[0], geometry["tip"], atol=1e-10)
                # the label sits inside its own tip, along the head
                # direction, so it must be *behind* the tip
                tip_screen = project_to_camera(geometry["tip"][None, :])[0]
                label_screen = project_to_camera(
                    labels[index].get_center()[None, :])[0]
                along = float(np.dot(label_screen - tip_screen,
                                     geometry["screen_tangent"]))
                self.assertLess(along, 0.0,
                                msg=(f"x{index + 1} label is not inside its "
                                     f"own tip at s={s}"))

    def test_axis_label_gap_from_its_own_tip_is_bounded(self):
        """The label stays a bounded distance behind the arrowhead.

        The label is pushed inside its own tip by a fixed *screen* amount,
        so the gap is measured in raster pixels: a label that has detached
        from its head -- the old failure mode, where the axis was clipped
        to the axis box and the label anchor to the narrower subject box --
        shows up here as a gap of hundreds of pixels.
        """
        warp = ValueTracker(0.5)
        labels = make_axis_labels(warp)
        pixels_per_unit = PIXEL_WIDTH / FRAME_WIDTH
        for s in self.SAMPLES:
            warp.set_value(s)
            labels.update(0)
            for index in range(3):
                geometry = self._geometry(index, s)
                tip_screen = project_to_camera(geometry["tip"][None, :])[0]
                label_screen = project_to_camera(
                    labels[index].get_center()[None, :])[0]
                distance = float(np.linalg.norm(label_screen - tip_screen)) \
                    * pixels_per_unit
                self.assertGreater(distance, 20.0,
                                   msg=f"x{index + 1} label sits on its tip "
                                       f"at s={s}")
                self.assertLess(distance, 400.0,
                                msg=(f"x{index + 1} label is {distance:.0f} px "
                                     f"from its tip at s={s}; the label and the "
                                     f"head have detached"))


class StaticTrajectoryTests(unittest.TestCase):
    """The highlighted trajectories are complete static curves, not trails."""

    def test_highlighted_path_is_the_complete_static_trajectory(self):
        warp = ValueTracker(1.0)
        for seed in HIGHLIGHT_SEEDS:
            curve = make_trajectory_curve(seed, warp)
            curve.update(0)
            expected = chart_to_scene(
                H_s(build_trajectory(seed)["points_arc"], 1.0))
            anchors = np.array(curve.get_anchors())
            self.assertEqual(len(anchors), 2 * (len(expected) - 1))
            assert_allclose(anchors[::2], expected[:-1], atol=1e-8)
            assert_allclose(anchors[1::2], expected[1:], atol=1e-8)
            assert_allclose(
                anchors[0],
                chart_to_scene(H_s(analytic_state(T_MODEL_START, seed), 1.0)),
                atol=1e-8)
            assert_allclose(
                anchors[-1],
                chart_to_scene(H_s(analytic_state(T_MODEL_END, seed), 1.0)),
                atol=1e-8)

    def test_path_does_not_depend_on_the_model_clock(self):
        warp = ValueTracker(1.0)
        clock = ValueTracker(T_MODEL_START)
        for seed in HIGHLIGHT_SEEDS:
            curve = make_trajectory_curve(seed, warp)
            clock.set_value(T_MODEL_END)
            curve.update(0)
            late = np.array(curve.get_anchors()).copy()
            clock.set_value(T_MODEL_START)
            curve.update(0)
            assert_allclose(np.array(curve.get_anchors()), late, atol=0.)
            self.assertAlmostEqual(curve.get_stroke_width(), PATH_WIDTH)
            self.assertAlmostEqual(curve.get_stroke_opacity(), PATH_OPACITY)
            self.assertEqual(curve.get_stroke_color(), ManimColor(PATH_COLOR))

    def test_static_path_warps_with_the_shared_chart_parameter(self):
        seed = HIGHLIGHT_SEEDS[0]
        warp = ValueTracker(1.0)
        curve = make_trajectory_curve(seed, warp)
        for s in (0.0, 0.37, 0.8, 1.0):
            warp.set_value(s)
            curve.update(0)
            expected = chart_to_scene(
                H_s(build_trajectory(seed)["points_arc"], s))
            anchors = np.array(curve.get_anchors())
            self.assertEqual(len(anchors), 2 * (len(expected) - 1))
            assert_allclose(anchors[::2], expected[:-1], atol=1e-8)
            assert_allclose(anchors[1::2], expected[1:], atol=1e-8)

    def test_state_marker_stays_on_the_mapped_trajectory(self):
        seed = HIGHLIGHT_SEEDS[2]
        warp = ValueTracker(1.0)
        clock = ValueTracker(T_MODEL_START)
        dot = make_state_dot(seed, clock, warp)
        for t in (0.0, 1.3, 5.0, T_MODEL_END):
            for s in (0.0, 0.6, 1.0):
                clock.set_value(t)
                warp.set_value(s)
                dot.update(0)
                expected = chart_to_scene(H_s(analytic_state(t, seed), s))
                assert_allclose(dot.get_center(), expected, atol=1e-8)

    def test_no_trail_or_history_effect_remains_in_the_source(self):
        for name in ("make_recent_trail", "make_history_curve", "TRAIL_SEGMENTS",
                     "TRAIL_WINDOW", "TRAIL_WIDTH_MIN", "TRAIL_WIDTH_MAX",
                     "TRAIL_OPACITY_MIN", "TRAIL_OPACITY_MAX", "TRAIL_AGE_GAMMA",
                     "HISTORY_WIDTH", "HISTORY_OPACITY", "partial_history"):
            self.assertFalse(hasattr(scene_module, name),
                             msg=f"{name} still exists in the scene module")

    def test_scene_draws_no_trail_group_and_no_duplicated_paths(self):
        scene = _construct_dry_scene()
        magenta = ManimColor(PATH_COLOR)
        # exactly four static curves and four state markers carry the
        # trajectory colour; a trail group would add dozens of segments
        self.assertEqual(len(scene.paths), len(HIGHLIGHT_SEEDS))
        self.assertEqual(len(scene.dots), len(HIGHLIGHT_SEEDS))
        for path in scene.paths:
            self.assertEqual(path.get_stroke_color(), magenta)
        for dot in scene.dots:
            self.assertEqual(dot.get_stroke_color(), magenta)
        crowded = [mob for mob in scene.mobjects
                   if isinstance(mob, VGroup)
                   and sum(1 for sub in mob.submobjects
                           if sub.get_stroke_color() == magenta)
                   > len(HIGHLIGHT_SEEDS)]
        self.assertEqual(crowded, [])
        for path in scene.paths:
            self.assertAlmostEqual(path.get_stroke_opacity(), PATH_OPACITY)


class GridAndAxisStyleTests(unittest.TestCase):
    """The strengthened coordinate net replaces the removed field layer."""

    def test_grid_is_prominent_and_keeps_a_distinct_muted_blue_gray_token(self):
        grid = ManimColor(NET_COLOR).to_rgb()
        path = ManimColor(PATH_COLOR).to_rgb()
        self.assertEqual(NET_COLOR, "#718A9B")
        self.assertAlmostEqual(NET_WIDTH, 1.4)
        self.assertAlmostEqual(NET_OPACITY, .38)
        self.assertNotEqual(NET_COLOR, PATH_COLOR)
        self.assertLess(_luminance(grid), 1.0)
        self.assertLess(_saturation(grid), _saturation(path))
        for s in (0.0, 1.0):
            net = make_net(ValueTracker(s))
            net.update(0)
            visible = 0
            for line in net:
                self.assertEqual(line.get_stroke_color(), ManimColor(NET_COLOR))
                self.assertAlmostEqual(line.get_stroke_width(), NET_WIDTH)
                if float(line.get_stroke_opacity()) < 1e-9:
                    # fully masked out of the raster at this chart parameter
                    continue
                visible += 1
                self.assertAlmostEqual(line.get_stroke_opacity(), NET_OPACITY)
            # The lattice deliberately ranges far wider than the raster so
            # its opening image can cover the frame, so most lines are
            # legitimately off-frame at any one chart parameter; what must
            # hold is that a substantial set is still drawn.
            self.assertGreaterEqual(visible, 6)

    def test_design_axes_are_colored_physical_axes_black_and_field_is_absent(self):
        design = make_design_frame()
        physical = make_frame(ValueTracker(1.0))
        design.update(0)
        physical.update(0)
        self.assertEqual(len(design.axis_lines), 3)
        self.assertEqual(len(physical.axis_lines), 3)
        for line, color in zip(design.axis_lines, Z_AXIS_COLORS):
            self.assertEqual(line.get_stroke_color(), ManimColor(color))
        for line in physical.axis_lines:
            self.assertEqual(line.get_stroke_color(), ManimColor(AXES_COLOR))
        self.assertFalse(hasattr(scene_module, "make_flow_layer"))
        for obsolete in ("FIELD_COLOR", "FIELD_BASE_WIDTH", "FIELD_BASE_OPACITY",
                         "FIELD_SEEDS", "FIELD_SEED_Z", "FIELD_SAMPLES",
                         "FIELD_BAND_WIDTH", "FIELD_BAND_OPACITY"):
            self.assertFalse(hasattr(scene_module, obsolete), msg=obsolete)

    def test_design_axes_are_dashed_and_physical_axes_solid(self):
        """The z axes are dashed, the x axes solid; geometry is unchanged."""
        design = make_design_frame()
        physical = make_frame(ValueTracker(1.0))
        design.update(0)
        physical.update(0)
        self.assertGreater(Z_DASH_COUNT, 1)
        self.assertGreater(Z_DASH_RATIO, 0.)
        self.assertLess(Z_DASH_RATIO, 1.)
        for index, line in enumerate(physical.axis_lines):
            self.assertAlmostEqual(line.get_stroke_width(), AXIS_WIDTH)
            self.assertEqual(line.get_stroke_color(), ManimColor(AXES_COLOR))
            # solid: one unbroken subpath, exactly the clipped axis span
            self.assertEqual(len(line.get_subpaths()), 1)
            anchors = np.array(line.get_start_anchors())
            expected = axis_geometry(
                index, 1.0, source_of=physical_axis_source,
                map_axis=lambda i, src, _s: H_s(src, _s),
                bounds=(AXIS_LO, AXIS_HI))["points"][:-1]
            assert_allclose(anchors, expected, atol=1e-8)
        dashes = list(design.dashed_lines)
        self.assertEqual(len(dashes), 3)
        for index, (line, color) in enumerate(zip(dashes, Z_AXIS_COLORS)):
            self.assertEqual(line.get_stroke_color(), ManimColor(color))
            self.assertAlmostEqual(line.get_stroke_width(), AXIS_WIDTH)
            self.assertAlmostEqual(float(line.get_stroke_opacity()), 1.)
            segments = [np.array(sub.get_anchors())
                        for sub in line.submobjects]
            self.assertEqual(len(segments), Z_DASH_COUNT)
            # consecutive dashes are separated by a gap: the stroke is broken
            for a, b in zip(segments, segments[1:]):
                self.assertGreater(
                    float(np.linalg.norm(b[0] - a[-1])), 1e-6)
            # the solid geometric line under the dashes is invisible
            solid = design.axis_lines[index]
            self.assertAlmostEqual(float(solid.get_stroke_opacity()), 0.)
        # coincident endpoints preserved: no geometric offset.  The dash
        # follows the *clipped* design axis, so the reference is that
        # clipped span.
        for index, dashed in enumerate(dashes):
            segments = [np.array(sub.get_anchors())
                        for sub in dashed.submobjects]
            expected = axis_geometry(
                index, 1.0, source_of=axis_source,
                map_axis=lambda i, src, _s: src,
                bounds=(AXIS_LO, AXIS_HI))["points"]
            assert_allclose(segments[0][0], expected[0], atol=1e-8)
            assert_allclose(segments[-1][-1], expected[-1], atol=1e-8)
        # the physical x2/x3 axes stay collinear with the design z2/z3 axes
        # at s=1, but are now longer: their endpoints enclose the design span.
        # The drawn axis is clipped to the *axis* box, so the reference is
        # that clipped transported span, not the raw source.
        for index in (1, 2):
            physical_line = physical.axis_lines[index]
            anchors = np.array(physical_line.get_anchors())
            expected = axis_geometry(
                index, 1.0, source_of=physical_axis_source,
                map_axis=lambda i, src, _s: H_s(src, _s),
                bounds=(AXIS_LO, AXIS_HI))["points"]
            assert_allclose(anchors[0], expected[0], atol=1e-8)
            assert_allclose(anchors[-1], expected[-1], atol=1e-8)
            design_span = chart_to_scene(axis_source(index))
            direction = anchors[-1] - anchors[0]
            direction /= np.linalg.norm(direction)
            for point in (design_span[0], design_span[-1]):
                offset = point - anchors[0]
                lateral = offset - float(np.dot(offset, direction)) * direction
                self.assertLess(float(np.linalg.norm(lateral)), 1e-8)
                self.assertGreater(float(np.dot(offset, direction)), 0.)
                self.assertLess(float(np.dot(offset, direction)),
                                float(np.linalg.norm(anchors[-1] - anchors[0])))
        # the lengthened axes really are longer than the design axes
        for index in range(3):
            self.assertGreater(PHYSICAL_AXIS_SPANS[index][1] - PHYSICAL_AXIS_SPANS[index][0],
                               AXIS_SPANS[index][1] - AXIS_SPANS[index][0])

    def test_design_axes_are_drawn_above_the_coincident_black_axes(self):
        """The coloured dashes must not be hidden by the black x axes."""
        design = make_design_frame()
        physical = make_frame(ValueTracker(1.0))
        design.update(0)
        physical.update(0)
        for dashed in design.dashed_lines:
            self.assertEqual(dashed.z_index, DESIGN_AXIS_Z_INDEX)
            for member in dashed.family_members_with_points():
                self.assertEqual(member.z_index, DESIGN_AXIS_Z_INDEX)
        for line in physical.axis_lines:
            self.assertLess(line.z_index, DESIGN_AXIS_Z_INDEX)
        # the draw order really puts the design dashes last
        from manim.utils.family import extract_mobject_family_members
        order = extract_mobject_family_members(
            [physical, design], use_z_index=True,
            only_those_with_points=True)
        black = order.index(physical.axis_lines[1])
        dashed = order.index(design.dashed_lines[1].submobjects[0])
        self.assertGreater(dashed, black)

    def test_design_arrowheads_are_hollow_and_physical_ones_solid(self):
        """The z tip is a stroked outline, the x tip a solid fill."""
        design = make_design_frame()
        physical = make_frame(ValueTracker(1.0))
        design.update(0)
        physical.update(0)
        self.assertEqual(len(design.arrowheads), 3)
        self.assertEqual(len(physical.arrowheads), 3)
        for head in design.arrowheads:
            # one closed screen-facing triangle: apex plus two base
            # corners, closed back onto the apex
            anchors = np.array(head.get_anchors())
            unique = np.unique(np.round(anchors, 9), axis=0)
            self.assertEqual(len(unique), 3)
            self.assertEqual(len(head.get_subpaths()), 1)
            # hollow: no fill, a visible stroke
            self.assertAlmostEqual(float(head.get_fill_opacity()), 0.)
            self.assertGreater(float(head.get_stroke_width()), 0.)
            self.assertAlmostEqual(float(head.get_stroke_opacity()), 1.)
        for head in physical.arrowheads:
            anchors = np.array(head.get_anchors())
            unique = np.unique(np.round(anchors, 9), axis=0)
            self.assertEqual(len(unique), 3)
            # solid: a filled triangle with no stroke
            self.assertAlmostEqual(float(head.get_fill_opacity()), 1.)
            self.assertAlmostEqual(float(head.get_stroke_width()), 0.)
            self.assertEqual(head.get_fill_color(), ManimColor(AXES_COLOR))
        labels = make_design_axis_labels()
        self.assertEqual(len(labels), 3)
        for label, color in zip(labels, Z_AXIS_COLORS):
            self.assertEqual(label.get_color(), ManimColor(color))

    def test_mapped_net_bleeds_to_the_frame_edges_at_the_x_endpoint(self):
        """The background net reaches the raster border at s=0.

        The physical x chart is the frame the audience reads at the end of
        the morph and the one whose cells must look square, so it is the
        frame where the single x1-x3 lattice fills the raster edge to edge.
        At s=1 the same lattice is the H_s image of those lines, which the
        nonlinear transport pulls into a narrower band; that is the
        approved behaviour, not a defect.
        """
        margin = 0.06 * min(PIXEL_WIDTH, PIXEL_HEIGHT)
        warp = ValueTracker(0.0)
        net = make_net(warp)
        net.update(0)
        visible = [mob for mob in net
                   if float(mob.get_stroke_opacity()) > 1e-9]
        self.assertTrue(visible)
        pts = np.concatenate([projected_to_pixels(
            project_to_camera(mob.get_all_points())) for mob in visible])
        self.assertLessEqual(float(pts[:, 0].min()), margin)
        self.assertGreaterEqual(float(pts[:, 0].max()), PIXEL_WIDTH - margin)
        self.assertLessEqual(float(pts[:, 1].min()), margin)
        self.assertGreaterEqual(float(pts[:, 1].max()), PIXEL_HEIGHT - margin)

    def test_net_is_visible_and_warps_through_h_s_at_every_chart_parameter(self):
        """At interior s the lattice stays present and stays the H_s image.

        An interior chart parameter moves the ``x_2`` coordinate through
        ``x_2 - s x_1^2``, so the sparse lattice occupies a
        narrower band than at the endpoints.  What must hold there is that
        the lattice is still drawn, still spans the frame vertically, and
        that every drawn anchor is exactly the ``H_s`` image of its source
        sample -- the net is never a screen-space overlay or a decoration.
        """
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp = ValueTracker(s)
            net = make_net(warp)
            net.update(0)
            visible = [mob for mob in net
                       if float(mob.get_stroke_opacity()) > 1e-9]
            # a healthy share of the sparse lattice survives on the raster
            self.assertGreaterEqual(len(visible), 8,
                                    msg=f"lattice nearly vanishes at s={s}")
            pts = np.concatenate([projected_to_pixels(
                project_to_camera(mob.get_all_points())) for mob in visible])
            self.assertGreater(float(np.ptp(pts[:, 1])),
                               0.5 * PIXEL_HEIGHT,
                               msg=f"lattice does not span the frame at s={s}")
            # every drawn anchor is an exact H_s image of a source sample
            for mob, source in zip(net, net.source_lines):
                anchors = mob.get_anchors()
                if not len(anchors) or float(mob.get_stroke_opacity()) < 1e-9:
                    continue
                mapped = chart_to_scene(H_s(source, s))
                for anchor in anchors:
                    self.assertTrue(
                        _on_polyline(anchor, mapped, tol=1e-6),
                        msg=f"net anchor is not an H_s image at s={s}")

    def test_subject_fills_the_frame_and_geometry_is_never_clipped(self):
        """Subject envelope is large; geometry never leaves the raster."""
        warp = ValueTracker(1.0)
        frame = make_frame(warp)
        design_frame = make_design_frame()
        labels = make_axis_labels(warp)
        design_labels = make_design_axis_labels()
        subject = []
        for s in (0.0, 0.5, 1.0):
            warp.set_value(s)
            frame.update(0.)
            design_frame.update(0.)
            labels.update(0.)
            for index in range(3):
                clipped = clip_to_subject(H_s(physical_axis_source(index), s))
                if clipped is not None:
                    subject.append(chart_to_scene(clipped))
            subject.extend(mob.get_all_points()
                           for mob in (*frame.axis_lines, *frame.arrowheads,
                                       *design_frame.axis_lines,
                                       *design_frame.arrowheads)
                           if len(mob.get_all_points()))
            subject.extend(mob.get_all_points()
                           for mob in (*labels, *design_labels)
                           if len(mob.get_all_points()))
            for seed in HIGHLIGHT_SEEDS:
                curve = make_trajectory_curve(seed, warp)
                curve.update(0)
                subject.append(curve.get_all_points())
                for t in (T_MODEL_START, T_MODEL_END / 2, T_MODEL_END):
                    clipped = clip_to_subject(np.atleast_2d(H_s(
                        np.atleast_2d(analytic_state(t, seed)), s)))
                    if clipped is not None:
                        subject.append(chart_to_scene(clipped))
        screen = np.concatenate(subject)
        px = projected_to_pixels(project_to_camera(screen))
        # the padding is the rendered stroke half-width and the marker
        # radius, expressed in raster pixels
        stroke_padding = max(stroke_padding_px(AXIS_WIDTH),
                              stroke_padding_px(PATH_WIDTH))
        marker_padding = radius_padding_px(max(DOT_RADIUS, ORIGIN_RADIUS))
        inset_x = RASTER_CLEARANCE_PX + stroke_padding + marker_padding
        inset_y = RASTER_CLEARANCE_PX + stroke_padding + marker_padding
        self.assertGreaterEqual(float(px[:, 0].min()), inset_x)
        self.assertLessEqual(float(px[:, 0].max()), PIXEL_WIDTH - inset_x)
        self.assertGreaterEqual(float(px[:, 1].min()), inset_y)
        self.assertLessEqual(float(px[:, 1].max()), PIXEL_HEIGHT - inset_y)
        # The front view is tall and narrow by construction: the vertical
        # axis spans the full chart depth while the horizontal axes are
        # capped by the cubic chart map, so the envelope is dominated by
        # the vertical extent.  The fractions therefore only have to show
        # that the subject genuinely fills the frame in the direction it
        # can, and stays a substantial subject rather than a dot.
        width_fraction = np.ptp(px[:, 0]) / PIXEL_WIDTH
        self.assertGreaterEqual(width_fraction, .50)
        self.assertLessEqual(width_fraction, .95)
        # the top of the envelope is bounded by the equation card, which the
        # lengthened x_3 tip deliberately stops short of
        height_fraction = np.ptp(px[:, 1]) / PIXEL_HEIGHT
        self.assertGreaterEqual(height_fraction, .68)
        self.assertLessEqual(height_fraction, .88)

    def test_highlighted_trajectories_are_complete_and_inside_the_raster(self):
        """Every highlighted path is a full static curve, fully on screen.

        The check runs at *every* sampled chart parameter, on the geometry
        that is actually rendered (``curve.get_all_points()`` after the
        updater has run), and pads by the full stroke half-width, so a
        trajectory that leaves the raster at ``s=0`` cannot slip through.
        """
        warp = ValueTracker(1.0)
        padding = stroke_padding_px(PATH_WIDTH)
        for seed in HIGHLIGHT_SEEDS:
            curve = make_trajectory_curve(seed, warp)
            for s in (0.0, 0.5, 1.0):
                warp.set_value(s)
                curve.update(0)
                # the whole curve survives the subject clip at every s
                mapped = H_s(build_trajectory(seed)["points_arc"], s)
                self.assertTrue(np.all(inside_subject(mapped)),
                                msg="highlighted path leaves the subject box")
                # the rendered curve keeps a real margin from every edge
                px = projected_to_pixels(
                    project_to_camera(curve.get_all_points()))
                self.assertGreaterEqual(
                    float(px[:, 0].min()), RASTER_CLEARANCE_PX + padding,
                    msg=f"trajectory crosses the left edge at s={s}")
                self.assertLessEqual(
                    float(px[:, 0].max()), PIXEL_WIDTH - RASTER_CLEARANCE_PX - padding,
                    msg=f"trajectory crosses the right edge at s={s}")
                self.assertGreaterEqual(
                    float(px[:, 1].min()), RASTER_CLEARANCE_PX + padding,
                    msg=f"trajectory crosses the top edge at s={s}")
                self.assertLessEqual(
                    float(px[:, 1].max()), PIXEL_HEIGHT - RASTER_CLEARANCE_PX - padding,
                    msg=f"trajectory crosses the bottom edge at s={s}")

    def test_axes_arrowheads_and_labels_keep_a_raster_margin(self):
        """Shaft, arrowhead and every label stay inside the raster."""
        warp = ValueTracker(1.0)
        frame = make_frame(warp)
        design_frame = make_design_frame()
        labels = make_axis_labels(warp)
        design_labels = make_design_axis_labels()
        shaft_pad = stroke_padding_px(AXIS_WIDTH)
        for s in (0.0, 0.5, 1.0):
            warp.set_value(s)
            frame.update(0.)
            design_frame.update(0.)
            labels.update(0.)
            for group, name in ((frame, "physical"), (design_frame, "design")):
                for line in group.axis_lines:
                    if not len(line.get_all_points()):
                        continue
                    px = projected_to_pixels(
                        project_to_camera(line.get_all_points()))
                    self.assertGreaterEqual(
                        float(px[:, 0].min()), RASTER_CLEARANCE_PX + shaft_pad,
                        msg=f"{name} axis crosses the left edge at s={s}")
                    self.assertLessEqual(
                        float(px[:, 0].max()),
                        PIXEL_WIDTH - RASTER_CLEARANCE_PX - shaft_pad,
                        msg=f"{name} axis crosses the right edge at s={s}")
                    self.assertGreaterEqual(
                        float(px[:, 1].min()), RASTER_CLEARANCE_PX + shaft_pad,
                        msg=f"{name} axis crosses the top edge at s={s}")
                    self.assertLessEqual(
                        float(px[:, 1].max()),
                        PIXEL_HEIGHT - RASTER_CLEARANCE_PX - shaft_pad,
                        msg=f"{name} axis crosses the bottom edge at s={s}")
                for head in group.arrowheads:
                    if not len(head.get_all_points()):
                        continue
                    px = projected_to_pixels(
                        project_to_camera(head.get_all_points()))
                    self.assertGreaterEqual(
                        float(px[:, 0].min()), RASTER_CLEARANCE_PX,
                        msg=f"{name} arrowhead crosses the left edge at s={s}")
                    self.assertLessEqual(
                        float(px[:, 0].max()), PIXEL_WIDTH - RASTER_CLEARANCE_PX,
                        msg=f"{name} arrowhead crosses the right edge at s={s}")
            # every label must exist and be inside the raster at every s
            for group, name in ((labels, "x"), (design_labels, "z")):
                self.assertEqual(len(group), 3,
                                 msg=f"missing {name} label at s={s}")
                for index, label in enumerate(group):
                    self.assertTrue(len(label.get_all_points()),
                                    msg=f"{name} label {index} has no geometry at s={s}")
                    px = projected_to_pixels(
                        project_to_camera(label.get_all_points()))
                    self.assertGreaterEqual(
                        float(px[:, 0].min()), RASTER_CLEARANCE_PX,
                        msg=f"{name} label {index} crosses the left edge at s={s}")
                    self.assertLessEqual(
                        float(px[:, 0].max()), PIXEL_WIDTH - RASTER_CLEARANCE_PX,
                        msg=f"{name} label {index} crosses the right edge at s={s}")
                    self.assertGreaterEqual(
                        float(px[:, 1].min()), RASTER_CLEARANCE_PX,
                        msg=f"{name} label {index} crosses the top edge at s={s}")
                    self.assertLessEqual(
                        float(px[:, 1].max()), PIXEL_HEIGHT - RASTER_CLEARANCE_PX,
                        msg=f"{name} label {index} crosses the bottom edge at s={s}")

    def test_state_markers_keep_a_raster_margin(self):
        """The solid state dots never touch the raster border."""
        warp = ValueTracker(1.0)
        clock = ValueTracker(T_MODEL_START)
        padding = radius_padding_px(DOT_RADIUS)
        for seed in HIGHLIGHT_SEEDS:
            dot = make_state_dot(seed, clock, warp)
            for s in (0.0, 0.5, 1.0):
                warp.set_value(s)
                for t in (T_MODEL_START, T_MODEL_END / 2, T_MODEL_END):
                    clock.set_value(t)
                    dot.update(0)
                    px = projected_to_pixels(
                        project_to_camera(dot.get_all_points()))
                    self.assertGreaterEqual(
                        float(px[:, 0].min()), RASTER_CLEARANCE_PX + padding,
                        msg=f"state dot crosses the left edge at s={s}, t={t}")
                    self.assertLessEqual(
                        float(px[:, 0].max()),
                        PIXEL_WIDTH - RASTER_CLEARANCE_PX - padding,
                        msg=f"state dot crosses the right edge at s={s}, t={t}")
                    self.assertGreaterEqual(
                        float(px[:, 1].min()), RASTER_CLEARANCE_PX + padding,
                        msg=f"state dot crosses the top edge at s={s}, t={t}")
                    self.assertLessEqual(
                        float(px[:, 1].max()),
                        PIXEL_HEIGHT - RASTER_CLEARANCE_PX - padding,
                        msg=f"state dot crosses the bottom edge at s={s}, t={t}")

    def test_coincident_axis_labels_do_not_overprint(self):
        """The x and z labels of a coincident axis stay clearly apart."""
        warp = ValueTracker(1.0)
        x_labels = make_axis_labels(warp)
        z_labels = make_design_axis_labels()
        for s in (0.0, 0.5, 1.0):
            warp.set_value(s)
            x_labels.update(0.)
            for index in range(3):
                x_px = projected_to_pixels(
                    project_to_camera(x_labels[index].get_all_points()))
                z_px = projected_to_pixels(
                    project_to_camera(z_labels[index].get_all_points()))
                x_box = (x_px[:, 0].min(), x_px[:, 0].max(),
                         x_px[:, 1].min(), x_px[:, 1].max())
                z_box = (z_px[:, 0].min(), z_px[:, 0].max(),
                         z_px[:, 1].min(), z_px[:, 1].max())
                # the two label boxes must not overlap
                overlap_x = min(x_box[1], z_box[1]) - max(x_box[0], z_box[0])
                overlap_y = min(x_box[3], z_box[3]) - max(x_box[2], z_box[2])
                self.assertFalse(overlap_x > 0 and overlap_y > 0,
                                 msg=(f"x{index + 1} and z{index + 1} labels "
                                      f"overprint at s={s}: {x_box} {z_box}"))
                # and they are unambiguously apart
                distance = float(np.hypot(
                    (x_box[0] + x_box[1]) / 2 - (z_box[0] + z_box[1]) / 2,
                    (x_box[2] + x_box[3]) / 2 - (z_box[2] + z_box[3]) / 2))
                self.assertGreater(distance, 40.0,
                                   msg=(f"x{index + 1} and z{index + 1} labels "
                                        f"are too close at s={s}: {distance:.1f}"))

    def test_axis_labels_never_rotate_and_stay_upright(self):
        """Every x/z label keeps one fixed, screen-upright orientation.

        A label is drawn by adding its own points to its projected centre as
        *screen* offsets, so its screen shape must be a pure translation of
        the pristine glyph at every chart parameter -- no rotation, no
        shear, no accumulated transform.
        """
        warp = ValueTracker(0.0)
        x_labels = make_axis_labels(warp)
        z_labels = make_design_axis_labels()

        def local_offsets(label):
            # pristine leaf points, relative to their common centroid
            pts = np.concatenate([leaf.points
                                  for leaf in label.family_members_with_points()])
            return pts - pts.mean(axis=0)

        reference = {}
        for index in range(3):
            reference[("x", index)] = local_offsets(x_labels[index])
            reference[("z", index)] = local_offsets(z_labels[index])
        for s in np.linspace(0.0, 1.0, 9):
            warp.set_value(s)
            x_labels.update(0.)
            for tag, group in (("x", x_labels), ("z", z_labels)):
                for index in range(3):
                    label = group[index]
                    pts = np.concatenate([leaf.points for leaf in
                                          label.family_members_with_points()])
                    offsets = pts - pts.mean(axis=0)
                    # identical local geometry: only the position changed
                    assert_allclose(offsets, reference[(tag, index)], atol=1e-12)
                    # and the *drawn* glyph is upright on screen.  The
                    # camera draws a fixed-orientation mobject by adding its
                    # own points to the projected centre as screen offsets,
                    # so the rendered shape is the raw local glyph mapped by
                    # the raster transform: no rotation and no shear.
                    centre = scene_module.reference_camera().project_point(
                        pts.mean(axis=0))
                    drawn = projected_to_pixels(centre[None, :] + offsets)
                    design = np.column_stack([offsets[:, 0], offsets[:, 1],
                                              np.ones(len(offsets))])
                    coef, *_ = np.linalg.lstsq(design, drawn, rcond=None)
                    ex, ey = coef[0], coef[1]
                    self.assertLess(abs(ex[1]), 1e-9,
                                    msg=f"{tag}{index + 1} tilted at s={s}")
                    self.assertLess(abs(ey[0]), 1e-9,
                                    msg=f"{tag}{index + 1} sheared at s={s}")
                    self.assertGreater(ex[0], 0.)
                    self.assertLess(ey[1], 0.)  # raster y points down

    def test_axis_labels_avoid_the_equation_card_at_every_chart_parameter(self):
        """No x or z label is ever drawn on the opaque equation paper."""
        warp = ValueTracker(0.0)
        x_labels = make_axis_labels(warp)
        z_labels = make_design_axis_labels()
        left, top, right, bottom = scene_module.PANEL_RESERVED_PX
        for s in np.linspace(0.0, 1.0, 21):
            warp.set_value(s)
            x_labels.update(0.)
            for tag, group in (("x", x_labels), ("z", z_labels)):
                for index, label in enumerate(group):
                    px = projected_to_pixels(
                        project_to_camera(label.get_all_points()))
                    overlaps = ((px[:, 0].max() > left) & (px[:, 0].min() < right)
                                & (px[:, 1].max() > top) & (px[:, 1].min() < bottom))
                    self.assertFalse(bool(overlaps),
                                     msg=f"{tag}{index + 1} label on the card at s={s}")

    def test_axis_labels_clear_their_own_arrowhead(self):
        """No x or z label is overprinted by the arrowhead it belongs to."""
        warp = ValueTracker(0.0)
        x_labels = make_axis_labels(warp)
        z_labels = make_design_axis_labels()

        def head_box(index, s):
            mapped = H_s(physical_axis_source(index), s)
            clipped = clip_to_subject(mapped)
            scene = chart_to_scene(clipped)
            tip = scene[-1]
            direction = scene[-1] - scene[-2]
            direction = direction / np.linalg.norm(direction)
            helper = np.array([0., 0., 1.])
            if abs(float(np.dot(helper, direction))) > 0.9:
                helper = np.array([0., 1., 0.])
            side = np.cross(direction, helper)
            side = side / np.linalg.norm(side)
            normal = np.cross(direction, side)
            base = tip - scene_module.AXIS_TIP_LENGTH * direction
            ring = [base + scene_module.AXIS_TIP_BASE
                    * (np.cos(a) * side + np.sin(a) * normal)
                    for a in (0., 2. * np.pi / 3, 4. * np.pi / 3)]
            px = projected_to_pixels(
                project_to_camera(np.array([tip] + ring)))
            return (px[:, 0].min(), px[:, 0].max(),
                    px[:, 1].min(), px[:, 1].max())

        for s in np.linspace(0.0, 1.0, 21):
            warp.set_value(s)
            x_labels.update(0.)
            for index in range(3):
                head = head_box(index, s)
                for tag, group in (("x", x_labels), ("z", z_labels)):
                    px = projected_to_pixels(
                        project_to_camera(group[index].get_all_points()))
                    box = (px[:, 0].min(), px[:, 0].max(),
                           px[:, 1].min(), px[:, 1].max())
                    overlap_x = min(head[1], box[1]) - max(head[0], box[0])
                    overlap_y = min(head[3], box[3]) - max(head[2], box[2])
                    self.assertFalse(overlap_x > 0 and overlap_y > 0,
                                     msg=(f"{tag}{index + 1} label overlaps its "
                                          f"arrowhead at s={s}"))

    def test_label_screen_rect_matches_the_real_camera_transform(self):
        """The rect helper agrees with what ``ThreeDCamera`` really draws.

        This drives the *actual* camera method rather than re-deriving its
        formula, so a helper that used the point centroid instead of
        ``get_center()`` fails here.  The probe glyph is deliberately
        asymmetric (``x_1`` plus a trailing ``i``), so its bounding-box
        centre and its point centroid genuinely differ; with a symmetric
        glyph the two would coincide and the test could not tell them apart.
        """
        from manim import ThreeDCamera
        probe = MathTex(r"x_{1\,i}", font_size=AXIS_LABEL_FONT_SIZE)
        try:
            probe = MathTex(r"x_{1}\,^{i}", font_size=AXIS_LABEL_FONT_SIZE)
        except Exception:
            pass
        camera = ThreeDCamera()
        camera.frame_center = np.array(scene_module.CAMERA_FRAME_CENTER, dtype=float)
        camera.set_phi(scene_module.CAMERA_PHI)
        camera.set_theta(scene_module.CAMERA_THETA)
        camera.set_zoom(scene_module.CAMERA_ZOOM)
        camera.set_focal_distance(scene_module.CAMERA_FOCAL_DISTANCE)
        camera.reset_rotation_matrix()
        camera.add_fixed_orientation_mobjects(probe)

        points = np.concatenate([leaf.points
                                 for leaf in probe.family_members_with_points()])
        bbox_center = np.asarray(probe.get_center(), dtype=float)
        centroid = points.mean(axis=0)
        # the probe must actually be asymmetric for this test to mean anything
        self.assertGreater(float(np.linalg.norm(bbox_center - centroid)), 1e-3,
                           msg="probe glyph is symmetric; it cannot "
                               "distinguish get_center from the centroid")

        # what the camera really produces, through its own method
        drawn = camera.transform_points_pre_display(probe, points.copy())
        expected = projected_to_pixels(drawn[:, :2])
        expected_rect = (float(expected[:, 0].min()), float(expected[:, 0].max()),
                         float(expected[:, 1].min()), float(expected[:, 1].max()))

        helper = label_screen_rect(probe)
        for got, want in zip(helper, expected_rect):
            self.assertAlmostEqual(got, want, delta=1e-6)

        # and the centroid-based variant is measurably wrong, which is what
        # this regression exists to prevent
        screen = (camera.project_point(bbox_center)[None, :2]
                  + (points - centroid)[:, :2])
        wrong = projected_to_pixels(screen)
        wrong_rect = (float(wrong[:, 0].min()), float(wrong[:, 0].max()),
                      float(wrong[:, 1].min()), float(wrong[:, 1].max()))
        self.assertGreater(
            max(abs(a - b) for a, b in zip(wrong_rect, expected_rect)), 0.5,
            msg="the centroid-based shortcut was indistinguishable from the "
                "camera transform; the probe is not asymmetric enough")

    def test_physical_labels_never_overprint_each_other_during_the_morph(self):
        """The three x labels keep clear of each other at every chart parameter.

        This measures the *rectangles the labels actually occupy on the
        raster*, not just their centres: a label is drawn as a
        fixed-orientation glyph whose local points become screen offsets,
        so a centre-only check happily passes while the glyphs collide.
        The morph is where they converge, so the sampled parameters are the
        ones inside the transition.
        """
        warp = ValueTracker(0.25)
        labels = make_axis_labels(warp)
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp.set_value(s)
            labels.update(0.)
            rects = [label_screen_rect(label) for label in labels]
            for i in range(3):
                for j in range(i + 1, 3):
                    self.assertFalse(
                        rects_overlap(rects[i], rects[j], margin=2.0),
                        msg=(f"x{i + 1} and x{j + 1} labels overprint at s={s}: "
                             f"{np.round(rects[i], 1)} vs {np.round(rects[j], 1)}"))

    def test_physical_labels_clear_the_axes_and_arrowheads_during_the_morph(self):
        """No x label is overprinted by a shaft or an arrowhead.

        The check uses the drawn label rectangle, so a label whose centre is
        clear but whose glyph runs into a shaft is still caught.  The labels
        sit inside their own tips, so the nearest geometry is the shaft of
        their own axis and the head that caps it.
        """
        warp = ValueTracker(0.25)
        labels = make_axis_labels(warp)
        frame = make_frame(warp)
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp.set_value(s)
            labels.update(0.)
            frame.update(0.)
            for index, label in enumerate(labels):
                box = label_screen_rect(label)
                # the tip geometry -- arrowhead plus the shaft stub behind
                # it -- is what the label rides inside; the rest of a long
                # shaft necessarily passes the label area
                geom = scene_module._label_obstacles(index, s)
                if geom is None:
                    continue
                self.assertFalse(
                    rects_overlap(box, geom, margin=0.0),
                    msg=(f"x{index + 1} label sits on its own tip geometry at "
                         f"s={s}: label {np.round(box, 1)} "
                         f"tip {np.round(geom, 1)}"))

    def test_physical_labels_clear_design_labels_and_design_arrowheads(self):
        """The x labels also keep off the coloured z annotation.

        The z labels and the hollow z arrowheads stay on screen during the
        opening and are fixed screen geometry, so an x label that drifts
        onto one is an overprint even though both are "just" labels.  Near
        the crowded tips this is the last thing to go wrong, so it is
        checked with the same drawn-rectangle comparison.
        """
        warp = ValueTracker(0.25)
        x_labels = make_axis_labels(warp)
        z_labels = make_design_axis_labels()
        design = make_design_frame()
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp.set_value(s)
            x_labels.update(0.)
            design.update(0.)
            x_rects = [label_screen_rect(label) for label in x_labels]
            for i, box in enumerate(x_rects):
                for j, z_label in enumerate(z_labels):
                    self.assertFalse(
                        rects_overlap(box, label_screen_rect(z_label), 2.0),
                        msg=f"x{i + 1} label overprints z{j + 1} at s={s}")
                for j, head in enumerate(design.arrowheads):
                    if not len(head.get_all_points()):
                        continue
                    px = projected_to_pixels(
                        project_to_camera(head.get_all_points()))
                    geom = (float(px[:, 0].min()), float(px[:, 0].max()),
                            float(px[:, 1].min()), float(px[:, 1].max()))
                    self.assertFalse(
                        rects_overlap(box, geom, 2.0),
                        msg=(f"x{i + 1} label overprints the z{j + 1} "
                             f"arrowhead at s={s}"))

    def test_storyboard_exposes_axes_equations_and_grid_at_each_phase(self):
        rendered = _construct_dry_scene()
        self.assertEqual([stage[0] for stage in rendered.stage_history],
                         ["design", "morph", "physical"])
        design, morph, physical = rendered.stage_history
        self.assertEqual(design[1], "design")
        self.assertEqual(physical[1], "physical")
        self.assertIn(r"\dot z_1", rendered.equations.design_tex)
        self.assertIn(r"z=\Phi(x)", rendered.equations.conversion_tex)
        self.assertIn(r"\dot x_1", rendered.equations.physical_tex)
        self.assertEqual(len(rendered.design_axes.axis_lines), 3)
        self.assertAlmostEqual(float(rendered.design_axes[0].get_stroke_opacity()), 0.)
        # the net keeps its style token where it is drawn; individual lines
        # may be masked out of the raster at a given chart parameter
        visible_net = [line for line in rendered.net
                       if float(line.get_stroke_opacity()) > 1e-9]
        self.assertTrue(visible_net)
        for line in visible_net:
            self.assertAlmostEqual(float(line.get_stroke_opacity()), NET_OPACITY)
            self.assertEqual(line.get_stroke_color(), ManimColor(NET_COLOR))
        self.assertEqual(rendered.equations.phase, "physical")
        self.assertNotIn("flow", rendered.layer_history)

class FieldRemovalTests(unittest.TestCase):
    def test_no_vector_field_builders_tokens_or_streamline_documentation_remain(self):
        for name in ("make_flow_layer", "FIELD_COLOR", "FIELD_BASE_WIDTH",
                     "FIELD_BASE_OPACITY", "FIELD_SEEDS", "FIELD_SEED_Z",
                     "FIELD_SAMPLES"):
            self.assertFalse(hasattr(scene_module, name), msg=name)


class GridMappingTests(unittest.TestCase):
    def test_net_uses_h_s_throughout_chart_morph(self):
        warp = ValueTracker(.5)
        net = make_net(warp)
        net.update(0)
        for line, source in zip(net, net.source_lines):
            mapped = chart_to_scene(H_s(source, .5))
            for anchor in line.get_anchors():
                # boundary points are interpolated in screen space
                self.assertTrue(_on_polyline(anchor, mapped, tol=1e-6))

class ReplayHandoffTests(unittest.TestCase):
    """The replay reuses the same static paths and hands over cleanly."""

    def test_replay_handoff_rewinds_the_clock_without_duplicating_paths(self):
        scene = _construct_dry_scene()
        design, morph, handoff, fade_in, replay = scene.records
        fade_out = handoff
        self.assertIs(fade_out[0][0].mobject, scene.dots)
        self.assertIs(fade_in[0][0].mobject, scene.dots)
        self.assertAlmostEqual(fade_out[1]["run_time"], T_REPLAY_HANDOFF / 2)
        self.assertAlmostEqual(fade_in[1]["run_time"], T_REPLAY_HANDOFF / 2)
        out_opacity = [mob.get_fill_opacity()
                       for mob in _leaves(fade_out[0][0].target_mobject)]
        in_opacity = [mob.get_fill_opacity()
                      for mob in _leaves(fade_in[0][0].target_mobject)]
        self.assertTrue(out_opacity)
        self.assertTrue(in_opacity)
        for value in out_opacity:
            self.assertAlmostEqual(float(value), 0.)
        for value in in_opacity:
            self.assertAlmostEqual(float(value), 1.)
        # the same static paths are on screen before and after the handoff
        for path in scene.paths:
            self.assertEqual(path.get_stroke_color(), ManimColor(PATH_COLOR))
            self.assertAlmostEqual(path.get_stroke_opacity(), PATH_OPACITY)
        for dot in scene.dots:
            self.assertAlmostEqual(float(dot.get_fill_opacity()), 1.)


if __name__ == '__main__':
    unittest.main()
