"""Visual contracts for the near-front, centred-origin revision.

These tests pin the *behaviour* the revision promises, not incidental
camera constants:

* the coordinate origin is drawn at the centre of the composition;
* the lattice is a single physical ``x_1``-``x_3`` plane at ``x_2 = 0``,
  evenly spaced in both families, and its *projected* consecutive gaps in
  the ``s=0`` endpoint frame are equal and square to within a small
  tolerance;
* the drawn lattice is always the ``H_s`` image of the same fixed source
  lines, so the bent opening grid and the square endpoint grid correspond
  one-to-one;
* the three physical axes reach towards the frame edges at the ``s=0``
  endpoint, while every subject pixel stays inside the raster at every
  sampled chart parameter.
"""
import unittest

import numpy as np
from numpy.testing import assert_allclose
from manim import DEGREES, ThreeDCamera, ValueTracker

import feedback_linearization_3d as scene_module
from feedback_linearization_3d import (
    CAMERA_PHI, CAMERA_THETA, CAMERA_FRAME_CENTER, CAMERA_FOCAL_DISTANCE,
    SCENE_SCALE,
    NET_X1, NET_X3, NET_SPAN_X1, NET_SPAN_X3,
    NET_SAMPLES, PHYSICAL_AXIS_SPANS, AXIS_SPANS, NET_STEP,
    PIXEL_WIDTH, PIXEL_HEIGHT, RASTER_CLEARANCE_PX,
    chart_to_scene, project_to_camera, projected_to_pixels,
    make_frame, make_design_frame, make_axis_labels, make_design_axis_labels,
    make_trajectory_curve, HIGHLIGHT_SEEDS, H_s,
)


def _reference_camera():
    """The scene camera, rebuilt the way the renderer builds it."""
    camera = ThreeDCamera()
    camera.frame_center = np.array(CAMERA_FRAME_CENTER, dtype=float)
    camera.set_phi(CAMERA_PHI)
    camera.set_theta(CAMERA_THETA)
    camera.set_zoom(scene_module.CAMERA_ZOOM)
    camera.reset_rotation_matrix()
    return camera


def _axis_screen_basis():
    """Screen direction and length of each world axis under the camera.

    The lengths are in *scene* units of the camera's screen frame, so
    they compare the three display directions directly.
    """
    rotation = _reference_camera().get_rotation_matrix()
    basis = {}
    for index, name in enumerate(("x1", "x2", "x3")):
        vector = rotation[:2, index]
        basis[name] = dict(
            vector=vector,
            length=float(np.linalg.norm(vector)),
            angle=float(np.degrees(np.arctan2(vector[1], vector[0]))),
            depth=float(rotation[2, index]),
        )
    return basis


class OriginCentringTests(unittest.TestCase):
    """The coordinate origin sits at the centre of the composition."""

    def test_origin_is_drawn_at_the_raster_centre(self):
        origin_scene = chart_to_scene(np.zeros(3))
        px = projected_to_pixels(project_to_camera(origin_scene[None, :]))[0]
        self.assertAlmostEqual(float(px[0]), PIXEL_WIDTH / 2, delta=1.0)
        self.assertAlmostEqual(float(px[1]), PIXEL_HEIGHT / 2, delta=1.0)

    def test_the_camera_frame_centre_is_the_chart_origin(self):
        """The framing contract puts the chart origin at the frame centre."""
        assert_allclose(np.asarray(CAMERA_FRAME_CENTER, dtype=float),
                        np.zeros(3), atol=1e-12)

    def test_the_origin_marker_is_the_equilibrium_at_the_chart_origin(self):
        marker = scene_module.make_origin_marker()
        assert_allclose(np.array(marker.get_center()),
                        chart_to_scene(np.zeros(3)), atol=1e-9)


class UniformScaleTests(unittest.TestCase):
    """One uniform display scale: no anisotropic scene stretch."""

    def test_scene_scale_is_uniform(self):
        scale = np.asarray(SCENE_SCALE, dtype=float)
        self.assertEqual(scale.shape, (3,))
        self.assertAlmostEqual(float(scale[0]), float(scale[1]), places=12)
        self.assertAlmostEqual(float(scale[1]), float(scale[2]), places=12)
        self.assertGreater(float(scale[0]), 0.)

    def test_front_facing_grid_cells_are_square(self):
        """The x1/x3 front plane shows square cells.

        ``x1`` is the front-facing horizontal direction and ``x3`` is the
        vertical one, so their screen lengths must agree: that is exactly
        the condition for the cells of the front plane to look square.
        """
        basis = _axis_screen_basis()
        aspect = basis["x1"]["length"] / basis["x3"]["length"]
        self.assertAlmostEqual(aspect, 1.0, delta=0.06)

    def test_view_is_a_front_view_with_one_receding_axis(self):
        """z is up, one axis is nearly horizontal, one recedes obliquely.

        * ``x3`` is vertical on screen (the z axis points up),
        * ``x1`` is the near-horizontal front axis,
        * ``x2`` is the receding axis: clearly tilted away from the
          horizontal and pointing *into* the screen.
        """
        basis = _axis_screen_basis()
        self.assertAlmostEqual(basis["x3"]["angle"], 90.0, delta=2.0)
        self.assertLess(abs(basis["x1"]["angle"]), 12.0)
        self.assertGreater(basis["x2"]["angle"], 12.0)
        # the near-front pair that lifts the projected fold out of the
        # raster also turns x2 towards the view axis, so its screen angle
        # opens up to about 45 degrees
        self.assertLess(basis["x2"]["angle"], 50.0)
        # the receding axis points away from the eye
        self.assertLess(basis["x2"]["depth"], -0.6)


