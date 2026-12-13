"""Behavioral contracts for the approved two-axis H_s chart and system panel."""
import unittest

import numpy as np
from numpy.testing import assert_allclose
from manim import DashedVMobject, ManimColor, ValueTracker

import feedback_linearization_3d as scene
from test_feedback_linearization_3d import _construct_dry_scene

RNG = np.random.default_rng(211023)


class TwoAxisChartTests(unittest.TestCase):
    def test_inverse_jacobian_determinant_and_endpoints(self):
        for x in RNG.normal(size=(24, 3)):
            for s in (0.0, 0.19, 0.5, 0.77, 1.0):
                q = scene.H_s(x, s)
                assert_allclose(scene.H_s_inv(q, s), x, atol=2e-12)
                h = 1e-6
                numeric = np.column_stack([
                    (scene.H_s(x + h * np.eye(3)[i], s)
                     - scene.H_s(x - h * np.eye(3)[i], s)) / (2 * h)
                    for i in range(3)
                ])
                assert_allclose(scene.D_H_s(x, s), numeric, rtol=2e-8, atol=2e-8)
                self.assertAlmostEqual(np.linalg.det(scene.D_H_s(x, s)), 1.0, places=11)
                if s == 0.0:
                    assert_allclose(q, x, atol=0)
                if s == 1.0:
                    assert_allclose(q, scene.phi(x), atol=1e-13)

    def test_transported_axis_images_and_endpoints_are_exact(self):
        """The unified homotopy fixes the x2 axis and bends only x1.

        ``H_s = (1-s) x + s Phi(x)`` has no extra term, so the ``x_2`` axis
        maps to ``(0, b, 0)`` at *every* chart parameter -- it stays straight
        while the ``x_1`` axis becomes the cubic ``(a, s a^2, 2 s a^3)``.
        """
        b = np.array([-0.6, 0.0, 0.6])
        x2_axis = np.column_stack([np.zeros(3), b, np.zeros(3)])
        straight = np.column_stack([np.zeros(3), b, np.zeros(3)])
        a = np.array([-0.7, 0.0, 0.7])
        x1_axis = np.column_stack([a, np.zeros(3), np.zeros(3)])
        for s in (0.25, 0.5, 0.75, 1.0):
            assert_allclose(scene.H_s(x2_axis, s), straight, atol=1e-13)
            q1 = scene.H_s(x1_axis, s)
            assert_allclose(q1, np.column_stack([a, s*a**2, 2*s*a**3]), atol=1e-12)
        for s in (0.25, 0.5, 0.75):
            q1 = scene.H_s(x1_axis, s)
            self.assertGreater(
                float(np.linalg.norm(np.cross(q1[1] - q1[0], q1[2] - q1[0]))),
                1e-5, msg=f"the x1 image does not bend at s={s}")
        assert_allclose(scene.H_s(x2_axis, 0.0)[:, 2], 0.0, atol=0)
        assert_allclose(scene.H_s(x2_axis, 1.0)[:, 2], 0.0, atol=0)

    def test_the_homotopy_carries_no_purely_visual_bend_term(self):
        """``chart_lambda`` and its amplitude are gone from the module."""
        for name in ("chart_lambda", "CHART_BETA"):
            self.assertFalse(hasattr(scene, name), msg=name)

    def test_geometry_helpers_and_axis_frames_share_h_s(self):
        s = 0.5
        warp = ValueTracker(s)
        frame = scene.make_frame(warp)
        frame.update(0)
        axis = scene.scene_to_chart(frame.axis_lines[1].get_anchors()[::2])
        assert_allclose(axis[:, 0], 0.0, atol=1e-10)
        # the x2 axis is fixed by the unified homotopy: no out-of-plane bend
        assert_allclose(axis[:, 2], 0.0, atol=1e-10)
        source = np.array([0.3, -0.2, 0.4])
        assert_allclose(scene.H_s(source, 0.0), source, atol=0)
        assert_allclose(scene.H_s(source, 1.0), scene.phi(source), atol=1e-13)

    def test_physical_equation_matches_the_closed_loop(self):
        for x in RNG.normal(size=(20, 3)):
            expected = np.array([
                x[0] ** 2 + x[1],
                x[2],
                -2 * x[0] - (2 * x[0] + 3) * x[2]
                - 2 * (x[1] + x[0] ** 2)
                * (x[1] + 3 * x[0] ** 2 + 3 * x[0] + 2),
            ])
            assert_allclose(scene.closed_rhs(x), expected, rtol=2e-12, atol=2e-12)
            assert_allclose(scene.phi_inv(scene.phi(x)), x, atol=1e-12)





