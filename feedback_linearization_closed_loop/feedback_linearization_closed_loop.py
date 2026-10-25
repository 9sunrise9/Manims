#!/usr/bin/env python3
"""Closed-loop FL: motion under twisted axes, restore to upright X, replay dots from x0.

Background coordinate net, warped frame and closed-loop paths all share the same
F_s homotopy, so the net bends exactly like the axes it belongs to.

Layout: the plot box fills almost the whole canvas, the net and the frame are
drawn with a heavier stroke than the bare minimum, and every piece of maths is
typeset bold through one shared LaTeX template. The top-left readout sits on a
white quiet-zone panel so the equations stay legible where the net reaches the
frame edge.
"""
from __future__ import annotations
from pathlib import Path
import sys
shared = next((parent / "stability_defin atone" / "_shared"
               for parent in Path(__file__).resolve().parents
               if (parent / "stability_defin atone" / "_shared" /
                   "mapped_flow_field.py").is_file()), None)
if shared is None:
    raise RuntimeError("Could not find mapped_flow_field.py")
sys.path.insert(0, str(shared))
import mapped_flow_field as mapped_flow

from stability_flow_field import polyline_distance
import numpy as np
from manim import (Scene, Axes, VGroup, Dot, VMobject, Arrow, Rectangle,
                   ValueTracker, FadeOut, Transform, linear, smooth,
                   config, WHITE, MathTex, TexTemplate, UL, DOWN, LEFT)

A = np.array([[0.0, 1.0], [-1.0, -0.8]])
X_MIN, X_MAX = -3.1, 3.1
Y_MIN, Y_MAX = -2.2, 2.2
GRID_Y_MIN = Y_MIN - X_MAX**2
GRID_COLOR, AXES_COLOR, PATH_COLOR = "#8C99A6", "#333333", "#C026A7"
TEXT_COLOR = "#2B2B2B"
# Plot box: the coordinate net and the frame fill almost the whole 16:9 canvas,
# so the picture no longer floats in a wide white margin.
AXES_X_LENGTH, AXES_Y_LENGTH = 12.7, 7.4
GRID_STEP_X, GRID_STEP_Y = .40, .40
GRID_WIDTH, GRID_OPACITY = 1.7, .34
AXIS_WIDTH = 2.8
HISTORY_WIDTH, HISTORY_OPACITY = 2.6, .40
TRAIL_SEGMENTS = 32
TRAIL_WINDOW = 2.2          # model-time window covered by the bright tail
TRAIL_WIDTH_MIN, TRAIL_WIDTH_MAX = 2.0, 7.0
TRAIL_OPACITY_MIN, TRAIL_OPACITY_MAX = .12, 1.0
TRAIL_AGE_GAMMA = .85
DOT_RADIUS = .105
SEEDS = [(-1.4, .9), (1.2, .6), (-.5, -1.1), (.9, -.8)]
# All math in this scene is typeset with the document-wide \boldmath switch, so
# the weight comes from the TeX font itself instead of a fake stroke.
BOLD_TEX_TEMPLATE = TexTemplate()
BOLD_TEX_TEMPLATE.add_to_document(r"\boldmath")
AXIS_LABEL_FONT_SIZE = 40
AXIS_TIP_LENGTH = .22        # data units
AXIS_TIP_WIDTH = 2.6
# Offsets of the coordinate labels from the frame tips. The x label rides the
# bent frame end and sits below its arrow shaft, so it never lies on the axis
# and stays inside the canvas for every warp.
X_LABEL_DISTANCE = .60        # scene units, below the arrow shaft
X_LABEL_X_SHIFT = -.15        # scene units, towards the origin side of the tip
Y_LABEL_OFFSET = np.array([.20, -.22])   # data units, from the y-axis tip
LABEL_FRAME_MARGIN = .12      # labels keep this much clear of the canvas edge
# Top-left readout: one change-of-coordinates line plus the closed loop written
# as a two-row system in whichever coordinates the frame currently shows.
FORMULA_FRAMES = ("z", "x")
FORMULA_COORD_CHANGE = r"z_1=x_1,\ z_2=x_2+x_1^2"
FORMULA_SYSTEM = {
    # z coordinates: the linear design the feedback linearization asks for.
    "z": (
        r"\begin{cases}\dot z_1=z_2\\[2pt]"
        r"\dot z_2=-z_1-0.8\,z_2\end{cases}"
    ),
    # x coordinates: the same trajectories in the physical plane.
    "x": (
        r"\begin{cases}\dot x_1=x_2+x_1^2\\[2pt]"
        r"\dot x_2=-x_1-0.8\,(x_2+x_1^2)-2x_1\,(x_2+x_1^2)\end{cases}"
    ),
}
FORMULA_FONT_SIZE = 23
FORMULA_REL_FONT_SIZE = FORMULA_FONT_SIZE
FORMULA_REL_OPACITY = 1.
FORMULA_BLOCK_BUFF = .18
FORMULA_MARGIN = .30
FORMULA_Z_INDEX = 10
# White quiet zone under the readout: the net reaches the frame edge, so the
# equations need a clear panel to stay legible. It never touches the motion.
FORMULA_PANEL_PADDING = .13
FORMULA_PANEL_OPACITY = 1.
# Clearance the readout must keep from the moving trajectories, trails and dots.
FORMULA_CONTENT_CLEARANCE = .2
# Narrative: twisted frame + warped net → motion → restore s:1→0 → replay from x0.
T_ESTABLISH = .75
T_TWISTED_RUN = 10.   # wall time: closed-loop under F_s(s=1) twisted axes
T_RESTORE = 11.       # wall time: F_s axes+trails s:1→0; clock frozen
T_LABEL_SWITCH = .35
# The readout swaps inside the label-switch window: the z system leaves first,
# the x system arrives second, so the two frames are never both on screen.
T_LABEL_SWITCH_SHARE_OUT = .5
T_LABEL_SWITCH_SHARE_IN = .5
T_REPLAY = 9.         # wall time for Euclidean re-run from x0
T_FREEZE = .9
T_MODEL_START = 0.
T_MODEL_MORPH = 10.   # model time at end of twisted run / restore freeze
T_MODEL_END = T_MODEL_MORPH
# Back-compat aliases used by older test imports / docs
T_OPENING = T_TWISTED_RUN
T_MORPH = T_RESTORE
T_TOTAL = (
    T_ESTABLISH + T_TWISTED_RUN + T_RESTORE
    + T_LABEL_SWITCH + T_REPLAY + T_FREEZE
)