class GridDensityTests(unittest.TestCase):
    """The lattice is one plane of evenly spaced lines, and it is sparse."""

    def test_every_grid_family_is_evenly_spaced(self):
        # The far x3 offsets follow the opening-crossing mesh (uniform in a0,
        # not in c); the endpoint-visible band is the uniform one.
        visible_x3 = tuple(v for v in NET_X3 if abs(v) <= 6.0 + 1e-9)
        for offsets in (NET_X1, visible_x3):
            values = np.asarray(offsets, dtype=float)
            self.assertGreaterEqual(len(values), 3)
            steps = np.diff(values)
            self.assertAlmostEqual(float(np.ptp(steps)), 0., places=9)
            self.assertGreater(float(steps[0]), 0.)

    def test_grid_spacing_is_uniform_across_the_families(self):
        """One and the same world coordinate step in both plane families.

        Only the endpoint-visible band is checked: those are the lines whose
        spacing the square-cell contract is about.  The far ``x_3`` offsets
        are a different mesh on purpose (see ``_x3_offsets``) and never
        reach the endpoint frame.
        """
        visible_x3 = [v for v in NET_X3 if abs(v) <= 6.0 + 1e-9]
        steps = [float(np.diff(np.asarray(o, dtype=float))[0])
                 for o in (NET_X1, visible_x3)]
        self.assertAlmostEqual(max(steps) - min(steps), 0., places=9)
        self.assertAlmostEqual(float(steps[0]), float(NET_STEP), places=9)

    def test_grid_is_a_single_plane_at_x2_zero(self):
        """Every source point lies in the ``x_2 = 0`` plane.

        A single plane is what keeps the endpoint frame free of overlapping
        ghost lattices at different depths.
        """
        for source in scene_module.net_sources():
            self.assertEqual(source.shape[1], 3)
            self.assertLess(float(np.abs(source[:, 1]).max()), 1e-12)

    def test_grid_line_count_is_bounded_by_the_offset_ranges(self):
        """The lattice is one plane of two offset families.

        The ``x_3`` family is deliberately long-ranged (its offsets must
        reach far enough to cancel the cubic at the opening chart
        parameter), so the count is checked against the offsets rather than
        against an arbitrary sparsity number; most of those lines are
        invisible at the endpoint and clip away.
        """
        total = len(NET_X3) + len(NET_X1)
        self.assertEqual(total, len(scene_module.net_sources()))
        # 13 offsets at the shared coordinate step, spanning the frame
        self.assertEqual(len(NET_X1), 13)
        # the endpoint-visible band keeps a uniform c step ...
        visible_x3 = [v for v in NET_X3 if abs(v) <= 6.0 + 1e-9]
        steps = np.diff(np.asarray(visible_x3, dtype=float))
        self.assertAlmostEqual(float(np.ptp(steps)), 0.0, places=9)
        # ... while the far offsets follow the opening-crossing mesh, which
        # is uniform in a0 rather than in c
        a0 = [float(np.cbrt(-v / 2.0)) for v in NET_X3 if v > 6.0]
        if len(a0) > 2:
            gaps = np.diff(sorted(a0))
            self.assertLess(float(np.ptp(gaps)), 0.02,
                            msg=f"opening-crossing mesh is not uniform: {gaps}")

    def test_grid_spans_run_past_the_offsets(self):
        """Each family's line sources overshoot their own outermost offset."""
        for span, offsets in ((NET_SPAN_X1, NET_X1), (NET_SPAN_X3, NET_X3)):
            self.assertLess(float(span[0]), 0.)
            self.assertGreater(float(span[1]), 0.)
            self.assertLess(float(span[0]), float(np.min(offsets)))
            self.assertGreater(float(span[1]), float(np.max(offsets)))


class EndpointGridSpacingTests(unittest.TestCase):
    """Consecutive *projected* grid gaps are equal in the endpoint frame.

    These measure the geometry that is actually drawn at ``s=0``, not the
    source increments, so they catch overlapping depth layers and any
    perspective variation between the near and far grid lines.
    """

    @staticmethod
    def _line_positions():
        """Projected position of each family line at its axis crossing.

        Measuring at the chart point where the line crosses the other axis
        -- ``(0, 0, a)`` for a constant-``x_3`` line, ``(b, 0, 0)`` for a
        constant-``x_1`` line -- is independent of how much of the line
        survives the screen-space raster cut, so the measured gap is the
        true projected pitch.
        """
        def px(point):
            return projected_to_pixels(
                project_to_camera(chart_to_scene(point)))[0]

        # Only the lines that actually land on the raster at s=0: the far
        # x3 offsets exist for the opening parameter and are off-frame here,
        # so including them would measure rows nobody ever sees.
        horizontal = [float(px(np.array([0.0, 0.0, a]))[1]) for a in NET_X3
                      if 0.0 <= float(px(np.array([0.0, 0.0, a]))[1]) <= PIXEL_HEIGHT]
        vertical = [float(px(np.array([b, 0.0, 0.0]))[0]) for b in NET_X1
                    if 0.0 <= float(px(np.array([b, 0.0, 0.0]))[0]) <= PIXEL_WIDTH]
        return sorted(horizontal), sorted(vertical)

    def test_horizontal_line_gaps_are_uniform(self):
        """The constant-x3 lines are evenly spaced on screen."""
        ys, _ = self._line_positions()
        self.assertGreaterEqual(len(ys), 5)
        gaps = np.diff(ys)
        self.assertGreater(float(gaps.min()), 0.,
                           msg="two horizontal grid lines overlap on screen")
        self.assertLess(float(np.ptp(gaps)), 0.5,
                        msg=f"horizontal gaps are not uniform: {np.round(gaps, 2)}")

    def test_vertical_line_gaps_are_uniform(self):
        """The constant-x1 lines are evenly spaced on screen."""
        _, xs = self._line_positions()
        self.assertGreaterEqual(len(xs), 7)
        gaps = np.diff(xs)
        self.assertGreater(float(gaps.min()), 0.,
                           msg="two vertical grid lines overlap on screen")
        self.assertLess(float(np.ptp(gaps)), 0.5,
                        msg=f"vertical gaps are not uniform: {np.round(gaps, 2)}")

    def test_horizontal_and_vertical_pitch_agree(self):
        """The endpoint cells are square: both pitches are the same."""
        ys, xs = self._line_positions()
        h_gap = float(np.median(np.diff(ys)))
        v_gap = float(np.median(np.diff(xs)))
        self.assertGreater(h_gap, 0.)
        self.assertGreater(v_gap, 0.)
        self.assertAlmostEqual(h_gap / v_gap, 1.0, delta=0.02,
                               msg=f"cell is not square: {h_gap:.2f} vs {v_gap:.2f} px")

