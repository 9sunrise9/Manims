#!/usr/bin/env python3
"""Behavioral invariants for the 2-D Lyapunov phase-plane animation."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from manim import DOWN, LEFT, UP, RIGHT, WHITE, MathTex, ValueTracker, config

_TMP_MEDIA = tempfile.TemporaryDirectory(prefix="lyap2d-test-media-")
config.media_dir = _TMP_MEDIA.name
sys.dont_write_bytecode = True
MODULE_PATH = Path(__file__).with_name("lyapunov_2d_manim.py")
spec = importlib.util.spec_from_file_location("lyapunov_2d_manim", MODULE_PATH)
assert spec and spec.loader
scene = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = scene
spec.loader.exec_module(scene)
TIMES = np.linspace(0.0, scene.T_END, 4001)
SAMPLES = TIMES[::200]
C_STATE_HEX = "#C026A7"
C_CURVE_HEX = "#D39A24"
C_FIELD_HEX = "#8C99A6"
READOUT_LABELS = (r"x_1(t)=", r"x_2(t)=", r"V(x(t))=")
CORNERS = (scene.ORIGIN, UP, DOWN, LEFT, RIGHT, UP + LEFT, UP + RIGHT, DOWN + LEFT, DOWN + RIGHT)


def value_text(label: str, text: str) -> str:
    if not text.startswith(label):
        raise AssertionError(f"{text!r} does not start with {label!r}")
    return text[len(label):]


def shown(value) -> str:
    return "".join("".join(glyph.char for glyph in slot.values() if glyph.active)
                   for slot in value.glyph_slots)


def px_per_unit() -> float:
    return config.pixel_width / config.frame_width


def channel_spread(rgb) -> int:
    """(max - min) of a colour given as '#RRGGBB' or an RGB triple."""
    channels = np.array(
        [int(str(rgb).lstrip("#")[k:k + 2], 16) for k in (0, 2, 4)] if isinstance(rgb, str)
        else list(rgb),
        dtype=float,
    )
    return int(round(float(channels.max() - channels.min())))


def composite_on_white(hex_color: str, alpha: float) -> np.ndarray:
    """What the wash actually paints on the shared white base."""
    return (1.0 - alpha) * 255.0 + alpha * np.array(
        [int(hex_color.lstrip("#")[k:k + 2], 16) for k in (0, 2, 4)], dtype=float
    )


def frame_times() -> np.ndarray:
    elapsed = np.arange(int(round(scene.S_MOVE * config.frame_rate))) / config.frame_rate
    return np.array([scene.system_time_at(float(s)) for s in elapsed])




def max_polyline_deviation(points: np.ndarray, t_end: float) -> float:
    dense = np.linspace(0.0, t_end, 2001)
    worst = 0.0
    for tau in dense:
        reference = scene.state_at(float(tau))
        start = points[:-1]
        direction = points[1:] - start
        along = np.clip(np.sum((reference - start) * direction, axis=1) /
                        np.sum(direction * direction, axis=1), 0.0, 1.0)
        gap = np.min(np.linalg.norm(reference - (start + along[:, None] * direction), axis=1))
        worst = max(worst, float(gap))
    return worst


class DynamicContourTests(unittest.TestCase):
    def test_the_only_lyapunov_line_is_the_dynamic_boundary(self) -> None:
        for t in (0.0, 5.25, scene.T_END):
            boundary = scene.Lyapunov2D._surface_mobject(t)
            self.assertEqual(len(boundary), 2)
            glow, contour = boundary
            self.assertAlmostEqual(contour.width / 2, scene.boundary_radius_at(t), places=9)
            self.assertAlmostEqual(glow.width / 2, scene.boundary_radius_at(t), places=9)
            self.assertEqual(contour.get_stroke_color().to_hex(), C_CURVE_HEX)
        for obsolete in ("REFERENCE_LEVELS", "level_crossing_time", "reference_level_reveal",
                         "reference_level_feedback", "reference_level_label"):
            self.assertFalse(hasattr(scene, obsolete), obsolete)
        self.assertFalse(hasattr(scene.Lyapunov2D, "_reference_levels"))
        self.assertFalse(hasattr(scene.Lyapunov2D, "_update_reference_level"))


class ExteriorShadeTests(unittest.TestCase):
    """The exterior shadow, and the white base it is the only departure from.

    Both sides of the boundary stand on the one white canvas; the single
    difference is a translucent, low-saturation wash outside the dynamic
    boundary.  These are object-level contracts, so they stay independent of
    any rendering; the pixel version lives in ``RenderedExteriorShadeTests``.
    """

    def test_the_canonical_base_is_white_on_both_sides_of_the_boundary(self) -> None:
        """One shared white canvas: the camera colour is the base everywhere."""
        self.assertEqual(config.background_color.to_hex(), "#FFFFFF")

    def test_shade_is_full_frame_exterior_annulus_following_the_dynamic_boundary(self) -> None:
        shade = scene.Lyapunov2D._shade_mobject(7.0)
        self.assertAlmostEqual(shade.get_fill_opacity(), scene.SHADE_OPACITY, places=9)
        self.assertAlmostEqual(shade.inner_radius, scene.boundary_radius_at(7.0), places=9)
        self.assertGreater(shade.outer_radius, np.hypot(config.frame_width / 2,
                           config.frame_width * config.pixel_height / config.pixel_width / 2))
        self.assertLess(shade.z_index, scene.Z_FIELD)

    def test_shade_uses_a_dedicated_muted_low_saturation_tint(self) -> None:
        """The wash is its own token, not the gold of the boundary curve."""
        self.assertTrue(hasattr(scene, "C_SHADE"), "the shade needs its own colour token")
        self.assertNotEqual(scene.C_SHADE, scene.C_CURVE,
                            "the boundary colour is a different job from the exterior wash")
        self.assertNotEqual(scene.C_SHADE, scene.C_FIELD)
        shade = scene.Lyapunov2D._shade_mobject(7.0)
        self.assertEqual(shade.get_fill_color().to_hex(), scene.C_SHADE)
        spread = channel_spread(scene.C_SHADE)
        self.assertLessEqual(spread / 255.0, 0.12,
                             f"the wash is not low-saturation enough: spread {spread}/255")

    def test_shade_is_translucent_and_the_composite_stays_a_low_saturation_shadow(self) -> None:
        """Translucency, not opacity: white has to read through the wash."""
        alpha = scene.SHADE_OPACITY
        self.assertGreater(alpha, 0.0)
        self.assertLess(alpha, 0.35, "the wash must stay translucent, never an opaque fill")
        composite = composite_on_white(scene.C_SHADE, alpha)
        self.assertGreaterEqual(255 - int(composite.min()), 6,
                                "the exterior shadow has to stay visible on a classroom screen")
        self.assertLessEqual(255 - int(composite.max()), 45, "the shadow must stay subdued")
        self.assertLessEqual(channel_spread(composite) / 255.0, 0.06,
                             f"the composite exterior is not a low-saturation shadow: {composite}")

    def test_shade_leaves_the_interior_unfilled(self) -> None:
        """The wash is a ring with a hole: nothing inside the boundary is painted."""
        for t in (0.0, 6.0, scene.T_END):
            shade = scene.Lyapunov2D._shade_mobject(t)
            boundary = scene.boundary_radius_at(float(t))
            self.assertIsInstance(shade, scene.Annulus,
                                  "the exterior wash must be an annulus, not a disc")
            self.assertGreaterEqual(shade.inner_radius, boundary,
                                    f"t={t}: the wash would reach into the interior")
            self.assertEqual(float(shade.get_stroke_opacity()), 0.0,
                             "the wash adds no stroke, so no dark rim is drawn")


# ---------------------------------------------------------------------------
# The Lyapunov function is V=x1^2+x2^2; the boundary level is V_edge(t), not V(x(t)).
# ---------------------------------------------------------------------------
class LevelSetTests(unittest.TestCase):
    """Unchanged V=|x|^2; the boundary is |x(t)|+0.22, not through the state."""

    def test_v_is_the_unscaled_quadratic_form(self) -> None:
        for t in TIMES[::25]:
            x_1, x_2 = scene.state_at(float(t))[:2]
            self.assertAlmostEqual(scene.v_at(float(t)), x_1 * x_1 + x_2 * x_2, places=12)
            self.assertAlmostEqual(
                scene.v_at(float(t)), scene.radius_at(float(t)) ** 2, places=12
            )

    def test_vdot_is_minus_two_alpha_v(self) -> None:
        """Vdot = -2*alpha*V holds for the unscaled V, checked two ways."""
        h = 1.0e-4
        for t in np.linspace(0.5, scene.T_END - 0.5, 41):
            t = float(t)
            derivative = (scene.v_at(t + h) - scene.v_at(t - h)) / (2.0 * h)
            self.assertAlmostEqual(derivative, -2.0 * scene.ALPHA * scene.v_at(t), places=6)
            self.assertAlmostEqual(
                scene.v_at(t + h) / scene.v_at(t), np.exp(-2.0 * scene.ALPHA * h), places=12
            )
        self.assertLess(scene.v_at(scene.T_END), scene.v_at(0.0), "V has to decrease")

    def test_no_level_factor_survives(self) -> None:
        """The user's own V is the level: no c(t), no factor in front of it."""
        for name in ("LEVEL_FACTOR", "level_factor", "C_FACTOR", "SLACK_BASE", "slack_at"):
            self.assertFalse(hasattr(scene, name), f"{name} should not exist")

    def test_boundary_level_uses_clearance_around_the_state(self) -> None:
        for t in TIMES[::25]:
            t = float(t)
            self.assertAlmostEqual(
                scene.boundary_v_at(t), (np.sqrt(scene.v_at(t)) + 0.22) ** 2, places=12
            )
            self.assertGreater(scene.boundary_v_at(t), scene.v_at(t))

    def test_boundary_radius_solves_the_drawn_level(self) -> None:
        for t in TIMES[::25]:
            self.assertAlmostEqual(
                scene.boundary_radius_at(float(t)) ** 2, scene.boundary_v_at(float(t)), places=10
            )

    def test_boundary_radius_exceeds_marker_footprint_by_clearance(self) -> None:
        gap = np.asarray(scene.boundary_radius_at(TIMES)) - np.asarray(scene.radius_at(TIMES))
        np.testing.assert_allclose(gap, 0.22, rtol=0.0, atol=1e-12)
        self.assertGreater(float(gap.min()), scene.R_DOT)

    def test_boundary_remains_outside_state_and_contracts_monotonically(self) -> None:
        radii = np.array([scene.boundary_radius_at(float(t)) for t in TIMES])
        levels = np.array([scene.boundary_v_at(float(t)) for t in TIMES])
        self.assertTrue(bool(np.all(np.diff(radii) < 0.0)), "R_b(t) must decrease everywhere")
        self.assertTrue(bool(np.all(np.diff(levels) < 0.0)), "V_b(t) must decrease everywhere")
        self.assertAlmostEqual(scene.boundary_radius_at(0.0), scene.R0 + 0.22, places=12)
        self.assertAlmostEqual(
            scene.boundary_radius_at(scene.T_END),
            scene.R0 * np.exp(-scene.ALPHA * scene.T_END) + 0.22,
            places=12,
        )