def phi(x):
    x1, x2 = map(float, x[:2])
    return np.array([x1, x2 + x1 * x1])


def phi_inv(z):
    z1, z2 = map(float, z[:2])
    return np.array([z1, z2 - z1 * z1])


def alpha(x):
    x1, x2 = map(float, x[:2])
    return -2.0 * x1 * (x2 + x1 * x1)


def v(z):
    z1, z2 = map(float, z[:2])
    return -z1 - 0.8 * z2


def closed_rhs(x):
    x1, x2 = map(float, x[:2])
    z = phi((x1, x2))
    return np.array([z[1], -2.0 * x1 * z[1] + v(z)])


def analytic_z(t, z0):
    """Exact underdamped solution with omega=sqrt(0.84)."""
    t = float(t)
    z1, z2 = map(float, z0[:2])
    omega = np.sqrt(0.84)
    envelope = np.exp(-0.4 * t)
    cosine, sine = np.cos(omega * t), np.sin(omega * t)
    return envelope * np.array([
        z1 * cosine + (z2 + 0.4 * z1) * sine / omega,
        z2 * cosine - (z1 + 0.4 * z2) * sine / omega,
    ])


def analytic_state(t, x0):
    return phi_inv(analytic_z(t, phi(x0)))


def F_s(x, s):
    x1, x2 = map(float, x[:2])
    return np.array([x1, x2 + float(s) * x1 * x1])


def DF_s(x, s):
    return np.array([[1.0, 0.0], [2.0 * float(s) * float(x[0]), 1.0]])


def initial_state(a, b):
    return phi_inv((a, b))


DISPLAY_CLEARANCE_SCENE = 0.045
DISPLAY_CLEARANCE_SAMPLES = 101


