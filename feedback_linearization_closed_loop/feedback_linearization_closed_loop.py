#!/usr/bin/env python3
"""Closed-loop FL: motion under twisted axes, restore to upright X, replay dots from x0."""
from __future__ import annotations
from pathlib import Path
import numpy as np
from manim import (Scene, Axes, VGroup, Dot, VMobject, Arrow, ValueTracker,
                   FadeIn, FadeOut, Transform, linear, smooth, config, WHITE,
                   Text, UL, RIGHT, UP)

A = np.array([[0.0, 1.0], [-1.0, -0.8]])
X_MIN, X_MAX = -3.1, 3.1
Y_MIN, Y_MAX = -2.2, 2.2
GRID_Y_MIN = Y_MIN - X_MAX**2
GRID_COLOR, AXES_COLOR, PATH_COLOR = "#8C99A6", "#6B7A8C", "#C026A7"
GRID_STEP_X, GRID_STEP_Y = .42, .38
SEEDS = [(-1.4, .9), (1.2, .6), (-.5, -1.1), (.9, -.8)]
# Narrative: twisted axes+static grid → motion → restore s:1→0 → replay from x0.
T_ESTABLISH = .75
T_TWISTED_RUN = 10.   # wall time: closed-loop under F_s(s=1) twisted axes
T_RESTORE = 11.       # wall time: F_s axes+trails s:1→0; clock frozen
T_LABEL_SWITCH = .35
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


def transported_grid_point(q, s):
    q1, q2 = map(float, q[:2])
    return np.array([q1, q2 - (1.0 - float(s)) * q1 * q1])


def initial_state(a, b):
    return phi_inv((a, b))


def get_grid_sources():
    xs = np.append(np.arange(X_MIN, X_MAX + 1e-8, GRID_STEP_X), X_MAX)
    y_max_source = Y_MAX + X_MAX**2
    ys = np.append(
        np.arange(GRID_Y_MIN, y_max_source + 1e-8, GRID_STEP_Y),
        y_max_source,
    )
    lines = []
    for q in np.unique(xs):
        points = np.column_stack(
            (np.full(81, q), np.linspace(GRID_Y_MIN, y_max_source, 81))
        )
        lines.append(points)
    for q in np.unique(ys):
        points = np.column_stack(
            (np.linspace(X_MIN, X_MAX, 241), np.full(241, q))
        )
        lines.append(points)
    return lines


GRID_SOURCES = get_grid_sources()


def get_cartesian_grid_sources():
    """Upright x-plane lattice clipped to the visible rectangle (opening, fixed)."""
    xs = np.append(np.arange(X_MIN, X_MAX + 1e-8, GRID_STEP_X), X_MAX)
    ys = np.append(np.arange(Y_MIN, Y_MAX + 1e-8, GRID_STEP_Y), Y_MAX)
    lines = []
    for q in np.unique(xs):
        lines.append(np.column_stack(
            (np.full(61, q), np.linspace(Y_MIN, Y_MAX, 61))
        ))
    for q in np.unique(ys):
        lines.append(np.column_stack(
            (np.linspace(X_MIN, X_MAX, 121), np.full(121, q))
        ))
    return lines


CARTESIAN_GRID_SOURCES = get_cartesian_grid_sources()


def axis_source_x():
    return np.column_stack((np.linspace(X_MIN, X_MAX, 241), np.zeros(241)))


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


def make_static_cartesian_grid(axes, color=GRID_COLOR, width=.9, opacity=.38):
    """Fixed upright grid — no warp updater (opening beat)."""
    group = VGroup()
    for source in CARTESIAN_GRID_SOURCES:
        group.add(_curve(
            [axes.c2p(*p) for p in source], color, width, opacity
        ))
    return group


def make_fs_strokes(axes, sources, axis_warp, color, width, opacity=1.):
    """Strokes mapped by F_s(source, axis_warp); used for opening twisted axes."""
    group = VGroup()
    for source in sources:
        line = VMobject(color=color, stroke_width=width, stroke_opacity=opacity,
                        fill_opacity=0.)

        def update(m, q=source):
            s = axis_warp.get_value()
            m.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in q])
            return m

        line.add_updater(update)
        update(line)
        group.add(line)
    return group


def make_fs_axes(axes, axis_warp):
    x_axis = make_fs_strokes(axes, [axis_source_x()], axis_warp, AXES_COLOR, 1.8)[0]
    y_axis = make_fs_strokes(axes, [axis_source_y()], axis_warp, AXES_COLOR, 1.8)[0]
    return VGroup(x_axis, y_axis)