# Local direction arrow
class LocalArrowTests(unittest.TestCase):
    def test_local_arrow_starts_at_state_and_tracks_the_real_vector_field(self) -> None:
        for t in (0.0, 2.5, scene.T_END / 2, scene.T_END):
            arrow = scene.Lyapunov2D._local_descent_arrow_for_time(t)
            np.testing.assert_allclose(arrow.get_start(), scene.state_at(t), rtol=0, atol=1e-12)
            direction = arrow.get_end() - arrow.get_start()
            field = scene.field_at(scene.state_at(t))
            self.assertGreater(np.dot(direction[:2], field[:2]) /
                               (np.linalg.norm(direction[:2]) * np.linalg.norm(field[:2])), .999999)
            self.assertGreater(scene.Lyapunov2D._dot_mobject(t).z_index, arrow.z_index)

# ---------------------------------------------------------------------------
class SurfaceGeometryTests(unittest.TestCase):
    def test_dynamic_contour_is_the_only_level_line(self) -> None:
        for t in SAMPLES[::4]:
            glow, contour = scene.Lyapunov2D._surface_mobject(float(t))
            self.assertEqual(contour.get_stroke_color().to_hex(), C_CURVE_HEX)
            self.assertAlmostEqual(contour.width / 2, scene.boundary_radius_at(float(t)), places=9)
            self.assertAlmostEqual(glow.width / 2, scene.boundary_radius_at(float(t)), places=9)
            self.assertLess(glow.z_index, contour.z_index)
        self.assertFalse(hasattr(scene, "REFERENCE_LEVELS"))
        self.assertFalse(hasattr(scene.Lyapunov2D, "_reference_levels"))




# ---------------------------------------------------------------------------
# The widest the curve ever gets is the opening one; it has to fit the frame
# ---------------------------------------------------------------------------
class FrameLayoutTests(unittest.TestCase):
    """The opening contour -- the widest one -- must fit, with its glow."""

    def test_opening_contour_and_its_glow_fit_inside_the_frame(self) -> None:
        half_w = config.frame_width / 2
        half_h = config.frame_width * config.pixel_height / config.pixel_width / 2
        margin = 0.10
        # Manim paints stroke_width * pixel_width / 1080 pixels wide
        glow_half = 0.5 * scene.W_CURVE_GLOW * config.frame_width / 1080.0
        for t in TIMES[::200]:
            outer = scene.boundary_radius_at(float(t)) + glow_half
            self.assertLess(outer, half_w - margin, f"contour leaves the frame at t={t}")
            self.assertLess(outer, half_h - margin, f"contour leaves the frame at t={t}")

    def test_axis_ranges_stay_symmetric_about_the_origin(self) -> None:
        """Concentricity: Axes centres itself on the midpoint of each range."""
        self.assertAlmostEqual(scene.X_RANGE[0], -scene.X_RANGE[1], places=12)
        self.assertAlmostEqual(scene.Y_RANGE[0], -scene.Y_RANGE[1], places=12)

    def test_axes_bracket_the_opening_contour(self) -> None:
        """The opening curve has to stay inside the arrow tips of both axes."""
        opening = scene.boundary_radius_at(0.0)
        self.assertGreater(scene.X_RANGE[1] + scene.AXIS_TIP_WIDTH, opening)
        self.assertGreater(scene.Y_RANGE[1] + scene.AXIS_TIP_WIDTH, opening)
        half_h = config.frame_width * config.pixel_height / config.pixel_width / 2
        self.assertLess(scene.Y_RANGE[1] + scene.AXIS_TIP_WIDTH, half_h - 0.10)
        half_w = config.frame_width / 2
        self.assertLess(scene.X_RANGE[1] + scene.AXIS_TIP_WIDTH, half_w - 0.10)

    def test_axis_name_labels_stay_inside_the_frame(self) -> None:
        half_w = config.frame_width / 2
        half_h = config.frame_width * config.pixel_height / config.pixel_width / 2
        plane = scene.Lyapunov2D._plane()
        for member in plane:
            for direction in (scene.ORIGIN, UP, DOWN, LEFT, RIGHT):
                point = np.array(member.get_corner(direction))[:2]
                self.assertLessEqual(abs(point[0]), half_w - 0.05)
                self.assertLessEqual(abs(point[1]), half_h - 0.05)


# ---------------------------------------------------------------------------
# The background flow field: streamlines of the ACTUAL system f, not -grad V
# ---------------------------------------------------------------------------
def pieces_of(group) -> list:
    """The fixed streamline pieces a built field group actually contains."""
    return [member for member in group.family_members_with_points()
            if isinstance(member, scene.FieldPiece)]


def lines_of(group) -> list:
    """The distinct streamlines behind a built field group, in drawing order."""
    seen, lines = set(), []
    for piece in pieces_of(group):
        if id(piece.line) not in seen:
            seen.add(id(piece.line))
            lines.append(piece.line)
    return lines


def closed_form_solution(seed: np.ndarray, tau) -> np.ndarray:
    """The exact solution of this system from `seed`, at the times `tau`.

    Written out here, from ALPHA/OMEGA alone, so the drawn geometry is compared
    against the model and never against the code that drew it.
    """
    tau = np.atleast_1d(np.asarray(tau, dtype=float))
    radius = float(np.hypot(seed[0], seed[1])) * np.exp(-scene.ALPHA * tau)
    angle = scene.OMEGA * tau + float(np.arctan2(seed[1], seed[0]))
    return np.stack([radius * np.cos(angle), radius * np.sin(angle), np.zeros_like(angle)], axis=1)