def _polyline_segment_distance(first, second):
    """Exact minimum over segment pairs, pruning pairs by conservative AABBs."""
    first, second = np.asarray(first, dtype=float), np.asarray(second, dtype=float)
    if len(first) == 1:
        first = np.vstack((first, first))
    if len(second) == 1:
        second = np.vstack((second, second))
    a, b, c, d = first[:-1], first[1:], second[:-1], second[1:]
    u, v = b - a, d - c
    c_min, c_max = np.minimum(c, d), np.maximum(c, d)
    best_sq = float("inf")
    # Bound temporary arrays: only AABB-near pairs in these small chunks get
    # exact geometry, while the conservative lower bound safely prunes others.
    for offset in range(0, len(a), 32):
        ends = min(offset + 32, len(a))
        aa, bb = a[offset:ends], b[offset:ends]
        lo, hi = np.minimum(aa, bb), np.maximum(aa, bb)
        gap = np.maximum(np.maximum(lo[:, None, :] - c_max[None, :, :],
                                    c_min[None, :, :] - hi[:, None, :]), 0.0)
        ii, jj = np.nonzero(np.sum(gap * gap, axis=2) < best_sq)
        if not len(ii):
            continue
        ii += offset
        p, q, r, t = a[ii], u[ii], c[jj], v[jj]
        w = r - p
        cross = q[:, 0] * t[:, 1] - q[:, 1] * t[:, 0]
        nonparallel = np.abs(cross) > 1e-24
        divisor = np.where(nonparallel, cross, 1.0)
        along_p = (w[:, 0] * t[:, 1] - w[:, 1] * t[:, 0]) / divisor
        along_q = (w[:, 0] * q[:, 1] - w[:, 1] * q[:, 0]) / divisor
        crossing = (nonparallel & (along_p >= 0.) & (along_p <= 1.)
                    & (along_q >= 0.) & (along_q <= 1.))
        distance_sq = np.full(len(ii), np.inf)
        for point, origin, direction in (
            (p, r, t), (p + q, r, t),
            (r, p, q), (r + t, p, q),
        ):
            delta = point - origin
            length_sq = np.sum(direction * direction, axis=1)
            fraction = np.clip(np.sum(delta * direction, axis=1) /
                               np.maximum(length_sq, 1e-24), 0., 1.)
            residual = delta - fraction[:, None] * direction
            distance_sq = np.minimum(distance_sq, np.sum(residual * residual, axis=1))
        distance_sq[crossing] = 0.0
        best_sq = min(best_sq, float(np.min(distance_sq)))
        if best_sq == 0.0:
            return 0.0
    return float(np.sqrt(best_sq))


class _PreparedClearancePaths:
    """Mapped trajectory polylines shared by all candidate lines in a field."""
    def __init__(self, paths, axes):
        self.samples = tuple(
            (float(s), tuple(
                np.asarray([axes.c2p(*F_s(point, s))[:2] for point in path])
                for path in paths
            ))
            for s in np.linspace(0.0, 1.0, DISPLAY_CLEARANCE_SAMPLES)
        )


def mapped_minimum_clearance(streamline, paths, axes, prepared_paths=None):
    """Exact segment gap at each of the inclusive 101 sampled homotopy values."""
    streamline = np.asarray(streamline, dtype=float)[:, :2]
    prepared = prepared_paths or _PreparedClearancePaths(paths, axes)
    best = float("inf")
    for s, mapped_paths in prepared.samples:
        mapped_line = np.asarray([
            axes.c2p(*F_s(point, s))[:2] for point in streamline
        ])
        for mapped_path in mapped_paths:
            best = min(best, _polyline_segment_distance(mapped_line, mapped_path))
    return best


def get_grid_sources():
    """Source lattice whose F_s image covers the viewport for every s in [0, 1].

    The horizontal family is extended down to GRID_Y_MIN so that the sheared
    image of the lattice still fills the frame once the net is warped.
    """
    xs = np.unique(np.append(np.arange(X_MIN, X_MAX + 1e-8, GRID_STEP_X), X_MAX))
    ys = np.unique(np.append(np.arange(GRID_Y_MIN, Y_MAX + 1e-8, GRID_STEP_Y), Y_MAX))
    lines = []
    for q in xs:
        lines.append(np.column_stack(
            (np.full(41, q), np.linspace(GRID_Y_MIN, Y_MAX, 41))
        ))
    for q in ys:
        lines.append(np.column_stack(
            (np.linspace(X_MIN, X_MAX, 97), np.full(97, q))
        ))
    return lines


