"""Check chart, seeds, axes images and integrator paths for Example 8.2."""
import numpy as np
from manim import config

from scene import (
    DESIGN_MODEL_DURATION, DESIGN_MOTION_RUNTIME, INITIAL_STATES,
    INITIAL_Z_STATES, INSET_BOX, MODEL_DURATION, PHYSICAL_MOTION_RUNTIME,
    WARP_FREEZES_MODEL_TIME,
    TRIM_BOX, X1_AXIS_RANGE, X2_ARROW_BACKSTEP, X2_ARROW_SOURCE,
    X2_AXIS_RANGE, X2_AXIS_SPAN, X2_FOLD, X2_GRID_RANGE, X2_SINGULAR,
    X3_AXIS_RANGE,
    axis_source, axis_tip, chart, clip_segment, design_path, in_box,
    inverse_chart, phi_axis_image, pieces_between, point_on_pieces,
    pose_blend, project_display, trim_axis, x2_axis_params, x2_axis_source,
    z_axis_line,
)


def det_formula(s, x2):
    return (2 * s - 1) * ((1 - s) - 2 * s * x2) - s * s


def verify():
    samples = np.array([[0.2, 0.3, 0.7], [-0.4, -0.49, -0.2], [0.0, 0.0, 0.0]])
    x1, x2, x3 = samples.T
    np.testing.assert_allclose(chart(samples, 0), np.stack((x3, -x1, x2), axis=-1))
    expected = np.stack((x3, x1 - x2, -x1 - x2 * x2), axis=-1)
    np.testing.assert_allclose(chart(samples, 1), expected)
    np.testing.assert_allclose(inverse_chart(expected), samples, atol=2e-14)

    delta = 1e-5
    for s in np.linspace(0, 1, 21):
        jacobian = np.stack([
            (chart(samples + delta * basis, s) - chart(samples - delta * basis, s))
            / (2 * delta)
            for basis in np.eye(3)
        ], axis=-1)
        determinants = np.linalg.det(jacobian)
        np.testing.assert_allclose(determinants, det_formula(s, x2), atol=2e-10)
        assert np.all(determinants < 0)

    # Grid domain: the plotted grid interval plus the seed x2 reach keeps the
    # chart Jacobian negative. This is independent of the visual frame checks
    # below, which measure axis reach rather than mesh coverage.
    x2_low = X2_GRID_RANGE[0]
    v0_x2_max = 0.0
    for x0 in INITIAL_STATES:
        _, b, c = chart(x0, 1)
        for t_end in (0.0, DESIGN_MODEL_DURATION):
            v0_x2_max = max(v0_x2_max, np.sqrt(0.25 - (b + c * t_end) - c) - 0.5)
    x2_high = max(X2_GRID_RANGE[1], float(v0_x2_max))
    worst = -np.inf
    for a in (x2_low, x2_high):
        for s in (0.0, 1.0, (3 + 2 * a) / (2 * (3 + 4 * a))):
            if 0.0 <= s <= 1.0:
                worst = max(worst, det_formula(s, a))
    assert worst < 0

    np.testing.assert_allclose(chart(INITIAL_STATES, 1), INITIAL_Z_STATES, atol=1e-12)
    np.testing.assert_allclose(inverse_chart(INITIAL_Z_STATES), INITIAL_STATES, atol=1e-12)
    assert np.min(INITIAL_STATES[:, 1] + 0.5) > 0.15
    assert np.all(INITIAL_Z_STATES[:, 1] + INITIAL_Z_STATES[:, 2] < 0.25)

    boundary = chart(np.array([[-0.8, -0.5, 0.2], [0.3, -0.5, -0.9]]), 1)
    np.testing.assert_allclose(boundary[:, 1] + boundary[:, 2], 0.25)

    t = np.linspace(0, DESIGN_MODEL_DURATION, 149)
    for x0, z0 in zip(INITIAL_STATES, INITIAL_Z_STATES):
        z = design_path(x0, t)
        np.testing.assert_allclose(z[0], z0, atol=1e-12)
        x = inverse_chart(z)
        np.testing.assert_allclose(x[0], x0, atol=1e-14)
        np.testing.assert_allclose(chart(x, 1), z, atol=1e-14)
        assert np.min(x[:, 1] + 0.5) > 0.15
        assert np.all(z[:, 1] + z[:, 2] < 0.25)

        # Design integrator: ż = (z2, z3, 0) under v=0.
        dz = (design_path(x0, t + delta) - design_path(x0, t - delta)) / (2 * delta)
        expected_dz = np.stack((z[:, 1], z[:, 2], np.zeros_like(t)), axis=-1)
        np.testing.assert_allclose(dz, expected_dz, atol=2e-9)

        # Physical closed-loop RHS with v=0.
        dx = (inverse_chart(design_path(x0, t + delta))
              - inverse_chart(design_path(x0, t - delta))) / (2 * delta)
        a, b, _ = x.T
        u = -2 * b * (a + b * b) / ((1 + 2 * b) * np.exp(b))
        physical_rhs = np.stack((np.exp(b) * u, a + b * b + np.exp(b) * u, a - b), axis=-1)
        np.testing.assert_allclose(dx, physical_rhs, atol=2e-9)

        # Constant z3 planes for the three seeds.
        np.testing.assert_allclose(z[:, 2], z0[2], atol=1e-12)

        # The longer design replay must stay inside the drawing frame at the
        # final pose for its whole clock.
        screen = project_display(
            design_path(x0, np.linspace(0, DESIGN_MODEL_DURATION, 241)),
            pose_blend(1))
        assert np.all(np.abs(screen[:, 0]) < INSET_BOX[1]), (x0, screen[:, 0].max())
        assert np.all(screen[:, 1] > INSET_BOX[2]), (x0, screen[:, 1].min())
        assert np.all(screen[:, 1] < INSET_BOX[3]), (x0, screen[:, 1].max())

    # Analytic images of the material axes under Phi.
    a = np.linspace(*X1_AXIS_RANGE, 17)
    b = np.linspace(-1.2, 1.4, 17)
    c = np.linspace(*X3_AXIS_RANGE, 17)
    np.testing.assert_allclose(phi_axis_image(1, a), np.stack((np.zeros_like(a), a, -a), axis=-1))
    np.testing.assert_allclose(
        phi_axis_image(2, b), np.stack((np.zeros_like(b), -b, -b * b), axis=-1)
    )
    np.testing.assert_allclose(phi_axis_image(3, c), np.stack((c, np.zeros_like(c), np.zeros_like(c)), axis=-1))

    # Independent z-axes are straight coordinate lines, not chart images.
    z1 = z_axis_line(1, (-1.6, 2.0))
    z2 = z_axis_line(2, (-1.8, 1.8))
    z3 = z_axis_line(3, (-1.2, 1.2))
    np.testing.assert_allclose(z1[:, 1:], 0)
    np.testing.assert_allclose(z2[:, [0, 2]], 0)
    np.testing.assert_allclose(z3[:, :2], 0)

    # x3-image coincides with z1.
    image_x3 = phi_axis_image(3, c)
    np.testing.assert_allclose(image_x3[:, 1:], 0)
    # Sampled z1 line covers the same direction through the origin.
    assert np.allclose(np.cross(image_x3[-1], z1[-1]), 0)

    # Visual reference extensions: the material axes must reach the inset
    # drawing frame at every pose without inventing a ray past their sampled
    # source range.
    frame_box = (-config.frame_width / 2, config.frame_width / 2,
                 -config.frame_height / 2, config.frame_height / 2)

    def on_border(point, box, tol=1e-9):
        left, right, bottom, top = box
        return min(abs(point[0] - left), abs(point[0] - right),
                   abs(point[1] - bottom), abs(point[1] - top)) <= tol

    def stroke_distance(point, polyline):
        best = np.inf
        for start, end in zip(polyline[:-1], polyline[1:]):
            seg = end[:2] - start[:2]
            denom = float(seg @ seg)
            u = 0.0 if denom < 1e-18 else float(
                np.clip((point[:2] - start[:2]) @ seg / denom, 0.0, 1.0))
            best = min(best, float(np.linalg.norm(point[:2] - start[:2] - u * seg)))
        return best

    # Requirements measured over the 2001-pose sweep against the actual frame.
    reach_required = {1: 12.710, 3: 10.582}
    required = {}
    poses = np.linspace(0.0, 1.0, 2001)
    for axis_index, span in ((1, X1_AXIS_RANGE), (3, X3_AXIS_RANGE)):
        source = axis_source(axis_index, span)
        worst = 0.0
        for fraction in poses:
            pose = pose_blend(fraction)
            points = project_display(chart(source, fraction), pose)
            end_x, end_y = points[-1][:2]
            assert not (frame_box[0] <= end_x <= frame_box[1]
                        and frame_box[2] <= end_y <= frame_box[3]), \
                f'x{axis_index} source ends inside the frame at {fraction}'
            base, tip = axis_tip(points, ())
            assert on_border(tip, INSET_BOX), (axis_index, fraction, tip)
            assert stroke_distance(tip, points) < 1e-9
            assert stroke_distance(base, points) < 1e-9
            u = float(tip[:2] @ points[-1][:2] / (points[-1][:2] @ points[-1][:2]))
            assert 0.0 < u <= 1.0 + 1e-12, (axis_index, fraction, u)
            hit = clip_segment(np.zeros(3), points[-1], frame_box)
            assert hit is not None
            worst = max(worst, span[1] * hit[1])
        required[axis_index] = worst
        assert span[1] >= reach_required[axis_index], (axis_index, span[1])
        assert span[1] > worst, (axis_index, span[1], worst)

    # A source that stops short stays short: the arrow tip is its endpoint, not
    # a border intersection on a fictitious ray.
    short = project_display(chart(axis_source(1, (-6.0, 6.0)), 0.3265),
                            pose_blend(0.3265))
    _, short_tip = axis_tip(short, ())
    np.testing.assert_allclose(short_tip, short[-1], atol=1e-12)
    left, right, bottom, top = INSET_BOX
    assert left < short_tip[0] < right and bottom < short_tip[1] < top

    # Curved x2 image. It can leave the enlarged trim box and come back: near
    # s≈0.02-0.033 the main stroke ends around x2≈9 while a detached positive
    # arc (x2≈17..40) floats back inside the real frame. Every interior subpath
    # must survive the trim as its own path, and the fixed marker must stay on
    # a stroke, so a first-exit trim or a single joined polyline is wrong.
    x2_source = x2_axis_source()
    x2_params = x2_axis_params()
    marker_tips = []
    reentries = []
    for fraction in poses:
        full = project_display(chart(x2_source, fraction), pose_blend(fraction))
        pieces = trim_axis(full, x2_params, TRIM_BOX)
        assert pieces, fraction
        for points, params in pieces:
            assert len(points) >= 2 and len(params) == len(points), fraction
            assert np.all(np.diff(params) > -1e-12), (fraction, params)
            for point, value in ((points[0], params[0]), (points[-1], params[-1])):
                at_source_end = abs(abs(value) - X2_AXIS_SPAN) < 1e-9
                assert at_source_end or on_border(point, TRIM_BOX), \
                    (fraction, value, point)
                assert in_box(point, TRIM_BOX) or on_border(point, TRIM_BOX), \
                    (fraction, value, point)
        # A gap between pieces is exterior: the source parameters between them
        # map outside the trim box, so joining the strokes would fabricate a
        # line across the screen.
        for (_, first_params), (_, second_params) in zip(pieces[:-1], pieces[1:]):
            assert second_params[0] > first_params[-1] + 1e-9, \
                (fraction, first_params[-1], second_params[0])
            gap = np.linspace(first_params[-1], second_params[0], 33)[1:-1]
            gap_source = np.stack((np.zeros_like(gap), gap, np.zeros_like(gap)), axis=-1)
            gap_points = project_display(chart(gap_source, fraction),
                                         pose_blend(fraction))
            assert not any(in_box(point, TRIM_BOX) for point in gap_points), \
                (fraction, first_params[-1], second_params[0])
        base = point_on_pieces(pieces, X2_ARROW_SOURCE - X2_ARROW_BACKSTEP)
        tip = point_on_pieces(pieces, X2_ARROW_SOURCE)
        assert any(stroke_distance(tip, points) < 1e-9 for points, _ in pieces), \
            (fraction, tip)
        assert any(stroke_distance(base, points) < 1e-9 for points, _ in pieces), \
            (fraction, base)
        assert INSET_BOX[0] < tip[0] < INSET_BOX[1], (fraction, tip)
        assert INSET_BOX[2] < tip[1] < INSET_BOX[3], (fraction, tip)
        marker_tips.append(tip)
        if len(pieces) > 1:
            reentries.append((fraction, pieces))
    marker_tips = np.array(marker_tips)
    steps = np.linalg.norm(np.diff(marker_tips[:, :2], axis=0), axis=1)
    assert steps.max() < 0.05, (float(steps.max()), float(poses[steps.argmax() + 1]))

    # Focused re-entry check at the actual pose where the detached arc is
    # widest; pose_blend is still 0 there, so this is the rendered view.
    assert reentries, 'no x2 exit/re-entry pose found'
    focused = [item for item in reentries if 0.02 <= item[0] <= 0.034]
    assert focused, 'no x2 re-entry near s=0.033'
    fraction, pieces = focused[len(focused) // 2]
    assert pose_blend(fraction) == 0.0, fraction
    assert len(pieces) == 2, (fraction, len(pieces))
    (_, first_params), (second_points, second_params) = pieces
    # A first-exit trim would have stopped at first_params[-1]; the detached
    # arc begins well beyond it and is entirely past the fold.
    assert second_params[0] > first_params[-1] + 1.0, \
        (fraction, first_params[-1], second_params[0])
    assert second_params[0] > X2_FOLD, (fraction, second_params[0])
    assert np.linalg.norm(second_points[-1, :2] - second_points[0, :2]) > 0.5, fraction
    visible = np.sum((np.abs(second_points[:, 0]) <= frame_box[1])
                     & (np.abs(second_points[:, 1]) <= frame_box[3]))
    assert visible >= 2, (fraction, int(visible))
    assert first_params[0] <= X2_ARROW_SOURCE <= first_params[-1], \
        (fraction, first_params)

    # The orange shading follows the same pieces: the detached arc is its own
    # shaded stroke, never joined to the main one across the exterior gap.
    positive_shade = pieces_between(pieces, X2_FOLD, np.inf)
    assert len(positive_shade) == 2, (fraction, len(positive_shade))
    assert positive_shade[1][1][0] > positive_shade[0][1][-1] + 1.0, fraction
    negative_shade = pieces_between(pieces, -np.inf, X2_SINGULAR)
    assert len(negative_shade) == 1, (fraction, len(negative_shade))

    # Scene invariants for the film timeline.
    assert MODEL_DURATION > 0
    assert DESIGN_MODEL_DURATION > MODEL_DURATION
    assert WARP_FREEZES_MODEL_TIME is True
    np.testing.assert_allclose(
        DESIGN_MOTION_RUNTIME / DESIGN_MODEL_DURATION,
        PHYSICAL_MOTION_RUNTIME / MODEL_DURATION, rtol=1e-12)

    print(
        'PASS: chart endpoints, inverse, Jacobian (grid + worst case), '
        'singular boundary, z-seeds, physical/design RHS, axis images, '
        'independent z-axes, x3≡z1 coincidence, straight axes reach the frame '
        f'(need x1={required[1]:.3f}, x3={required[3]:.3f}), '
        'curved x2 keeps every interior subpath (detached positive arc near '
        f's≈{fraction:.4f} kept as its own stroke), x2 marker stays on the '
        f'stroke and moves continuously (max step {steps.max():.4f}), '
        'design replay fits the frame, freeze flag, and matched model-time speed'
    )


if __name__ == '__main__':
    verify()