class AxisLegendTests(unittest.TestCase):
    """A fixed card names the two axis families for the whole opening phase."""

    def test_legend_is_opaque_paper_inside_its_reserved_rectangle(self):
        legend = scene.make_legend(ValueTracker(0.0))
        card = legend.card
        self.assertAlmostEqual(float(card.get_fill_opacity()), 1.0)
        self.assertEqual(card.get_fill_color(), scene.WHITE)
        self.assertEqual(card.get_stroke_width(), 0)
        left, top, right, bottom = scene.LEGEND_RESERVED_PX
        self.assertGreaterEqual(left, 20.0)
        self.assertGreaterEqual(top, 20.0)
        self.assertLessEqual(right, scene.PIXEL_WIDTH - 20.0)
        self.assertLessEqual(bottom, scene.PIXEL_HEIGHT - 20.0)
        card_px = scene.projected_to_pixels(card.get_all_points())
        assert_allclose([card_px[:, 0].min(), card_px[:, 1].min(),
                         card_px[:, 0].max(), card_px[:, 1].max()],
                        [left, top, right, bottom], atol=0.5)
        # the printed rows really sit on their own paper
        block_px = scene.projected_to_pixels(legend.block.get_all_points())
        self.assertGreaterEqual(float(block_px[:, 0].min()), left)
        self.assertLessEqual(float(block_px[:, 0].max()), right)
        self.assertGreaterEqual(float(block_px[:, 1].min()), top)
        self.assertLessEqual(float(block_px[:, 1].max()), bottom)
        self.assertLess(card.z_index, legend.block.z_index)

    def test_legend_names_solid_physical_axes_and_dashed_design_axes(self):
        legend = scene.make_legend(ValueTracker(0.0))
        sample, x_text = legend.x_row
        self.assertEqual(sample.get_stroke_color(), ManimColor(scene.AXES_COLOR))
        self.assertNotIsInstance(sample, DashedVMobject)
        # the black entry names the mapped axis set, not scalar coordinates
        self.assertIn(r"H_s(x\text{-axes})", x_text.tex_string)
        self.assertEqual(len(legend.z_rows), 3)
        for row, color in zip(legend.z_rows, scene.Z_AXIS_COLORS):
            sample, label = row
            self.assertIsInstance(sample, DashedVMobject)
            self.assertGreater(len(sample.submobjects), 2,
                               msg="the design-axis sample is not dashed")
            leaf_colors = {ManimColor(leaf.get_fill_color())
                           for leaf in label.family_members_with_points()}
            self.assertEqual(leaf_colors, {ManimColor(color)})
        self.assertIn(r"z_3", legend.z_rows[2][1].tex_string)
        # the faint mapped source grid is named on its own row
        self.assertEqual(legend.grid_row[0].get_stroke_color(),
                         ManimColor(scene.NET_COLOR))
        self.assertIn(r"H_s(\text{source grid})", legend.grid_row[1].tex_string)

    def test_the_legend_readout_digits_stay_above_the_card(self):
        clock = ValueTracker(1.0)
        legend = scene.make_legend(clock)
        clock.set_value(3.0)
        legend.update(0)
        self.assertAlmostEqual(legend.t_value.get_value(), 3.0)
        self.assertGreaterEqual(float(legend.t_value.get_z_index()),
                                legend.block.z_index - 1)
        for leaf in legend.t_value.family_members_with_points():
            self.assertGreaterEqual(float(leaf.get_z_index()),
                                    legend.block.z_index - 1)

    def test_the_legend_readout_digits_stay_fixed_in_frame(self):
        """``set_value`` replaces the digit family; the camera re-registers.

        ``ThreeDCamera.add_fixed_in_frame_mobjects`` registers the glyph
        family *at add time*, while ``DecimalNumber.set_value`` swaps the
        family on every update -- without an unregister/re-register pair the
        fresh digits would be projected as ordinary 3D geometry.
        """
        from manim import ThreeDCamera
        clock = ValueTracker(1.0)
        camera = ThreeDCamera()
        legend = scene.make_legend(clock, camera)
        old_leaves = set(legend.t_value.family_members_with_points())
        self.assertTrue(old_leaves)
        for leaf in old_leaves:
            self.assertIn(leaf, camera.fixed_in_frame_mobjects)
        clock.set_value(3.0)
        legend.update(0)
        new_leaves = set(legend.t_value.family_members_with_points())
        self.assertTrue(new_leaves)
        for leaf in new_leaves:
            self.assertIn(leaf, camera.fixed_in_frame_mobjects,
                          msg="a regenerated digit is not fixed in frame")
        # the previous value's glyphs no longer sit in the registration set
        for leaf in old_leaves - new_leaves:
            self.assertNotIn(leaf, camera.fixed_in_frame_mobjects)

    def test_the_legend_net_row_is_arranged_like_the_other_rows(self):
        """The appended ``source grid`` row lays its sample beside its label."""
        legend = scene.make_legend(ValueTracker(0.0))
        net_sample, net_label = legend.grid_row
        gap = float(net_label.get_left()[0] - net_sample.get_right()[0])
        self.assertAlmostEqual(gap, scene.LEGEND_SAMPLE_GAP, places=6)
        # and the row's own height is one glyph, not the stacked overlap
        self.assertLess(float(legend.grid_row.height), 2.5 * net_label.height)

    def test_the_net_is_masked_out_of_the_legend_card(self):
        left, top, right, bottom = scene.LEGEND_RESERVED_PX
        for s in np.linspace(0.0, 1.0, 11):
            net = scene.make_net(ValueTracker(s))
            net.update(0.0)
            for line in net:
                if (float(line.get_stroke_opacity()) < 1e-9
                        or not len(line.get_all_points())):
                    continue
                px = scene.projected_to_pixels(
                    scene.project_to_camera(line.get_all_points()))
                inside = ((px[:, 0] >= left) & (px[:, 0] <= right)
                          & (px[:, 1] >= top) & (px[:, 1] <= bottom))
                self.assertFalse(bool(inside.any()),
                                 msg=f"net line enters the legend at s={s}")

    def test_no_axis_label_or_trajectory_enters_the_legend_card(self):
        left, top, right, bottom = scene.LEGEND_RESERVED_PX
        legend_box = (left, right, top, bottom)
        for s in np.linspace(0.0, 1.0, 11):
            warp = ValueTracker(s)
            frame = scene.make_frame(warp)
            frame.update(0.0)
            for index in range(3):
                for mob in (frame.axis_lines[index], frame.arrowheads[index]):
                    if not len(mob.get_all_points()):
                        continue
                    px = scene.projected_to_pixels(
                        scene.project_to_camera(mob.get_all_points()))
                    inside = ((px[:, 0] >= left) & (px[:, 0] <= right)
                              & (px[:, 1] >= top) & (px[:, 1] <= bottom))
                    self.assertFalse(bool(inside.any()),
                                     msg=f"axis {index} enters the legend at s={s}")
            labels = scene.make_axis_labels(warp)
            labels.update(0.0)
            for label in labels:
                self.assertFalse(
                    scene.rects_overlap(scene.label_screen_rect(label), legend_box),
                    msg=f"axis label enters the legend at s={s}")
            for seed in scene.HIGHLIGHT_SEEDS:
                curve = scene.make_trajectory_curve(seed, warp)
                curve.update(0.0)
                px = scene.projected_to_pixels(
                    scene.project_to_camera(curve.get_all_points()))
                inside = ((px[:, 0] >= left) & (px[:, 0] <= right)
                          & (px[:, 1] >= top) & (px[:, 1] <= bottom))
                self.assertFalse(bool(inside.any()),
                                 msg=f"trajectory enters the legend at s={s}")

    @staticmethod
    def _leaf_opacity(mob):
        """Largest fill opacity of the real glyph leaves of ``mob``."""
        return max(float(leaf.get_fill_opacity())
                   for leaf in mob.family_members_with_points()
                   if len(leaf.points))

    def test_legend_readout_tracks_the_model_clock(self):
        """The card's bottom strip carries a live ``t`` readout."""
        clock = ValueTracker(2.5)
        legend = scene.make_legend(clock)
        self.assertAlmostEqual(legend.t_value.get_value(), 2.5)
        clock.set_value(5.0)
        legend.update(0)
        self.assertAlmostEqual(legend.t_value.get_value(), 5.0)
        # the readout rides the unused bottom strip: the key rows keep their
        # anchors and the whole block stays on its own paper
        left, top, right, bottom = scene.LEGEND_RESERVED_PX
        block_px = scene.projected_to_pixels(legend.block.get_all_points())
        self.assertGreaterEqual(float(block_px[:, 0].min()), left)
        self.assertLessEqual(float(block_px[:, 0].max()), right)
        self.assertGreaterEqual(float(block_px[:, 1].min()), top)
        self.assertLessEqual(float(block_px[:, 1].max()), bottom)
        key_top = scene.projected_to_pixels(
            legend.x_row.get_all_points())[:, 1].min()
        block_top = block_px[:, 1].min()
        self.assertAlmostEqual(float(key_top), float(block_top), places=6)

    def test_legend_tracks_rewind_and_replay_after_design_rows_fade(self):
        sim = scene.ThreeDScene()
        clock = ValueTracker(scene.T_MODEL_END)
        legend = scene.make_legend(clock, sim.camera)
        sim.add_fixed_in_frame_mobjects(legend)
        fade = legend.z_rows.animate.set_opacity(0.).build()
        sim.add_mobjects_from_animations([fade])
        fade.begin()
        fade.finish()
        self.assertIn(legend, sim.mobjects)
        self.assertIn(legend.z_rows, legend.block.submobjects)
        replay_t = scene.model_time_at(3.2 / scene.T_REPLAY)
        for t in (scene.T_MODEL_START, replay_t):
            clock.set_value(t)
            sim.update_mobjects(0.)
            self.assertAlmostEqual(legend.t_value.get_value(), t)
            for glyph in legend.t_value.family_members_with_points():
                self.assertIn(glyph, sim.camera.fixed_in_frame_mobjects)
                self.assertGreater(glyph.z_index, legend.card.z_index)

    def test_scene_keeps_the_legend_and_drops_the_z_rows_with_the_design_axes(self):
        rendered = _construct_dry_scene()
        self.assertIn(rendered.legend, rendered.mobjects)
        self.assertFalse(rendered.legend.readout.updaters)
        self.assertAlmostEqual(
            self._leaf_opacity(rendered.legend.x_row[1]), 1.0)
        for row in rendered.legend.z_rows:
            self.assertAlmostEqual(
                self._leaf_opacity(row[1]), 0.0,
                msg="the z legend rows outlive the z axes")
        # the readout stays legible through the morph and reads the model
        # clock that the replay just finished advancing
        self.assertAlmostEqual(
            float(rendered.legend.t_value.get_value()), scene.T_MODEL_END)