GRID_SOURCES = get_grid_sources()


def axis_source_y():
    return np.column_stack((np.zeros(101), np.linspace(Y_MIN, Y_MAX, 101)))


def visible_fs_x_endpoint(s, inset=0.16):
    """Clip positive F_s(x-axis) tip so the upward parabola stays in frame."""
    s = float(s)
    if s <= 1e-9:
        return X_MAX
    return min(X_MAX, float(np.sqrt(max(0.0, (Y_MAX - inset) / s))))


def build_trajectory_data():
    times = np.linspace(T_MODEL_START, T_MODEL_MORPH, 501)
    result = []
    for a, b in SEEDS:
        x0 = initial_state(a, b)
        states = np.stack([analytic_state(t, x0) for t in times])
        result.append(dict(x0=x0, z0=np.array([a, b]), times=times, states=states))
    return result


def _partial_history(md, t):
    t = float(np.clip(t, T_MODEL_START, T_MODEL_MORPH))
    count = int(np.searchsorted(md['times'], t, side='right'))
    return np.vstack((md['states'][:max(count, 1)], analytic_state(t, md['x0'])))


def _curve(points, color, width, opacity=1.):
    m = VMobject(color=color, stroke_width=width, fill_opacity=0.)
    p = np.asarray(points)
    m.set_points_as_corners([np.array([q[0], q[1], 0.]) for q in p])
    m.set_stroke(opacity=opacity)
    return m


def make_warped_strokes(axes, sources, warp, color, width, opacity=1.):
    """Strokes carried by the shared F_s homotopy (net, frame, paths)."""
    group = VGroup()
    for source in sources:
        line = VMobject(color=color, stroke_width=width, stroke_opacity=opacity,
                        fill_opacity=0.)

        def update(m, q=source):
            s = warp.get_value()
            m.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in q])
            return m

        line.add_updater(update)
        update(line)
        group.add(line)
    return group


def make_instantaneous_field(axes, warp, clock, trajectory_data):
    """Frozen source streamlines mapped by F_s with the instantaneous DF_s f."""
    def pushed(x, s, field):
        return DF_s(x, s) @ field

    source_paths = tuple(np.asarray(md["states"], dtype=float) for md in trajectory_data)
    prepared_paths = _PreparedClearancePaths(source_paths, axes)

    def clear_of_trajectories(line, minimum_distance=DISPLAY_CLEARANCE_SCENE,
                              maximum_distance=None):
        distance = mapped_minimum_clearance(
            np.asarray(line.points, dtype=float)[:, :2], source_paths, axes,
            prepared_paths,
        )
        return distance >= minimum_distance and (
            maximum_distance is None or distance < maximum_distance
        )

    def make_field(cell, minimum_distance, maximum_distance=None,
                   opacity_scale=1.0, color="#9AA7B2"):
        return mapped_flow.mapped_streamline_group(
            axes, closed_rhs, pushed, F_s, warp, clock,
            source_half=(X_MAX, abs(GRID_Y_MIN)),
            cell=cell, clip=(5.95, 3.45), color=color,
            opacity_scale=opacity_scale,
            line_filter=lambda line: clear_of_trajectories(
                line, minimum_distance, maximum_distance
            )
        )

    # De-emphasize the broad field; the local filaments use a darker, modestly
    # denser stroke so they read beside the magenta paths without a swirl carpet.
    background = make_field((3.0, 2.9), DISPLAY_CLEARANCE_SCENE,
                            opacity_scale=0.34)
    near_trajectory = make_field(
        (1.05, 1.05), DISPLAY_CLEARANCE_SCENE, 1.5,
        opacity_scale=0.75, color="#758491",
    )

    field = VGroup(background, near_trajectory)
    field.background_field = background
    field.near_trajectory_field = near_trajectory
    field.streamline_count = background.streamline_count + near_trajectory.streamline_count
    field.source_lines = background.source_lines + near_trajectory.source_lines
    return field


def make_warped_net(axes, warp):
    """Background coordinate net: same F_s map as the frame and the closed paths."""
    net = make_warped_strokes(
        axes, GRID_SOURCES, warp, GRID_COLOR, GRID_WIDTH, GRID_OPACITY
    )
    net.set_z_index(0)
    return net


