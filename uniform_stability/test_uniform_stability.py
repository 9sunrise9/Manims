"""Behavioural contract for the shared-orbit Duffing carrier and scene timeline."""

from __future__ import annotations

import numpy as np
import pytest
from manim import Rectangle, SurroundingRectangle, config, linear

import uniform_stability as U
from uniform_stability import (
    C_AXIS,
    C_DELTA,
    C_EPSILON,
    C_STATE,
    DELTA,
    DELTA_PROOF,
    EPSILON,
    FIELD_CURVE_ENERGIES,
    FILM_END,
    HOLD_RUN,
    MODEL_SCALE,
    MOTION_END,
    MOTION_RUN,
    MOTION_START,
    ORBIT_SEGMENTS,
    PHYSICAL_TIME_PER_SECOND,
    STATE_DOT_RADIUS,
    STATIC_RUN,
    T0_FIRST,
    T0_SECOND,
    TAU_END,
    UniformStability,
    Z0,
    elapsed_tau,
    energy,
    format_coordinate,
    global_time_at_video,
    history_span,
    rhs,
    state_at,
    video_second_of,
)


def build_scene() -> UniformStability:
    scene = UniformStability()
    scene.build()
    return scene



def advance(scene: UniformStability, t: float) -> None:
    """Move the one shared elapsed-time clock and refresh its dynamic geometry."""
    scene.tracker.set_value(t)
    scene.dynamic.update(0.0)


def test_duffing_exact_solution_has_its_rhs_derivative_and_conserves_energy():
    amplitude, t0, tau, step = 0.31, 0.7, 0.4, 1e-6
    z = state_at(t0, tau, amplitude)
    derivative = (state_at(t0, tau + step, amplitude) - z) / step
    assert np.allclose(derivative, rhs(t0 + tau, z), atol=2e-6)
    assert energy(z) == pytest.approx(energy([amplitude, 0.0]), abs=1e-12)


def test_energy_delta_formula_is_start_time_independent_and_implies_radius_bound():
    expected = np.sqrt((np.sqrt(1 + 4 * EPSILON**2) - 1) / 2)
    assert U.DELTA_PROOF == pytest.approx(expected)
    assert DELTA == 0.75 < U.DELTA_PROOF
    assert np.sqrt(DELTA**2 + DELTA**4) == pytest.approx(0.9375)
    assert 0.9375 < EPSILON
    for t0 in (T0_FIRST, T0_SECOND):
        for tau in np.linspace(0.0, TAU_END, 25):
            assert np.linalg.norm(state_at(t0, float(tau), float(Z0[0]))) < 0.9375


def test_one_elapsed_clock_and_start_times():
    assert T0_FIRST == 0.0
    assert T0_SECOND == pytest.approx(np.pi)
    assert global_time_at_video(0.0) == 0.0
    assert global_time_at_video(MOTION_START) == 0.0
    assert global_time_at_video(MOTION_END) == pytest.approx(TAU_END)
    assert global_time_at_video(FILM_END) == pytest.approx(TAU_END)
    assert video_second_of(np.pi) == pytest.approx(
        MOTION_START + np.pi / PHYSICAL_TIME_PER_SECOND
    )


def test_elapsed_time_and_causal_history_use_physical_time():
    assert elapsed_tau(0.0) == 0.0
    assert elapsed_tau(TAU_END) == pytest.approx(TAU_END)
    for tau in (0.0, 1.25, TAU_END):
        start, end = history_span(tau)
        assert start == 0.0 and end == pytest.approx(tau)
        assert end - start <= TAU_END


def test_scene_chart_and_origin_dot_are_centered_and_isotropic():
    scene = build_scene()
    assert scene.axes.x_axis.unit_size == pytest.approx(MODEL_SCALE)
    assert scene.axes.y_axis.unit_size == pytest.approx(MODEL_SCALE)
    center = scene.axes.c2p(0.0, 0.0)
    assert center == pytest.approx([0.0, 0.0, 0.0])
    assert scene.origin.get_center() == pytest.approx(center)
    assert scene.origin.radius == pytest.approx(0.055)
    assert scene.origin.get_color().to_hex().upper() == C_AXIS
    assert scene.origin.get_z_index() > scene.axes.get_z_index()