def make_fs_axis_decor(axes, axis_warp):
    """Tips + z₁/z₂ labels that ride F_s while twisted, then restore."""
    tx = Arrow(axes.c2p(0, 0), axes.c2p(0.18, 0), buff=0,
               color=AXES_COLOR, stroke_width=1.7)
    ty = Arrow(axes.c2p(0, 0), axes.c2p(0, 0.18), buff=0,
               color=AXES_COLOR, stroke_width=1.7)
    lx = Text("z₁", color=AXES_COLOR).scale(0.42)
    ly = Text("z₂", color=AXES_COLOR).scale(0.42)

    def update_x_tip(mob):
        s = axis_warp.get_value()
        x = visible_fs_x_endpoint(s)
        start = F_s((max(0.0, x - 0.14), 0.0), s)
        end = F_s((x, 0.0), s)
        mob.put_start_and_end_on(axes.c2p(*start), axes.c2p(*end))

    def update_y_tip(mob):
        mob.put_start_and_end_on(axes.c2p(0.0, Y_MAX - 0.18), axes.c2p(0.0, Y_MAX))

    def update_x_label(mob):
        s = axis_warp.get_value()
        point = F_s((visible_fs_x_endpoint(s), 0.0), s)
        mob.move_to(axes.c2p(*(point + np.array([-0.22, -0.28]))))

    def update_y_label(mob):
        mob.move_to(axes.c2p(0.23, Y_MAX - 0.12))

    for mob, updater in (
        (tx, update_x_tip), (ty, update_y_tip),
        (lx, update_x_label), (ly, update_y_label),
    ):
        mob.add_updater(lambda m, fn=updater: fn(m))
        updater(mob)
    return VGroup(tx, ty), VGroup(lx, ly)


def make_transported_strokes(axes, sources, warp, color, width, opacity=1.):
    group = VGroup()
    for source in sources:
        line = VMobject(color=color, stroke_width=width, stroke_opacity=opacity, fill_opacity=0.)

        def update(m, q=source):
            s = warp.get_value()
            m.set_points_as_corners([axes.c2p(*transported_grid_point(p, s)) for p in q])
            return m

        line.add_updater(update)
        update(line)
        group.add(line)
    return group


def make_closed_trajectory_curve(axes, md, clock, warp):
    curve = _curve([axes.c2p(*F_s(md['x0'], 0))], PATH_COLOR, 2.35, 0.)

    def update(m):
        pts = _partial_history(md, clock.get_value())
        s = warp.get_value()
        m.set_points_as_corners([axes.c2p(*F_s(p, s)) for p in pts])
        m.set_stroke(opacity=.96)
        return m

    curve.add_updater(update)
    return curve


def make_closed_dot(axes, md, clock, warp):
    dot = Dot(axes.c2p(*F_s(md['x0'], warp.get_value())), radius=.067,
              color=PATH_COLOR, fill_opacity=1.)
    dot.add_updater(
        lambda m: m.move_to(
            axes.c2p(*F_s(analytic_state(clock.get_value(), md['x0']), warp.get_value()))
        )
    )
    return dot


def make_replay_dot(axes, md, clock):
    """Euclidean replay: always s=0, follows analytic_state from x0 as clock runs 0→T_MODEL_MORPH."""
    dot = Dot(axes.c2p(*md['x0']), radius=.067, color=PATH_COLOR, fill_opacity=1.)
    dot.add_updater(
        lambda m: m.move_to(axes.c2p(*analytic_state(clock.get_value(), md['x0'])))
    )
    return dot


def freeze_trail_at(axes, md, t, s, width=2.35, opacity=.96):
    """Static trail baked at (t,s); used after morph so replay does not clear first-run paths."""
    pts = _partial_history(md, t)
    return _curve([axes.c2p(*F_s(p, s)) for p in pts], PATH_COLOR, width, opacity)


def _map_axis(axes, warp, source):
    line = VMobject(color=AXES_COLOR, stroke_width=1.8, fill_opacity=0.)
    line.add_updater(
        lambda m: m.set_points_as_corners(
            [axes.c2p(*transported_grid_point(p, warp.get_value())) for p in source]
        )
    )
    line.update(0)
    return line


def _axis_decor(axes, warp):
    tx = Arrow(axes.c2p(0, 0), axes.c2p(0.18, 0), buff=0,
               color=AXES_COLOR, stroke_width=1.7)
    ty = Arrow(axes.c2p(0, 0), axes.c2p(0, 0.18), buff=0,
               color=AXES_COLOR, stroke_width=1.7)
    lx = Text("z₁", color=AXES_COLOR).scale(0.42)
    ly = Text("z₂", color=AXES_COLOR).scale(0.42)

    def visible_endpoint():
        s = warp.get_value()
        if s >= 1.0:
            return X_MAX
        margin = 0.32
        return min(X_MAX, np.sqrt(max(0.0, (-Y_MIN - margin) / (1.0 - s))))

    def update_x_tip(mob):
        s = warp.get_value()
        x = visible_endpoint()
        start = transported_grid_point((max(0.0, x - 0.14), 0.0), s)
        end = transported_grid_point((x, 0.0), s)
        mob.put_start_and_end_on(axes.c2p(*start), axes.c2p(*end))

    def update_y_tip(mob):
        mob.put_start_and_end_on(
            axes.c2p(0.0, Y_MAX - 0.18), axes.c2p(0.0, Y_MAX)
        )

    def update_x_label(mob):
        s = warp.get_value()
        point = transported_grid_point((visible_endpoint(), 0.0), s)
        mob.move_to(axes.c2p(*(point + np.array([-0.22, 0.24]))))

    def update_y_label(mob):
        mob.move_to(axes.c2p(0.23, Y_MAX - 0.12))

    for mob, updater in (
        (tx, update_x_tip), (ty, update_y_tip),
        (lx, update_x_label), (ly, update_y_label),
    ):
        mob.add_updater(lambda m, fn=updater: fn(m))
        updater(mob)
    return VGroup(tx, ty), VGroup(lx, ly)