def make_warped_x_axis(axes, warp):
    """Bent x-axis clipped to the visible frame; straightens to the full axis at s=0."""
    line = VMobject(color=AXES_COLOR, stroke_width=AXIS_WIDTH, fill_opacity=0.)

    def update(m):
        s = warp.get_value()
        limit = visible_fs_x_endpoint(s)
        xs = np.linspace(-limit, limit, 121)
        m.set_points_as_corners([axes.c2p(*F_s((x, 0.0), s)) for x in xs])
        return m

    line.add_updater(update)
    update(line)
    return line


def make_warped_y_axis(axes, warp):
    """Vertical frame line; F_s leaves the x1 = 0 line fixed."""
    return make_warped_strokes(
        axes, [axis_source_y()], warp, AXES_COLOR, AXIS_WIDTH
    )[0]


def x_label_position(axes, s):
    """Scene position of the x-axis label for a given warp.

    The label rides the end of the (possibly bent) frame and is placed below
    the arrow shaft, so it never sits on the axis and always stays inside the
    canvas: the frame end itself moves with the warp, but the label keeps a
    constant distance below the shaft it belongs to.
    """
    x = visible_fs_x_endpoint(s)
    tip = np.array(axes.c2p(*F_s((x, 0.0), s))[:2], dtype=float)
    back = np.array(
        axes.c2p(*F_s((max(0.0, x - AXIS_TIP_LENGTH), 0.0), s))[:2], dtype=float)
    y = min(tip[1], back[1]) - X_LABEL_DISTANCE
    return np.array([tip[0] + X_LABEL_X_SHIFT, y, 0.])


def make_fs_axis_decor(axes, warp):
    """Tips and coordinate labels that ride the warped frame."""
    tx = Arrow(axes.c2p(0, 0), axes.c2p(AXIS_TIP_LENGTH, 0), buff=0,
               color=AXES_COLOR, stroke_width=AXIS_TIP_WIDTH,
               max_tip_length_to_length_ratio=0.45)
    ty = Arrow(axes.c2p(0, 0), axes.c2p(0, AXIS_TIP_LENGTH), buff=0,
               color=AXES_COLOR, stroke_width=AXIS_TIP_WIDTH,
               max_tip_length_to_length_ratio=0.45)
    lx = MathTex("z_1", color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                 tex_template=BOLD_TEX_TEMPLATE)
    ly = MathTex("z_2", color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                 tex_template=BOLD_TEX_TEMPLATE)

    def update_x_tip(mob):
        s = warp.get_value()
        x = visible_fs_x_endpoint(s)
        start = F_s((max(0.0, x - AXIS_TIP_LENGTH), 0.0), s)
        end = F_s((x, 0.0), s)
        mob.put_start_and_end_on(axes.c2p(*start), axes.c2p(*end))

    def update_y_tip(mob):
        mob.put_start_and_end_on(
            axes.c2p(0.0, Y_MAX - AXIS_TIP_LENGTH), axes.c2p(0.0, Y_MAX))

    def update_x_label(mob):
        mob.move_to(x_label_position(axes, warp.get_value()))

    def update_y_label(mob):
        mob.move_to(axes.c2p(*(np.array([0.0, Y_MAX]) + Y_LABEL_OFFSET)))

    for mob, updater in (
        (tx, update_x_tip), (ty, update_y_tip),
        (lx, update_x_label), (ly, update_y_label),
    ):
        mob.add_updater(lambda m, fn=updater: fn(m))
        updater(mob)
    return VGroup(tx, ty), VGroup(lx, ly)


def make_history_curve(axes, md, clock, warp):
    """Faint travelled history of the closed loop under the current warp."""
    curve = _curve([axes.c2p(*F_s(md['x0'], 0))], PATH_COLOR, HISTORY_WIDTH, 0.)

    def update(m):
        pts = _partial_history(md, clock.get_value())
        s = warp.get_value()
        m.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in pts])
        m.set_stroke(opacity=HISTORY_OPACITY)
        return m

    curve.add_updater(update)
    return curve


