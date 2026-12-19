"""Example 8.2: chart homotopy from physical display to design coordinates."""
import sys
from itertools import product
from pathlib import Path

import numpy as np
from manim import (
    DEGREES, Dot, UL, WHITE, MathTex, Polygon,
    ThreeDScene, ValueTracker, VMobject, linear, smooth,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# Export params live in export.py.
film_utils.apply_scene_export(Path(__file__), "Example82CoordinateWarp")

INITIAL_Z_STATES = np.array([
    [-0.50, 0.25, -0.65],
    [0.95, -1.50, 0.55],
    [1.30, -0.55, 0.00],
])
MODEL_DURATION = 1.6
# The design replay runs a longer clock at the same model-time speed.
DESIGN_MODEL_DURATION = 1.9

# Filled after inverse_chart is defined.
INITIAL_STATES = None

BG = film_utils.PAPER
GRID_COLOR = '#A1B2C3'
GRID_WIDTH = 1.2
GRID_OPACITY = 0.30
X_AXIS_COLOR = '#334155'
X_AXIS_WIDTH = 3.0
X_IMAGE_COLOR = '#64748B'
X_IMAGE_WIDTH = 2.0
Z_AXIS_COLOR = '#174C80'
Z_AXIS_WIDTH = 3.2
TIP_LENGTH = 0.26
EQUATION_COLOR = '#1F2937'
EQUATION_FONT = 30
EQUATION_PAD = 0.20
# Below this glyph opacity the card is invisible enough to let strokes through.
EQUATION_VISIBLE = 0.05
LABEL_FONT = 30
TRAIL_COLORS = ('#C02683', '#078477', '#D08716')
TRAIL_WIDTH = 4.4
SCALE = 1.90
FRAME_HALF_W = 7.05
FRAME_HALF_H = 3.95
FRAME_INSET = 0.32
INSET_BOX = (-FRAME_HALF_W + FRAME_INSET, FRAME_HALF_W - FRAME_INSET,
             -FRAME_HALF_H + FRAME_INSET, FRAME_HALF_H - FRAME_INSET)
LABEL_BOX = (-FRAME_HALF_W + 0.62, FRAME_HALF_W - 0.62,
             -FRAME_HALF_H + 0.50, FRAME_HALF_H - 0.50)
ELEVATION = 30 * DEGREES

PHYSICAL_TEX = r'''\begin{aligned}
\dot x_1 &= e^{x_2}u\\
\dot x_2 &= x_1+x_2^2+e^{x_2}u\\
\dot x_3 &= x_1-x_2\\
u &= -\dfrac{2x_2(x_1+x_2^2)}{(1+2x_2)e^{x_2}}\\
v &= 0
\end{aligned}'''
TRANSFORM_TEX = r'''\begin{aligned}
z_1 &= x_3\\
z_2 &= x_1-x_2\\
z_3 &= -x_1-x_2^2
\end{aligned}'''
DESIGN_TEX = r'''\begin{aligned}
\dot z_1 &= z_2\\
\dot z_2 &= z_3\\
\dot z_3 &= 0
\end{aligned}'''

# Full-frame ranges: Φ_s(sources) must cover the 16:9 viewport at every s.
X1_RANGE = (-14.0, 14.0)
X2_LEVELS = np.array([-0.45, 0.20, 0.85])
X3_RANGE = (-14.0, 14.0)
GRID_STEP = 2.3
# Camera blend against chart fraction. The straight r0 -> RIGHT blend passes
# through an orientation that projects the warped mesh onto a narrow band, so
# the rotation waits for the chart to turn, crosses that band quickly, and
# settles before the z-frame fades in. Measured against the projected hull of
# the mesh: every knot below keeps the frame edges covered.
POSE_KNOTS = ((0.00, 0.00), (0.22, 0.00), (0.38, 0.66), (0.60, 1.00))
# The x2 axis runs through the whole screen; only (X2_SINGULAR, X2_FOLD) keeps
# the straight-line homotopy a bijection, so the rest is shaded.
X2_AXIS_SPAN = 40.0
X2_SINGULAR = -0.5
X2_FOLD = 1.5
X2_GRID_RANGE = (-0.45, 1.30)
# Marker anchor: a fixed positive source parameter on the visible x2 stroke,
# kept clear of the frame borders so the arrow and label cannot slide along an
# edge or teleport when the curved image grazes a corner.
X2_ARROW_SOURCE = 1.0
X2_ARROW_BACKSTEP = 0.15
SHADOW_COLOR = '#C97000'
SHADOW_WIDTH = 16
SHADOW_OPACITY = 0.28
TRIM_BOX = (-FRAME_HALF_W * 1.3, FRAME_HALF_W * 1.3,
            -FRAME_HALF_H * 1.3, FRAME_HALF_H * 1.3)
X1_AXIS_RANGE = (-14.0, 14.0)
X3_AXIS_RANGE = (-12.0, 12.0)
Z1_RANGE = (-12.0, 12.0)
Z2_RANGE = (-12.0, 12.0)
Z3_RANGE = (-8.0, 8.0)
Z_GRID = 2.3
PHYSICAL_MOTION_RUNTIME = 5.0
MODEL_TIME_SPEED = MODEL_DURATION / PHYSICAL_MOTION_RUNTIME
DESIGN_MOTION_RUNTIME = DESIGN_MODEL_DURATION / MODEL_TIME_SPEED
WARP_FREEZES_MODEL_TIME = True

RIGHT = np.array([-1.0, 1.0, 0.0])
RIGHT /= np.linalg.norm(RIGHT)
UP = np.array([
    -np.sin(ELEVATION) / np.sqrt(2.0),
    -np.sin(ELEVATION) / np.sqrt(2.0),
    np.cos(ELEVATION),
])
# H0 maps material x -> display at s=0: (x3,-x1,x2).
H0_INV = np.array([[0.0, -1.0, 0.0],
                   [0.0, 0.0, 1.0],
                   [1.0, 0.0, 0.0]])


def chart(x, fraction):
    x1, x2, x3 = np.moveaxis(np.asarray(x, float), -1, 0)
    out = np.stack((
        x3,
        (2 * fraction - 1) * x1 - fraction * x2,
        -fraction * x1 + (1 - fraction) * x2 - fraction * x2 * x2,
    ), axis=-1)
    return out


def inverse_chart(z):
    z1, z2, z3 = np.moveaxis(np.asarray(z, float), -1, 0)
    x2 = np.sqrt(0.25 - z2 - z3) - 0.5
    return np.stack((z2 + x2, x2, z1), axis=-1)


INITIAL_STATES = inverse_chart(INITIAL_Z_STATES)


def design_path(x0, t):
    a, b, c = chart(np.asarray(x0, float), 1)
    t = np.asarray(t, float)
    return np.stack((a + b * t + 0.5 * c * t * t, b + c * t,
                     np.full_like(t, c, dtype=float)), axis=-1)


def phi_axis_image(axis_index, params):
    params = np.asarray(params, float)
    zeros = np.zeros_like(params)
    if axis_index == 1:
        points = np.stack((params, zeros, zeros), axis=-1)
    elif axis_index == 2:
        points = np.stack((zeros, params, zeros), axis=-1)
    else:
        points = np.stack((zeros, zeros, params), axis=-1)
    return chart(points, 1)


def axis_source(axis_index, span, samples=33):
    """Material axis points, negative end first, along one coordinate."""
    params = np.linspace(*span, samples)
    points = np.zeros((samples, 3))
    points[:, axis_index - 1] = params
    return points


def x2_axis_params():
    """Dense near the origin, reaching +-X2_AXIS_SPAN, with exact shade limits."""
    u = np.linspace(-1.0, 1.0, 241)
    params = X2_AXIS_SPAN * np.sign(u) * u * u
    return np.unique(np.concatenate((params, [X2_SINGULAR, X2_FOLD])))


def x2_axis_source():
    params = x2_axis_params()
    points = np.zeros((len(params), 3))
    points[:, 1] = params
    return points


def trim_axis(points, params, box):
    """Interior subpaths of a projected axis, each with its source parameters.

    The warped x2 image leaves the trim box and comes back: near s≈0.02-0.033
    the main stroke ends around x2≈9 while a detached positive arc (x2≈17..40)
    floats back inside the box. Stopping at the first exit dropped that arc, and
    one polyline through both would also connect them across the screen. Every
    segment is clipped instead, and pieces merge only where they meet.
    """
    pts = np.asarray(points, float)
    params = np.asarray(params, float)
    pieces = []
    for i in range(len(pts) - 1):
        start, end = pts[i], pts[i + 1]
        p0, p1 = params[i], params[i + 1]
        hit = clip_segment(start, end, box)
        if hit is None:
            continue
        u0, u1 = hit
        if u1 - u0 < 1e-12:
            continue
        cut_start = start + u0 * (end - start)
        cut_end = start + u1 * (end - start)
        cut_params = np.array([p0 + u0 * (p1 - p0), p0 + u1 * (p1 - p0)])
        if pieces and np.allclose(pieces[-1][0][-1], cut_start, atol=1e-12):
            chunk, chunk_params = pieces[-1]
            pieces[-1] = (np.vstack((chunk, cut_end)),
                          np.append(chunk_params, cut_params[1]))
        else:
            pieces.append((np.stack((cut_start, cut_end)), cut_params))
    return pieces


def split_piece(points, params, value):
    """One piece cut at a source parameter, interpolating the cut point."""
    if not (params[0] + 1e-12 < value < params[-1] - 1e-12):
        return [(points, params)]
    index = int(np.searchsorted(params, value))
    index = min(max(index, 1), len(params) - 1)
    point = polyline_point_at_param(points, params, value)
    return [
        (np.vstack((points[:index], point)), np.append(params[:index], value)),
        (np.vstack((point, points[index:])), np.insert(params[index:], 0, value)),
    ]


def pieces_between(pieces, lo, hi):
    """Pieces restricted to a source-parameter interval, split at its ends."""
    kept = []
    for points, params in pieces:
        chunks = [(points, params)]
        for value in (lo, hi):
            chunks = [part for chunk in chunks
                      for part in split_piece(chunk[0], chunk[1], value)]
        for chunk_points, chunk_params in chunks:
            middle = 0.5 * (chunk_params[0] + chunk_params[-1])
            if lo - 1e-9 <= middle <= hi + 1e-9:
                kept.append((chunk_points, chunk_params))
    return kept


def point_on_pieces(pieces, value):
    """Point at a source parameter on the drawn pieces.

    The marker must stay on a stroke: when the parameter falls inside an
    exterior gap it snaps to the nearest piece end instead of interpolating
    across the gap.
    """
    for points, params in pieces:
        if params[0] - 1e-9 <= value <= params[-1] + 1e-9:
            return polyline_point_at_param(points, params, value)
    if not pieces:
        return np.zeros(3)
    ends = [(abs(params[0] - value), points[0]) for points, params in pieces]
    ends += [(abs(params[-1] - value), points[-1]) for points, params in pieces]
    return min(ends, key=lambda item: item[0])[1]


def polyline_point_at_param(points, params, value):
    """Point on a sampled polyline at a source parameter between its vertices."""
    pts = np.asarray(points, float)
    params = np.asarray(params, float)
    index = int(np.searchsorted(params, value))
    index = min(max(index, 1), len(params) - 1)
    lo, hi = params[index - 1], params[index]
    weight = 0.0 if hi - lo < 1e-12 else (value - lo) / (hi - lo)
    return pts[index - 1] + weight * (pts[index] - pts[index - 1])


def set_shadow(mobject, pieces, forbidden, opacity):
    # Style first: write_subpaths owns the opacity so a clipped-away stroke
    # stays hidden instead of being revived by a later reset.
    mobject.set_stroke(color=SHADOW_COLOR, width=SHADOW_WIDTH)
    subpaths = [subpath for points, _ in pieces
                for subpath in clip_to_boxes(points, forbidden)]
    if not subpaths:
        hide_stroke(mobject)
        return
    write_subpaths(mobject, subpaths, opacity)


def z_axis_line(axis_index, span, samples=33):
    lo, hi = span
    params = np.linspace(lo, hi, samples)
    zeros = np.zeros_like(params)
    if axis_index == 1:
        return np.stack((params, zeros, zeros), axis=-1)
    if axis_index == 2:
        return np.stack((zeros, params, zeros), axis=-1)
    return np.stack((zeros, zeros, params), axis=-1)


def view_basis(cam_blend):
    """Blend initial H0-corrected view into final identity view."""
    # At cam=0: map display p through H0_INV before the conventional basis.
    # At cam=1: conventional basis on display/z coordinates.
    r0 = H0_INV.T @ RIGHT
    u0 = H0_INV.T @ UP
    r1 = RIGHT
    u1 = UP
    right = (1 - cam_blend) * r0 + cam_blend * r1
    up = (1 - cam_blend) * u0 + cam_blend * u1
    right = right / np.linalg.norm(right)
    # Re-orthonormalize up against right.
    up = up - np.dot(up, right) * right
    up = up / np.linalg.norm(up)
    return right, up


def project_display(points, cam_blend):
    pts = np.asarray(points, float)
    single = pts.ndim == 1
    pts = np.atleast_2d(pts)
    right, up = view_basis(cam_blend)
    xy = np.column_stack((pts @ right, pts @ up)) * SCALE
    out = np.column_stack((xy, np.zeros(len(pts))))
    return out[0] if single else out

def in_box(point, box):
    x, y = point[0], point[1]
    return box[0] <= x <= box[1] and box[2] <= y <= box[3]


def pose_blend(fraction):
    """Camera blend for a chart fraction, smoothstep between POSE_KNOTS."""
    x = float(fraction)
    for (x0, y0), (x1, y1) in zip(POSE_KNOTS[:-1], POSE_KNOTS[1:]):
        if x <= x1:
            span = x1 - x0
            t = 0.0 if span < 1e-9 else min(max((x - x0) / span, 0.0), 1.0)
            return y0 + (y1 - y0) * (3 * t * t - 2 * t * t * t)
    return POSE_KNOTS[-1][1]


def blocking_box(point, boxes):
    """First active equation box containing ``point``, if any."""
    for box in boxes or ():
        if in_box(point, box):
            return box
    return None


def axis_tip(points, forbidden):
    """Positive visible end of a projected straight axis polyline.

    ``points`` runs from the negative to the positive source parameter, so the
    positive end is ``points[-1]``; it is never re-chosen by screen distance,
    which used to flip short axes. The actual positive half-axis is clipped from
    the screen origin to its own endpoint, so the arrow lands on the last drawn
    point inside the inset frame and never on a fictitious ray past the source
    range. A tip that would land inside the equation box is pulled back to the
    last visible point of the stroke.
    """
    pts = np.asarray(points, float)
    tip = pts[-1].copy()
    base = pts[-2].copy()
    direction = tip - np.zeros(3)
    norm = np.linalg.norm(direction[:2])
    hit = clip_segment(np.zeros(3), tip, INSET_BOX)
    if hit is not None:
        tip = hit[1] * direction
    if norm > 1e-8:
        direction = direction / np.linalg.norm(direction)
        base = tip - 0.4 * direction
    box = blocking_box(tip, forbidden)
    if box is not None:
        hit = clip_segment(np.zeros(3), tip, box)
        if hit is not None and hit[0] > 1e-9:
            tip = hit[0] * tip
            if norm > 1e-8:
                base = tip - 0.4 * direction
    return base, tip


def arrow_tip(base, tip, color):
    direction = tip - base
    length = np.linalg.norm(direction[:2])
    if length < 1e-8:
        return VMobject()
    unit = direction / np.linalg.norm(direction)
    side = np.array([-unit[1], unit[0], 0.0])
    side /= np.linalg.norm(side)
    left = tip - TIP_LENGTH * unit + 0.45 * TIP_LENGTH * side
    right = tip - TIP_LENGTH * unit - 0.45 * TIP_LENGTH * side
    return Polygon(tip, left, right, color=color, fill_color=color,
                   fill_opacity=1.0, stroke_width=0)


def clip_segment(start, end, forbidden):
    left, right, bottom, top = forbidden
    x0, y0 = start[:2]
    x1, y1 = end[:2]
    dx, dy = x1 - x0, y1 - y0
    p = (-dx, dx, -dy, dy)
    q = (x0 - left, right - x0, y0 - bottom, top - y0)
    u0, u1 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-14:
            if qi < 0:
                return None
            continue
        t = qi / pi
        if pi < 0:
            u0 = max(u0, t)
        else:
            u1 = min(u1, t)
        if u0 > u1:
            return None
    return u0, u1


def clip_to_boxes(points, boxes):
    """Keep the pieces outside every active equation box."""
    pieces = [np.asarray(points, float)]
    for box in boxes or ():
        pieces = [piece for chunk in pieces for piece in clip_polyline(chunk, box)]
        if not pieces:
            return []
    return pieces


def clip_polyline(points, forbidden):
    if forbidden is None or len(points) < 2:
        return [np.asarray(points)]
    left, right, bottom, top = forbidden
    pieces = []

    def outside(point):
        x, y = point[:2]
        return not (left <= x <= right and bottom <= y <= top)

    for start, end in zip(points[:-1], points[1:]):
        start = np.asarray(start, float)
        end = np.asarray(end, float)
        hit = clip_segment(start, end, forbidden)
        if hit is None:
            if outside(start) and outside(end):
                pieces.append(np.stack((start, end)))
            continue
        u0, u1 = hit
        if u0 > 1e-9:
            pieces.append(np.stack((start, start + u0 * (end - start))))
        if u1 < 1 - 1e-9:
            pieces.append(np.stack((start + u1 * (end - start), end)))
    if not pieces:
        return []
    merged = [pieces[0]]
    for piece in pieces[1:]:
        if np.allclose(merged[-1][-1], piece[0]):
            merged[-1] = np.vstack((merged[-1], piece[1:]))
        else:
            merged.append(piece)
    return merged


def hide_stroke(mobject):
    mobject.set_points_as_corners(np.zeros((2, 3)))
    mobject.set_stroke(opacity=0)


def write_subpaths(mobject, subpaths, opacity):
    """Lay separate polylines on one mobject without joining them."""
    mobject.set_points_as_corners(np.asarray(subpaths[0], float))
    for subpath in subpaths[1:]:
        mobject.start_new_path(np.asarray(subpath[0], float))
        if len(subpath) > 1:
            mobject.add_points_as_corners(np.asarray(subpath[1:], float))
    mobject.set_stroke(opacity=opacity)


def set_clipped(mobject, points, forbidden, opacity):
    # Cairo clips to the framebuffer, so only the visible equation cards are cut
    # out here; clip_polyline keeps the exterior pieces of a forbidden region.
    subpaths = clip_to_boxes(points, forbidden)
    if not subpaths:
        hide_stroke(mobject)
        return
    write_subpaths(mobject, subpaths, opacity)


def set_pieces(mobject, pieces, forbidden, opacity):
    """Draw every (points, params) piece as its own path, equation-clipped."""
    subpaths = [subpath for points, _ in pieces
                for subpath in clip_to_boxes(points, forbidden)]
    if not subpaths:
        hide_stroke(mobject)
        return
    write_subpaths(mobject, subpaths, opacity)


def dash_subpaths(mobject, subpaths, opacity, dash=0.16, gap=0.11):
    """Alternating dash segments along each subpath; each restarts with a dash."""
    started = False
    for piece in subpaths:
        piece = np.asarray(piece, float)
        if len(piece) < 2:
            continue
        cursor = 0.0
        draw = True
        for start, end in zip(piece[:-1], piece[1:]):
            seg = end - start
            length = float(np.linalg.norm(seg[:2]))
            if length < 1e-9:
                continue
            direction = seg / length
            consumed = 0.0
            while consumed < length - 1e-9:
                remaining = (dash if draw else gap) - cursor
                step = min(remaining, length - consumed)
                a = start + consumed * direction
                b = start + (consumed + step) * direction
                if draw and step > 1e-9:
                    if not started:
                        mobject.set_points_as_corners(np.stack((a, b)))
                        started = True
                    else:
                        mobject.start_new_path(a)
                        mobject.add_points_as_corners([b])
                consumed += step
                cursor += step
                if cursor + 1e-9 >= (dash if draw else gap):
                    cursor = 0.0
                    draw = not draw
    if not started:
        hide_stroke(mobject)
        return
    mobject.set_stroke(opacity=opacity)


def set_dashed_clipped(mobject, points, forbidden, opacity, dash=0.16, gap=0.11):
    """Exact equation-box exterior clip, then alternating dash segments."""
    dash_subpaths(mobject, clip_to_boxes(points, forbidden), opacity, dash, gap)


def set_dashed_pieces(mobject, pieces, forbidden, opacity, dash=0.16, gap=0.11):
    """Same dashes for several (points, params) pieces, each its own path."""
    dash_subpaths(mobject,
                  [subpath for points, _ in pieces
                   for subpath in clip_to_boxes(points, forbidden)],
                  opacity, dash, gap)


def make_line(color, width):
    return VMobject(stroke_color=color, stroke_width=width, fill_opacity=0.0)


def equation_opacity(card):
    """Ink actually on screen for a MathTex card.

    A MathTex keeps its glyphs in submobjects and leaves its own fill opacity
    at 0, so ``card.get_fill_opacity()`` reports nothing whether the formula is
    on screen or not. The animated opacity lives on the glyph family, which is
    what decides whether the card may cut the net.
    """
    return max((member.get_fill_opacity()
                for member in card.family_members_with_points()), default=0.0)


def equation_boxes(cards, pad=EQUATION_PAD):
    """Padded screen boxes of the equation cards that are actually visible."""
    boxes = []
    for card in cards:
        if equation_opacity(card) < EQUATION_VISIBLE:
            continue
        boxes.append((
            card.get_left()[0] - pad, card.get_right()[0] + pad,
            card.get_bottom()[1] - pad, card.get_top()[1] + pad,
        ))
    return tuple(boxes)


class Example82CoordinateWarp(ThreeDScene):
    def construct(self):
        self.camera.background_color = WHITE
        # Geometry uses a custom orthographic map; keep Manim camera idle.
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES, zoom=1)

        time = ValueTracker(0)
        fraction = ValueTracker(0)
        x_grid_opacity = ValueTracker(GRID_OPACITY)
        z_grid_opacity = ValueTracker(0)
        x_axis_opacity = ValueTracker(1)
        z_axis_opacity = ValueTracker(0)
        trail_opacity = ValueTracker(1)

        def project_material(points):
            return project_display(
                chart(np.asarray(points, float), fraction.get_value()),
                pose_blend(fraction.get_value()),
            )

        def project_z(points):
            return project_display(np.asarray(points, float),
                                   pose_blend(fraction.get_value()))

        # Sparse material grid covering the trajectory region.
        x1_levels = np.unique(np.append(
            np.arange(X1_RANGE[0], X1_RANGE[1] + 1e-9, GRID_STEP), X1_RANGE[1]))
        x3_levels = np.unique(np.append(
            np.arange(X3_RANGE[0], X3_RANGE[1] + 1e-9, GRID_STEP), X3_RANGE[1]))
        grid_sources = []
        for x2 in X2_LEVELS:
            for x1 in x1_levels:
                grid_sources.append(np.column_stack((
                    np.full(25, x1), np.full(25, x2), np.linspace(*X3_RANGE, 25))))
            for x3 in x3_levels:
                grid_sources.append(np.column_stack((
                    np.linspace(*X1_RANGE, 25), np.full(25, x2), np.full(25, x3))))
        for x1, x3 in product(x1_levels[::2], x3_levels[::2]):
            grid_sources.append(np.column_stack((
                np.full(17, x1), np.linspace(*X2_GRID_RANGE, 17), np.full(17, x3))))
        x_grid = [(make_line(GRID_COLOR, GRID_WIDTH), source) for source in grid_sources]

        # Orthogonal z-grid (never through chart).
        z_grid_sources = []
        z1_levels = np.arange(Z1_RANGE[0], Z1_RANGE[1] + 1e-9, Z_GRID)
        z2_levels = np.arange(Z2_RANGE[0], Z2_RANGE[1] + 1e-9, Z_GRID)
        z3_levels = np.arange(Z3_RANGE[0], Z3_RANGE[1] + 1e-9, Z_GRID)
        for z2 in z2_levels[::2]:
            for z1 in z1_levels:
                z_grid_sources.append(np.column_stack((
                    np.full(21, z1), np.full(21, z2), np.linspace(*Z3_RANGE, 21))))
            for z3 in z3_levels:
                z_grid_sources.append(np.column_stack((
                    np.linspace(*Z1_RANGE, 21), np.full(21, z2), np.full(21, z3))))
        for z1, z3 in product(z1_levels[::2], z3_levels[::2]):
            z_grid_sources.append(np.column_stack((
                np.full(17, z1), np.linspace(*Z2_RANGE, 17), np.full(17, z3))))
        z_grid = [(make_line(GRID_COLOR, GRID_WIDTH), source) for source in z_grid_sources]

        axis_sources = [
            axis_source(1, X1_AXIS_RANGE),
            x2_axis_source(),
            axis_source(3, X3_AXIS_RANGE),
        ]
        x2_params = x2_axis_params()
        x2_shadows = [make_line(SHADOW_COLOR, SHADOW_WIDTH) for _ in range(2)]
        x_axes = []
        x_tips = []
        x_labels = []
        for index, source in enumerate(axis_sources):
            x_axes.append((make_line(X_AXIS_COLOR, X_AXIS_WIDTH), source))
            x_tips.append(VMobject())
            x_labels.append(MathTex(rf'x_{index + 1}', font_size=LABEL_FONT, color=X_AXIS_COLOR))

        z_sources = [
            z_axis_line(1, Z1_RANGE),
            z_axis_line(2, Z2_RANGE),
            z_axis_line(3, Z3_RANGE),
        ]
        z_axes = []
        z_tips = []
        z_labels = []
        for index, source in enumerate(z_sources):
            z_axes.append((make_line(Z_AXIS_COLOR, Z_AXIS_WIDTH), source))
            z_tips.append(VMobject())
            z_labels.append(MathTex(rf'z_{index + 1}', font_size=LABEL_FONT, color=Z_AXIS_COLOR))

        traces = []
        for state, color in zip(INITIAL_STATES, TRAIL_COLORS):
            trail = VMobject(stroke_color=color, stroke_width=TRAIL_WIDTH)
            marker = Dot(radius=0.07, color=color, stroke_color=WHITE, stroke_width=2)
            traces.append((state, trail, marker))

        physical = MathTex(PHYSICAL_TEX, font_size=EQUATION_FONT, color=EQUATION_COLOR)
        transform = MathTex(TRANSFORM_TEX, font_size=EQUATION_FONT, color=EQUATION_COLOR)
        design = MathTex(DESIGN_TEX, font_size=EQUATION_FONT, color=EQUATION_COLOR)
        for card in (physical, transform, design):
            card.to_corner(UL, buff=0.28)
        transform.set_opacity(0)
        design.set_opacity(0)
        self.add_fixed_in_frame_mobjects(physical, transform, design)

        def current_forbidden():
            # Only the equation cards actually on screen may cut the net; the
            # union of all three left a permanent oversized white hole. Their
            # ink sits on the glyph submobjects, not on the MathTex itself.
            return equation_boxes((physical, transform, design))

        previous = None

        def place_label(label, base, tip, forbidden, opacity):
            direction = tip - base
            norm = np.linalg.norm(direction[:2])
            if norm < 1e-8:
                label.set_opacity(0)
                return
            direction = direction / norm
            side = np.array([-direction[1], direction[0], 0.0])
            # Sit beside the stroke, never on it: step back along the axis and
            # out sideways, preferring the side clear of the equation box.
            candidates = [tip - 0.30 * direction + sign * 0.34 * side
                          for sign in (1.0, -1.0)]
            anchor = next(
                (c for c in candidates
                 if blocking_box(c, forbidden) is None and in_box(c, LABEL_BOX)),
                next((c for c in candidates if blocking_box(c, forbidden) is None),
                     candidates[0]))
            label.move_to(anchor)
            label.set_opacity(opacity)

        def sync(_):
            nonlocal previous
            state = (
                time.get_value(), fraction.get_value(), pose_blend(fraction.get_value()),
                x_grid_opacity.get_value(), z_grid_opacity.get_value(),
                x_axis_opacity.get_value(), z_axis_opacity.get_value(),
                trail_opacity.get_value(),
                equation_opacity(physical), equation_opacity(transform),
                equation_opacity(design),
            )
            if state == previous:
                return
            previous = state
            forbidden = current_forbidden()

            for line, source in x_grid:
                set_clipped(line, project_material(source), forbidden,
                            x_grid_opacity.get_value())
            for line, source in z_grid:
                set_clipped(line, project_z(source), forbidden,
                            z_grid_opacity.get_value())

            # Material / warped x-axes. After the warp they become gray dashes.
            warped = fraction.get_value() >= 0.98
            x_color = X_IMAGE_COLOR if warped else X_AXIS_COLOR
            x_width = X_IMAGE_WIDTH if warped else X_AXIS_WIDTH
            for index, (tip, label, (line, source)) in enumerate(
                    zip(x_tips, x_labels, x_axes)):
                points = project_material(source)
                if index == 1:
                    # Curved and long: keep every interior subpath (the warped
                    # image can leave the trim box and come back) and shade the
                    # parts where the chart is singular or folded. Each subpath
                    # stays a separate stroke, so nothing is drawn across a gap.
                    pieces = trim_axis(points, x2_params, TRIM_BOX)
                    shade = SHADOW_OPACITY * x_axis_opacity.get_value()
                    set_shadow(x2_shadows[0],
                               pieces_between(pieces, -np.inf, X2_SINGULAR),
                               forbidden, shade)
                    set_shadow(x2_shadows[1],
                               pieces_between(pieces, X2_FOLD, np.inf),
                               forbidden, shade)
                    if warped:
                        set_dashed_pieces(line, pieces, forbidden,
                                          x_axis_opacity.get_value())
                    else:
                        set_pieces(line, pieces, forbidden,
                                   x_axis_opacity.get_value())
                elif warped:
                    set_dashed_clipped(line, points, forbidden, x_axis_opacity.get_value())
                else:
                    set_clipped(line, points, forbidden, x_axis_opacity.get_value())
                line.set_stroke(color=x_color, width=x_width)
                if index == 1:
                    # Border-following tips slide along the frame and teleport
                    # when the curved image grazes a corner, so the marker sits
                    # at one fixed source parameter on the drawn stroke.
                    base = point_on_pieces(
                        pieces, X2_ARROW_SOURCE - X2_ARROW_BACKSTEP)
                    end = point_on_pieces(pieces, X2_ARROW_SOURCE)
                else:
                    base, end = axis_tip(points, forbidden=forbidden)
                tip.become(arrow_tip(base, end, color=x_color))
                tip.set_opacity(x_axis_opacity.get_value())
                place_label(label, base, end, forbidden,
                            x_axis_opacity.get_value() * (0.55 if warped else 1.0))
                label.set_color(x_color)

            for tip, label, (line, source) in zip(z_tips, z_labels, z_axes):
                points = project_z(source)
                set_clipped(line, points, forbidden, z_axis_opacity.get_value())
                base, end = axis_tip(points, forbidden=forbidden)
                tip.become(arrow_tip(base, end, color=Z_AXIS_COLOR))
                tip.set_opacity(z_axis_opacity.get_value())
                place_label(label, base, end, forbidden, z_axis_opacity.get_value())

            samples = np.linspace(0, time.get_value(), 81)
            opacity = trail_opacity.get_value()
            for state0, trail, marker in traces:
                if time.get_value() <= 1e-9:
                    trail.set_stroke(opacity=0)
                    marker.move_to(project_material(state0)).set_opacity(opacity)
                    continue
                positions = project_material(inverse_chart(design_path(state0, samples)))
                set_clipped(trail, positions, forbidden, opacity)
                marker.move_to(positions[-1]).set_opacity(opacity)

        driver = VMobject()
        sync(driver)
        driver.add_updater(sync)

        geometry = [
            *(line for line, _ in x_grid),
            *(line for line, _ in z_grid),
            *x2_shadows,
            *(line for line, _ in x_axes), *x_tips, *x_labels,
            *(line for line, _ in z_axes), *z_tips, *z_labels,
        ]
        for _, trail, marker in traces:
            geometry.extend((trail, marker))
        self.add(driver, *geometry)
        self.add_fixed_in_frame_mobjects(*geometry)

        # Phase 1: establish x-frame (~2s).
        self.wait(2)
        # Phase 2: physical motion. Same model-time speed as the later replay.
        self.play(
            time.animate.set_value(MODEL_DURATION),
            run_time=PHYSICAL_MOTION_RUNTIME,
            rate_func=linear,
        )
        # Phase 3: freeze time, warp (~8s).
        self.play(
            physical.animate.set_opacity(0),
            transform.animate.set_opacity(1),
            run_time=0.8,
        )
        # The pose rotates with the chart: a fixed physical pose would collapse
        # the warped z-space to a narrow band and empty the frame sides.
        self.play(
            fraction.animate.set_value(1),
            run_time=7.2,
            rate_func=smooth,
        )
        # Phase 4: introduce z-axes / grids (~3s); the pose is already final.
        self.play(
            transform.animate.set_opacity(0),
            design.animate.set_opacity(1),
            x_grid_opacity.animate.set_value(0),
            z_grid_opacity.animate.set_value(GRID_OPACITY),
            x_axis_opacity.animate.set_value(0.45),
            z_axis_opacity.animate.set_value(1),
            run_time=3,
            rate_func=smooth,
        )
        # Phase 5: replay design motion (~6s).
        self.play(trail_opacity.animate.set_value(0), run_time=0.35)
        time.set_value(0)
        self.play(trail_opacity.animate.set_value(1), run_time=0.35)
        self.play(
            time.animate.set_value(DESIGN_MODEL_DURATION),
            run_time=DESIGN_MOTION_RUNTIME,
            rate_func=linear,
        )
        # Phase 6: hold (~2s).
        self.wait(2)