def make_formula():
    formula = Text('z₁ = x₁,  z₂ = x₂ + x₁²    v = −z₁ − 0.8z₂', color=AXES_COLOR)
    formula.scale(.34).to_corner(UL, buff=.28).set_z_index(10)
    return formula


def _cartesian_axes(axes):
    return VGroup(
        _curve([axes.c2p(x, 0) for x in np.linspace(X_MIN, X_MAX, 241)], AXES_COLOR, 1.8),
        _curve([axes.c2p(0, y) for y in np.linspace(Y_MIN, Y_MAX, 101)], AXES_COLOR, 1.8),
    )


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
        warp = ValueTracker(1.)  # F_s for axes + trails; 1=twisted, 0=Euclidean
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[Y_MIN, Y_MAX, 1],
            x_length=9.3, y_length=6.6, tips=False,
            axis_config={
                'color': AXES_COLOR, 'stroke_width': 1.7,
                'include_numbers': False, 'include_ticks': False,
            },
        )
        formula = make_formula()

        # --- Establish: stationary upright grid + twisted F_s axes (s=1) ---
        static_grid = make_static_cartesian_grid(axes)
        fs_axes = make_fs_axes(axes, warp)
        fs_tips, fs_labels = make_fs_axis_decor(axes, warp)
        data = build_trajectory_data()
        trails, dots = VGroup(), VGroup()
        for md in data:
            trails.add(make_closed_trajectory_curve(axes, md, clock, warp))
            dots.add(make_closed_dot(axes, md, clock, warp))
        for g in (fs_axes, fs_tips, fs_labels, trails, dots):
            g.update(0)
        self.add(static_grid, fs_axes, fs_tips, fs_labels, trails, dots)
        self.play(
            FadeIn(static_grid), FadeIn(fs_axes), FadeIn(fs_tips), FadeIn(fs_labels),
            FadeIn(trails), FadeIn(dots), FadeIn(formula),
            run_time=T_ESTABLISH, rate_func=linear,
        )

        # 1) Motion under twisted coordinates (warp stays at 1)
        self.play(
            clock.animate.set_value(T_MODEL_MORPH),
            run_time=T_TWISTED_RUN, rate_func=linear,
        )

        # 2) Restore: F_s axes + trails s:1→0; physics frozen; grid stays put
        self.play(warp.animate.set_value(0.), run_time=T_RESTORE, rate_func=smooth)

        true_axes = _cartesian_axes(axes)
        true_tips = VGroup(
            Arrow(axes.c2p(0, 0), axes.c2p(X_MAX, 0), buff=0,
                  color=AXES_COLOR, stroke_width=1.7),
            Arrow(axes.c2p(0, 0), axes.c2p(0, Y_MAX), buff=0,
                  color=AXES_COLOR, stroke_width=1.7),
        )
        xlab = Text('x₁', color=AXES_COLOR).scale(.42)
        ylab = Text('x₂', color=AXES_COLOR).scale(.42)
        xlab.next_to(axes.c2p(X_MAX, 0), RIGHT, buff=0.1)
        ylab.next_to(axes.c2p(0, Y_MAX), UP, buff=0.1)
        for g in (fs_axes, fs_tips, fs_labels):
            g.clear_updaters()
            for mob in g:
                mob.clear_updaters()
        self.play(
            FadeOut(fs_axes), FadeOut(fs_tips), FadeIn(true_axes), FadeIn(true_tips),
            Transform(fs_labels[0], xlab), Transform(fs_labels[1], ylab),
            run_time=T_LABEL_SWITCH, rate_func=linear,
        )

        # 3) Bake first-run trails (s=0); do not clear them
        for g in (trails, dots):
            g.clear_updaters()
            for mob in g:
                mob.clear_updaters()
        baked = VGroup()
        for md in data:
            baked.add(freeze_trail_at(axes, md, T_MODEL_MORPH, 0.0))
        self.remove(trails, dots)
        self.add(baked)

        replay_dots = VGroup()
        clock.set_value(T_MODEL_START)
        for md in data:
            replay_dots.add(make_replay_dot(axes, md, clock))
        for d in replay_dots:
            d.update(0)
        self.add(replay_dots)

        # 4) Re-run closed-loop from initial x0; only motion points (old trails stay)
        self.play(
            clock.animate.set_value(T_MODEL_MORPH),
            run_time=T_REPLAY, rate_func=linear,
        )

        for g in (static_grid, baked, replay_dots, fs_labels):
            g.clear_updaters()
            for mob in g:
                mob.clear_updaters()
        self.wait(T_FREEZE)