def make_recent_trail(axes, md, clock, warp):
    """Bright tail: fixed segments, shared endpoints, newest segment at the state."""
    group = VGroup(*[
        VMobject(color=PATH_COLOR, stroke_width=TRAIL_WIDTH_MIN, fill_opacity=0.)
        for _ in range(TRAIL_SEGMENTS)
    ])
    offsets = np.linspace(0., TRAIL_WINDOW, TRAIL_SEGMENTS + 1)

    def update(group):
        t = clock.get_value()
        s = warp.get_value()
        times = t - offsets
        pts = [
            axes.c2p(*F_s(analytic_state(max(ti, T_MODEL_START), md['x0']), s))
            for ti in times
        ]
        for k, seg in enumerate(group):
            if times[k] < T_MODEL_START - 1e-12:
                # Not travelled yet: keep the segment collapsed and invisible.
                seg.set_points_as_corners([pts[0], pts[0]])
                seg.set_stroke(width=TRAIL_WIDTH_MIN, opacity=0.)
                continue
            gain = (1. - offsets[k] / TRAIL_WINDOW) ** TRAIL_AGE_GAMMA
            seg.set_points_as_corners(pts[k:k + 2])
            seg.set_stroke(
                width=TRAIL_WIDTH_MIN + (TRAIL_WIDTH_MAX - TRAIL_WIDTH_MIN) * gain,
                opacity=TRAIL_OPACITY_MIN + (TRAIL_OPACITY_MAX - TRAIL_OPACITY_MIN) * gain,
            )
        return group

    group.add_updater(update)
    return group


def make_state_dot(axes, md, clock, warp):
    """Solid state marker; follows the analytic state under the current warp."""
    dot = Dot(axes.c2p(*F_s(md['x0'], warp.get_value())), radius=DOT_RADIUS,
              color=PATH_COLOR, fill_opacity=1.)
    dot.add_updater(
        lambda m: m.move_to(
            axes.c2p(*F_s(analytic_state(clock.get_value(), md['x0']), warp.get_value()))
        )
    )
    return dot


def make_formula(frame):
    """Top-left readout of the closed loop written in the coordinates on screen.

    `frame` selects the coordinate system the *picture* is drawn in, so the
    twisted z-frame stages read the z-system and the restored x-frame stages
    read its x-coordinate image; the change of coordinates on top states that
    the two are the same closed loop. Both versions share the UL anchor, so
    swapping them keeps the block fixed while only the system changes.

    The readout sits on a white knockout panel: the coordinate net now reaches
    the frame edge, and the panel is the quiet zone that keeps the equations
    legible. It lives in the top-left corner, where the motion envelope never
    reaches, so it never covers a trajectory, a trail or a state dot.
    """
    if frame not in FORMULA_FRAMES:
        raise ValueError(f"frame must be one of {FORMULA_FRAMES}, got {frame!r}")
    relation = MathTex(FORMULA_COORD_CHANGE, color=TEXT_COLOR,
                       font_size=FORMULA_REL_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE
                       ).set_opacity(FORMULA_REL_OPACITY)
    system = MathTex(FORMULA_SYSTEM[frame], color=TEXT_COLOR,
                     font_size=FORMULA_FONT_SIZE,
                     tex_template=BOLD_TEX_TEMPLATE)
    block = VGroup(relation, system).arrange(
        DOWN, buff=FORMULA_BLOCK_BUFF, aligned_edge=LEFT)
    block.to_corner(UL, buff=FORMULA_MARGIN + FORMULA_PANEL_PADDING)
    block.set_z_index(FORMULA_Z_INDEX)
    panel = Rectangle(
        width=block.width + 2 * FORMULA_PANEL_PADDING,
        height=block.height + 2 * FORMULA_PANEL_PADDING,
        fill_color=WHITE, fill_opacity=FORMULA_PANEL_OPACITY, stroke_width=0,
    )
    panel.move_to(block.get_center()).set_z_index(FORMULA_Z_INDEX - 1)
    return VGroup(panel, block)


here = Path(__file__).resolve().parent
config.media_dir = str(here / 'media')
config.tex_dir = str(here / 'media' / 'Tex')
config.video_dir = str(here / 'media' / 'videos')
config.images_dir = str(here / 'media' / 'images')
config.background_color = WHITE