def test_axis_tips_remain_inside_frame_and_grid_is_present():
    scene = build_scene()
    half_width, half_height = config.frame_width / 2, config.frame_height / 2
    for axis in (scene.axes.x_axis, scene.axes.y_axis):
        end_val = axis.get_end()[0] if axis is scene.axes.x_axis else axis.get_end()[1]
        half = half_width if axis is scene.axes.x_axis else half_height
        assert 0 < end_val <= half
        assert half - end_val <= 0.25
        start_val = axis.get_start()[0] if axis is scene.axes.x_axis else axis.get_start()[1]
        assert -half <= start_val < 0
        assert half + start_val <= 0.25
        assert axis.has_tip(), "Axis must have positive-end tip"
        assert axis.has_start_tip(), "Axis must have negative-start tip"
    assert hasattr(scene, "grid")
    assert len(scene.grid) > 0
    assert hasattr(U, "GRID_STEP")


def test_both_cases_visible_from_first_frame():
    scene = build_scene()
    advance(scene, 0.0)
    centers = [view.dot.get_center() for view in scene.cases]
    assert centers[0] == pytest.approx(centers[1])
    assert centers[0] == pytest.approx(scene.axes.c2p(*Z0))
    for view in scene.cases:
        assert all(segment.get_stroke_opacity() == 0.0 for segment in view.segments)
        assert view.dot.get_fill_opacity() == pytest.approx(1.0)


def test_experiment_colors_are_shared_and_consistent():
    scene = build_scene()
    advance(scene, 0.5)
    case_a, case_b = scene.cases
    assert case_a.dot.get_color().to_hex().upper() == U.C_STATE.upper()
    assert case_a.tip.get_stroke_color().to_hex().upper() == U.C_STATE.upper()
    for segment in case_a.segments:
        assert segment.get_stroke_color().to_hex().upper() == U.C_STATE.upper()
    assert case_b.dot.get_color().to_hex().upper() == U.C_STATE.upper()
    assert case_b.tip.get_stroke_color().to_hex().upper() == U.C_STATE.upper()
    for segment in case_b.segments:
        assert segment.get_stroke_color().to_hex().upper() == U.C_STATE.upper()


def test_initial_markers_are_concentric_and_share_one_filled_style():
    scene = build_scene()
    advance(scene, 0.0)
    first, second = scene.cases
    assert first.dot.get_center() == pytest.approx(second.dot.get_center())
    assert first.dot.get_center() == pytest.approx(scene.axes.c2p(*Z0))
    for view in (first, second):
        assert type(view.dot) is type(first.dot)
        assert view.dot.radius == pytest.approx(STATE_DOT_RADIUS)
        assert view.dot.get_fill_opacity() == pytest.approx(1.0)
        assert view.dot.get_stroke_width() == pytest.approx(0.0)