class EquationPanelTests(unittest.TestCase):
    def test_endpoint_systems_and_conversion_are_pretypeset(self):
        panel = scene.make_equation_panel()
        self.assertIn(r"\dot z_1", panel.design_tex)
        self.assertIn(r"z=\Phi(x)", panel.conversion_tex)
        self.assertIn(r"x=\Phi^{-1}(z)", panel.conversion_inverse_tex)
        self.assertIn(r"\dot x_1", panel.physical_tex)

    def test_both_systems_are_left_aligned_blocks(self):
        """Rows line up on their left edge, not on a shared equals sign.

        The systems are typeset as a single left column, so the row starts
        are all at the same x.  The physical third equation continues on a
        second line of the same row, so it is not a fourth row.
        """
        panel = scene.make_equation_panel()
        for tex in (panel.design_tex, panel.physical_tex):
            self.assertIn(r"\begin{array}{@{}l@{}}", tex)
            # no alignment tab after an equals sign: that would align on "="
            self.assertNotIn("={}&", tex)
            self.assertNotIn("&", tex.split(r"\begin{aligned}")[0]
                             if r"\begin{aligned}" in tex else tex)
        # the two systems have the same number of rows; the physical block's
        # extra line break lives *inside* the third row's aligned group
        import re
        physical_rows = re.sub(r"\\begin\{aligned\}\[t\].*?\\end\{aligned\}",
                               "", panel.physical_tex)
        self.assertEqual(physical_rows.count(r"\\"),
                         panel.design_tex.count(r"\\"))
        self.assertIn(r"\dot x_3", panel.physical_tex)
        self.assertIn(r"\begin{aligned}[t]", panel.physical_tex)

    def test_every_displayed_equation_has_the_same_actual_rendered_size(self):
        """Design system, physical system and conversion are one type size.

        ``font_size`` is a *request*; what the viewer sees is the rendered
        glyph.  The behavioral contract is therefore stated against the
        rendered geometry: characters the four displayed blocks genuinely
        share must be drawn at exactly the same height and width in all of
        them.  A block typeset at a different size, in a different style,
        or scaled to fit afterwards would drop out of that intersection.
        """
        panel = scene.make_equation_panel()
        blocks = {"design": panel.design, "physical": panel.physical,
                  "conversion": panel.conversion,
                  "conversion_inverse": panel.conversion_inverse}
        cell_sets = {
            name: set((round(float(m.height), 9), round(float(m.width), 9))
                      for m in block.family_members_with_points())
            for name, block in blocks.items()}
        # The equals sign, the subscript digit, the comma and the digit 2
        # occur in every displayed equation, so their drawn cell must be
        # identical in all four blocks.
        shared = set.intersection(*cell_sets.values())
        self.assertGreaterEqual(len(shared), 4,
                                msg="the four blocks share too few character "
                                    "cells to compare their rendered size")
        for name, cells in cell_sets.items():
            self.assertEqual(len(cells & shared), len(shared),
                             msg=f"{name} does not draw the shared character "
                                 f"cells at the common size")
        # and no block was independently scaled after typesetting: each is
        # exactly the unscaled output of its own source string, in the
        # scene's own bold template, so the *style* matches as well
        for name, block, tex in (
                ("design", panel.design, panel.design_tex),
                ("physical", panel.physical, panel.physical_tex),
                ("conversion", panel.conversion, panel.conversion_tex),
                ("conversion_inverse", panel.conversion_inverse,
                 panel.conversion_inverse_tex)):
            fresh = scene.MathTex(tex, font_size=scene.EQUATION_FONT_SIZE,
                                  tex_template=scene.BOLD_TEX_TEMPLATE)
            self.assertAlmostEqual(float(block.width), float(fresh.width),
                                   places=12,
                                   msg=f"{name} was scaled horizontally")
            self.assertAlmostEqual(float(block.height), float(fresh.height),
                                   places=12,
                                   msg=f"{name} was scaled vertically")
            self.assertIs(block.tex_template, scene.BOLD_TEX_TEMPLATE)

    def test_systems_share_one_left_edge_and_one_vertical_centre(self):
        panel = scene.make_equation_panel()
        self.assertAlmostEqual(float(panel.physical.get_left()[0]),
                               float(panel.design.get_left()[0]), places=6)
        self.assertAlmostEqual(float(panel.physical.get_center()[1]),
                               float(panel.design.get_center()[1]), places=6)

    def test_the_conversion_block_is_independent_of_the_system_blocks(self):
        """The conversion sits in its own bottom-left card, not in the
        design-system group, so it is never faded as part of the design
        system and never inherits its layout."""
        panel = scene.make_equation_panel()
        # the design group holds the design system only
        self.assertEqual(len(panel.design_group), 1)
        self.assertIs(panel.design_group[0], panel.design)
        # the conversion lives in its own fixed-in-frame card
        # the conversion has its own card, distinct from the system card
        self.assertIsNot(panel.conversion_block_card, panel.card)
        # the two cards are siblings inside the panel, not nested
        self.assertIn(panel.conversion_block_card, panel.submobjects)
        self.assertIn(panel.conversion_block, panel.submobjects)
        # the conversion is not part of the design system group
        self.assertNotIn(panel.conversion, list(panel.design_group))
        self.assertNotIn(panel.conversion_inverse, list(panel.design_group))

    def test_the_conversion_card_sits_at_the_bottom_left(self):
        """The conversion card is a bottom-left fixed card, not top-left."""
        panel = scene.make_equation_panel()
        left, top, right, bottom = panel.conversion_pixel_bbox
        # bottom-left means its top is well below the middle of the raster
        self.assertGreater(top, 0.5 * scene.PIXEL_HEIGHT)
        # and its bottom is close to the bottom margin
        self.assertGreaterEqual(bottom, scene.PIXEL_HEIGHT - 60.0)
        self.assertLessEqual(right, 0.5 * scene.PIXEL_WIDTH)
        # it stays inside the raster with the same quiet margin as the card
        self.assertGreaterEqual(left, 20.0)
        self.assertLessEqual(right, scene.PIXEL_WIDTH - 20.0)
        self.assertLessEqual(top, scene.PIXEL_HEIGHT - 20.0)

    def test_both_conversion_directions_are_left_aligned_in_one_block(self):
        panel = scene.make_equation_panel()
        self.assertAlmostEqual(float(panel.conversion_inverse.get_left()[0]),
                               float(panel.conversion.get_left()[0]), places=6)
        self.assertLess(float(panel.conversion_inverse.get_top()[1]),
                        float(panel.conversion.get_bottom()[1]))
        # each direction keeps its full mathematical text
        self.assertIn(r"x_2+x_1^2", panel.conversion_tex)
        self.assertIn(r"x_3+2x_1(x_2+x_1^2)", panel.conversion_tex)
        self.assertIn(r"z_2-z_1^2", panel.conversion_inverse_tex)
        self.assertIn(r"z_3-2z_1z_2", panel.conversion_inverse_tex)

    def test_the_conversion_card_covers_its_equations_on_opaque_paper(self):
        panel = scene.make_equation_panel()
        card = panel.conversion_block_card
        self.assertAlmostEqual(float(card.get_fill_opacity()), 1.0)
        self.assertEqual(card.get_fill_color(), scene.WHITE)
        self.assertEqual(card.get_stroke_width(), 0)
        cl, ct, cr, cb = panel.conversion_card_pixel_bbox
        el, et, er, eb = panel.conversion_pixel_bbox
        self.assertLessEqual(cl, el)
        self.assertLessEqual(ct, et)
        self.assertGreaterEqual(cr, er)
        self.assertGreaterEqual(cb, eb)
        # the equations are drawn on top of their own paper
        self.assertLess(card.z_index, panel.conversion_block.z_index)

    def test_scene_runs_design_morph_physical_sequence(self):
        rendered_scene = _construct_dry_scene()
        self.assertEqual([stage[0] for stage in rendered_scene.stage_history],
                         ["design", "morph", "physical"])
        self.assertEqual(rendered_scene.equations.phase, "physical")
        self.assertAlmostEqual(rendered_scene.warp.get_value(), 0.0)
        self.assertAlmostEqual(rendered_scene.replay_clock.get_value(), scene.T_MODEL_END)

    def test_the_conversion_is_visible_through_the_morph(self):
        """The coordinate relation must not be faded as part of the design
        system: it stays legible while the chart morphs."""
        rendered_scene = _construct_dry_scene()
        equations = rendered_scene.equations
        self.assertGreater(float(equations.conversion.get_fill_opacity()), 0.99)
        self.assertGreater(float(equations.conversion_inverse.get_fill_opacity()),
                           0.99)
        self.assertGreater(float(equations.conversion_block.get_fill_opacity()),
                           0.99)

    def test_panel_has_top_left_layout_and_no_overlap_with_chart_geometry(self):
        panel = scene.make_equation_panel()
        box = panel.pixel_bbox
        self.assertLessEqual(box[0], scene.EQUATION_PANEL_LEFT_PX + 1.0)
        self.assertGreaterEqual(box[0], 20.0)
        self.assertLessEqual(box[2], scene.PIXEL_WIDTH - 20.0)
        self.assertGreaterEqual(box[1], 20.0)
        self.assertLessEqual(box[3], scene.PIXEL_HEIGHT - 20.0)
        self.assertTrue(scene.equation_panel_clearance(panel, samples=11))

    def test_panel_geometry_sits_at_the_requested_raster_position(self):
        """The printed panel really lands where the pixel contract says."""
        panel = scene.make_equation_panel()
        family = panel.equations.family_members_with_points()
        left = min(mm.get_left()[0] for mm in family)
        right = max(mm.get_right()[0] for mm in family)
        top = max(mm.get_top()[1] for mm in family)
        bottom = min(mm.get_bottom()[1] for mm in family)
        # the top-left of the printed equations is at the requested pixel
        px_left = (left - (-scene.FRAME_WIDTH / 2)) * scene.PIXEL_WIDTH / scene.FRAME_WIDTH
        px_top = (scene.FRAME_HEIGHT / 2 - top) * scene.PIXEL_HEIGHT / scene.FRAME_HEIGHT
        self.assertAlmostEqual(px_left, scene.EQUATION_PANEL_LEFT_PX, places=3)
        self.assertAlmostEqual(px_top, scene.EQUATION_PANEL_TOP_PX, places=3)
        # and the printed box matches the declared raster box
        px_right = (right - (-scene.FRAME_WIDTH / 2)) * scene.PIXEL_WIDTH / scene.FRAME_WIDTH
        px_bottom = (scene.FRAME_HEIGHT / 2 - bottom) * scene.PIXEL_HEIGHT / scene.FRAME_HEIGHT
        self.assertAlmostEqual(px_right, panel.pixel_bbox[2], places=3)
        self.assertAlmostEqual(px_bottom, panel.pixel_bbox[3], places=3)
        # the whole panel is inside the raster
        self.assertGreater(px_left, 0.0)
        self.assertLess(px_right, scene.PIXEL_WIDTH)
        self.assertGreater(px_top, 0.0)
        self.assertLess(px_bottom, scene.PIXEL_HEIGHT)

    def test_panel_is_drawn_on_an_opaque_card_that_covers_the_equations(self):
        panel = scene.make_equation_panel()
        self.assertAlmostEqual(float(panel.card.get_fill_opacity()), 1.0)
        self.assertEqual(panel.card.get_fill_color(), scene.WHITE)
        self.assertEqual(panel.card.get_stroke_width(), 0)
        # the card is at least as large as the printed box
        card = panel.card_pixel_bbox
        self.assertLessEqual(card[0], panel.pixel_bbox[0])
        self.assertLessEqual(card[1], panel.pixel_bbox[1])
        self.assertGreaterEqual(card[2], panel.pixel_bbox[2])
        self.assertGreaterEqual(card[3], panel.pixel_bbox[3])
        # the card is behind the equations in the draw order
        self.assertLess(panel.card.z_index, panel.equations.z_index)

    def test_background_net_is_masked_out_of_both_cards(self):
        """No net line is drawn inside either reserved card rectangle."""
        panel = scene.make_equation_panel()
        for box in (panel.pixel_bbox, panel.card_pixel_bbox,
                    panel.conversion_pixel_bbox,
                    panel.conversion_card_pixel_bbox):
            left, top, right, bottom = box
            for s in np.linspace(0.0, 1.0, 11):
                net = scene.make_net(ValueTracker(s))
                net.update(0.)
                for line in net:
                    if float(line.get_stroke_opacity()) < 1e-9:
                        continue
                    pts = line.get_all_points()
                    if not len(pts):
                        continue
                    px = scene.projected_to_pixels(scene.project_to_camera(pts))
                    inside = ((px[:, 0] >= left) & (px[:, 0] <= right)
                              & (px[:, 1] >= top) & (px[:, 1] <= bottom))
                    self.assertFalse(bool(inside.any()),
                                     msg=f"net line enters the card {box} at s={s}")

    def test_no_axis_or_label_collides_with_either_card(self):
        """No axis label and no axis stroke is drawn on either paper card."""
        panel = scene.make_equation_panel()
        boxes = (panel.card_pixel_bbox, panel.conversion_card_pixel_bbox)
        for s in np.linspace(0.0, 1.0, 21):
            warp = ValueTracker(s)
            x_labels = scene.make_axis_labels(warp)
            x_labels.update(0.)
            z_labels = scene.make_design_axis_labels()
            for tag, group in (("x", x_labels), ("z", z_labels)):
                for index, label in enumerate(group):
                    px = scene.projected_to_pixels(
                        scene.project_to_camera(label.get_all_points()))
                    for left, top, right, bottom in boxes:
                        overlaps = ((px[:, 0].max() > left) & (px[:, 0].min() < right)
                                    & (px[:, 1].max() > top) & (px[:, 1].min() < bottom))
                        self.assertFalse(bool(overlaps),
                                         msg=f"{tag}{index + 1} label on a card at s={s}")
            for index in range(3):
                axis = scene.chart_to_scene(
                    scene.clip_to_axis(scene.H_s(scene.physical_axis_source(index), s)))
                px = scene.projected_to_pixels(scene.project_to_camera(axis))
                # A bounding-box overlap is not an overlap: a long axis that
                # merely spans the card's x range while sitting entirely
                # above or below it must not be reported.  Every drawn
                # segment is tested against the card instead.
                for left, top, right, bottom in boxes:
                    hits = any(
                        scene._segment_hits_box(a, b, left, top, right, bottom)
                        for a, b in zip(px[:-1], px[1:]))
                    self.assertFalse(hits,
                                     msg=f"axis {index + 1} crosses a card at s={s}")

    def test_no_trajectory_or_marker_collides_with_either_card(self):
        """No highlighted trajectory or state marker is drawn on a card."""
        panel = scene.make_equation_panel()
        boxes = (panel.card_pixel_bbox, panel.conversion_card_pixel_bbox)
        for s in np.linspace(0.0, 1.0, 21):
            for seed in scene.HIGHLIGHT_SEEDS:
                times = np.linspace(scene.T_MODEL_START, scene.T_MODEL_END, 200)
                curve = np.array([scene.H_s(scene.analytic_state(t, seed), s)
                                  for t in times])
                px = scene.projected_to_pixels(
                    scene.project_to_camera(scene.chart_to_scene(curve)))
                for left, top, right, bottom in boxes:
                    inside = ((px[:, 0] >= left) & (px[:, 0] <= right)
                              & (px[:, 1] >= top) & (px[:, 1] <= bottom))
                    self.assertFalse(bool(inside.any()),
                                     msg=f"trajectory inside a card at s={s}")

if __name__ == "__main__":
    unittest.main()