class FeedbackLinearizationClosedLoop(Scene):
    """Twisted-coord motion, restore to upright X, then replay dots from x0."""

    def construct(self):
        clock = ValueTracker(T_MODEL_START)
        warp = ValueTracker(1.)  # F_s for net, axes and trails; 1=twisted, 0=Euclidean
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=AXES_X_LENGTH, y_length=AXES_Y_LENGTH, tips=False,
            axis_config={
                'color': AXES_COLOR, 'stroke_width': AXIS_WIDTH,
                'include_numbers': False, 'include_ticks': False,
            },
        )
        formula_z = make_formula('z')   # the picture is the twisted z-frame here

        data = build_trajectory_data()
        field = make_instantaneous_field(axes, warp, clock, data)
        field.set_z_index(-1)
        net = make_warped_net(axes, warp)
        frame = VGroup(make_warped_x_axis(axes, warp), make_warped_y_axis(axes, warp))
        frame.set_z_index(1)
        fs_tips, fs_labels = make_fs_axis_decor(axes, warp)
        fs_tips.set_z_index(2)
        fs_labels.set_z_index(3)
        histories, trails, dots = VGroup(), VGroup(), VGroup()
        for md in data:
            histories.add(make_history_curve(axes, md, clock, warp))
            trails.add(make_recent_trail(axes, md, clock, warp))
            dots.add(make_state_dot(axes, md, clock, warp))
        histories.set_z_index(4)
        trails.set_z_index(5)
        dots.set_z_index(6)
        for g in (field, net, frame, fs_tips, fs_labels, histories, trails, dots):
            g.update(0)
        self.add(field, net, frame, fs_tips, fs_labels, histories, trails, dots, formula_z)
        self.wait(T_ESTABLISH, frozen_frame=False)

        # 1) Motion under twisted coordinates (warp stays at 1)
        self.play(
            clock.animate.set_value(T_MODEL_MORPH),
            run_time=T_TWISTED_RUN, rate_func=linear,
        )

        # 2) Restore: net, frame and trails all follow F_s s:1→0; physics frozen
        self.play(warp.animate.set_value(0.), run_time=T_RESTORE, rate_func=smooth)

        # The travelled history is now the Euclidean (x-plane) image: freeze it.
        histories.clear_updaters()
        for mob in histories:
            mob.clear_updaters()

        # 3) Switch the frame from the twisted z-frame back to x1/x2. The
        #    readout follows: the z system leaves as the x system arrives, so
        #    the two coordinate frames are never on screen at the same time.
        xlab = MathTex("x_1", color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)
        ylab = MathTex("x_2", color=AXES_COLOR, font_size=AXIS_LABEL_FONT_SIZE,
                       tex_template=BOLD_TEX_TEMPLATE)
        xlab.move_to(x_label_position(axes, 0.))
        ylab.move_to(axes.c2p(*(np.array([0.0, Y_MAX]) + Y_LABEL_OFFSET)))
        formula_x = make_formula('x')
        self.play(
            FadeOut(trails), FadeOut(dots), FadeOut(formula_z),
            Transform(fs_labels[0], xlab), Transform(fs_labels[1], ylab),
            run_time=T_LABEL_SWITCH * T_LABEL_SWITCH_SHARE_OUT, rate_func=linear,
        )
        self.remove(trails, dots, formula_z)
        self.add(formula_x)
        self.wait(
            T_LABEL_SWITCH * T_LABEL_SWITCH_SHARE_IN, frozen_frame=False,
        )

        # 4) Re-run the closed loop from x0 in the restored frame; old history stays
        replay_warp = ValueTracker(0.)
        clock.set_value(T_MODEL_START)
        replay_trails, replay_dots = VGroup(), VGroup()
        for md in data:
            replay_trails.add(make_recent_trail(axes, md, clock, replay_warp))
            replay_dots.add(make_state_dot(axes, md, clock, replay_warp))
        replay_trails.set_z_index(5)
        replay_dots.set_z_index(6)
        for g in (replay_trails, replay_dots):
            g.update(0)
        self.add(replay_trails, replay_dots)

        self.play(
            clock.animate.set_value(T_MODEL_MORPH),
            run_time=T_REPLAY, rate_func=linear,
        )

        for g in (net, frame, fs_tips, fs_labels, histories, replay_trails, replay_dots):
            g.clear_updaters()
            for mob in g:
                mob.clear_updaters()
        self.wait(T_FREEZE)