def test_live_coordinate_labels_follow_the_same_exact_state():
    scene = build_scene()
    for t in (0.0, 0.8, 1.0, 2.0, 3.0, TAU_END):
        advance(scene, t)
        for view in scene.cases:
            state = state_at(view.t0, elapsed_tau(t), view.amplitude)
            assert view.readout.last == (
                format_coordinate(state[0]),
                format_coordinate(state[1]),
            )
            # The label stays inside the frame.
            assert view.label.get_left()[0] > -config.frame_width / 2.0
            assert view.label.get_right()[0] < config.frame_width / 2.0
            assert view.label.get_bottom()[1] > -config.frame_height / 2.0
            assert view.label.get_top()[1] < config.frame_height / 2.0
            # Exact marker adjacency: one gap past the marker edge, above
            # the dot for t0=0 and below it for t0=pi.
            assert view.label.get_left()[0] == pytest.approx(
                view.dot.get_right()[0] + U.LABEL_DOT_GAP
            )
            if view.t0 == T0_FIRST:
                assert view.label.get_bottom()[1] == pytest.approx(
                    view.dot.get_top()[1] + U.LABEL_DOT_GAP
                )
            else:
                assert view.label.get_top()[1] == pytest.approx(
                    view.dot.get_bottom()[1] - U.LABEL_DOT_GAP
                )
            # Coordinate-only label: the parenthesis template is the leftmost
            # element, so no identity text precedes the coordinates, and the
            # group holds exactly the template plus one glyph per slot.
            assert view.label.get_left()[0] == pytest.approx(
                view.label.submobjects[0].get_left()[0]
            )
            slot_count = sum(len(field) for field in U.LABEL_FIELD_ARGS)
            assert len(view.label.submobjects) == len(U.LABEL_TAIL) + slot_count
            # The label stays unbacked: no plate, no halo and no connector
            # are drawn behind the glyphs.
            assert not any(
                isinstance(mob, (Rectangle, SurroundingRectangle))
                for mob in view.label.get_family()
            )


def test_opening_labels_stay_apart_while_showing_the_same_coordinates():
    scene = build_scene()
    advance(scene, 0.0)
    first, second = scene.cases
    assert first.t0 == T0_FIRST and second.t0 == T0_SECOND
    # Both cases open on the same point with the same coordinates.
    assert first.dot.get_center() == pytest.approx(second.dot.get_center())
    assert first.readout.last == second.readout.last
    assert first.readout.last == (
        format_coordinate(float(Z0[0])),
        format_coordinate(float(Z0[1])),
    )
    # One label reads upper-right, the other lower-right of that point.
    assert first.label.get_bottom()[1] == pytest.approx(
        first.dot.get_top()[1] + U.LABEL_DOT_GAP
    )
    assert second.label.get_top()[1] == pytest.approx(
        second.dot.get_bottom()[1] - U.LABEL_DOT_GAP
    )
    assert first.label.get_left()[0] == pytest.approx(second.label.get_left()[0])
    # Disjoint vertical spans: the two labels cannot overlap.
    assert first.label.get_bottom()[1] > second.label.get_top()[1]