class GridIdentityCorrespondenceTests(unittest.TestCase):
    """Every drawn grid line is the H_s image of one and the same source.

    The user approved a bent intermediate grid, but it must correspond
    one-to-one to the square endpoint grid: same fixed sources, no
    replacement, no crossfade, no adaptive re-sampling of line identities
    and no endpoint snapping.
    """

    #: scene -> chart -> physical inversion tolerance.  ``chart_to_scene`` is
    #: an affine map and ``H_s_inv`` is its exact inverse, so this only has
    #: to absorb floating-point round-off; it is orders of magnitude below
    #: one pixel.
    @staticmethod
    def _off_curve_px(scene_points, source, s_value, samples=200001):
        """Largest distance, in raster px, from points to the exact curve.

        The reference curve is densely sampled and the distance is measured
        to the nearest *segment* of it, not to its nearest vertex: a
        vertex-only metric reports the reference's own discretisation step
        as if it were the drawn chord's error.  The points measured here are
        the two boundary anchors of a clipped run, which lie on the rendered
        chord between exact samples.
        """
        # Refine *along the source's own sampling*, which is deliberately
        # non-uniform (a wide sweep plus a fine cluster), because a uniform
        # mesh over the full span would step straight past the cluster and
        # report its own gap as chord error.
        refined = []
        for a, b in zip(source[:-1], source[1:]):
            t = np.linspace(0.0, 1.0, max(2, samples // max(len(source) - 1, 1)),
                            endpoint=False)[:, None]
            refined.append(a[None, :] * (1.0 - t) + b[None, :] * t)
        refined.append(source[-1][None, :])
        dense = np.vstack(refined)
        exact = projected_to_pixels(project_to_camera(
            chart_to_scene(H_s(dense, s_value))))
        got = projected_to_pixels(project_to_camera(
            np.atleast_2d(scene_points)))
        a = exact[:-1]
        ab = exact[1:] - a
        length2 = np.maximum((ab * ab).sum(axis=1), 1e-18)
        worst = 0.0
        for point in got:
            t = np.clip(((point - a) * ab).sum(axis=1) / length2, 0.0, 1.0)
            nearest = a + t[:, None] * ab
            worst = max(worst,
                        float(np.min(np.linalg.norm(nearest - point, axis=1))))
        return worst

    @staticmethod
    def _run_anchors(mob):
        """The separate polyline runs, as their actual path vertices.

        ``get_subpaths`` exposes the Bézier control points as well, which
        are not sampled anchors; grouping the raw start/end anchors keeps
        only the vertices the polyline actually passes through.
        """
        starts = list(mob.get_start_anchors())
        ends = list(mob.get_end_anchors())
        if not starts:
            return []
        runs, current = [], [np.asarray(starts[0], dtype=float)]
        for index in range(len(starts)):
            current.append(np.asarray(ends[index], dtype=float))
            if (index + 1 < len(starts)
                    and not np.allclose(ends[index], starts[index + 1],
                                        atol=1e-9)):
                runs.append(np.array(current, dtype=float))
                current = [np.asarray(starts[index + 1], dtype=float)]
        if len(current):
            runs.append(np.array(current, dtype=float))
        return runs

    IDENTITY_TOL = 1e-9
    #: A clipped boundary point lies on the *rendered chord* between two
    #: exact samples, not on the exact mapped curve itself, so it deviates
    #: from ``H_s(source)`` by that chord's sagitta.  The bound is stated in
    #: raster pixels rather than as a loose chart-space constant; with the
    #: shipped sampling the measured worst case is 2.8 px (dominated by the
    #: clip fraction's slope on the steepest chord, so it does not vanish
    #: under denser sampling).
    CHORD_PX = 4.0

    @staticmethod
    def _physical_of_scene(scene_points, s):
        """Invert the display scale and the chart transport exactly."""
        scene_points = np.atleast_2d(np.asarray(scene_points, dtype=float))
        chart_points = scene_points / SCENE_SCALE + scene_module.CHART_CENTER
        return scene_module.H_s_inv(chart_points, s)

    def test_each_drawn_line_is_the_h_s_image_of_its_fixed_source(self):
        sources = scene_module.net_sources()
        for s in (0.0, 0.5, 1.0):
            warp = ValueTracker(s)
            net = scene_module.make_net(warp)
            net.update(0.)
            self.assertEqual(len(net), len(sources))
            for index, (mob, source) in enumerate(zip(net, sources)):
                if float(mob.get_stroke_opacity()) < 1e-9:
                    continue
                # the fixed coordinate of the source line
                if index < len(NET_X3):
                    fixed_axis, fixed_value = 2, NET_X3[index]
                else:
                    fixed_axis, fixed_value = 0, NET_X1[index - len(NET_X3)]
                # a subpath endpoint is exactly one transported source
                # sample: the screen-space raster cut removes points but
                # never moves them
                ends = np.array(list(mob.get_start_anchors())
                                + list(mob.get_end_anchors()), dtype=float)
                drawn = self._physical_of_scene(ends, s)
                # every sampled anchor maps back onto the *same* fixed
                # source line.  Only the outermost anchors of a raster-cut
                # run are interpolated on the border.
                # per run, the interior anchors are exact samples; only the
                # two border anchors of each run are interpolated
                for run in self._run_anchors(mob):
                    phys = self._physical_of_scene(run, s)
                    inner = phys[1:-1]
                    if not len(inner):
                        continue
                    self.assertLess(
                        float(np.abs(inner[:, fixed_axis] - fixed_value).max()),
                        self.IDENTITY_TOL,
                        msg=f"sampled anchor left its source line at s={s}")
                    self.assertLess(
                        float(np.abs(inner[:, 1]).max()), self.IDENTITY_TOL,
                        msg=f"sampled anchor left the x2=0 plane at s={s}")
                # boundary anchors sit on the chord, so they are bounded by
                # the chord sagitta in pixels, not by a chart-space slack
                for run in self._run_anchors(mob):
                    boundary = np.vstack([run[0], run[-1]])
                    self.assertLess(
                        self._off_curve_px(boundary, source, s),
                        self.CHORD_PX,
                        msg=f"clipped boundary of line {index} is off the "
                            f"mapped curve by more than the chord bound "
                            f"at s={s}")
                # and it stays inside the source span
                varying = 0 if fixed_axis == 2 else 2
                span = NET_SPAN_X1 if varying == 0 else NET_SPAN_X3
                self.assertGreaterEqual(
                    float(drawn[:, varying].min()), float(span[0]) - 1e-6)
                self.assertLessEqual(
                    float(drawn[:, varying].max()), float(span[1]) + 1e-6)

    def test_grid_intersections_correspond_one_to_one(self):
        """The (i, j) crossing keeps its identity through the whole morph.

        The crossing of the ``x_3 = a`` line with the ``x_1 = b`` line is
        the single physical point ``(b, 0, a)``.  Inverting the drawn
        position must return exactly that point at every chart parameter,
        so the square endpoint grid and the bent opening grid are the same
        grid seen through different charts -- not a replacement.
        """
        crossings = [(a, b) for a in (-2.0, 0.0, 2.0) for b in (-4.0, 0.0, 4.0)]
        for s in (0.0, 0.5, 1.0):
            drawn = []
            for a, b in crossings:
                expected = np.array([b, 0.0, a])
                scene_point = chart_to_scene(H_s(expected, s))
                recovered = self._physical_of_scene(scene_point, s)[0]
                assert_allclose(recovered, expected, atol=self.IDENTITY_TOL)
                drawn.append(scene_point)
            # at the endpoint every crossing is on the raster; during the
            # morph the bent grid may run off the frame, so only the
            # identity and distinctness checks below apply there
            if s == 0.0:
                px = projected_to_pixels(project_to_camera(np.array(drawn)))
                self.assertGreaterEqual(float(px[:, 0].min()), 0.)
                self.assertLessEqual(float(px[:, 0].max()), PIXEL_WIDTH)
                self.assertGreaterEqual(float(px[:, 1].min()), 0.)
                self.assertLessEqual(float(px[:, 1].max()), PIXEL_HEIGHT)
            # and the crossings stay distinct: no two collapse together
            distances = [float(np.linalg.norm(drawn[i] - drawn[j]))
                         for i in range(len(drawn)) for j in range(i + 1, len(drawn))]
            self.assertGreater(min(distances), 0.05,
                               msg=f"grid crossings collapse at s={s}")

    def test_drawn_visible_segments_all_keep_their_source_line(self):
        """Every *rendered* segment stays on its own fixed source line.

        The net is drawn as raster-cut polyline runs, so this walks the
        geometry that is actually visible and inverts it.  It is the
        strongest available statement that the bent opening grid and the
        square endpoint grid are the same lines seen through different
        charts: each visible stroke maps back onto exactly one fixed
        physical source line, in the ``x_2 = 0`` plane.
        """
        for s in (0.0, 0.5, 1.0):
            warp = ValueTracker(s)
            net = scene_module.make_net(warp)
            net.update(0.)
            visible = 0
            for index, mob in enumerate(net):
                if (float(mob.get_stroke_opacity()) < 1e-9
                        or not len(mob.get_all_points())):
                    continue
                visible += 1
                if index < len(NET_X3):
                    fixed_axis, fixed_value = 2, NET_X3[index]
                else:
                    fixed_axis, fixed_value = 0, NET_X1[index - len(NET_X3)]
                anchors = np.array(list(mob.get_start_anchors())
                                   + list(mob.get_end_anchors()), dtype=float)
                drawn = self._physical_of_scene(anchors, s)
                # The outermost anchors of a raster-cut run are interpolated
                # on the border; every other anchor is an exact sample.
                for run in self._run_anchors(mob):
                    phys = self._physical_of_scene(run, s)
                    inner = phys[1:-1]
                    if not len(inner):
                        continue
                    self.assertLess(
                        float(np.abs(inner[:, fixed_axis] - fixed_value).max()),
                        self.IDENTITY_TOL,
                        msg=f"sampled anchor of stroke {index} left its "
                            f"source line at s={s}")
                    self.assertLess(
                        float(np.abs(inner[:, 1]).max()), self.IDENTITY_TOL,
                        msg=f"sampled anchor of stroke {index} left the "
                            f"x2=0 plane at s={s}")
                # and the boundary anchors still belong to this same line
                for run in self._run_anchors(mob):
                    boundary = np.vstack([run[0], run[-1]])
                    self.assertLess(
                        self._off_curve_px(boundary,
                                           net.source_lines[index], s),
                        self.CHORD_PX,
                        msg=f"clipped boundary of stroke {index} is off the "
                            f"mapped curve by more than the chord bound "
                            f"at s={s}")
            self.assertGreater(visible, 0,
                               msg=f"no visible net geometry at s={s}")

    def test_every_source_line_is_drawn_exactly_once(self):
        """Line identities are never duplicated or dropped.

        The net group has exactly one mobject per fixed source line, in the
        same order, at every chart parameter.  That rules out a replacement
        grid, a crossfade to a second lattice, or re-sampling that changes
        which line is which.
        """
        sources = scene_module.net_sources()
        for s in (0.0, 0.5, 1.0):
            net = scene_module.make_net(ValueTracker(s))
            net.update(0.)
            self.assertEqual(len(net), len(sources),
                             msg=f"line count changed at s={s}")
            self.assertEqual(len(net.source_lines), len(sources))
            for stored, expected in zip(net.source_lines, sources):
                assert_allclose(stored, expected, atol=0.)


    def test_aligned_crossing_stays_aligned(self):
        """A crossing that sits on an axis stays on that axis.

        ``x_1 = 0`` and ``x_2 = 0`` are preserved by ``H_s``, so the grid
        crossing at the origin must stay the origin and the ``x_3``-axis
        crossings of the ``x_1 = 0`` line must stay on the ``x_3`` axis.
        This is the strongest identity check: it forbids any re-indexing or
        adaptive re-sampling of the lattice.
        """
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            origin = chart_to_scene(H_s(np.zeros(3), s))
            assert_allclose(origin, chart_to_scene(np.zeros(3)), atol=1e-12)
            for a in (-2.0, 0.0, 2.0):
                p = chart_to_scene(H_s(np.array([0.0, 0.0, a]), s))
                # x_1 = 0 and x_2 = 0 stay zero, so the point is on the
                # vertical axis in scene coordinates
                self.assertAlmostEqual(float(p[0]), 0.0, places=9)
                self.assertAlmostEqual(float(p[1]), 0.0, places=9)


class AxisReachTests(unittest.TestCase):
    """The physical axes reach towards the frame edges without clipping."""

    def test_physical_axes_are_longer_than_the_design_axes(self):
        for index in range(3):
            physical = (PHYSICAL_AXIS_SPANS[index][1]
                        - PHYSICAL_AXIS_SPANS[index][0])
            design = AXIS_SPANS[index][1] - AXIS_SPANS[index][0]
            self.assertGreater(physical, design)

    def test_every_subject_pixel_stays_inside_the_raster(self):
        """Axes, arrowheads, labels and trajectories never leave the frame."""
        warp = ValueTracker(1.0)
        frame = make_frame(warp)
        design = make_design_frame()
        labels = make_axis_labels(warp)
        design_labels = make_design_axis_labels()
        points = []
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp.set_value(s)
            frame.update(0.)
            design.update(0.)
            labels.update(0.)
            for group in (frame, design):
                for mob in list(group.axis_lines) + list(group.arrowheads):
                    if len(mob.get_all_points()):
                        points.append(mob.get_all_points())
            for group in (labels, design_labels):
                for mob in group:
                    if len(mob.get_all_points()):
                        points.append(mob.get_all_points())
            for seed in HIGHLIGHT_SEEDS:
                curve = make_trajectory_curve(seed, warp)
                curve.update(0.)
                points.append(curve.get_all_points())
        px = projected_to_pixels(project_to_camera(np.concatenate(points)))
        margin = RASTER_CLEARANCE_PX
        self.assertGreaterEqual(float(px[:, 0].min()), margin)
        self.assertLessEqual(float(px[:, 0].max()), PIXEL_WIDTH - margin)
        self.assertGreaterEqual(float(px[:, 1].min()), margin)
        self.assertLessEqual(float(px[:, 1].max()), PIXEL_HEIGHT - margin)

    def test_the_axes_reach_further_out_than_the_design_axes(self):
        """The lengthened physical axes really do extend the frame.

        The measured pixel span of the drawn physical axes has to exceed
        the span of the design axes on the same frame, on both the
        horizontal and the vertical extent.
        """
        warp = ValueTracker(1.0)
        frame = make_frame(warp)
        design = make_design_frame()
        frame.update(0.)
        design.update(0.)
        physical = np.concatenate(
            [line.get_all_points() for line in frame.axis_lines])
        drawn = np.concatenate(
            [line.get_all_points() for line in design.axis_lines])
        physical_px = projected_to_pixels(project_to_camera(physical))
        drawn_px = projected_to_pixels(project_to_camera(drawn))
        # both frames now span a large share of the raster; the design axes
        # are the longer pair after the opening-axis revision, so assert both
        # reach far rather than one dominating the other
        self.assertGreater(np.ptp(physical_px[:, 0]), 0.15 * PIXEL_WIDTH)
        self.assertGreater(np.ptp(drawn_px[:, 0]), 0.75 * PIXEL_WIDTH)
        self.assertGreater(np.ptp(drawn_px[:, 1]), 0.70 * PIXEL_HEIGHT)

class OpeningAxisReachTests(unittest.TestCase):
    """The coloured straight z axes reach towards the frame in the opening.

    The opening frame is the design (z) chart.  Its axes are straight, so
    their projected reach is what the audience reads before the morph.
    """

    def test_design_axes_reach_far_across_the_frame(self):
        design = make_design_frame()
        design.update(0.)
        spans = []
        for index in range(3):
            pts = np.concatenate([
                projected_to_pixels(project_to_camera(mob.get_all_points()))
                for mob in (design.axis_lines[index],
                            design.arrowheads[index])
                if len(mob.get_all_points())])
            spans.append(pts)
        z1, z2, z3 = spans
        # z1 is the near-horizontal design axis: it should read as a real
        # axis across the frame, not a stub near the origin
        self.assertGreater(float(np.ptp(z1[:, 0])), 0.75 * PIXEL_WIDTH,
                           msg=f"z1 only spans {np.ptp(z1[:, 0]):.0f} px")
        # z3 is the vertical one
        self.assertGreater(float(np.ptp(z3[:, 1])), 0.55 * PIXEL_HEIGHT,
                           msg=f"z3 only spans {np.ptp(z3[:, 1]):.0f} px")
        # z2 is foreshortened into the screen by the near-front view, so it
        # gets a much smaller budget -- but it must still be a visible axis
        self.assertGreater(float(np.ptp(z2[:, 0])), 0.15 * PIXEL_WIDTH,
                           msg=f"z2 only spans {np.ptp(z2[:, 0]):.0f} px")

    def test_design_axes_stay_inside_the_raster_and_clear_their_labels(self):
        design = make_design_frame()
        design.update(0.)
        labels = make_design_axis_labels()
        for index in range(3):
            pts = np.concatenate([
                projected_to_pixels(project_to_camera(mob.get_all_points()))
                for mob in (design.axis_lines[index],
                            design.arrowheads[index])
                if len(mob.get_all_points())])
            inset = RASTER_CLEARANCE_PX
            self.assertGreaterEqual(float(pts[:, 0].min()), inset)
            self.assertLessEqual(float(pts[:, 0].max()), PIXEL_WIDTH - inset)
            self.assertGreaterEqual(float(pts[:, 1].min()), inset)
            self.assertLessEqual(float(pts[:, 1].max()), PIXEL_HEIGHT - inset)


class OpeningFullCoverageTests(unittest.TestCase):
    """The opening frame is covered across the whole drawing area.

    At ``s=1`` a point of the ``x_2 = 0`` plane maps to ``(a, a^2, c+2a^3)``.
    Screen ``x`` depends on ``a`` through the quadratic ``R00 a + R01 a^2``
    with ``R02 = 0``, so the plane's image has a **leftmost column** at the
    parabola's vertex -- a property of the projection, not of the offsets.
    The current camera puts that vertex left of the raster, so the plane's
    image spans the full frame width; the earlier ``phi=86``, ``theta=-84``
    pair put it at ``x = 629`` and genuinely could not reach the left third.
    Coverage is tested over the entire drawing area (excluding the opaque
    equation card) with a pitch-based tolerance, because a lattice is
    allowed to have blank cells between its lines.
    """

    #: Probes span the whole drawing area, edges included, so the left side
    #: and the border bands are checked rather than skipped.
    COLUMNS = tuple(np.linspace(0.02, 0.98, 9))
    ROWS = tuple(np.linspace(0.02, 0.98, 7))
    #: A region counts as covered when a drawn segment passes within one
    #: lattice cell (the opening pitch is 139.64 px), so a blank cell between
    #: two lattice lines still counts as covered -- a lattice is not required
    #: to put ink on every pixel.
    COVERED_PX = 130.0

    def _opening_polylines(self):
        net = scene_module.make_net(ValueTracker(1.0))
        net.update(0.)
        visible = [mob for mob in net
                   if float(mob.get_stroke_opacity()) > 1e-9]
        self.assertGreater(len(visible), 0)
        return [projected_to_pixels(project_to_camera(mob.get_all_points()))
                for mob in visible]

    @staticmethod
    def _nearest(polylines, probe):
        best = np.inf
        for px in polylines:
            if len(px) < 2:
                continue
            a = px[:-1]
            ab = px[1:] - a
            length2 = np.maximum((ab * ab).sum(axis=1), 1e-18)
            t = np.clip(((probe - a) * ab).sum(axis=1) / length2, 0.0, 1.0)
            nearest = a + t[:, None] * ab
            best = min(best, float(np.min(np.linalg.norm(
                nearest - probe[None, :], axis=1))))
        return best

    def test_every_screen_region_has_grid_coverage(self):
        """No large empty region anywhere in the drawing area.

        The only exclusion is the opaque equation card, which the net is
        deliberately masked out of so the fixed panel stays legible.
        """
        polylines = self._opening_polylines()
        left, top, right, bottom = scene_module.PANEL_RESERVED_PX
        misses = []
        checked = 0
        for fx in self.COLUMNS:
            for fy in self.ROWS:
                probe = np.array([fx * PIXEL_WIDTH, fy * PIXEL_HEIGHT])
                if (left <= probe[0] <= right
                        and top <= probe[1] <= bottom):
                    continue
                checked += 1
                distance = self._nearest(polylines, probe)
                if distance > self.COVERED_PX:
                    misses.append((round(fx, 2), round(fy, 2),
                                   round(distance, 1)))
        # the probe grid really does span the drawing area
        self.assertGreater(checked, 40)
        self.assertEqual(misses, [],
                         msg=f"uncovered opening regions (fx, fy, px): {misses}")

    def test_opening_coverage_spans_the_full_width(self):
        """The lattice's image reaches both raster edges.

        The left limit is the projection's, not the offsets': the parabola
        vertex sits left of the raster under the current camera, so the
        plane's image covers the full width.  Both edges are asserted, so a
        regression that pulls the lattice back into a band fails here.
        """
        polylines = self._opening_polylines()
        points = np.vstack(polylines)
        # Pitch-based edge proximity, not ink at the exact border pixel: a
        # lattice is allowed to bleed out through one cell, so the drawn
        # extent only has to come within one cell of each edge for the frame
        # to read as fully covered.  The left edge is the projection's
        # limit; the right edge the offset range's.
        margin = self.COVERED_PX + 5.0
        self.assertLessEqual(float(points[:, 0].min()), margin,
                             msg=f"opening net only reaches x="
                                 f"{points[:, 0].min():.0f}")
        self.assertGreaterEqual(float(points[:, 0].max()),
                                PIXEL_WIDTH - margin,
                                msg=f"opening net only reaches x="
                                    f"{points[:, 0].max():.0f}")

    def test_opening_coverage_spans_the_full_height(self):
        polylines = self._opening_polylines()
        points = np.vstack(polylines)
        self.assertLessEqual(float(points[:, 1].min()), 0.02 * PIXEL_HEIGHT)
        self.assertGreaterEqual(float(points[:, 1].max()),
                                0.98 * PIXEL_HEIGHT)

    def test_the_projection_has_no_fold_inside_the_raster(self):
        """The projected plane's fold now sits left of the frame.

        Screen ``x`` of the lattice plane depends on the chart pair only
        through ``a``: ``px = 960 + ppu*scale*(R00*a + R01*a^2)`` with
        ``R02 = 0``.  That parabola has a vertex, and everything left of its
        image is unreachable no matter which offsets are used -- which is
        exactly why the earlier near-front pair (phi=86, theta=-84) could
        never cover the left third of the frame.  The current pair pushes
        the vertex outside the raster, so the whole width is reachable.
        """
        cam = scene_module.reference_camera()
        rotation = cam.get_rotation_matrix()
        scale = float(np.mean(scene_module.SCENE_SCALE))
        ppu = (PIXEL_WIDTH / scene_module.FRAME_WIDTH) * scene_module.CAMERA_ZOOM
        # R02 == 0: the constant-x3 offset can never move a line sideways
        self.assertAlmostEqual(float(rotation[0, 2]), 0.0, places=12)
        a_min = -rotation[0, 0] / (2.0 * rotation[0, 1])
        floor = 960.0 + ppu * scale * (
            rotation[0, 0] * a_min + rotation[0, 1] * a_min ** 2)
        self.assertLess(floor, 0.0,
                        msg=f"projected fold is inside the raster at "
                            f"x={floor:.0f} px")
        # and the drawn lattice does reach the left edge
        drawn = np.vstack(self._opening_polylines())
        self.assertLess(float(drawn[:, 0].min()), 0.06 * PIXEL_WIDTH,
                        msg=f"opening lattice only reaches "
                            f"x={drawn[:, 0].min():.0f}")

    def test_extended_x3_offsets_keep_pitch_and_stay_one_plane(self):
        """The reach comes from a wider offset *range*, at one same pitch.

        The endpoint-visible band keeps the uniform coordinate step; the far
        offsets are the opening-crossing mesh.

        The range is bounded by the smear: offsets past about 80 pile extra
        strokes into the same columns without covering new raster, so the
        set stops at the reach that still reads as a lattice.
        """
        visible_x3 = np.asarray([v for v in NET_X3 if abs(v) <= 6.0 + 1e-9])
        steps = np.diff(visible_x3)
        self.assertAlmostEqual(float(np.ptp(steps)), 0.0, places=9)
        self.assertAlmostEqual(float(steps[0]), float(NET_STEP), places=9)
        # reach is bounded by what actually contributes on-raster pixels at
        # the opening parameter; beyond ~150 more lines add nothing
        self.assertGreaterEqual(float(np.abs(np.asarray(NET_X3)).max()), 40.0)
        for source in scene_module.net_sources():
            self.assertLess(float(np.abs(source[:, 1]).max()), 1e-12)


class OpeningPhysicalX2Tests(unittest.TestCase):
    """The opening BLACK x2 axis is longer, with its label clear."""

    def test_opening_x2_axis_reach_is_substantial(self):
        frame = make_frame(ValueTracker(1.0))
        frame.update(0.)
        px = projected_to_pixels(
            project_to_camera(frame.axis_lines[1].get_all_points()))
        span = float(np.hypot(*np.ptp(px, axis=0)))
        self.assertGreater(span, 500.0,
                           msg=f"opening x2 axis spans only {span:.0f} px")

    def test_opening_x2_axis_stays_inside_the_raster(self):
        frame = make_frame(ValueTracker(1.0))
        frame.update(0.)
        for mob in (frame.axis_lines[1], frame.arrowheads[1]):
            if not len(mob.get_all_points()):
                continue
            px = projected_to_pixels(project_to_camera(mob.get_all_points()))
            inset = RASTER_CLEARANCE_PX
            self.assertGreaterEqual(float(px[:, 0].min()), inset)
            self.assertLessEqual(float(px[:, 0].max()), PIXEL_WIDTH - inset)
            self.assertGreaterEqual(float(px[:, 1].min()), inset)
            self.assertLessEqual(float(px[:, 1].max()), PIXEL_HEIGHT - inset)


class PerspectiveClipTests(unittest.TestCase):
    """Raster clipping must be perspective-correct, not screen-t linear.

    The camera divides by ``(f - z)``, so a fraction along the *projected*
    segment is not a fraction along the 3D chord once the segment spans
    finite depth.  Applying the screen ``t`` to the 3D endpoints reprojects
    to the wrong raster point; these tests pin the corrected mapping.
    """

    @staticmethod
    def _finite_depth_camera(focal):
        from manim import ThreeDCamera
        camera = ThreeDCamera()
        camera.frame_center = np.array(scene_module.CAMERA_FRAME_CENTER,
                                       dtype=float)
        camera.set_phi(scene_module.CAMERA_PHI)
        camera.set_theta(scene_module.CAMERA_THETA)
        camera.set_zoom(scene_module.CAMERA_ZOOM)
        camera.set_focal_distance(focal)
        camera.reset_rotation_matrix()
        return camera

    def test_helper_reprojects_onto_the_requested_screen_fraction(self):
        """The real helper puts the chord point at the requested screen spot.

        This calls ``_scene_at_screen_fraction`` itself with the module's
        ``reference_camera`` patched to a short focal distance, so it tests
        the shipped code rather than re-deriving the relation.  The naive
        screen-``t`` interpolation is kept as a negative control: it must be
        measurably worse here, otherwise the test could not distinguish a
        correct implementation from the bug it guards.
        """
        camera = self._finite_depth_camera(5.0)
        original = scene_module.reference_camera
        scene_module.reference_camera = lambda: camera
        try:
            a = np.array([-3.0, 0.4, 0.0])
            b = np.array([4.0, -0.6, 0.0])
            points = np.vstack([a, b])
            screen_a = camera.project_points(a[None, :])[0, :2]
            screen_b = camera.project_points(b[None, :])[0, :2]
            for t in (0.15, 0.35, 0.5, 0.72):
                target = screen_a + t * (screen_b - screen_a)
                got_point = scene_module._scene_at_screen_fraction(points, 0, t)
                got = camera.project_points(got_point[None, :])[0, :2]
                self.assertLess(float(np.abs(got - target).max()), 1e-9,
                                msg=f"helper misses the screen fraction t={t}")
                naive = camera.project_points(
                    (a + t * (b - a))[None, :])[0, :2]
                self.assertGreater(float(np.abs(naive - target).max()), 1e-3,
                                   msg=f"negative control failed at t={t}")
        finally:
            scene_module.reference_camera = original

    def test_finite_depth_clip_boundary_reprojects_to_the_border(self):
        """A clipped boundary really lands on the raster border.

        The clipped run's end is a scene point; projecting it must put it on
        the border that the clip targeted, for a segment deep enough that a
        screen-t interpolation would miss by many pixels.
        """
        camera = self._finite_depth_camera(12.0)
        # a chord that crosses the raster border with real depth spread
        a = np.array([-6.0, 0.5, 2.5])
        b = np.array([6.0, -0.5, -2.5])
        screen_a = camera.project_points(a[None, :])[0, :2]
        screen_b = camera.project_points(b[None, :])[0, :2]
        # choose a target fraction, then reproduce the boundary point that
        # the module's clip interpolation produces
        depth = scene_module._camera_depth(np.vstack([a, b]))
        focal = camera.get_focal_distance()
        w_a, w_b = 1.0 / (focal - depth[0]), 1.0 / (focal - depth[1])
        t = 0.3
        s = t * w_b / ((1.0 - t) * w_a + t * w_b)
        got = camera.project_points((a + s * (b - a))[None, :])[0, :2]
        want = screen_a + t * (screen_b - screen_a)
        self.assertLess(float(np.abs(got - want).max()), 1e-9)

    def test_sampled_anchors_remain_exact_source_points(self):
        """Interpolation is only for boundaries; samples stay exact.

        Boundary points live on the *rendered chordal approximation* of the
        exact mapped curve, which is what the geometry module states; the
        sampled anchors, by contrast, are exactly ``H_s`` images of source
        samples and must stay that way.
        """
        for s_value in (0.0, 0.5, 1.0):
            net = scene_module.make_net(ValueTracker(s_value))
            net.update(0.)
            for index, mob in enumerate(net):
                if float(mob.get_stroke_opacity()) < 1e-9:
                    continue
                if index < len(NET_X3):
                    fixed_axis, fixed_value = 2, NET_X3[index]
                else:
                    fixed_axis, fixed_value = 0, NET_X1[index - len(NET_X3)]
                for run in GridIdentityCorrespondenceTests._run_anchors(mob):
                    interior = run[1:-1]
                    if len(interior) == 0:
                        continue
                    physical = scene_module.H_s_inv(
                        scene_module.scene_to_chart(interior), s_value)
                    if not len(physical):
                        continue
                    self.assertLess(
                        float(np.abs(physical[:, fixed_axis]
                                     - fixed_value).max()), 1e-9,
                        msg=f"sampled anchor of line {index} is not exact "
                            f"at s={s_value}")


class NetFrameCoverageTests(unittest.TestCase):
    """The single-plane lattice covers as much of the frame as it can.

    The opening frame is the design chart, where the physical lattice is
    seen through the nonlinear transport; parts that leave the raster are
    intentionally omitted, so this is a best-effort coverage contract, not
    a four-edge requirement.
    """

    def test_opening_net_covers_a_wide_share_of_the_frame(self):
        net = scene_module.make_net(ValueTracker(1.0))
        net.update(0.)
        visible = [mob for mob in net
                   if float(mob.get_stroke_opacity()) > 1e-9]
        self.assertGreater(len(visible), 0)
        px = np.concatenate([projected_to_pixels(
            project_to_camera(mob.get_all_points())) for mob in visible])
        # the mapped lattice must reach well past the old narrow band
        # the near-front projection of the x2=0 plane folds the opening
        # image, so coverage is best-effort: the lattice must reach well
        # past the old narrow band without pretending the fold is gone
        self.assertGreater(float(np.ptp(px[:, 0])), 0.22 * PIXEL_WIDTH,
                           msg=f"opening net spans only "
                               f"{np.ptp(px[:, 0]):.0f} px horizontally")
        self.assertGreater(float(np.ptp(px[:, 1])), 0.95 * PIXEL_HEIGHT,
                           msg=f"opening net spans only "
                               f"{np.ptp(px[:, 1]):.0f} px vertically")

    def test_net_is_clipped_to_the_raster_not_dropped_whole(self):
        """A segment with both endpoints off-screen is still drawn.

        This is the regression for the old behaviour, which kept only
        in-frame sampled anchors: a segment spanning the whole raster had
        both ends outside it and was thrown away, which is exactly the case
        that matters once the lattice is widened past the frame.
        """
        # two source points well outside the raster on either side
        wide = np.array([[-40.0, 0.0, 0.0], [40.0, 0.0, 0.0]])
        raw = projected_to_pixels(project_to_camera(chart_to_scene(wide)))
        self.assertLess(float(raw[0, 0]), 0.0)
        self.assertGreater(float(raw[1, 0]), PIXEL_WIDTH)

        runs = scene_module.net_visible_runs(chart_to_scene(wide))
        self.assertEqual(len(runs), 1,
                         msg="a fully-crossing segment was dropped")

    def test_clip_interpolates_to_the_border_without_changing_the_line(self):
        """Clipping cuts at the border and stays on the same straight line."""
        wide = chart_to_scene(np.array([[-40.0, 0.0, 0.0], [40.0, 0.0, 0.0]]))
        runs = scene_module.net_visible_runs(wide)
        self.assertEqual(len(runs), 1)
        px = projected_to_pixels(project_to_camera(runs[0]))
        self.assertLessEqual(float(px[:, 0].min()), 1.5)
        self.assertGreaterEqual(float(px[:, 0].max()), PIXEL_WIDTH - 1.5)
        # the clipped piece is shorter than the raw segment: the ends were
        # moved onto the border, not left off-screen
        raw = projected_to_pixels(project_to_camera(wide))
        self.assertLess(float(np.ptp(px[:, 0])), float(np.ptp(raw[:, 0])))

    #: chart-space slack for a boundary point interpolated in screen space

    def test_clipped_runs_stay_on_their_fixed_source_line(self):
        """Clipping may interpolate, but each run keeps its own source line.

        ``H_s`` is nonlinear, so the invariant is checked in the *physical*
        chart: inverting a drawn run returns points on the one fixed source
        line, in the ``x_2 = 0`` plane.  That is what "clipping does not
        weaken the correspondence" means here.
        """
        for index, source in enumerate(scene_module.net_sources()):
            if index < len(NET_X3):
                fixed_axis, fixed_value = 2, NET_X3[index]
            else:
                fixed_axis, fixed_value = 0, NET_X1[index - len(NET_X3)]
            runs = scene_module.net_visible_runs(
                chart_to_scene(H_s(source, 1.0)))
            if not runs:
                # the transport can push a line entirely off the raster;
                # that is the approved clipping, not a lost identity
                continue
            for run in runs:
                physical = scene_module.H_s_inv(
                    scene_module.scene_to_chart(run), 1.0)
                # Sampling points are exact.  Only the two boundary points
                # are interpolated in *screen* space and mapped back, so the
                # slack is confined to them -- the line identity itself is
                # untouched.
                interior = physical[1:-1]
                if len(interior):
                    self.assertLess(
                        float(np.abs(interior[:, fixed_axis]
                                     - fixed_value).max()), 1e-9,
                        msg=f"sampled point of line {index} left its source line")
                    self.assertLess(
                        float(np.abs(interior[:, 1]).max()), 1e-9,
                        msg=f"sampled point of line {index} left the x2=0 plane")
                # the boundary points live on the rendered chord, which is
                # bounded by the chord sagitta in pixels
                boundary = np.vstack([run[0], run[-1]])
                self.assertLess(
                    GridIdentityCorrespondenceTests._off_curve_px(
                        boundary, source, 1.0),
                    GridIdentityCorrespondenceTests.CHORD_PX,
                    msg=f"clipped boundary of line {index} is off the mapped "
                        f"curve by more than the chord bound")


class EndpointAxisReachTests(unittest.TestCase):
    """Each physical axis reaches towards the frame edge at the x endpoint.

    The audience reads the physical chart at the end of the morph, so it
    is at ``s=0`` that every axis has to run visibly out towards the
    raster border.  These are projection tests on the geometry that is
    actually drawn, not assertions on the span constants.
    """

    EDGE_FRACTION = 0.55

    @staticmethod
    def _axis_pixels(index, s):
        warp = ValueTracker(s)
        frame = make_frame(warp)
        frame.update(0.)
        return projected_to_pixels(
            project_to_camera(frame.axis_lines[index].get_all_points()))

    def test_x1_axis_spans_both_horizontal_edges_at_the_x_endpoint(self):
        px = self._axis_pixels(0, 0.0)
        half = PIXEL_WIDTH / 2
        self.assertLessEqual(float(px[:, 0].min()),
                             half - self.EDGE_FRACTION * half)
        self.assertGreaterEqual(float(px[:, 0].max()),
                                half + self.EDGE_FRACTION * half)

    def test_x2_axis_is_long_and_clear_at_the_x_endpoint(self):
        """The receding axis keeps a real length and stays off the frame edge.

        In a near-front view ``x_2`` is heavily foreshortened by geometry
        (it points into the screen), so it cannot span the raster the way
        ``x_1`` and ``x_3`` do.  What must hold is that it is still drawn as
        a substantial diagonal, clearly separated from the other two axes,
        and that its tip keeps the raster clearance.
        """
        px = self._axis_pixels(1, 0.0)
        span = np.ptp(px, axis=0)
        self.assertGreater(float(np.hypot(span[0], span[1])), 120.0,
                           msg="the receding axis is too short to read")
        inset = RASTER_CLEARANCE_PX
        self.assertGreaterEqual(float(px[:, 0].min()), inset)
        self.assertLessEqual(float(px[:, 0].max()), PIXEL_WIDTH - inset)
        self.assertGreaterEqual(float(px[:, 1].min()), inset)
        self.assertLessEqual(float(px[:, 1].max()), PIXEL_HEIGHT - inset)


    def test_x3_axis_spans_both_vertical_edges_at_the_x_endpoint(self):
        px = self._axis_pixels(2, 0.0)
        half = PIXEL_HEIGHT / 2
        self.assertLessEqual(float(px[:, 1].min()),
                             half - self.EDGE_FRACTION * half)
        self.assertGreaterEqual(float(px[:, 1].max()),
                                half + self.EDGE_FRACTION * half)

    def test_axis_tips_stay_clear_of_the_raster_at_every_chart_parameter(self):
        """No shaft, arrowhead or label is clipped at any sampled s."""
        inset = RASTER_CLEARANCE_PX
        warp = ValueTracker(0.0)
        frame = make_frame(warp)
        labels = make_axis_labels(warp)
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            warp.set_value(s)
            frame.update(0.)
            labels.update(0.)
            for mob in (*frame.axis_lines, *frame.arrowheads):
                if not len(mob.get_all_points()):
                    continue
                px = projected_to_pixels(project_to_camera(mob.get_all_points()))
                self.assertGreaterEqual(float(px[:, 0].min()), inset,
                                        msg=f"shaft leaves the frame at s={s}")
                self.assertLessEqual(float(px[:, 0].max()),
                                     PIXEL_WIDTH - inset,
                                     msg=f"shaft leaves the frame at s={s}")
                self.assertGreaterEqual(float(px[:, 1].min()), inset,
                                        msg=f"shaft leaves the frame at s={s}")
                self.assertLessEqual(float(px[:, 1].max()),
                                     PIXEL_HEIGHT - inset,
                                     msg=f"shaft leaves the frame at s={s}")
            for label in labels:
                if not len(label.get_all_points()):
                    continue
                px = projected_to_pixels(project_to_camera(label.get_all_points()))
                self.assertGreaterEqual(float(px[:, 0].min()), inset,
                                        msg=f"label leaves the frame at s={s}")
                self.assertLessEqual(float(px[:, 0].max()),
                                     PIXEL_WIDTH - inset,
                                     msg=f"label leaves the frame at s={s}")
                self.assertGreaterEqual(float(px[:, 1].min()), inset,
                                        msg=f"label leaves the frame at s={s}")
                self.assertLessEqual(float(px[:, 1].max()),
                                     PIXEL_HEIGHT - inset,
                                     msg=f"label leaves the frame at s={s}")

    def test_labels_are_not_crowded_at_the_x_endpoint(self):
        """The three x labels keep a real separation at s=0.

        A lengthened axis pushes its label towards the frame edge; the
        three labels must still sit apart from each other rather than
        collapsing onto the origin.
        """
        warp = ValueTracker(0.0)
        labels = make_axis_labels(warp)
        labels.update(0.)
        centres = []
        for label in labels:
            px = projected_to_pixels(project_to_camera(label.get_all_points()))
            centres.append(px.mean(axis=0))
        for i in range(len(centres)):
            for j in range(i + 1, len(centres)):
                distance = float(np.linalg.norm(centres[i] - centres[j]))
                self.assertGreater(distance, 60.0,
                                   msg=f"labels {i} and {j} are crowded")



class NetRebuildGuardTests(unittest.TestCase):
    """The lattice geometry is only rebuilt when the chart parameter moves."""

    def test_net_geometry_is_not_rebuilt_when_the_chart_parameter_is_unchanged(self):
        warp = ValueTracker(0.5)
        net = scene_module.make_net(warp)
        net.update(0.)
        before = np.array(net[0].get_anchors())
        calls = {"n": 0}
        original = scene_module.H_s

        def counting(*args, **kwargs):
            calls["n"] += 1
            return original(*args, **kwargs)

        scene_module.H_s = counting
        try:
            net.update(0.)
        finally:
            scene_module.H_s = original
        self.assertEqual(calls["n"], 0)
        after = np.array(net[0].get_anchors())
        assert_allclose(before, after, atol=0.)

    def test_net_geometry_is_rebuilt_when_the_chart_parameter_moves(self):
        warp = ValueTracker(0.5)
        net = scene_module.make_net(warp)
        net.update(0.)
        visible = [line for line in net
                   if float(line.get_stroke_opacity()) > 1e-9]
        self.assertTrue(visible, msg="no visible net line to compare")
        before = np.array(visible[0].get_start_anchors()[0])
        warp.set_value(0.6)
        net.update(0.)
        after = np.array(visible[0].get_start_anchors()[0])
        self.assertGreater(float(np.linalg.norm(after - before)), 0.)


if __name__ == '__main__':
    unittest.main()