class FlowingFieldTests(unittest.TestCase):
    """Curved streamlines of f(x1,x2) = (-alpha*x1-omega*x2, omega*x1-alpha*x2).

    The geometry is integrated from ``f`` once and then frozen; only a soft
    brightness band moves along it, downstream, at the local ``|f|``.
    """

    @staticmethod
    def panel() -> "scene.VGroup":
        from manim import ValueTracker

        return scene.Lyapunov2D._readout(ValueTracker(0.0))

    @classmethod
    def field_group(cls) -> "scene.VGroup":
        return scene.Lyapunov2D._vector_field(cls.panel())

    # -- f itself ----------------------------------------------------------
    def test_field_vector_is_the_closed_form_of_the_system(self) -> None:
        for x_1, x_2 in ((1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (-1.0, 0.5), (2.0, -1.5), (-2.5, -2.0)):
            point = np.array([x_1, x_2, 0.0])
            expected = np.array(
                [
                    -scene.ALPHA * x_1 - scene.OMEGA * x_2,
                    scene.OMEGA * x_1 - scene.ALPHA * x_2,
                    0.0,
                ]
            )
            actual = np.asarray(scene.field_at(point), dtype=float)
            self.assertTrue(np.allclose(actual, expected, atol=1e-12), f"at ({x_1},{x_2})")
            # the field is exactly what differentiates the closed-form solution
            h = 1.0e-6
            step = (scene.state_at(0.7 + h) - scene.state_at(0.7 - h)) / (2.0 * h)
            self.assertTrue(np.allclose(scene.field_at(scene.state_at(0.7)), step, atol=1e-6))

    def test_field_is_not_the_negative_gradient_of_v(self) -> None:
        """-grad V is radial; the real field leans on omega and must not look like it."""
        for x_1, x_2 in ((1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (2.0, -1.0), (-1.5, 2.0)):
            point = np.array([x_1, x_2, 0.0])
            flow = np.asarray(scene.field_at(point), dtype=float)
            descent = -2.0 * point  # -grad V for V = |x|^2
            cosine = float(
                np.dot(flow, descent) / (np.linalg.norm(flow) * np.linalg.norm(descent))
            )
            self.assertGreater(cosine, 0.0, "f leans the same way as the descent, not against it")
            self.assertLess(cosine, 0.5, "but nowhere near it")
            cross = flow[0] * point[1] - flow[1] * point[0]  # signed area of the pair
            radial = float(np.abs(cross) / (np.linalg.norm(flow) * np.linalg.norm(point)))
            self.assertGreater(radial, 0.5, "the field must not be radial")

    # -- the geometry, integrated from f and then frozen --------------------
    def test_streamlines_are_integral_curves_of_the_actual_system(self) -> None:
        """Every drawn piece of every line runs downstream along f."""
        lines = scene.field_streamlines(self.panel())
        self.assertGreater(len(lines), 0)
        for line in lines:
            points = np.asarray(line.points, dtype=float)
            runs = points[1:] - points[:-1]
            middle = 0.5 * (points[1:] + points[:-1])
            for run, point in zip(runs, middle):
                flow = np.asarray(scene.field_at(point), dtype=float)
                cosine = float(np.dot(run, flow) / (np.linalg.norm(run) * np.linalg.norm(flow)))
                self.assertGreater(
                    cosine, 0.98, f"a piece at {point[:2]} does not follow f (cos={cosine})"
                )

    def test_streamline_geometry_is_the_exact_solution_of_the_same_system(self) -> None:
        """Each drawn vertex is a point of the closed form started at its seed.

        Solving the model for the system time that reaches a drawn radius gives
        the exact position of that vertex, so the comparison pins the *whole*
        streamline against the model rather than against the drawing code.  The
        budget is the chord error of the drawn polyline (FIELD_SAGITTA) plus the
        RK4 error of the integration, both far below 0.02 scene units.
        """
        budget = 4.0 * scene.FIELD_SAGITTA + 0.01
        for line in scene.field_streamlines(self.panel()):
            seed_radius = float(np.hypot(line.seed[0], line.seed[1]))
            for point in np.asarray(line.points, dtype=float):
                radius = float(np.hypot(point[0], point[1]))
                tau = -np.log(radius / seed_radius) / scene.ALPHA
                expected = closed_form_solution(line.seed, float(tau))[0]
                self.assertLess(
                    float(np.linalg.norm(point - expected)), budget,
                    f"a vertex at {point[:2]} is off the exact streamline",
                )

    def test_streamlines_actually_curve_instead_of_pointing(self) -> None:
        """A streamline turns all the way round the origin; a short arrow does not."""
        for line in scene.field_streamlines(self.panel()):
            points = np.asarray(line.points, dtype=float)
            runs = points[1:] - points[:-1]
            norms = np.linalg.norm(runs, axis=1)
            cosines = np.clip(
                (runs[:-1] * runs[1:]).sum(axis=1) / (norms[:-1] * norms[1:]), -1.0, 1.0
            )
            turning = float(np.sum(np.arccos(cosines)))
            self.assertGreater(
                turning, 0.75,
                f"a streamline that only turns {turning:.3f} rad is not a curve",
            )

    def test_the_field_draws_lines_and_not_arrows_or_particles(self) -> None:
        pieces = pieces_of(self.field_group())
        self.assertGreater(len(pieces), 0)
        for member in self.field_group().family_members_with_points():
            self.assertNotIsInstance(member, scene.Arrow)
            self.assertNotIsInstance(member, (scene.Dot, scene.Circle, scene.Arrow))
        for piece in pieces:
            self.assertIsInstance(piece, scene.Line)
            self.assertEqual(float(piece.get_fill_opacity()), 0.0, "a stroke, never a blob")

    def test_field_geometry_never_moves_while_the_brightness_does(self) -> None:
        """Fixed geometry, fixed topology, changing brightness -- no translation."""
        group = self.field_group()
        before = [np.array(piece.get_points()) for piece in pieces_of(group)]
        count = len(before)
        scene.advance_field(group, 0.0)
        at_zero = [float(piece.get_stroke_opacity()) for piece in pieces_of(group)]
        scene.advance_field(group, scene.T_END)
        after = [np.array(piece.get_points()) for piece in pieces_of(group)]
        at_end = [float(piece.get_stroke_opacity()) for piece in pieces_of(group)]

        self.assertEqual(len(after), count, "the field must keep one fixed topology")
        for index, (first, second) in enumerate(zip(before, after)):
            self.assertTrue(np.array_equal(first, second), f"piece {index} moved")
        difference = np.abs(np.array(at_end) - np.array(at_zero))
        self.assertGreater(
            float(difference.max()), 0.05, "the band has to change the picture, not sit still"
        )

    # -- the band that travels along the frozen lines -----------------------
    def test_streamlines_precompute_local_travel_time_and_band_speed(self) -> None:
        """A crest obeys ds/dt=|f| everywhere along every fixed line."""
        lines = scene.field_streamlines(self.panel())
        step = 1.0e-3
        checked = 0
        for line in lines[:8]:
            self.assertTrue(
                hasattr(line, "travel_time"),
                "fixed streamline data must include its cumulative local travel-time coordinate",
            )
            for fraction in (0.15, 0.5, 0.85):
                arc = fraction * line.length
                tau = scene.field_travel_time(line, arc)
                for label in (-2, -1, 0, 1, 2):
                    time_value = tau - line.phase - label * scene.FIELD_BAND_TRAVEL_TIME
                    if time_value < 0.0:
                        continue
                    before = scene.field_crest_arc_length(line, time_value, label)
                    after = scene.field_crest_arc_length(line, time_value + step, label)
                    self.assertAlmostEqual(before, arc, delta=1.0e-4)
                    local_speed = float(
                        np.linalg.norm(scene.field_at(scene.field_point_at(line, before)))
                    )
                    crest_speed = (after - before) / step
                    self.assertGreater(crest_speed, 0.0, "bands must move downstream")
                    self.assertAlmostEqual(
                        crest_speed,
                        local_speed,
                        delta=0.03 * local_speed,
                        msg=f"crest speed {crest_speed:.4f} differs from local |f|={local_speed:.4f}",
                    )
                    checked += 1
        self.assertGreaterEqual(checked, 30)

    def test_travel_time_spacing_prevents_late_time_stall(self) -> None:
        """Every line still carries a band at the end with speed tied to local |f|."""
        step = 1.0e-3
        for line in scene.field_streamlines(self.panel())[:8]:
            self.assertTrue(
                hasattr(line, "travel_span"),
                "each streamline must precompute its travel-time span",
            )
            self.assertGreaterEqual(
                line.travel_span,
                scene.FIELD_BAND_TRAVEL_TIME,
                "each line must cover at least one full band period",
            )
            self.assertTrue(hasattr(line, "travel_time"))
            arc = 0.1 * line.length
            tau = scene.field_travel_time(line, arc)
            label = int(round((tau - scene.T_END - line.phase) / scene.FIELD_BAND_TRAVEL_TIME))
            time_value = tau - line.phase - label * scene.FIELD_BAND_TRAVEL_TIME
            if time_value > scene.T_END:
                label += 1
                time_value = tau - line.phase - label * scene.FIELD_BAND_TRAVEL_TIME
            if time_value < scene.T_END - scene.FIELD_BAND_TRAVEL_TIME:
                label -= 1
                time_value = tau - line.phase - label * scene.FIELD_BAND_TRAVEL_TIME
            self.assertGreaterEqual(time_value, scene.T_END - scene.FIELD_BAND_TRAVEL_TIME)
            self.assertLessEqual(time_value, scene.T_END)
            before = scene.field_crest_arc_length(line, time_value, label)
            after = scene.field_crest_arc_length(line, time_value + step, label)
            local_speed = float(
                np.linalg.norm(scene.field_at(scene.field_point_at(line, before)))
            )
            crest_speed = (after - before) / step
            self.assertGreater(crest_speed, 0.5 * local_speed, "late-time flow must not stall")
            self.assertAlmostEqual(crest_speed, local_speed, delta=0.03 * local_speed)

    def test_travel_time_coordinate_is_monotone_and_uses_local_flow(self) -> None:
        """Stored tau(s) integrates ds/|f| on the actual streamline geometry."""
        for line in scene.field_streamlines(self.panel()):
            self.assertTrue(
                hasattr(line, "travel_time"),
                "each streamline must store cumulative travel time",
            )
            tau = np.asarray(line.travel_time, dtype=float)
            self.assertEqual(tau.shape, line.arc.shape)
            self.assertEqual(float(tau[0]), 0.0)
            self.assertTrue(bool(np.all(np.diff(tau) > 0.0)))
            expected_speed = np.linalg.norm(
                np.asarray([scene.field_at(point) for point in line.points]), axis=1
            )
            expected_dt = 0.5 * np.diff(line.arc) * (
                1.0 / expected_speed[:-1] + 1.0 / expected_speed[1:]
            )
            self.assertTrue(
                np.allclose(np.diff(tau), expected_dt, rtol=1.0e-10, atol=1.0e-12)
            )
            self.assertAlmostEqual(line.travel_span, float(tau[-1]))
    def test_local_speed_profile_is_continuous_at_piece_boundaries(self) -> None:
        """The interpolated travel coordinate has no speed jumps at vertices."""
        lines = scene.field_streamlines(self.panel())
        for line in lines[:6]:
            for index in (len(line.arc) // 3, 2 * len(line.arc) // 3):
                arc = float(line.arc[index])
                h = 1.0e-4 * min(
                    arc - float(line.arc[index - 1]),
                    float(line.arc[index + 1]) - arc,
                )
                left_speed = h / (
                    scene.field_travel_time(line, arc)
                    - scene.field_travel_time(line, arc - h)
                )
                right_speed = h / (
                    scene.field_travel_time(line, arc + h)
                    - scene.field_travel_time(line, arc)
                )
                self.assertAlmostEqual(
                    left_speed,
                    right_speed,
                    delta=0.002 * left_speed,
                    msg="the moving band may not jump in speed at a piece boundary",
                )


    def test_a_line_carries_a_downstream_traveling_band_at_every_time(self) -> None:
        """At each scene time, some band crest on the line is interior and moving."""
        step = 1.0e-3
        for line in scene.field_streamlines(self.panel())[:8]:
            for time_value in (0.0, 3.0, 9.0, scene.T_END - step):
                candidates = []
                for label in range(-32, 33):
                    arc = scene.field_crest_arc_length(line, time_value, label)
                    if 0.05 * line.length < arc < 0.95 * line.length:
                        candidates.append((label, arc))
                self.assertTrue(candidates, "the moving band must not leave a whole line blank")
                label, arc = candidates[0]
                following = scene.field_crest_arc_length(line, time_value + step, label)
                self.assertGreater(following, arc, "a band crest must never reverse or stop")

    def test_every_line_carries_its_own_phase_offset(self) -> None:
        lines = scene.field_streamlines(self.panel())
        phases = [scene.field_phase_offset(line) for line in lines]
        self.assertEqual(
            len(set(np.round(phases, 9))), len(lines), "no two lines may share a phase"
        )
        offsets = np.asarray(phases) % scene.FIELD_BAND_TRAVEL_TIME
        self.assertEqual(
            len(set(np.round(offsets, 9))),
            len(lines),
            "every line must shift the travel-time band phase",
        )
        self.assertGreater(
            float(np.ptp(offsets)), 0.2,
            "the lines must not pulse in sync",
        )

    def test_each_line_fades_in_and_out_at_its_drawn_ends(self) -> None:
        """The end of a drawn line has to taper away, not stop dead.

        The end piece is about FIELD_ARC_MAX long, so the smoothstep of
        FIELD_FADE has only barely started there: the drawn ends carry under a
        quarter of the interior ink, and the taper is monotone on both sides.
        """
        for line in scene.field_streamlines(self.panel()):
            middle = 0.5 * (line.arc[:-1] + line.arc[1:])
            envelope = scene.field_endpoint_envelope(middle, line.length)
            self.assertTrue(bool(np.all(envelope >= 0.0)) and bool(np.all(envelope <= 1.0 + 1e-12)))
            self.assertLess(float(envelope[0]), 0.25, "a line has to fade in at its first end")
            self.assertLess(float(envelope[-1]), 0.25, "a line has to fade out at its last end")
            self.assertAlmostEqual(float(envelope.max()), 1.0, places=12)
            peak = int(np.argmax(envelope))
            self.assertTrue(
                bool(np.all(np.diff(envelope[: peak + 1]) >= 0.0)),
                "the fade-in has to be monotone, so it cannot flicker",
            )
            self.assertTrue(
                bool(np.all(np.diff(envelope[peak:]) <= 0.0)),
                "the fade-out has to be monotone, so it cannot flicker",
            )

        group = self.field_group()
        scene.advance_field(group, 7.5)
        opacities = np.array([float(piece.get_stroke_opacity()) for piece in pieces_of(group)])
        self.assertLess(float(opacities.min()), 0.04, "the drawn ends must fade away")
        self.assertGreater(float(opacities.max()), 0.30, "the band has to be visible")

    def test_brightness_is_bounded_smooth_and_periodic_in_travel_time(self) -> None:
        for line in scene.field_streamlines(self.panel())[:6]:
            samples = np.linspace(0.0, line.length, 601)
            self.assertGreaterEqual(
                line.travel_span,
                scene.FIELD_BAND_TRAVEL_TIME,
                "line must span at least one band period",
            )
            for t_value in (0.0, 3.0, 12.0, scene.T_END):
                crest = scene.field_band_crest(line, samples, t_value)
                self.assertGreaterEqual(float(crest.min()), 0.0)
                self.assertLessEqual(float(crest.max()), 1.0 + 1e-12)
                self.assertGreater(
                    float(crest.max()), 0.9,
                    msg="the smooth profile must approach its crest",
                )
                self.assertTrue(
                    np.allclose(
                        crest,
                        scene.field_band_crest(
                            line, samples, t_value + scene.FIELD_BAND_TRAVEL_TIME
                        ),
                        atol=1e-12,
                    ),
                    "the moving train repeats every travel-time period",
                )
                self.assertLess(
                    float(np.abs(np.diff(crest)).max()), 0.2,
                    "the band must be a soft gradient, not a step",
                )
    def test_the_band_never_jumps_between_delivered_frames(self) -> None:
        """Frame-to-frame continuity at the delivered cadence, on every frame.

        Two things move, and both have to move gently: the ink, and the width of
        the stroke under the band.  A stroke that could gain half its own band
        range in one frame would have its edge leap across the pixel grid, which
        is what a flicker looks like in the raster.
        """
        times = frame_times()
        quietest, liveliest, widest = 1.0, 0.0, 0.0
        for line in scene.field_streamlines(self.panel())[:8]:
            frames = [scene.field_stroke_arrays(line, float(t)) for t in times]
            opacities = np.array([frame[1] for frame in frames])
            widths = np.array([frame[0] for frame in frames])
            steps = np.abs(np.diff(opacities, axis=0))
            quietest = min(quietest, float(steps.max()))
            liveliest = max(liveliest, float(steps.max()))
            widest = max(widest, float(np.abs(np.diff(widths, axis=0)).max()))
        self.assertGreater(
            quietest, 0.0,
            "every line has to be moving: brightness that never changes is not a flow",
        )
        self.assertLess(
            liveliest, 0.06,
            f"the band travelled {liveliest:.4f} of opacity in one delivered frame: a flicker",
        )
        self.assertLess(
            widest, 0.5 * scene.W_FIELD_BAND,
            f"the stroke gained {widest:.3f} of width in one delivered frame: its edge leaps",
        )

    def test_the_updater_writes_the_profile_onto_the_drawn_pieces(self) -> None:
        group = self.field_group()
        for t_value in (0.0, 7.5, scene.T_END):
            scene.advance_field(group, t_value)
            for piece in pieces_of(group)[:400]:
                arc, t = piece.arc_mid, float(t_value)
                self.assertAlmostEqual(
                    float(piece.get_stroke_opacity()), scene.field_opacity_at(piece.line, arc, t),
                    places=9,
                )
                self.assertAlmostEqual(
                    float(piece.get_stroke_width()), scene.field_width_at(piece.line, arc, t),
                    places=9,
                )

    # -- layout: sparse, clear of what has to be read -----------------------
    def test_seeds_are_deterministic_and_sparse(self) -> None:
        panel = self.panel()
        first = scene.field_seed_bases(panel)
        second = scene.field_seed_bases(panel)
        self.assertTrue(np.array_equal(first, second), "the field must not vary between calls")
        self.assertGreaterEqual(len(first), 10, "a flow field has to exist")
        self.assertLessEqual(len(first), 40, "and has to stay background furniture")

    def test_no_two_seeds_crowd_each_other(self) -> None:
        bases = scene.field_seed_bases(self.panel())
        gaps = np.array(
            [
                np.linalg.norm(first[:2] - second[:2])
                for index, first in enumerate(bases)
                for second in bases[index + 1 :]
            ]
        )
        self.assertGreater(float(gaps.min()), scene.FIELD_CLEAR_NEIGHBOUR)

    def test_seeds_stay_clear_of_the_panel_the_origin_and_the_orbit(self) -> None:
        panel = self.panel()
        left, right, bottom, top = scene.field_panel_box(panel)
        for base in scene.field_seed_bases(panel):
            x_1, x_2 = float(base[0]), float(base[1])
            outside_panel = (
                x_1 < left - scene.FIELD_CLEAR_PANEL
                or x_1 > right + scene.FIELD_CLEAR_PANEL
                or x_2 < bottom - scene.FIELD_CLEAR_PANEL
                or x_2 > top + scene.FIELD_CLEAR_PANEL
            )
            self.assertTrue(outside_panel, f"a seed sits on the panel at {base[:2]}")
            self.assertGreater(
                float(np.hypot(x_1, x_2)), scene.FIELD_CLEAR_ORIGIN,
                f"a seed crowds the equilibrium at {base[:2]}",
            )
            self.assertGreater(
                scene.distance_to_orbit(np.asarray(base, dtype=float)), scene.FIELD_CLEAR_ORBIT,
                f"a seed crowds the trajectory at {base[:2]}",
            )

    def test_streamlines_stay_clear_of_the_panel_the_origin_and_the_orbit(self) -> None:
        """No drawn point may sit on the live numbers, the equilibrium or the trail."""
        panel = self.panel()
        left, right, bottom, top = scene.field_panel_box(panel)
        half_w = config.frame_width / 2
        half_h = config.frame_width * config.pixel_height / config.pixel_width / 2
        for line in scene.field_streamlines(panel):
            for point in np.asarray(line.points, dtype=float):
                x_1, x_2 = float(point[0]), float(point[1])
                outside_panel = (
                    x_1 < left - scene.FIELD_CLEAR_PANEL
                    or x_1 > right + scene.FIELD_CLEAR_PANEL
                    or x_2 < bottom - scene.FIELD_CLEAR_PANEL
                    or x_2 > top + scene.FIELD_CLEAR_PANEL
                )
                self.assertTrue(outside_panel, f"the field runs through the panel at {point[:2]}")
                self.assertGreater(
                    float(np.hypot(x_1, x_2)), scene.FIELD_CLEAR_ORIGIN,
                    f"the field crowds the equilibrium at {point[:2]}",
                )
                self.assertGreater(
                    scene.distance_to_orbit(point), scene.FIELD_CLEAR_ORBIT,
                    f"the field crowds the trajectory at {point[:2]}",
                )
                self.assertLess(abs(x_1), half_w - 0.05, "the field leaves the frame")
                self.assertLess(abs(x_2), half_h - 0.05, "the field leaves the frame")

    def test_streamlines_have_a_fixed_topology_the_clock_never_touches(self) -> None:
        counts = {len(line.points) for line in scene.field_streamlines(self.panel())}
        self.assertGreater(len(counts), 1, "lines of different lengths are expected")
        group = self.field_group()
        scene.advance_field(group, 0.0)
        first = len(pieces_of(group))
        scene.advance_field(group, scene.T_END)
        self.assertEqual(len(pieces_of(group)), first)

    def test_field_is_subdued_and_stays_inside_the_frame(self) -> None:
        half_w = config.frame_width / 2
        half_h = config.frame_width * config.pixel_height / config.pixel_width / 2
        pieces = pieces_of(self.field_group())
        self.assertGreater(len(pieces), 0)
        for piece in pieces:
            self.assertEqual(piece.get_stroke_color().to_hex(), C_FIELD_HEX)
            self.assertGreaterEqual(float(piece.get_stroke_opacity()), 0.0)
            self.assertLessEqual(float(piece.get_stroke_opacity()), 0.55, "stays subdued")
            self.assertGreaterEqual(
                float(piece.get_stroke_width()), scene.W_FIELD_BASE - 1e-9
            )
            self.assertLessEqual(
                float(piece.get_stroke_width()), scene.W_FIELD_BASE + scene.W_FIELD_BAND + 1e-9
            )
            for point in piece.get_all_points():
                self.assertLess(abs(float(point[0])), half_w - 0.05, "the field leaves the frame")
                self.assertLess(abs(float(point[1])), half_h - 0.05, "the field leaves the frame")
        for t_value in (0.0, 9.0, scene.T_END):
            scene.advance_field(self.field_group(), t_value)
        worst = 0.0
        for t_value in np.linspace(0.0, scene.T_END, 25):
            group = self.field_group()
            scene.advance_field(group, float(t_value))
            worst = max(worst, max(float(p.get_stroke_opacity()) for p in pieces_of(group)))
        self.assertLessEqual(worst, 0.55, "the crest must stay subdued too")
        self.assertLessEqual(worst, scene.OP_FIELD_BASE + scene.OP_FIELD_BAND + 1e-9)

    def test_field_sits_behind_the_foreground(self) -> None:
        field = self.field_group()
        plane = scene.Lyapunov2D._plane()
        self.assertLess(float(field.z_index), float(plane.z_index))
        self.assertLess(float(field.z_index), float(scene.Lyapunov2D._history_mobject(5.0).z_index))
        self.assertLess(float(field.z_index), float(scene.Lyapunov2D._surface_mobject(5.0).z_index))
        self.assertLess(float(field.z_index), float(scene.Lyapunov2D._dot_mobject(5.0).z_index))

    def test_the_field_never_touches_the_single_clock_of_the_rest(self) -> None:
        """Only the band moves; the trajectory, contour and marker do not move either."""
        group = self.field_group()
        scene.advance_field(group, 0.0)
        field_at_zero = np.array([p.get_points() for p in pieces_of(group)])
        plane_before = np.array(scene.Lyapunov2D._plane().get_all_points())
        history_before = np.array(scene.Lyapunov2D._history_mobject(4.0).get_all_points())
        contour_before = np.array(scene.Lyapunov2D._surface_mobject(4.0).get_all_points())
        scene.advance_field(group, scene.T_END)
        self.assertTrue(
            np.array_equal(field_at_zero, np.array([p.get_points() for p in pieces_of(group)]))
        )
        self.assertTrue(np.array_equal(plane_before, np.array(scene.Lyapunov2D._plane().get_all_points())))
        self.assertTrue(
            np.array_equal(
                history_before, np.array(scene.Lyapunov2D._history_mobject(4.0).get_all_points())
            )
        )
        self.assertTrue(
            np.array_equal(
                contour_before, np.array(scene.Lyapunov2D._surface_mobject(4.0).get_all_points())
            )
        )


# ---------------------------------------------------------------------------
# The field as it is actually painted: visible, flowing, and not flickering
# ---------------------------------------------------------------------------
#: the frames the probe paints, and the system time each of them shows.  The
#: delivered video advances one frame per 30/1 s, i.e. by T_END/(S_MOVE*fps)
#: units of system time, and the probe animates its tracker over exactly that
#: many steps -- so the frame-to-frame differences below are the delivered ones.
FIELD_PROBE_FRAMES = 40
FIELD_PROBE_FPS = 30


def render_field_probe(frames: int = FIELD_PROBE_FRAMES) -> np.ndarray:
    """Paint the delivered field on its own and return the ink of every frame.

    The scene is the delivered one: the same ``_vector_field`` and the same
    ``field_updater`` that ``Lyapunov2D.construct`` installs, driven by a real
    ``ValueTracker`` at the delivered frame rate.  Only the foreground is left
    out, so every non-white pixel of these frames is field and nothing else --
    which is what makes a pixel-level statement about the field possible.
    """
    from PIL import Image
    from manim import ValueTracker, linear, tempconfig

    step = scene.T_END / (scene.S_MOVE * FIELD_PROBE_FPS)
    finish = step * (frames - 1)

    class _FieldProbe(scene.Scene):
        def construct(self) -> None:
            self.camera.background_color = WHITE
            tracker = ValueTracker(0.0)
            field = scene.Lyapunov2D._vector_field(scene.Lyapunov2D._readout(tracker))
            field.add_updater(scene.field_updater(tracker))
            self.add(field)
            self.play(
                tracker.animate.set_value(finish),
                run_time=(frames - 1) / FIELD_PROBE_FPS,
                rate_func=linear,
            )
            self.wait(1.0 / FIELD_PROBE_FPS)

    with tempfile.TemporaryDirectory(prefix="lyap2d-field-") as media:
        with tempconfig(
            {
                "media_dir": media,
                "format": "png-sequence",
                "frame_width": config.frame_width,
                "pixel_width": 240,
                "pixel_height": 180,
                "frame_rate": FIELD_PROBE_FPS,
                "background_color": WHITE,
            }
        ):
            _FieldProbe().render()
            paths = sorted(Path(media).rglob("*.png"))
            pictures = np.stack([np.array(Image.open(path).convert("RGB")) for path in paths])
    if pictures.shape[0] < frames:
        raise AssertionError(f"the field probe painted only {pictures.shape[0]} frames")
    return pictures


class RenderedFieldTests(unittest.TestCase):
    """The field is painted, it flows, and it never blinks -- on real pixels."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.pictures = render_field_probe()

    def test_the_field_is_painted_in_every_frame(self) -> None:
        ink = 255 - self.pictures.min(axis=3).astype(int)
        self.assertEqual(ink.shape[0], FIELD_PROBE_FRAMES)
        for index in range(ink.shape[0]):
            self.assertGreater(int(ink[index].max()), 8, f"frame {index} shows no field at all")
            self.assertGreater(int(ink[index].sum()), 2000, f"frame {index} is nearly empty")

    def test_the_painted_field_flows(self) -> None:
        """Consecutive delivered frames have to differ: the band has to move."""
        ink = 255 - self.pictures.min(axis=3).astype(int)
        steps = np.abs(np.diff(ink, axis=0))
        self.assertGreater(
            float(steps.max()), 1, "the field never changed: it is not flowing"
        )

    def test_the_painted_field_does_not_flicker(self) -> None:
        """No pixel may jump between band and background in one frame.

        The band amplitude is OP_FIELD_BAND of the field colour, so a hard blink
        would move a pixel by about that much of the peak ink; a band that
        travels at the local |f| moves it by a small fraction of it.
        """
        ink = 255 - self.pictures.min(axis=3).astype(int)
        steps = np.abs(np.diff(ink, axis=0))
        peak = float(ink.max())
        self.assertGreater(peak, 10.0, "the probe has to show a field at all")
        self.assertLessEqual(
            float(steps.max()), 0.35 * peak,
            f"a pixel changed by {steps.max()} of a peak ink of {peak:.0f} in one frame",
        )

    def test_the_painted_field_never_translates(self) -> None:
        """The picture stays put; only its brightness changes.

        A travelling band is a change of ink along a fixed line, so the
        ink-weighted centroid of the frame barely moves.  A field that translated
        its lines -- or slid its whole picture -- would move it by a visible
        fraction of the frame, so the bound below is orders away from that while
        still being tight against the measured drift.
        """
        ink = 255 - self.pictures.min(axis=3).astype(int)
        rows, columns = np.mgrid[0 : ink.shape[1], 0 : ink.shape[2]]
        centroids = []
        for frame in ink:
            total = float(frame.sum())
            centroids.append(
                (float((frame * columns).sum()) / total, float((frame * rows).sum()) / total)
            )
        centroids = np.array(centroids)
        spread = centroids.max(axis=0) - centroids.min(axis=0)
        self.assertLess(
            float(spread[0]), 0.03 * ink.shape[2],
            f"the painted field drifted {spread[0]:.2f} px sideways over the probe",
        )
        self.assertLess(
            float(spread[1]), 0.03 * ink.shape[1],
            f"the painted field drifted {spread[1]:.2f} px vertically over the probe",
        )




_PROBES: dict = {}


def render_probe() -> tuple:
    """Render the actual scene at reduced resolution for pixel assertions."""
    if _PROBES:
        return _PROBES["rendered"]
    from PIL import Image
    from manim import tempconfig
    frame_rate = 10
    compressed_move = 1.6
    pixel_width, pixel_height = 480, 360
    with tempfile.TemporaryDirectory(prefix="lyap2d-shade-") as media:
        with tempconfig({
            "media_dir": media, "format": "png-sequence",
            "frame_width": config.frame_width, "pixel_width": pixel_width,
            "pixel_height": pixel_height, "frame_rate": frame_rate,
            "background_color": WHITE,
        }):
            move, hold = scene.S_MOVE, scene.S_HOLD
            try:
                scene.S_MOVE, scene.S_HOLD = compressed_move, 0.4
                scene.Lyapunov2D().render()
                paths = sorted(Path(media).rglob("*.png"))
                times = np.array([scene.system_time_at(index / frame_rate)
                                  for index in range(len(paths))])
            finally:
                scene.S_MOVE, scene.S_HOLD = move, hold
            pictures = np.stack([np.array(Image.open(path).convert("RGB")) for path in paths])
    if len(pictures) < 8:
        raise AssertionError(f"the probe rendered only {len(pictures)} frames")
    _PROBES["rendered"] = pictures, times
    return _PROBES["rendered"]


class RenderedExteriorShadeTests(unittest.TestCase):
    """The white base and the exterior shadow, on real rendered pixels.

    The statistics are robust medians and ratios, because legal ink -- the
    axes, the trajectory, the flow streamlines and the state glow -- may sit on
    either side of the boundary; the base itself is what is being measured.
    """

    #: two pixels count as "dimmed by the wash" when white is 4..70 levels away in
#: every channel and the result stays near-neutral (spread <= 12).  The legal
#: cool-grey flow lines inside the boundary can match this signature too, which
#: is why the interior is judged against the exterior, not against zero.
    SHADOW_MIN_DROP = 4
    SHADOW_MAX_DROP = 70
    SHADOW_SPREAD = 12

    def frames_and_radii(self) -> tuple:
        pictures, times = render_probe()
        height, width = pictures.shape[1:3]
        units = config.frame_width / width
        x = (np.arange(width) - width / 2.0) * units
        y = (height / 2.0 - np.arange(height)) * units
        xx, yy = np.meshgrid(x, y)
        return pictures, times, xx, yy, np.hypot(xx, yy)

    def shadow_mask(self, pixels) -> np.ndarray:
        drop = 255 - pixels.min(axis=2)
        spread = pixels.max(axis=2) - pixels.min(axis=2)
        return ((drop >= self.SHADOW_MIN_DROP) & (drop <= self.SHADOW_MAX_DROP) &
                (spread <= self.SHADOW_SPREAD))

    def exterior_reference(self, pixels, xx, yy) -> np.ndarray:
        """The wash as the frame corners actually paint it, read off the render."""
        corners = (np.abs(xx) > 4.0) & (np.abs(yy) > 3.0)
        return np.median(pixels[corners], axis=0)

    def test_exterior_is_a_visible_low_saturation_shadow_of_white(self) -> None:
        """Outside the boundary the base is white dimmed by a muted tint."""
        pictures, times, _, _, radius = self.frames_and_radii()
        for index in (0, len(times) // 2, len(times) - 1):
            t_value = float(times[index])
            boundary = scene.boundary_radius_at(t_value)
            outside = (radius > boundary + 0.25) & (radius < 3.5)
            pixels = pictures[index].astype(int)
            self.assertGreater(int(outside.sum()), 1000, f"frame {index}: no exterior sampled")
            median = np.median(pixels[outside], axis=0)
            drop = 255 - median
            self.assertGreaterEqual(int(drop.min()), 6,
                                    f"frame {index}: the exterior shadow is invisible")
            self.assertLessEqual(int(drop.max()), 45,
                                 f"frame {index}: the exterior shadow is not subdued")
            self.assertLessEqual(channel_spread(median) / 255.0, 0.06,
                                 f"frame {index}: exterior is not low-saturation: {median}")

    def test_every_viewport_corner_is_tinted(self) -> None:
        """The wash reaches the corners, so it reads as a shadow, not a ring."""
        pictures, times, xx, yy, radius = self.frames_and_radii()
        for index in (0, len(times) // 2, len(times) - 1):
            boundary = scene.boundary_radius_at(float(times[index]))
            pixels = pictures[index].astype(int)
            corners = (np.abs(xx) > 4.0) & (np.abs(yy) > 3.0)
            self.assertTrue(bool((corners & (radius > boundary)).any()),
                            f"frame {index}: the sampled corners are inside the boundary")
            corner_median = self.exterior_reference(pixels, xx, yy)
            self.assertGreaterEqual(int(255 - corner_median.min()), 6,
                                    f"frame {index}: an unpainted corner breaks the shadow")
            self.assertLessEqual(channel_spread(corner_median) / 255.0, 0.06,
                                 f"frame {index}: corner tint is not low-saturation")

    def test_interior_base_is_the_same_white_as_the_canvas(self) -> None:
        """Inside the boundary the base is untouched white, glow and ink aside."""
        pictures, times, _, _, radius = self.frames_and_radii()
        sampled = 0
        for index in (0, len(times) // 2, len(times) - 1):
            t_value = float(times[index])
            boundary = scene.boundary_radius_at(t_value)
            # Sample the interior background only: outside the state glow, so
            # the shrinking interior still has background left to measure.
            glow = max(float(layer.width) / 2 for layer in scene.Lyapunov2D._glow_mobject(t_value))
            inside = (radius > glow + 0.08) & (radius < boundary - 0.10)
            if int(inside.sum()) < 400:
                continue  # a fully shrunken interior is all glow and ink
            sampled += 1
            pixels = pictures[index].astype(int)
            median = np.median(pixels[inside], axis=0)
            self.assertGreaterEqual(int(median.min()), 254,
                                    f"frame {index}: the interior base is not white: {median}")
            white = float((pixels[inside].min(axis=1) >= 248).mean())
            self.assertGreater(white, 0.60,
                               f"frame {index}: only {white:.2f} of the interior is white")
        self.assertGreaterEqual(sampled, 2, "too few interior samples were measurable")

    def test_the_interior_carries_none_of_the_exterior_wash(self) -> None:
        """The exterior base is dimmed all over; the interior base is not.

        A near-neutral dimming of the white base is what the wash does, and the
        cool-grey flow lines can produce the same signature where they run
        inside the boundary.  So the contract is the contrast between the two
        sides: the wash covers essentially the whole exterior, while the interior
        stays almost entirely undimmed white.
        """
        pictures, times, _, _, radius = self.frames_and_radii()
        measured = 0
        for index in (0, len(times) // 2, len(times) - 1):
            t_value = float(times[index])
            boundary = scene.boundary_radius_at(t_value)
            glow = max(float(layer.width) / 2 for layer in scene.Lyapunov2D._glow_mobject(t_value))
            inside = (radius > glow + 0.08) & (radius < boundary - 0.10)
            outside = (radius > boundary + 0.25) & (radius < 3.5)
            pixels = pictures[index].astype(int)
            shadow = self.shadow_mask(pixels)
            exterior = float(shadow[outside].mean())
            self.assertGreater(exterior, 0.60,
                               f"frame {index}: the wash does not cover the exterior")
            if int(inside.sum()) < 400:
                continue
            measured += 1
            interior = float(shadow[inside].mean())
            self.assertLess(interior, 0.25,
                            f"frame {index}: {interior:.2f} of the interior carries the wash")
            self.assertLess(interior, 0.35 * exterior,
                            f"frame {index}: interior {interior:.3f} vs exterior {exterior:.3f}")
        self.assertGreaterEqual(measured, 2, "too few interior samples were measurable")


# ---------------------------------------------------------------------------
# The state marker and its soft glow
# ---------------------------------------------------------------------------
class StateMarkerTests(unittest.TestCase):
    def test_marker_is_solid_state_colour_on_the_exact_state(self) -> None:
        for t in (0.0, 4.25, 11.0, scene.T_END):
            dot = scene.Lyapunov2D._dot_mobject(float(t))
            self.assertAlmostEqual(float(dot.get_fill_opacity()), 1.0, places=9)
            self.assertEqual(dot.get_fill_color().to_hex(), C_STATE_HEX)
            self.assertLess(float(np.linalg.norm(dot.get_center() - scene.state_at(float(t)))), 1e-9)

    def test_glow_is_two_or_three_translucent_soft_disks(self) -> None:
        self.assertIn(len(scene.GLOW_RADII), (2, 3))
        layers = scene.Lyapunov2D._glow_mobject(3.0)
        self.assertEqual(len(layers), len(scene.GLOW_RADII))
        radii = [float(layer.width) / 2 for layer in layers]
        opacities = [float(layer.get_fill_opacity()) for layer in layers]
        self.assertTrue(all(np.diff(radii) > 0.0), "glow disks must grow outwards")
        self.assertTrue(all(np.diff(opacities) < 0.0), "glow must fade outwards")
        for radius, opacity in zip(radii, opacities):
            self.assertGreater(radius, 0.0)
            self.assertGreater(opacity, 0.0)
            self.assertLessEqual(opacity, 0.45, "the glow stays restrained, never neon")
        for layer in layers:
            self.assertEqual(float(layer.get_stroke_opacity()), 0.0)
            self.assertLess(float(np.linalg.norm(layer.get_center() - scene.state_at(3.0))), 1e-9)

    def test_glow_is_restrained_over_the_whole_video(self) -> None:
        """No disk ever becomes a saturated blob."""
        for t in TIMES[::50]:
            for layer in scene.Lyapunov2D._glow_mobject(float(t)):
                self.assertLessEqual(float(layer.get_fill_opacity()), 0.45)

    def test_glow_intensity_is_smooth_and_falls_with_the_speed(self) -> None:
        times = np.linspace(0.0, scene.T_END, 801)
        strength = np.array([scene.glow_strength(float(t)) for t in times])
        self.assertTrue(bool(np.all(np.diff(strength) < 0.0)), "intensity must follow the speed")
        self.assertAlmostEqual(strength[0], 1.0, places=12)
        self.assertAlmostEqual(strength[-1], float(np.exp(-scene.ALPHA * scene.T_END)), places=12)
        self.assertLess(float(np.abs(np.diff(strength, 2)).max()), 1e-4, "not smooth enough")
        # the exact field speed is the only input
        for t in (0.0, 2.5, 13.0, scene.T_END):
            expected = float(np.hypot(scene.ALPHA, scene.OMEGA) * scene.radius_at(float(t)))
            self.assertAlmostEqual(scene.speed_at(float(t)), expected, places=12)

    def test_glow_does_not_flicker_frame_to_frame(self) -> None:
        radii = np.array(
            [[float(layer.width) for layer in scene.Lyapunov2D._glow_mobject(float(t))]
             for t in frame_times()]
        )
        per_frame = float(np.abs(np.diff(radii, axis=0)).max()) / px_per_unit()
        self.assertLess(per_frame, 0.25, "glow disks may not jump between frames")

    def test_marker_is_above_glow(self) -> None:
        dot = scene.Lyapunov2D._dot_mobject(0.0)
        glow = scene.Lyapunov2D._glow_mobject(0.0)
        self.assertGreater(dot.z_index, min(float(layer.z_index) for layer in glow))


# ---------------------------------------------------------------------------
# The trail: one low-opacity history plus a 2-unit gradient tail
# ---------------------------------------------------------------------------
class TrailTests(unittest.TestCase):
    def test_history_prefix_is_the_exact_past_trajectory(self) -> None:
        for t in (0.4, 5.0, 17.25):
            t = float(t)
            points = scene.history_points(t)
            self.assertLess(float(np.linalg.norm(points[0] - scene.state_at(0.0))), 1e-9)
            self.assertLess(float(np.linalg.norm(points[-1] - scene.state_at(t))), 1e-9)
            self.assertLess(max_polyline_deviation(points, t), 1.0 / px_per_unit())

    def test_rendered_history_spans_the_exact_past(self) -> None:
        t = 9.0
        prefix = scene.Lyapunov2D._history_mobject(t)
        self.assertEqual(len(prefix), 1)
        line = prefix[0]
        self.assertLess(float(np.linalg.norm(line.get_start() - scene.state_at(0.0))), 1e-6)
        self.assertLess(float(np.linalg.norm(line.get_end() - scene.state_at(t))), 1e-6)
        self.assertEqual(line.get_stroke_color().to_hex(), C_STATE_HEX)
        self.assertAlmostEqual(float(line.get_stroke_opacity()), scene.OP_HISTORY, places=9)
        self.assertAlmostEqual(float(line.get_stroke_width()), scene.W_HISTORY, places=9)

    def test_tail_window_is_two_units_of_system_time(self) -> None:
        self.assertAlmostEqual(scene.TAIL_WINDOW, 2.0, places=12)
        for t in (0.5, 2.0, 9.75, scene.T_END):
            start, end = scene.tail_time_bounds(float(t))
            self.assertAlmostEqual(end, float(t), places=12)
            self.assertAlmostEqual(start, max(0.0, float(t) - scene.TAIL_WINDOW), places=12)
            self.assertLessEqual(start, end)

    def test_tail_segments_are_exact_states_with_shared_endpoints(self) -> None:
        for t in (0.3, 2.0, 8.5, scene.T_END):
            times = scene.tail_segment_times(float(t))
            points = scene.tail_segment_points(float(t))
            self.assertEqual(len(times), scene.N_TAIL_SEGMENTS + 1)
            self.assertEqual(len(points), scene.N_TAIL_SEGMENTS)
            self.assertTrue(bool(np.all(np.diff(times) >= 0.0)), "the window is ordered oldest first")
            self.assertAlmostEqual(float(times[-1]), float(t), places=12)
            self.assertAlmostEqual(float(times[0]), max(0.0, float(t) - scene.TAIL_WINDOW), places=12)
            for index, block in enumerate(points):
                self.assertEqual(block.shape, (2, 3))
                self.assertLess(
                    float(np.linalg.norm(block[0] - scene.state_at(float(times[index])))), 1e-12
                )
                self.assertLess(
                    float(np.linalg.norm(block[1] - scene.state_at(float(times[index + 1])))), 1e-12
                )
            for index in range(1, len(points)):  # shared endpoints, no gaps
                self.assertLess(float(np.linalg.norm(points[index][0] - points[index - 1][1])), 1e-12)

    def test_tail_segment_count_is_fixed_at_every_time(self) -> None:
        for t in (0.0, 0.05, 1.0, 2.0, 7.0, 21.4, scene.T_END):
            self.assertEqual(len(scene.tail_segment_points(float(t))), scene.N_TAIL_SEGMENTS)
            self.assertEqual(len(scene.tail_segment_times(float(t))), scene.N_TAIL_SEGMENTS + 1)
            self.assertGreaterEqual(scene.N_TAIL_SEGMENTS, 16)

    def test_tail_gradient_is_monotone_in_the_segment_age(self) -> None:
        widths, opacities = scene.tail_widths(), scene.tail_opacities()
        self.assertEqual(len(widths), scene.N_TAIL_SEGMENTS)
        self.assertEqual(len(opacities), scene.N_TAIL_SEGMENTS)
        self.assertTrue(bool(np.all(np.diff(widths) > 0.0)), "thicker towards the state")
        self.assertTrue(bool(np.all(np.diff(opacities) > 0.0)), "brighter towards the state")
        self.assertGreater(widths[-1], widths[0])
        self.assertGreater(opacities[-1], opacities[0])
        self.assertAlmostEqual(float(widths[-1]), scene.W_TAIL_NEAR, places=9)
        self.assertAlmostEqual(float(widths[0]), scene.W_TAIL_FAR, places=9)
        self.assertAlmostEqual(float(opacities[-1]), scene.OP_TAIL_NEAR, places=9)
        self.assertAlmostEqual(float(opacities[0]), scene.OP_TAIL_FAR, places=9)
        self.assertAlmostEqual(float(opacities[-1]), 1.0, places=9)

    def test_tail_gradient_is_smooth_and_time_independent(self) -> None:
        """The profile is a function of age alone: no per-frame re-topology."""
        widths, opacities = scene.tail_widths(), scene.tail_opacities()
        ages = np.linspace(1.0, 0.0, scene.N_TAIL_SEGMENTS)
        for profile, near, far in (
            (widths, scene.W_TAIL_NEAR, scene.W_TAIL_FAR),
            (opacities, scene.OP_TAIL_NEAR, scene.OP_TAIL_FAR),
        ):
            expected = near + (far - near) * ages**scene.TAIL_GRADIENT_GAMMA
            self.assertTrue(bool(np.allclose(profile, expected, atol=1e-12)))
            # no single segment may jump: banding would read as flicker
            step = np.abs(np.diff(profile))
            self.assertLess(
                float(step.max()), 0.15 * float(profile[-1] - profile[0]), "gradient is banded"
            )
        for t in (0.1, 3.0, 12.0, scene.T_END):
            self.assertEqual(len(scene.tail_segment_points(float(t))), len(widths))

    def test_rendered_tail_uses_the_profile(self) -> None:
        t = 6.0
        tail = scene.Lyapunov2D._tail_mobject(t)
        self.assertEqual(len(tail), scene.N_TAIL_SEGMENTS)
        widths, opacities = scene.tail_widths(), scene.tail_opacities()
        for index, segment in enumerate(tail):
            self.assertAlmostEqual(float(segment.get_stroke_width()), float(widths[index]), places=9)
            self.assertAlmostEqual(float(segment.get_stroke_opacity()), float(opacities[index]), places=9)
            self.assertEqual(segment.get_stroke_color().to_hex(), C_STATE_HEX)

    def test_rendered_tail_endpoints_match_the_window(self) -> None:
        t = 15.0
        tail = scene.Lyapunov2D._tail_mobject(t)
        start, end = scene.tail_time_bounds(t)
        self.assertLess(
            float(np.linalg.norm(tail[0].get_start() - scene.state_at(start))), 1e-6
        )
        self.assertLess(float(np.linalg.norm(tail[-1].get_end() - scene.state_at(end))), 1e-6)

    def test_tail_length_follows_the_exact_speed_and_shrinks_late(self) -> None:
        """A 2-unit window in system time gets spatially shorter as the state slows."""
        # the closed form is cross-checked against the polyline the scene draws
        for t in (0.0, 5.0, 12.0, scene.T_END):
            times = np.linspace(max(0.0, t - scene.TAIL_WINDOW), t, 4001)
            sampled = np.array([scene.state_at(float(tau)) for tau in times])
            measured = float(np.sum(np.linalg.norm(np.diff(sampled, axis=0), axis=1)))
            self.assertAlmostEqual(scene.tail_length_at(t), measured, delta=1e-3)
        late = np.linspace(15.0, scene.T_END, 121)
        lengths = np.array([scene.tail_length_at(float(t)) for t in late])
        self.assertTrue(bool(np.all(np.diff(lengths) < 0.0)), "the tail must shorten late on")
        self.assertLess(lengths[-1], 0.5 * lengths[0])
        # the same 2 units of system time is ~15x longer at the first full window
        opening = scene.tail_length_at(scene.TAIL_WINDOW)
        self.assertGreater(opening, 2.0 * scene.tail_length_at(scene.T_END))
        self.assertLess(scene.tail_length_at(scene.T_END), 0.25 * opening)

    def test_tail_does_not_flicker_between_frames(self) -> None:
        times = frame_times()[::5]
        endpoints = np.array(
            [scene.tail_segment_points(float(t))[scene.N_TAIL_SEGMENTS // 2][0] for t in times]
        )
        steps = np.linalg.norm(np.diff(endpoints, axis=0), axis=1)
        self.assertLess(float(steps.max()) / px_per_unit(), 1.0, "mid-tail segments may not jump")


# ---------------------------------------------------------------------------
# The three live rows
# ---------------------------------------------------------------------------
class ReadoutTests(unittest.TestCase):
    def test_three_rows_carry_the_requested_labels(self) -> None:
        self.assertEqual(len(scene.READOUT_ROWS), 3)
        self.assertEqual(tuple(row[0] for row in scene.READOUT_ROWS), READOUT_LABELS)
        for t in SAMPLES[::8]:
            texts = scene.readout_text(float(t))
            self.assertEqual(len(texts), 3)
            for label, text in zip(READOUT_LABELS, texts):
                self.assertTrue(text.startswith(label), f"{text!r} lost its label")

    def test_no_level_row_is_left_in_the_panel(self) -> None:
        """The user asked for x1, x2 and V only -- no c(t) = 2V row."""
        for t in SAMPLES[::8]:
            joined = "".join(scene.readout_text(float(t)))
            self.assertNotIn("c(t)", joined)
        self.assertEqual(len(scene.readout_values(0.0)), 3)

    def test_row_values_match_the_closed_form(self) -> None:
        """x1, x2 and V(x(t)) -- to the last decimal."""
        for t in SAMPLES[::8]:
            t = float(t)
            x_1, x_2 = scene.state_at(t)[:2]
            v_state = x_1 * x_1 + x_2 * x_2
            expected = (x_1, x_2, v_state)
            texts = scene.readout_text(t)
            for (label, places, _), number, text in zip(scene.READOUT_ROWS, expected, texts):
                self.assertEqual(text, f"{label}{number:.{places}f}")
            for number, actual in zip(expected, scene.readout_values(t)):
                self.assertAlmostEqual(float(actual), float(number), places=12)

    def test_state_rows_go_negative_and_the_value_row_never_does(self) -> None:
        negative = [False, False]
        for t in TIMES[::10]:
            t = float(t)
            x_1, x_2 = scene.state_at(t)[:2]
            texts = scene.readout_text(t)
            negative[0] |= x_1 < 0.0
            negative[1] |= x_2 < 0.0
            for index in (0, 1):
                self.assertEqual(
                    value_text(READOUT_LABELS[index], texts[index]).startswith("-"),
                    x_1 < 0.0 if index == 0 else x_2 < 0.0,
                )
            self.assertNotIn("-", value_text(READOUT_LABELS[2], texts[2]))
            self.assertGreater(scene.v_at(t), 0.0)
        self.assertEqual(negative, [True, True], "both state components must go negative")

    def test_signed_rows_reserve_the_sign_slot_and_unsigned_rows_do_not(self) -> None:
        """A reserved slot keeps the digits still while the sign comes and goes."""
        self.assertEqual([bool(row[2]) for row in scene.READOUT_ROWS], [True, True, False])

    def test_unsigned_math_value_refuses_a_negative_value(self) -> None:
        """The panel leans on this: V(x(t)) is non-negative by model."""
        unsigned = scene.MathValue(0.0, 4, signed=False)
        with self.assertRaises(ValueError):
            unsigned.set_value(-1.0)
        signed = scene.MathValue(0.0, 4, signed=True)
        signed.set_value(-1.0)
        self.assertEqual(shown(signed), "-1.0000")
        signed.set_value(1.0)
        self.assertEqual(shown(signed), "1.0000")

    def test_math_value_rejects_a_value_of_a_different_width(self) -> None:
        """A row built from its widest value must never re-lay itself out."""
        value = scene.MathValue(14.58, 4, integer_digits=scene.integer_digits_of(14.58))
        self.assertEqual(value.digit_count, len("14.5800"))
        self.assertEqual(scene.integer_digits_of(14.58), 2)
        self.assertEqual(scene.integer_digits_of(9.058), 1)
        with self.assertRaises(ValueError):
            value.set_value(114.58)

    def test_math_value_keeps_its_width_when_a_whole_digit_is_lost(self) -> None:
        """A value falling 14.5800 -> 9.0580: the empty slot must hold its place."""
        value = scene.MathValue(14.58, 4, integer_digits=scene.integer_digits_of(14.58))
        width = float(value.width)
        value.set_value(9.058)
        self.assertEqual(value.text(9.058), " 9.0580")
        self.assertEqual(shown(value), "9.0580")
        self.assertAlmostEqual(float(value.width), width, places=9)

    def test_readout_group_shows_the_closed_form_at_every_row(self) -> None:
        from manim import ValueTracker

        tracker = ValueTracker(0.0)
        readout = scene.Lyapunov2D._readout(tracker)
        self.assertEqual(len(readout), len(READOUT_LABELS))
        for t in (0.0, 1.7, 4.0, 6.5, 9.0, 13.5, scene.T_END):
            tracker.set_value(float(t))
            readout.update()
            values = scene.readout_values(float(t))
            for row, number, (label, places, _) in zip(readout, values, scene.READOUT_ROWS):
                self.assertEqual(row[0].tex_string, label)
                self.assertAlmostEqual(float(row[1].num_decimal_places), float(places), places=9)
                self.assertEqual(shown(row[1]), f"{number:.{places}f}")

    def test_rows_keep_one_width_and_one_place_while_the_sign_flips(self) -> None:
        from manim import ValueTracker

        tracker = ValueTracker(0.0)
        readout = scene.Lyapunov2D._readout(tracker)
        widths = [float(row[1].width) for row in readout]
        heights = [float(row[1].height) for row in readout]
        places = [float(row[1].num_decimal_places) for row in readout]
        for t in np.linspace(0.0, scene.T_END, 97):
            tracker.set_value(float(t))
            readout.update()
            self.assertEqual([float(row[1].width) for row in readout], widths)
            self.assertEqual([float(row[1].height) for row in readout], heights)
            self.assertEqual([float(row[1].num_decimal_places) for row in readout], places)

    def test_axis_labels_are_kept(self) -> None:
        from manim import MathTex

        plane = scene.Lyapunov2D._plane()
        texts = [m for m in plane.submobjects if isinstance(m, MathTex)]
        self.assertEqual({m.tex_string for m in texts}, {"x_1", "x_2"})

    def test_panel_stays_inside_the_frame_and_clears_the_opening_contour(self) -> None:
        from manim import ValueTracker

        tracker = ValueTracker(0.0)
        readout = scene.Lyapunov2D._readout(tracker)
        half_w = config.frame_width / 2
        half_h = config.frame_width * config.pixel_height / config.pixel_width / 2
        opening = scene.boundary_radius_at(0.0)
        for row in readout:
            corners = np.array([row.get_corner(direction) for direction in CORNERS])
            self.assertGreater(float(corners[:, 0].min()), -half_w + 0.10)
            self.assertLess(float(corners[:, 0].max()), half_w - 0.10)
            self.assertGreater(float(corners[:, 1].min()), -half_h + 0.10)
            self.assertLess(float(corners[:, 1].max()), half_h - 0.10)
            nearest = float(
                np.min(np.linalg.norm(corners[:, :2] - np.array(scene.ORIGIN)[:2], axis=1))
            )
            self.assertGreater(
                nearest, opening, f"the panel must clear the opening contour ({nearest} <= {opening})"
            )


# ---------------------------------------------------------------------------
# Timeline
# ---------------------------------------------------------------------------
class TimelineTests(unittest.TestCase):
    def test_total_duration_and_hold(self) -> None:
        self.assertAlmostEqual(scene.S_MOVE, 28.5, places=9)
        self.assertAlmostEqual(scene.S_HOLD, 1.5, places=9)
        self.assertAlmostEqual(scene.S_MOVE + scene.S_HOLD, 30.0, places=9)
        self.assertEqual(round((scene.S_MOVE + scene.S_HOLD) * config.frame_rate), 900)

    def test_system_time_is_linear_over_the_motion_then_frozen(self) -> None:
        self.assertAlmostEqual(scene.system_time_at(0.0), 0.0, places=12)
        self.assertAlmostEqual(scene.system_time_at(scene.S_MOVE / 2), scene.T_END / 2, places=9)
        self.assertAlmostEqual(scene.system_time_at(scene.S_MOVE), scene.T_END, places=12)
        self.assertAlmostEqual(
            scene.system_time_at(scene.S_MOVE + scene.S_HOLD), scene.T_END, places=12
        )
        motion = np.array([scene.system_time_at(s) for s in np.linspace(0.0, scene.S_MOVE, 601)])
        self.assertTrue(bool(np.all(np.diff(motion) > 0.0)), "the clock may never stall")
        held = np.array(
            [scene.system_time_at(s) for s in np.linspace(scene.S_MOVE, 30.0, 61)]
        )
        self.assertTrue(bool(np.all(held == scene.T_END)), "the final frame must be frozen")

    def test_delivery_spec(self) -> None:
        entry = scene.film_utils.scene_export(MODULE_PATH, "Lyapunov2D")
        if entry.active() == entry.delivery:
            self.assertEqual((config.pixel_width, config.pixel_height, config.frame_rate),
                             (1440, 1080, 30))
            self.assertEqual(config.background_color.to_hex(), WHITE.to_hex())


if __name__ == "__main__":
    unittest.main(verbosity=2)