def test_polyline_is_cut_only_where_a_box_crosses_it():
    box = (0.0, -1.0, 1.0, 1.0)
    straight = np.array([[-2.0, 0.0, 0.0], [2.0, 0.0, 0.0]])
    # A polyline that misses every box is not cut at all.
    assert U.cut_polyline(straight, [(5.0, 5.0, 6.0, 6.0)]) is None
    assert U.cut_polyline(straight, []) is None
    # A polyline that crosses a box keeps both sides and nothing between.
    pieces = U.cut_polyline(straight, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([-2.0, 0.0, 0.0])
    assert pieces[0][-1] == pytest.approx([0.0, 0.0, 0.0])
    assert pieces[1][0] == pytest.approx([1.0, 0.0, 0.0])
    assert pieces[1][-1] == pytest.approx([2.0, 0.0, 0.0])
    # A polyline that lies inside a box has no surviving piece at all.
    assert U.cut_polyline(np.array([[0.2, 0.0, 0.0], [0.4, 0.0, 0.0]]), [box]) == []
    # A polyline that misses the box keeps every vertex.
    corner = np.array([[2.0, 2.0, 0.0], [3.0, 3.0, 0.0]])
    assert U.cut_polyline(corner, [box]) is None
    # Two boxes cut the same polyline into three pieces.
    long_line = np.array([[-3.0, 0.0, 0.0], [3.0, 0.0, 0.0]])
    pieces = U.cut_polyline(
        long_line, [(-2.0, -1.0, -1.0, 1.0), (1.0, -1.0, 2.0, 1.0)]
    )
    assert pieces is not None and len(pieces) == 3
    assert pieces[0][0] == pytest.approx([-3.0, 0.0, 0.0])
    assert pieces[1][0] == pytest.approx([-1.0, 0.0, 0.0])
    assert pieces[1][-1] == pytest.approx([1.0, 0.0, 0.0])
    assert pieces[2][0] == pytest.approx([2.0, 0.0, 0.0])
    assert pieces[2][-1] == pytest.approx([3.0, 0.0, 0.0])


def test_polyline_cut_reversed_horizontal():
    box = (0.0, -1.0, 1.0, 1.0)
    reversed_line = np.array([[2.0, 0.0, 0.0], [-2.0, 0.0, 0.0]])
    pieces = U.cut_polyline(reversed_line, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([2.0, 0.0, 0.0])
    assert pieces[0][-1] == pytest.approx([1.0, 0.0, 0.0])
    assert pieces[1][0] == pytest.approx([0.0, 0.0, 0.0])
    assert pieces[1][-1] == pytest.approx([-2.0, 0.0, 0.0])


def test_polyline_cut_vertical_and_diagonal():
    box = (0.0, -1.0, 1.0, 1.0)
    vertical = np.array([[0.5, -2.0, 0.0], [0.5, 2.0, 0.0]])
    pieces = U.cut_polyline(vertical, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([0.5, -2.0, 0.0])
    assert pieces[0][-1] == pytest.approx([0.5, -1.0, 0.0])
    assert pieces[1][0] == pytest.approx([0.5, 1.0, 0.0])
    assert pieces[1][-1] == pytest.approx([0.5, 2.0, 0.0])

    diagonal = np.array([[-2.0, -2.0, 0.0], [2.0, 2.0, 0.0]])
    pieces = U.cut_polyline(diagonal, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([-2.0, -2.0, 0.0])
    assert pieces[0][-1] == pytest.approx([0.0, 0.0, 0.0])
    assert pieces[1][0] == pytest.approx([1.0, 1.0, 0.0])
    assert pieces[1][-1] == pytest.approx([2.0, 2.0, 0.0])


def test_polyline_tangent_and_boundary_aligned_segments():
    box = (0.0, -1.0, 1.0, 1.0)
    # A segment lying exactly on the box boundary does not enter its
    # interior, so the production predicate must not flag it.
    tangent = np.array([[-2.0, 1.0, 0.0], [2.0, 1.0, 0.0]])
    assert U.segment_enters_box(tangent[0], tangent[1], box) is False
    pieces = U.cut_polyline(tangent, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([-2.0, 1.0, 0.0])
    assert pieces[0][-1] == pytest.approx([0.0, 1.0, 0.0])
    assert pieces[1][0] == pytest.approx([1.0, 1.0, 0.0])
    assert pieces[1][-1] == pytest.approx([2.0, 1.0, 0.0])

    boundary_aligned = np.array([[1.0, -2.0, 0.0], [1.0, 2.0, 0.0]])
    assert U.segment_enters_box(boundary_aligned[0], boundary_aligned[1], box) is False
    pieces = U.cut_polyline(boundary_aligned, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([1.0, -2.0, 0.0])
    assert pieces[0][-1] == pytest.approx([1.0, -1.0, 0.0])
    assert pieces[1][0] == pytest.approx([1.0, 1.0, 0.0])
    assert pieces[1][-1] == pytest.approx([1.0, 2.0, 0.0])


def test_polyline_cut_at_existing_vertex():
    box = (0.0, -1.0, 1.0, 1.0)
    # The middle vertex already sits on the box boundary, so the clip
    # boundary coincides with an existing vertex rather than an
    # interpolated point.
    line = np.array([[-2.0, 0.0, 0.0], [0.0, 0.0, 0.0], [2.0, 0.0, 0.0]])
    pieces = U.cut_polyline(line, [box])
    assert pieces is not None and len(pieces) == 2
    assert pieces[0][0] == pytest.approx([-2.0, 0.0, 0.0])
    assert pieces[0][-1] == pytest.approx([0.0, 0.0, 0.0])
    assert pieces[1][0] == pytest.approx([1.0, 0.0, 0.0])
    assert pieces[1][-1] == pytest.approx([2.0, 0.0, 0.0])


def test_cut_stroke_two_box_cut_exposes_manim_subpaths():
    from manim import VMobject

    points = np.array([[-3.0, 0.0, 0.0], [3.0, 0.0, 0.0]])
    mob = VMobject()
    stroke = U.CutStroke(mob, points)
    boxes = [(-2.0, -1.0, -1.0, 1.0), (1.0, -1.0, 2.0, 1.0)]
    stroke.cut(boxes)
    subpaths = mob.get_subpaths()
    assert len(subpaths) == 3
    expected = [
        ([-3.0, 0.0, 0.0], [-2.0, 0.0, 0.0]),
        ([-1.0, 0.0, 0.0], [1.0, 0.0, 0.0]),
        ([2.0, 0.0, 0.0], [3.0, 0.0, 0.0]),
    ]
    for subpath, (start, end) in zip(subpaths, expected):
        assert subpath.shape == (4, 3)
        assert subpath[0] == pytest.approx(start)
        assert subpath[-1] == pytest.approx(end)


def test_no_drawn_ink_crosses_the_live_labels():
    scene = build_scene()
    for t in (0.0, 0.8, 1.6, 2.4, 3.2, TAU_END):
        advance(scene, t)
        boxes = U.label_blocker_boxes([view.label for view in scene.cases])
        for stroke in scene.cut_strokes:
            for piece in U.drawn_polylines(stroke.mob):
                for a, b in zip(piece[:-1], piece[1:]):
                    for box in boxes:
                        assert not U.segment_enters_box(a, b, box)


def test_ink_across_a_label_is_cut_and_ink_away_from_it_is_preserved():
    scene = build_scene()
    advance(scene, 1.0)
    boxes = U.label_blocker_boxes([view.label for view in scene.cases])
    cut, whole, crossing, split = 0, 0, 0, 0
    for stroke in scene.cut_strokes:
        pieces = U.drawn_polylines(stroke.mob)
        model_length = float(
            np.linalg.norm(np.diff(stroke.points, axis=0), axis=1).sum()
        )
        drawn_length = sum(
            float(np.linalg.norm(np.diff(piece, axis=0), axis=1).sum())
            for piece in pieces
        )
        if drawn_length < model_length - 1e-9:
            cut += 1
        else:
            whole += 1
        model_crosses = any(
            U.segment_enters_box(a, b, box)
            for a, b in zip(stroke.points[:-1], stroke.points[1:])
            for box in boxes
        )
        if model_crosses:
            crossing += 1
            # The ink inside the label box is gone and nothing is bridged
            # across the gap.
            assert drawn_length <= model_length + 1e-9
            if len(pieces) >= 2:
                split += 1
    assert crossing > 0, "the labels must cross some ink"
    assert cut > 0, "the labels must cut the ink that runs through them"
    assert whole > 0, "ink away from the labels must be preserved"
    assert split > 0, "a label must split the ink that runs through it"


def test_axis_ink_is_drawn_by_its_own_cut_strokes():
    scene = build_scene()
    advance(scene, 1.0)
    for axis, stroke in zip((scene.axes.x_axis, scene.axes.y_axis), scene.axis_strokes):
        # The axis object keeps its own geometry, because the chart maps
        # model numbers through its endpoints; only its stroke is handed
        # over to the cut stroke that draws the axis ink.
        assert axis.get_stroke_opacity() == 0.0
        assert len(axis.points) > 0
        ink = stroke.mob
        assert ink.get_stroke_color().to_hex().upper() == C_AXIS.upper()
        assert ink.get_stroke_width() == pytest.approx(U.AXIS_STROKE_WIDTH)
        model_length = float(
            np.linalg.norm(np.diff(stroke.points, axis=0), axis=1).sum()
        )
        drawn_length = sum(
            float(np.linalg.norm(np.diff(piece, axis=0), axis=1).sum())
            for piece in U.drawn_polylines(ink)
        )
        assert 0.0 < drawn_length <= model_length


def test_scene_owns_no_backing_plate_behind_the_labels():
    scene = build_scene()
    advance(scene, 1.0)
    for mob in scene.get_mobject_family_members():
        assert not isinstance(mob, (Rectangle, SurroundingRectangle))


def test_coordinate_readouts_use_signed_fixed_slots():
    scene = build_scene()
    view = scene.cases[0]
    offsets = [
        [
            (slot.anchor.get_center() - view.label_anchor.get_center()).copy()
            for slot in field
        ]
        for field in view.readout.fields
    ]
    order = [view.label_anchor.get_center()[0]] + [
        slot.anchor.get_center()[0]
        for field in view.readout.fields
        for slot in field
    ]
    assert order == sorted(order)
    assert len(set(round(value, 6) for value in order)) == len(order)

    seen_signs = set()
    for t in (0.0, 1.5, 2.0, 3.0, TAU_END):
        advance(scene, t)
        for field, field_offsets in zip(view.readout.fields, offsets):
            for slot, offset in zip(field, field_offsets):
                assert slot.anchor.get_center() - view.label_anchor.get_center() == pytest.approx(offset)
        for text, field in zip(view.readout.last, view.readout.fields):
            assert text[0] in "+−"
            assert text[2] == "."
            seen_signs.add(text[0])
            baseline_anchor = field[1].anchor
            baseline = baseline_anchor.get_bottom()[1]
            reference = baseline_anchor.height
            for char, slot in zip((text[0], text[1], text[3], text[4]), field):
                offset = U.READOUT_BASELINE_OFFSET.get(char, 0.0) * reference
                assert slot.mob.get_bottom()[1] == pytest.approx(
                    baseline + offset, abs=1e-6
                )
    assert seen_signs == {"+", "−"}


def test_boundary_labels_sit_outside_their_rings_in_identity_colors():
    scene = build_scene()
    unit = scene.axes.x_axis.unit_size
    center = scene.axes.c2p(0.0, 0.0)
    for label, ring, color, ring_radius in (
        (scene.delta_label, scene.delta, C_DELTA, DELTA * unit),
        (scene.epsilon_label, scene.epsilon, C_EPSILON, EPSILON * unit),
    ):
        token = ring[0]
        assert np.linalg.norm(token.get_start() - center) == pytest.approx(ring_radius)
        distance = float(np.linalg.norm(label.get_center() - center))
        assert distance == pytest.approx(ring_radius + U.BOUNDARY_LABEL_GAP)
        assert label.get_color().to_hex().upper() == color.upper()


def test_states_match_jacobi_solution_and_stay_inside_epsilon():
    scene = build_scene()
    max_radius = 0.0
    for t in np.linspace(0.0, TAU_END, 31):
        advance(scene, float(t))
        for view in scene.cases:
            elapsed = elapsed_tau(float(t))
            z = state_at(view.t0, elapsed, view.amplitude)
            assert scene.axes.c2p(*z) == pytest.approx(view.dot.get_center())
            assert energy(z) == pytest.approx(energy([view.amplitude, 0.0]), abs=1e-12)
            radius = float(np.linalg.norm(z))
            assert radius < 0.9375 < EPSILON
            max_radius = max(max_radius, radius)
    assert max_radius > DELTA


def test_histories_are_causal_and_share_elapsed_time():
    scene = build_scene()
    for t in (0.6, 2.7, TAU_END):
        advance(scene, t)
        elapsed = elapsed_tau(t)
        full = min(ORBIT_SEGMENTS, int(elapsed / TAU_END * ORBIT_SEGMENTS))
        for view in scene.cases:
            live = scene.axes.c2p(*state_at(view.t0, elapsed, view.amplitude))
            # The tip's model geometry ends at the live state; the drawn
            # stroke may stop earlier, where a label cuts it.
            assert np.linalg.norm(view.tip_stroke.points[-1] - live) < 1e-9
            drawn_end = np.asarray(view.tip.points[-1])
            assert np.linalg.norm(drawn_end - live) <= np.linalg.norm(
                view.tip_stroke.points[0] - live
            ) + 1e-9
            for i in range(full):
                assert view.segments[i].get_stroke_opacity() > 0.0
            for i in range(full, ORBIT_SEGMENTS):
                assert view.segments[i].get_stroke_opacity() == 0.0
        assert elapsed_tau(TAU_END) == pytest.approx(TAU_END)
    assert elapsed_tau(0.6) == pytest.approx(0.6)


def test_field_curves_are_outside_epsilon_and_match_their_energy_levels():
    scene = build_scene()
    unit = scene.axes.x_axis.unit_size
    for stroke, target_energy in zip(scene.field_strokes, U.FIELD_CURVE_ENERGIES):
        assert target_energy > EPSILON
        # The sampled level set itself carries the exact energy level.
        model_points = stroke.points[:, :2] / unit
        assert np.all(np.linalg.norm(model_points, axis=1) > EPSILON)
        residuals = [energy(point) - target_energy for point in model_points]
        assert max(abs(value) for value in residuals) < 1e-8
        # The drawn curve only loses the part a live label cuts away, and
        # stays outside epsilon there as well.
        for piece in U.drawn_polylines(stroke.mob):
            drawn_points = np.asarray(piece)[:, :2] / unit
            assert np.all(np.linalg.norm(drawn_points, axis=1) > EPSILON)


def test_epsilon_and_delta_token_rings_cover_all_45_degree_sectors():
    scene = build_scene()
    origin = scene.axes.c2p(0.0, 0.0)
    for ring in (scene.epsilon, scene.delta):
        angles = []
        for token in ring:
            start = np.asarray(token.get_start())
            end = np.asarray(token.get_end())
            mid = (start + end) / 2.0
            angles.append(float(np.arctan2(mid[1] - origin[1], mid[0] - origin[0])))
        assert angles, "ring must contain at least one token"
        for k in range(8):
            lo = -np.pi + k * np.pi / 4
            hi = lo + np.pi / 4
            assert any(lo <= a < hi for a in angles), (
                f"no token midpoint in 45° sector {k} for ring {ring}"
            )


def test_field_curves_are_static():
    scene = build_scene()
    before = [np.asarray(stroke.points).copy() for stroke in scene.field_strokes]
    for curve in scene.field:
        assert curve.get_stroke_color().to_hex().upper() == U.FIELD_COLOR.upper()
    advance(scene, 2.0)
    # The sampled level set never moves; only the local cut around the live
    # labels changes, and that cut is covered by the clipping tests.
    for a, b in zip(before, [np.asarray(stroke.points) for stroke in scene.field_strokes]):
        assert np.allclose(a, b)

def _cairo_classification(scene: UniformStability) -> tuple[list, list]:
    """Classify scene geometry exactly as Cairo's renderer does
    (Scene.begin_animations): moving families are repainted every frame from
    current points, static families are baked into the cached frame."""
    class _StubCamera:
        use_z_index = True

    class _StubRenderer:
        def __init__(self) -> None:
            self.camera = _StubCamera()

    scene.renderer = _StubRenderer()
    scene.moving_mobjects = []
    scene.static_mobjects = []
    return scene.get_moving_and_static_mobjects([])


def test_clipped_stroke_containers_are_cairo_moving_roots():
    """Regression for the 13.6 s render defect: the grid, field and axis_ink
    strokes are cut around the live labels every frame by the single
    ``update_dynamic`` owner, so Cairo must treat those containers as moving
    roots and repaint from current points.  If they stay static roots, the
    renderer reuses opening-frame pixels and the x-axis keeps crossing the
    live label with stale holes at old label positions."""
    scene = build_scene()
    moving, static = _cairo_classification(scene)
    moving_ids = {id(m) for m in moving}
    static_ids = {id(m) for m in static}

    for container in (scene.grid, scene.field, scene.axis_ink):
        assert container in moving
        assert container not in static
        for child in container.get_family():
            assert id(child) in moving_ids
            assert id(child) not in static_ids

    # Per-case history segments and tips are cut each frame as well.
    for view in scene.cases:
        assert view.tip in moving
        assert view.tip not in static
        for segment in view.segments:
            assert id(segment) in moving_ids
            assert id(segment) not in static_ids

def test_equations_panel_keeps_upper_left_text_region_clear_of_grid():
    scene = build_scene()
    equations = scene.equations
    assert len(equations) == 3
    half_w = config.frame_width / 2.0
    half_h = config.frame_height / 2.0
    assert equations.get_left()[0] + half_w == pytest.approx(
        U.EQUATION_CORNER_BUFF, abs=1e-6
    )
    assert half_h - equations.get_top()[1] == pytest.approx(
        U.EQUATION_CORNER_BUFF, abs=1e-6
    )
    assert equations.get_right()[0] < 0.0 and equations.get_bottom()[1] > 0.0
    assert equations.get_z_index() > scene.grid.get_z_index()
    left = equations.get_left()[0] - U.TEXT_CLEARANCE
    right = equations.get_right()[0] + U.TEXT_CLEARANCE
    bottom = equations.get_bottom()[1] - U.TEXT_CLEARANCE
    top = equations.get_top()[1] + U.TEXT_CLEARANCE
    for line in scene.grid:
        start, end = line.get_start(), line.get_end()
        lo_x, hi_x = sorted((start[0], end[0]))
        lo_y, hi_y = sorted((start[1], end[1]))
        assert (
            hi_x <= left + 1e-9
            or lo_x >= right - 1e-9
            or hi_y <= bottom + 1e-9
            or lo_y >= top - 1e-9
        )


def test_full_scene_holds_at_true_final_frame():
    scene = UniformStability()
    waits: list[float] = []
    run_times: list[float] = []
    rate_funcs: list = []

    def fake_wait(duration=1.0, **kwargs):
        waits.append(duration)

    def fake_play(animation, **kwargs):
        animation.mobject.set_value(animation.mobject.target.get_value())
        scene.dynamic.update(0.0)
        run_times.append(kwargs["run_time"])
        rate_funcs.append(kwargs["rate_func"])

    scene.wait = fake_wait
    scene.play = fake_play
    scene.construct()
    assert waits == [STATIC_RUN, HOLD_RUN]
    assert run_times == [MOTION_RUN]
    assert rate_funcs == [linear]
    assert sum(waits) + sum(run_times) == pytest.approx(FILM_END)
    assert scene.tracker.get_value() == pytest.approx(TAU_END)
    assert scene.field in scene.mobjects and scene.origin in scene.mobjects


def test_case_separations_match_expected_contract():
    expected = {
        np.pi / 2: 0.5416723,
        np.pi: 1.1007505,
        4.0: 0.8644282,
    }
    for tau, value in expected.items():
        z0 = state_at(T0_FIRST, tau, float(Z0[0]))
        z1 = state_at(T0_SECOND, tau, float(Z0[0]))
        assert np.linalg.norm(z0 - z1) == pytest.approx(value, abs=1e-6)


def test_both_cases_share_amplitude_and_orbit():
    scene = build_scene()
    assert scene.cases[0].amplitude == pytest.approx(scene.cases[1].amplitude)
    assert scene.cases[0].amplitude == pytest.approx(float(Z0[0]))