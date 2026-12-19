"""Autonomous coordinate linearization shown through one chart homotopy."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DEGREES,
    Dot3D,
    MathTex,
    Rectangle,
    ThreeDCamera,
    ThreeDScene,
    ValueTracker,
    VMobject,
    VGroup,
    WHITE,
    linear,
    smooth,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# Export params live in export.py (pixels/fps/background; camera frame is set in construct).
film_utils.apply_scene_export(Path(__file__), "AutonomousCoordinateLinearization3D")

try:
    from .model import (
        H_s,
        axis_sources,
        grid_sources,
        mapped_grid,
        mapped_markers,
        mapped_trajectories,
    )
except ImportError:  # Manim may import this file as a top-level scene module.
    from model import (
        H_s,
        axis_sources,
        grid_sources,
        mapped_grid,
        mapped_markers,
        mapped_trajectories,
    )

# Delivered frame: 24.8 seconds at 1800x1200 (3:2) and 30 fps.
PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE = 1800, 1200, 30
T_X_RUN = 8.0
T_CHART_MORPH = 6.0
T_Z_RUN = 9.0
T_FINAL_HOLD = 1.0
#: Duration of each half of the marker fade that brackets the model-clock
#: rewind at the end of the chart morph.  The two halves add 0.8 s to the
#: delivered timeline, so the total is 24.8 s, not 24 s.
MARKER_FADE_SECONDS = 0.4
T_MORPH_END = T_X_RUN + T_CHART_MORPH
T_Z_START = T_MORPH_END + 2.0 * MARKER_FADE_SECONDS
T_Z_END = T_Z_START + T_Z_RUN
T_TOTAL = T_Z_END + T_FINAL_HOLD
MODEL_TIME_PER_VIDEO_SECOND = 0.15
T_X_END = T_X_RUN * MODEL_TIME_PER_VIDEO_SECOND
#: Model time reached at the end of the z run.  The z run replays the same
#: exact autonomous solution from model time 0, so its span is the z run's
#: own duration, not a continuation of the x-run end value.
T_Z_MODEL_END = T_Z_RUN * MODEL_TIME_PER_VIDEO_SECOND
#: Elevation of the fixed shot.  A 60 degree elevation looks down into the
#: wireframe room from above: the floor reads as a floor and both rear walls
#: rise behind the chart origin, so the frame shows genuine width, height and
#: depth instead of a single flat plane.
CAMERA_PHI = 60.0 * DEGREES
#: Azimuth of the fixed shot.  The 30 degree azimuth is a true three-quarter
#: view into the room corner: the x1 axis projects up and to the left, the x2
#: axis to the right and the x3 axis down the frame centre, and all three
#: screen-line separations exceed 45 degrees.  The zero azimuth used by the
#: first version projected x1 and x3 onto the *same* vertical screen line,
#: which is what made the scene read as two-dimensional.  The viewing
#: direction is also well away from all four initial ray directions: every
#: one of them keeps at least 88% of its length on screen, so none is seen
#: end-on.
CAMERA_THETA = 30.0 * DEGREES
#: Initial uniform zoom of the scene camera at chart value ``s = 0``.
#: The camera itself still points at the scene origin, so the chart origin
#: projects exactly onto the frame centre.
CAMERA_ZOOM = 1.0
#: Extra uniform camera zoom applied as the chart morphs to the design
#: chart.  The zoom is a single isotropic factor centred on the frame
#: origin: it changes the framing of the shot, not the geometry of the
#: chart, so the four straight design rays stay straight and the axes
#: keep their meaning.  At ``s = 1`` the camera is zoomed by
#: ``1 + CAMERA_ZOOM_GAIN``.
#:
#: The gain is modest because the four retuned per-orbit amplitudes
#: already carry the orbit starts into the outer frame band.  ``H_s``
#: bends the room and the orbits outward in the middle of the morph (the
#: ``lambda(s)`` bulge peaks near ``s = 1/2``), so the drawn content is
#: widest halfway through; at 0.15 the four orbits, their markers and the
#: visible part of the grid stay inside the frame at every sampled chart
#: value, while the design chart still closes slightly tighter on the
#: four straight rays.
CAMERA_ZOOM_GAIN = 0.15
#: Focal distance of the delivered shot.  The value is very large but
#: finite: Manim's own projection computes ``focal / (focal - z)``, which
#: degenerates to ``inf / inf`` for an infinite focal distance.  At 1e9
#: the perspective factor differs from 1 by less than 2e-9 over the whole
#: scene extent, so the four straight design rays project to straight
#: image segments at every depth, and the exact inverse stays finite.
CAMERA_FOCAL_DISTANCE = 1.0e9
#: Centre of the chart-to-scene display calibration.  The chart is scaled
#: about this chart point, so it fixes where the drawn geometry sits.  It is
#: the chart origin: the coordinate-axis intersection is the camera target
#: and therefore projects onto the frame centre, with no display-only pan.
CHART_CENTER = np.zeros(3)
#: Uniform display scaling of the drawn chart.  The scale is a single
#: positive number: the chart is not anisotropically stretched, so a
#: straight design ray stays straight and the four tetrahedral rays keep
#: their true relative geometry.  Camera orientation, not space warping,
#: is what separates the four rays on screen.  The scale is a display
#: transform only: the model, the homotopy and the axis meanings are
#: untouched.
#:
#: The value is fixed for the whole animation.  The final framing is
#: reached by the camera zoom instead, which is an isotropic change of
#: the shot and not a deformation of the chart.  At 1.45 the four orbits and
#: their markers span most of the frame height in the opening chart, and the
#: room's floor and two rear walls sit behind them as a compact corner block.
SCENE_SCALE = 1.45
GRID_COLOR = "#C9D0D5"
GRID_WIDTH = 1.8
GRID_OPACITY = 0.55
AXIS_COLOR = "#44484D"
AXIS_WIDTH = 4.0
#: Colours of the four drawn trajectories.  The first tetrahedral ray
#: keeps the original magenta and therefore keeps the visual focus; the
#: three secondary rays use muted tones so they read as supporting
#: curves rather than as four competing highlights.
PATH_COLORS = ("#C026A7", "#3F6FA8", "#B08A3E", "#6E8F6A")
#: Stroke widths of the four drawn trajectories.  The primary carries the
#: focus; the secondary curves are drawn thinner but still clearly bold.
PATH_WIDTHS = (8.0, 6.0, 6.0, 6.0)
#: Stroke opacities of the four drawn trajectories.  The secondary curves
#: are less opaque, which keeps them clearly behind the primary.
PATH_OPACITIES = (0.95, 0.80, 0.80, 0.80)
#: Radii of the four state markers.  The secondary markers are modestly
#: smaller than the primary one.
MARKER_RADII = (0.13, 0.11, 0.11, 0.11)
#: The primary trajectory keeps the original magenta, the colour the
#: single-orbit scene used.
PATH_COLOR = PATH_COLORS[0]

#: Axis polylines are clipped to this inset rectangle of the raster frame.
#: The inset is the modest margin reserved for the arrowhead glyph and
#: the label beside it, so neither has to draw on or beyond the raster
#: border.
FRAME_INSET_PX = 24.0

#: Arrowheads on the positive ends of the drawn axes.  The apex is the
#: positive end of the clipped, actually drawn shaft: the tip rides the
#: clipped run, so it always sits on its own axis as ``H_s`` morphs and
#: never leaves the visible shaft.  The head is a filled triangle whose
#: plane faces the camera, so it is built from screen-space pixels and
#: converted back to scene units.  The sizes are given in raster pixels
AXIS_TIP_LENGTH_PX = 44.0
AXIS_TIP_BASE_PX = 48.0

#: Gap, in raster pixels, left between the base of the arrowhead and the
#: near edge of the label glyph box along the axis tangent.
AXIS_LABEL_GAP_PX = 8.0
#: Extra backward distance, in raster pixels, that each label keeps from
#: the base of its arrowhead along the axis tangent, on top of the common
#: gap.  It separates the glyph from its own arrowhead and from the
#: neighbouring labels: the x3 glyph shares the top frame edge with the
#: x1 glyph for a short stretch of the morph, so it is pushed a further
#: ``50`` px down its own axis.  With these values no glyph box ever
#: overlaps another glyph box or an arrowhead at any sampled chart value.
AXIS_LABEL_EXTRA_BACK_PX = (0.0, 0.0, 50.0)
AXIS_LABEL_FONT_SIZE = 52
#: Perpendicular distance in raster pixels between the label centre and
#: its own axis, measured along the axis's own screen perpendicular: the
#: label sits immediately behind the arrowhead, along the axis tangent,
#: and is then pushed sideways by this constant, so it rides its own
#: axis's positive end continuously and stays fully inside the viewport
#: for every chart value.  The sign picks the side of the axis: negative
#: puts the label on the opposite side.
AXIS_LABEL_PERPENDICULAR_PX = (34.0, 30.0, -30.0)
#: Padding of the opaque backing plate under a label, in raster pixels.
#: The padding is deliberately small: the plate only has to keep the
#: glyph legible where a secondary trajectory runs behind it, and a wide
#: plate would clip the state markers that pass close to the label.
AXIS_LABEL_BACKING_PX = 2.0
#: Paint indices of the axis labels.  The paths carry 0, so the plate is
#: painted just above them and covers a trajectory that runs behind the
#: label; the markers are painted above the plate so a marker that runs
#: close to a label stays visible; and the glyph is painted above both, so
#: the coordinate name stays readable.
AXIS_LABEL_PLATE_Z_INDEX = 1.0
AXIS_LABEL_MARKER_Z_INDEX = 2.0
AXIS_LABEL_GLYPH_Z_INDEX = 3.0
#: Paint index of the axis arrowheads.  The heads sit above the grid and
#: the axis shafts, so a nearer grid line cannot paint over a farther
#: head.
AXIS_HEAD_Z_INDEX = 1.5
#: The bold TeX template used by the axis labels.
BOLD_TEX_TEMPLATE = film_utils.bold_tex_template()

#: Font size of the two endpoint system panels.  The x-panel is the
#: widest of the two, so it sets the readable size of both.  The panels
#: are deliberately large: the user asked for the endpoint systems to be
#: read at a glance, and for this scene the opaque plate is allowed to
#: cover a curve or an axis that runs behind it.
EQUATION_PANEL_FONT_SIZE = 48
#: Padding of the opaque white plate behind a system panel, in raster
#: pixels.  The plate keeps the glyph legible over the pale grid.
EQUATION_PANEL_BACKING_PX = 14.0
#: Margin, in raster pixels, between the panel plate and the top and
#: right frame borders.  Both panels are anchored by the same top-right
#: corner: the plate's own bounding box is measured, and the plate is
#: then moved so that this margin is respected on both sides.  Nothing
#: is guessed about the panel width, so a longer formula can never be
#: clipped by the right frame edge.
EQUATION_PANEL_MARGIN_PX = 24.0
#: Paint indices of the system panel.  The plate is painted above the
#: paths and the axes, the glyph above the plate.
EQUATION_PANEL_PLATE_Z_INDEX = 4.0
EQUATION_PANEL_GLYPH_Z_INDEX = 5.0

#: Duration of the brief cross-fade between the two endpoint system
#: panels.  The physical system fades out over the last 0.4 s of the x
#: run, so it is gone before the chart morph starts, and the design
#: system fades in over the first 0.4 s after the morph ends.
PANEL_FADE_SECONDS = 0.4

#: The physical-coordinate system, exactly as implemented by
#: :func:`autonomous_rhs`.
X_SYSTEM_TEX = (
    r"\left\{\begin{aligned}"
    r"\dot x_1&=-x_1\\"
    r"\dot x_2&=-x_2+x_1^2\\"
    r"\dot x_3&=-x_3+2x_1(x_2+x_1^2)"
    r"\end{aligned}\right."
)

#: The design-coordinate system, exactly ``z_dot = -z``.
Z_SYSTEM_TEX = (
    r"\left\{\begin{aligned}"
    r"\dot z_1&=-z_1\\"
    r"\dot z_2&=-z_2\\"
    r"\dot z_3&=-z_3"
    r"\end{aligned}\right."
)

_REFERENCE_CAMERA = None

#: The camera zoom currently in force.  It is set from the chart value by
#: :func:`set_camera_zoom` and read by every projection helper, so the
#: grid, the axes, the arrowheads, the curves, the markers and the label
#: anchors are all projected with the same zoom and nothing is scaled
#: twice.
_CURRENT_ZOOM = CAMERA_ZOOM


def camera_zoom(s):
    """Uniform camera zoom at chart value ``s``.

    The zoom grows linearly from :data:`CAMERA_ZOOM` at ``s = 0`` to
    ``CAMERA_ZOOM * (1 + CAMERA_ZOOM_GAIN)`` at ``s = 1``.  It is a single
    isotropic factor centred on the frame origin: it changes the framing
    of the shot, not the geometry of the chart.
    """
    return CAMERA_ZOOM * (1.0 + CAMERA_ZOOM_GAIN * float(s))


def set_camera_zoom(s):
    """Set the camera zoom that belongs to chart value ``s``.

    The zoom is a single isotropic factor centred on the frame origin, so
    it changes the framing of the shot and not the geometry of the chart.
    Every projected quantity is computed with this zoom, so nothing is
    scaled twice.
    """
    global _CURRENT_ZOOM
    _CURRENT_ZOOM = camera_zoom(s)
    camera = reference_camera()
    camera.set_zoom(_CURRENT_ZOOM)
    return _CURRENT_ZOOM


def reference_camera():
    """A camera carrying the scene orientation, for geometry checks."""
    global _REFERENCE_CAMERA
    if _REFERENCE_CAMERA is None:
        camera = ThreeDCamera(
            pixel_width=PIXEL_WIDTH,
            pixel_height=PIXEL_HEIGHT,
            frame_rate=FRAME_RATE,
        )
        camera.set_phi(CAMERA_PHI)
        camera.set_theta(CAMERA_THETA)
        camera.set_zoom(CAMERA_ZOOM)
        camera.frame_center = np.zeros(3)
        camera.reset_rotation_matrix()
        camera.focal_distance = CAMERA_FOCAL_DISTANCE
        camera.focal_distance_tracker.set_value(CAMERA_FOCAL_DISTANCE)
        camera.frame_width = PIXEL_WIDTH / 100.0
        camera.frame_height = PIXEL_HEIGHT / 100.0
        _REFERENCE_CAMERA = camera
    _REFERENCE_CAMERA.set_zoom(_CURRENT_ZOOM)
    return _REFERENCE_CAMERA

def perspective_factor(depth):
    """Scale a scene direction by the delivered projection.

    The delivered shot uses a very large focal distance, so the factor
    ``focal / (focal - depth)`` is 1 to within 2e-9 over the whole scene
    extent and a straight ray projects to a straight image segment.  The
    helper keeps the exact inverse finite: it never divides by an infinite
    focal distance.
    """
    focal = float(CAMERA_FOCAL_DISTANCE)
    if not np.isfinite(focal):
        return 1.0
    return focal / (focal - float(depth))


def frame_scale():
    """Pixels per scene unit in the fixed-in-frame overlay plane."""
    return PIXEL_WIDTH / reference_camera().frame_width


def chart_to_scene(points):
    """Apply the fixed display calibration after the mathematical chart map.

    The calibration is a single uniform scale about :data:`CHART_CENTER`,
    which is the chart origin, with no extra translation.  It is a
    display transform only: the model, the homotopy and the axis
    meanings are untouched.  Because the camera also points at the scene
    origin, the chart origin — the intersection of the three coordinate
    axes — projects exactly onto the frame centre.
    """
    points = np.asarray(points, dtype=float)
    return (points - CHART_CENTER) * SCENE_SCALE

def project_to_subpixel(points_scene):
    """Raster coordinates of 3D scene points under the fixed scene camera."""
    points = np.atleast_2d(np.asarray(points_scene, dtype=float))
    return reference_camera().points_to_subpixel_coords(None, points)


def chart_to_subpixel(points_chart):
    """Raster coordinates of chart points after the display calibration."""
    return project_to_subpixel(chart_to_scene(points_chart))


def scene_depth(point):
    """Camera depth of one scene point along the viewing axis."""
    camera = reference_camera()
    point = np.asarray(point, dtype=float)
    return float(point @ camera.get_rotation_matrix()[2, :])


def screen_to_scene(pixels, depth):
    """Lift raster coordinates back to scene points at a fixed camera depth.

    This is the exact inverse of the scene camera projection: a point at
    camera depth ``d`` is scaled by the perspective factor
    :func:`perspective_factor` and by the camera zoom on its way to the
    image plane.  The delivered shot is orthographic, so the factor is
    exactly 1 and the inverse never divides by an infinite focal
    distance.
    """
    pixels = np.atleast_2d(np.asarray(pixels, dtype=float))
    camera = reference_camera()
    factor = perspective_factor(depth)
    scale = 1.0 / (factor * camera.get_zoom())
    x = (pixels[:, 0] - PIXEL_WIDTH / 2.0) * (camera.frame_width / PIXEL_WIDTH) * scale
    y = (PIXEL_HEIGHT / 2.0 - pixels[:, 1]) * (camera.frame_height / PIXEL_HEIGHT) * scale
    camera_points = np.stack((x, y, np.full(len(pixels), depth)), axis=-1)
    return camera_points @ camera.get_rotation_matrix()


def frame_to_subpixel(points_frame):
    """Raster coordinates of fixed-in-frame mobject points."""
    points = np.atleast_2d(np.asarray(points_frame, dtype=float))
    camera = reference_camera()
    shifted = points - camera.frame_center
    x = shifted[:, 0] * frame_scale() + PIXEL_WIDTH / 2.0
    y = -shifted[:, 1] * (PIXEL_HEIGHT / camera.frame_height) + PIXEL_HEIGHT / 2.0
    return np.stack((x, y), axis=-1)


def subpixel_to_frame(pixels):
    """Inverse of :func:`frame_to_subpixel`, keeping z at zero."""
    pixels = np.atleast_2d(np.asarray(pixels, dtype=float))
    camera = reference_camera()
    x = (pixels[:, 0] - PIXEL_WIDTH / 2.0) / frame_scale()
    y = (PIXEL_HEIGHT / 2.0 - pixels[:, 1]) / (PIXEL_HEIGHT / camera.frame_height)
    return np.stack((x, y, np.zeros(len(pixels))), axis=-1)


def frame_inset_rect():
    """The inset raster rectangle that keeps the drawn axes inside the frame."""
    return (FRAME_INSET_PX, FRAME_INSET_PX,
            PIXEL_WIDTH - FRAME_INSET_PX, PIXEL_HEIGHT - FRAME_INSET_PX)

def _inside_rect(points, rect):
    points = np.atleast_2d(np.asarray(points, dtype=float))
    return ((points[:, 0] >= rect[0]) & (points[:, 0] <= rect[2])
            & (points[:, 1] >= rect[1]) & (points[:, 1] <= rect[3]))


def _segment_rect_interval(start, end, rect):
    """Parameter interval of a segment inside an axis-aligned rectangle."""
    t0, t1 = 0.0, 1.0
    for axis in (0, 1):
        low, high = rect[axis], rect[axis + 2]
        delta = float(end[axis] - start[axis])
        if abs(delta) < 1e-12:
            if start[axis] < low or start[axis] > high:
                return None
            continue
        first = (low - start[axis]) / delta
        second = (high - start[axis]) / delta
        if first > second:
            first, second = second, first
        t0 = max(t0, first)
        t1 = min(t1, second)
        if t0 > t1:
            return None
    return t0, t1



def clip_to_frame(points_chart):
    """Clip a mapped chart polyline to the frame inset.

    Screening happens in raster space; the cut points are linear
    interpolations on the crossing segments, evaluated with the same
    parameter on the chart and raster polylines, so the visible run varies
    continuously with the chart parameter instead of snapping to samples.

    The drawn axis must stay connected to the chart origin, so the
    returned run is the one that **contains the source origin**: the run
    whose source index range covers the midpoint of the source polyline.
    Only when no run covers the origin does it fall back to the run that
    reaches the positive end of the source polyline (the run with the
    highest last index).  The source ordering is preserved, so the last
    point of the returned run is the positive end of the visible shaft.
    Returns ``None`` when no sample lies inside the inset.
    """
    chart_points = np.atleast_2d(np.asarray(points_chart, dtype=float))
    pixels = chart_to_subpixel(chart_points)
    rect = frame_inset_rect()
    inside = _inside_rect(pixels, rect)
    if not inside.any():
        return None

    runs = []
    start = None
    for index, flag in enumerate(inside):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            runs.append((start, index - 1))
            start = None
    if start is not None:
        runs.append((start, len(inside) - 1))

    # The source origin is the midpoint of the source polyline.
    origin_index = (len(chart_points) - 1) // 2
    best = None
    best_last = -1
    best_contains_origin = False
    for first, last in runs:
        entry = chart_points[first]
        if first > 0:
            interval = _segment_rect_interval(pixels[first - 1], pixels[first], rect)
            if interval is not None:
                entry = (chart_points[first - 1]
                         + interval[0] * (chart_points[first] - chart_points[first - 1]))
        exit_ = chart_points[last]
        if last < len(chart_points) - 1:
            interval = _segment_rect_interval(pixels[last], pixels[last + 1], rect)
            if interval is not None:
                exit_ = (chart_points[last]
                         + interval[1] * (chart_points[last + 1] - chart_points[last]))
        run_chart = np.vstack((entry, chart_points[first:last + 1], exit_))
        run_pixels = chart_to_subpixel(run_chart)
        contains_origin = first <= origin_index <= last
        # The run that contains the source origin always wins, so the
        # drawn axis stays connected to the centre of the frame.  Only
        # among runs that all miss the origin does the run reaching the
        # positive end win, so the arrowhead keeps the increasing sense.
        if (contains_origin and not best_contains_origin) or (
                contains_origin == best_contains_origin
                and last > best_last):
            best_last = last
            best_contains_origin = contains_origin
            best = {"chart": run_chart, "pixels": run_pixels,
                    "tail_px": run_pixels[0], "head_px": run_pixels[-1]}
    return best



def axis_arrow_state(s, index):
    """Tip and raster tangent of the arrowhead on the positive axis end.

    The arrowhead sits at the positive end of the **actually drawn**,
    clipped axis segment: the apex is the last point of the clipped run
    and the shaft direction is the tangent of the last drawn samples
    (skipping duplicates), so the head always lies on its own axis, marks
    the increasing-coordinate direction, and the shaft can never project
    past the arrow tip.  Both ride the clipped run continuously as the
    chart morphs.  The return value is ``(tip_scene, tip_px, shaft_px)``:
    the scene-space tip for depth placement, its raster position, and
    the unit raster tangent.  Returns ``None`` when the axis is
    completely outside the frame inset.
    """
    run = clip_to_frame(H_s(axis_sources()[index], s))
    if run is None:
        return None
    return _positive_end_state(run)


def _positive_end_state(run):
    """Tip and unit raster tangent at the positive end of a clipped run."""
    pixels = run["pixels"]
    tip_px = pixels[-1]
    shaft_px = None
    for k in range(len(pixels) - 2, -1, -1):
        delta = tip_px - pixels[k]
        norm = float(np.linalg.norm(delta))
        if norm > 1e-9:
            shaft_px = delta / norm
            break
    if shaft_px is None:
        return None
    tip_scene = chart_to_scene(run["chart"][-1])
    return tip_scene, tip_px, shaft_px


def arrow_head_pixels(tip_px, shaft_px):
    """Screen-space corners of the filled arrowhead whose apex is ``tip_px``.

    The head is a flat triangle whose plane faces the camera: the apex
    sits at the raster tip, the base is centred ``AXIS_TIP_LENGTH_PX``
    back along the raster tangent and spans the arrow width in screen
    space.  Building the head in raster space keeps it a clean, filled
    arrow at every axis orientation, including the near-vertical x3 axis,
    where a world-space pyramid collapses to a sliver.
    """
    tip_px = np.asarray(tip_px, dtype=float)
    shaft_px = np.asarray(shaft_px, dtype=float)
    norm = float(np.linalg.norm(shaft_px))
    if norm < 1e-12:
        # Degenerate tangent: fall back to a fixed screen direction so the
        # head still reads as an arrow.
        shaft_px = np.array([0.0, -1.0])
    else:
        shaft_px = shaft_px / norm
    side = np.array([-shaft_px[1], shaft_px[0]])
    base_centre = tip_px - AXIS_TIP_LENGTH_PX * shaft_px
    half = 0.5 * AXIS_TIP_BASE_PX
    return np.array([tip_px,
                     base_centre + half * side,
                     base_centre - half * side])


def arrow_head_corners(tip_scene, tip_px, shaft_px):
    """Scene-space corners of the filled arrowhead.

    The triangle is built in raster space by :func:`arrow_head_pixels`
    and then lifted back into the scene at the tip's camera depth, so
    the head always faces the camera and keeps a constant on-screen size.
    """
    pixels = arrow_head_pixels(tip_px, shaft_px)
    return screen_to_scene(pixels, scene_depth(tip_scene))


def axis_label_anchor(s, index, glyph_px):
    """Raster centre of one axis label at chart parameter ``s``.

    The label is anchored immediately **behind the arrowhead** of its own
    axis: the anchor walks back along the axis's raster tangent from the
    clipped positive tip by the arrow length, the clearance gap, the
    per-axis extra gap and the half-extent of the glyph box measured
    along the tangent, then steps sideways along the axis's own screen
    perpendicular by the constant per-axis offset.  Because the tip, the
    tangent and the offsets are all functions of the clipped run, the
    label rides its own axis continuously through the chart morph with no
    frame-edge jump.  The frame clip inset and the offsets are chosen so
    that every glyph box stays inside the raster frame and clear of the
    other glyphs and arrowheads at every chart value, so no per-frame
    label clamp or collision search is needed.  Returns ``None`` when the
    axis draws no clipped run.
    """
    state = axis_arrow_state(s, index)
    if state is None:
        return None
    _tip_scene, tip_px, shaft_px = state
    perpendicular = np.array([-shaft_px[1], shaft_px[0]])
    half_along = 0.5 * (abs(float(glyph_px[0]) * shaft_px[0])
                        + abs(float(glyph_px[1]) * shaft_px[1]))
    back = (AXIS_TIP_LENGTH_PX + AXIS_LABEL_GAP_PX
            + AXIS_LABEL_EXTRA_BACK_PX[index] + half_along)
    return (tip_px - back * shaft_px
            + AXIS_LABEL_PERPENDICULAR_PX[index] * perpendicular)


def place_axis_labels(labels, glyph_px, s):
    """Move a three-label group onto the anchors for chart parameter ``s``.

    The glyph is moved onto its anchor and the opaque backing plate is
    moved with it, so the plate always sits exactly behind the glyph it
    backs.
    """
    for index, label in enumerate(labels):
        anchor = axis_label_anchor(s, index, glyph_px[index])
        if anchor is not None:
            target = subpixel_to_frame(anchor)[0]
            label.glyph.move_to(target)
            label.plate.move_to(target)
    return labels


def make_axis_heads():
    """Three filled arrowhead mobjects, ready for the geometry updater."""
    heads = []
    for _ in range(3):
        head = VMobject()
        head.set_stroke(width=0.0)
        head.set_fill(color=AXIS_COLOR, opacity=1.0)
        heads.append(head)
    return heads


def make_axis_labels(tex_strings):
    """Axis labels typeset with the bold template, one per coordinate.

    Each label is drawn on a small opaque white plate.  The plate is a
    restrained backing: it keeps the coordinate name readable where a
    secondary trajectory runs behind it, without changing the label's
    position or the axis it names.

    The paint order is: paths, then the plate, then the markers, then
    the glyph.  A trajectory running behind the label is covered by the
    plate, which is what makes the name legible; a state marker that runs
    close to a label is painted above the plate, so it stays visible; and
    the glyph is painted above both.
    """
    labels = []
    for tex in tex_strings:
        glyph = MathTex(tex, color=AXIS_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                        tex_template=BOLD_TEX_TEMPLATE)
        pad = AXIS_LABEL_BACKING_PX / frame_scale()
        plate = Rectangle(width=glyph.width + 2.0 * pad,
                          height=glyph.height + 2.0 * pad,
                          stroke_width=0.0)
        plate.set_fill(WHITE, opacity=1.0)
        plate.set_z_index(AXIS_LABEL_PLATE_Z_INDEX)
        glyph.set_z_index(AXIS_LABEL_GLYPH_Z_INDEX)
        group = VGroup(plate, glyph)
        group.glyph = glyph
        group.plate = plate
        labels.append(group)
    return VGroup(*labels)


def glyph_pixels(labels):
    """Per-label glyph boxes in raster pixels for fixed-in-frame placement."""
    return [(float(label.glyph.width) * frame_scale(),
             float(label.glyph.height) * frame_scale()) for label in labels]


def make_system_panel(tex_string):
    """One fixed-in-frame bracketed system panel on an opaque plate.

    The glyph is typeset once, with the same bold template as the axis
    labels, and drawn on a small opaque white plate.  The plate is a
    restrained backing: it keeps the system readable where the pale grid
    runs behind it, without changing what the panel says.
    """
    glyph = MathTex(tex_string, color=AXIS_COLOR,
                    font_size=EQUATION_PANEL_FONT_SIZE,
                    tex_template=BOLD_TEX_TEMPLATE)
    pad = EQUATION_PANEL_BACKING_PX / frame_scale()
    plate = Rectangle(width=glyph.width + 2.0 * pad,
                      height=glyph.height + 2.0 * pad,
                      stroke_width=0.0)
    plate.set_fill(WHITE, opacity=1.0)
    plate.set_z_index(EQUATION_PANEL_PLATE_Z_INDEX)
    glyph.set_z_index(EQUATION_PANEL_GLYPH_Z_INDEX)
    group = VGroup(plate, glyph)
    group.glyph = glyph
    group.plate = plate
    return group


def place_system_panel(panel, margin_px=None):
    """Move a system panel onto its fixed-in-frame top-right anchor.

    The anchor is a margin from the top and right frame borders, not a
    guessed centre.  The plate's own raster bounding box is measured
    first, so the complete glyph and plate stay inside the frame for
    any panel width: the right edge of the plate sits one margin from
    the right border and the top edge one margin below the top border.
    Both panels use the same anchor, so the x panel and the z panel are
    aligned identically in the corner.
    """
    margin = (EQUATION_PANEL_MARGIN_PX if margin_px is None
              else float(margin_px))
    scale = frame_scale()
    width_px = float(panel.plate.width) * scale
    height_px = float(panel.plate.height) * scale
    center_px = np.array([PIXEL_WIDTH - margin - 0.5 * width_px,
                           margin + 0.5 * height_px])
    target = subpixel_to_frame(center_px[None, :])[0]
    panel.plate.move_to(target)
    panel.glyph.move_to(target)
    return panel


class AutonomousCoordinateLinearization3D(ThreeDScene):
    """Show four curved physical orbits and their four straight design rays."""

    def construct(self):
        self.camera.background_color = film_utils.PAPER
        self.set_camera_orientation(
            phi=CAMERA_PHI,
            theta=CAMERA_THETA,
            zoom=CAMERA_ZOOM,
            frame_center=np.zeros(3),
        )
        # Orthographic projection: a straight design ray stays a straight
        # image segment at every depth, so the four linear-chart rays read
        # as straight lines instead of being bent by perspective.
        self.camera.focal_distance = CAMERA_FOCAL_DISTANCE
        self.camera.focal_distance_tracker.set_value(CAMERA_FOCAL_DISTANCE)
        # Keep the camera frame 3:2, matching the 1800x1200 raster.
        self.camera.frame_width = PIXEL_WIDTH / 100.0
        self.camera.frame_height = PIXEL_HEIGHT / 100.0
        chart = ValueTracker(0.0)
        marker_fade = ValueTracker(1.0)
        clock = ValueTracker(0.0)
        wall = ValueTracker(0.0)
        grid_data = grid_sources()
        axis_data = axis_sources()
        grid_lines = [
            VMobject(color=GRID_COLOR, stroke_width=GRID_WIDTH)
            .set_stroke(opacity=GRID_OPACITY)
            for _ in grid_data
        ]
        axis_lines = [
            VMobject(color=AXIS_COLOR, stroke_width=AXIS_WIDTH)
            for _ in axis_data
        ]
        axis_heads = make_axis_heads()
        # The 3-D camera sorts 3-D mobjects by their distance from the
        # camera and shades them, which overrides the explicit paint order
        # and lets a nearer grid line paint over a farther arrowhead.  The
        # depth sorting and the shading are therefore switched off for the
        # whole scene geometry, and the explicit paint order (grid, then
        # axes, then heads, then paths, then markers) is what the renderer
        # uses.  The camera is already orthographic, so the shading adds
        # nothing but the depth-sort artefact.
        for mobject in (*grid_lines, *axis_lines, *axis_heads):
            for part in mobject.get_family():
                part.shade_in_3d = False
        for head in axis_heads:
            head.set_z_index(AXIS_HEAD_Z_INDEX)
        # Four complete trajectories of the same linear system: the primary
        # eigenmode plus three secondary solutions.  Every path is drawn as
        # one complete static curve, and every marker is a solid dot that
        # rides its own exact state.
        paths = []
        for index, color in enumerate(PATH_COLORS):
            path = VMobject(color=color, stroke_width=PATH_WIDTHS[index])
            path.set_stroke(opacity=PATH_OPACITIES[index])
            for part in path.get_family():
                part.shade_in_3d = False
            paths.append(path)
        markers = [
            Dot3D(
                point=chart_to_scene(mapped_markers(0.0, 0.0)[index]),
                radius=MARKER_RADII[index],
                color=PATH_COLORS[index],
                stroke_width=0.0,
                fill_opacity=1.0,
            )
            for index in range(len(PATH_COLORS))
        ]
        # The markers are painted above the label backing plates, so a
        # marker that runs close to an axis label stays visible instead
        # of being swallowed by the plate.  The plate covers the drawn
        # paths, which is what keeps the coordinate names legible.
        #
        # A marker is a 3-D dot, and the 3-D camera sorts such objects by
        # their distance from the camera, which would override the paint
        # index.  The depth sorting is therefore switched off for the
        # markers, so the explicit paint order is what the renderer uses.
        for marker in markers:
            marker.set_z_index(AXIS_LABEL_MARKER_Z_INDEX)
            for part in marker.get_family():
                part.shade_in_3d = False

        # The axis labels keep identifying the transported physical axes for
        # the whole animation.  The image of the physical x1-axis is
        # Phi(a, 0, 0) = (a, a^2, 2a^3), which is not the Cartesian z1-axis,
        # so no z-label swap would be correct here.  The labels are built
        # before the geometry updater, because the updater places them on
        # their own axes: they are fixed-in-frame overlays, so they carry
        # no updater of their own.
        x_labels = make_axis_labels((r"x_1", r"x_2", r"x_3"))
        x_glyph_px = glyph_pixels(x_labels)

        # The two endpoint systems are drawn as fixed-in-frame overlays on
        # small opaque white plates.  Both glyphs are typeset once; the
        # panels are never rebuilt and never recompiled per frame.  The
        # physical system is shown during the x run, the design system
        # from the end of the chart morph onwards, and neither is shown
        # while the intermediate chart is on screen: during the morph the
        # drawn dynamics is neither the x system nor the z system, so no
        # endpoint system would be truthful there.
        x_panel = make_system_panel(X_SYSTEM_TEX)
        z_panel = make_system_panel(Z_SYSTEM_TEX)
        place_system_panel(x_panel)
        place_system_panel(z_panel)

        def update_panels(_group, _dt=0.0):
            wall_time = float(wall.get_value())
            # The physical system fades out over the last 0.4 s of the x
            # run, so it is already gone when the chart morph starts.
            x_alpha = 1.0 - min(1.0, max(0.0, (wall_time
                                              - (T_X_RUN - PANEL_FADE_SECONDS))
                                          / PANEL_FADE_SECONDS))
            # The design system fades in over the first 0.4 s after the
            # morph ends, while the design chart is already on screen.
            z_alpha = min(1.0, max(0.0, (wall_time - T_MORPH_END)
                                    / PANEL_FADE_SECONDS))
            for panel, alpha in ((x_panel, x_alpha), (z_panel, z_alpha)):
                panel.plate.set_opacity(alpha)
                panel.glyph.set_opacity(alpha)
            return _group

        panels = VGroup(x_panel, z_panel)
        panels.add_updater(update_panels)
        update_panels(panels)

        geometry_state = {"s": None}
        rebuilds = {"count": 0}
        def update_visuals(_group, _dt=0.0):
            s = float(chart.get_value())
            if s != geometry_state["s"]:
                # The camera zoom that belongs to this chart value is set
                # before anything is projected, so the grid, the axes, the
                # arrowheads, the curves, the markers and the label
                # anchors all use the same zoom and nothing is scaled
                # twice.  The zoom is a global centred isotropic change
                # of the shot, not a deformation of the chart.
                set_camera_zoom(s)
                self.camera.set_zoom(camera_zoom(s))
                self.camera.frame_center = np.zeros(3)
                self.camera.reset_rotation_matrix()
                for line, points in zip(grid_lines, mapped_grid(s)):
                    line.set_points_as_corners(chart_to_scene(points))
                for index, (line, head) in enumerate(zip(axis_lines, axis_heads)):
                    run = clip_to_frame(H_s(axis_sources()[index], s))
                    if run is None:
                        line.set_points_as_corners(np.zeros((2, 3)))
                        line.set_stroke(opacity=0.0)
                        head.set_points_as_corners(np.zeros((3, 3)))
                        head.set_fill(opacity=0.0)
                    else:
                        line.set_points_as_corners(chart_to_scene(run["chart"]))
                        line.set_stroke(opacity=1.0)
                        state = _positive_end_state(run)
                        if state is None:
                            head.set_points_as_corners(np.zeros((3, 3)))
                            head.set_fill(opacity=0.0)
                        else:
                            head.set_points_as_corners(
                                arrow_head_corners(*state))
                            head.set_fill(color=AXIS_COLOR, opacity=1.0)
                for path, points in zip(paths, mapped_trajectories(s)):
                    path.set_points_as_corners(chart_to_scene(points))
                geometry_state["s"] = s
                rebuilds["count"] += 1
            # All four markers advance together on the shared model clock,
            # and they share the marker-fade tracker's opacity.
            marker_states = chart_to_scene(mapped_markers(s, clock.get_value()))
            opacity = float(marker_fade.get_value())
            for marker, state in zip(markers, marker_states):
                marker.move_to(state)
                marker.set_fill(opacity=opacity)
            # The axis labels ride their own axes: they are placed in the
            # same updater that transports the geometry, so they follow
            # their axis continuously through the morph.  The labels are
            # fixed-in-frame overlays, so they carry no updater of their
            # own and would never be refreshed by one.
            place_axis_labels(x_labels, x_glyph_px, s)
            return _group

        visuals = VGroup(*grid_lines, *axis_lines, *axis_heads, *paths, *markers)
        update_visuals(visuals)
        visuals.add_updater(update_visuals)
        # The marker-fade tracker drives the opacity of all four state
        # markers.  It is 1 during the x run, dips to 0 while the model clock
        # is rewound to 0 at the end of the morph, and returns to 1 for the
        # z run, so the z phase replays the same exact autonomous solution
        # from its boundary start.  Without the rewind the markers would
        # already sit at exp(-1.2) ~ 0.30 of their start radius and the z
        # run would show almost no travel.

        # Every required 3D layer is present from the opening frame. The
        # four complete sampled trajectories stay visible; only their solid
        # state markers move.  The axis labels are fixed-in-frame overlays
        # that keep identifying the transported physical axes.
        self.add(visuals, chart, clock, wall, marker_fade)
        self.add_fixed_in_frame_mobjects(x_labels, x_panel, z_panel)
        self.add(panels)
        # The axis labels keep identifying the transported physical axes at
        # every chart value, so they are never faded out or swapped.
        self.grid_lines = tuple(grid_lines)
        self.axis_lines = tuple(axis_lines)
        self.axis_heads = tuple(axis_heads)
        self.paths = tuple(paths)
        self.markers = tuple(markers)
        self.chart = chart
        self.clock = clock
        self.marker_fade = marker_fade
        self.wall = wall
        self.x_labels = x_labels
        self.x_glyph_px = tuple(x_glyph_px)
        self.geometry_state = geometry_state
        self.geometry_rebuilds = rebuilds
        self.x_panel = x_panel
        self.z_panel = z_panel
        self.panels = panels

        # 0–8 s: the nonlinear physical model advances at constant model time.
        self.play(
            clock.animate.set_value(T_X_END),
            wall.animate.set_value(T_X_RUN),
            run_time=T_X_RUN,
            rate_func=linear,
        )

        # 8–14 s: freeze the model clock and transport all geometry by H_s.
        self.play(
            chart.animate(rate_func=smooth).set_value(1.0),
            wall.animate(rate_func=linear).set_value(T_MORPH_END),
            run_time=T_CHART_MORPH,
        )
        # 14.0–14.4 s: fade the four markers out.
        self.play(
            marker_fade.animate(rate_func=smooth).set_value(0.0),
            wall.animate(rate_func=linear).set_value(T_MORPH_END
                                                     + MARKER_FADE_SECONDS),
            run_time=MARKER_FADE_SECONDS,
        )

        # Rewind the shared model clock to 0 and rebuild the markers in
        # place while they are invisible.  This is an explicit replay of the
        # same exact autonomous solution from its boundary start, never a
        # teleport: the complete drawn paths are untouched.
        clock.set_value(0.0)
        update_visuals(visuals)

        # 14.4–14.8 s: fade the four markers back in at their boundary starts.
        self.play(
            marker_fade.animate(rate_func=smooth).set_value(1.0),
            wall.animate(rate_func=linear).set_value(T_Z_START),
            run_time=MARKER_FADE_SECONDS,
        )

        # 14.8–23.8 s: continue the same solution in z = Phi(x). Every image
        # is an exact straight ray k_j v_j exp(-t); the complete paths remain
        # displayed behind the moving markers.
        self.play(
            clock.animate.set_value(T_Z_MODEL_END),
            wall.animate.set_value(T_Z_END),
            run_time=T_Z_RUN,
            rate_func=linear,
        )

        visuals.clear_updaters()
        self.wait(T_FINAL_HOLD)
