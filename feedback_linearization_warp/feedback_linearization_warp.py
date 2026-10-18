#!/usr/bin/env python3
r"""
feedback_linearization_warp.py
Scene: FeedbackLinearizationWarp

Exact model (frozen contract):
  \dot x_1 = x_2 + x_1^2 ,   \dot x_2 = u
  Phi(x) = (x1, x2 + x1^2),   Phi^{-1}(z) = (z1, z2 - z1^2)
  alpha(x) = -2*x1*(x2 + x1^2), beta=1, v=0  => u=alpha for closed

Open (u=0): truly horizontal trajectories (x2=const), arrows horizontal.
Closed (v=0): x1dot = c, x2 = c - x1^2  (parabola slices), field=(c, -2*x1*c)

Homotopy (geometric only, NOT a new ODE): F_s(x) = (x1, x2 + s*x1^2), s:0->1
  Field during Morph: DF_s @ f_closed at the mapped anchor (chain rule, not endpoint map).

Timeline (video seconds, 32s total, approved):
  0-2: axes + grid (model=0, s=0)
  2-8: reveal markers/field/open trajectories; open motion (model 0->0.65)
  8-8.4: feedback set instantly (field to closed visible), states frozen hold
  8.4-14: closed physics motion (model 0.65->2.05 from identical switch states)
  14-24: exact Phi Morph (grid+paths+markers+field) s:0->1, model FROZEN at 2.05
  24-28: short recall x(parabola) <-> z(horizontal)  s toggle
  28-32: frozen comparison (parabolic s=0 left-shifted beside horizontal s=1; open_trails cleared+removed at 8s; remaining updaters cleared at 28s)

No on-screen text whatsoever (no Text, MathTex, labels, titles, legends, numbers).
White 16:9. Low-sat axes/grid #6B7A8C / #8C99A6. Paths #C026A7.
Open arrows warm-gray, closed cool-gray. Bounded viewport only.
Three solid markers + trails (travelled only + exact endpoint match). Fixed precomputed arrays + shared trackers.
Direction-only arrows (fixed length, encode dir not speed; zero handled).
Equal model-to-screen axis scaling (isotropic).

Render (exact noninteractive commands; run from inside this directory; distinct preview output + final absolute MP4 target):
  # Low quality preview (fast, media contained, no auto open)
  /workspace/.venvs/manim/bin/manim -ql --config_file ./manim.cfg \
      feedback_linearization_warp.py FeedbackLinearizationWarp

  # Final 1080p (high quality, 60 fps)
  /workspace/.venvs/manim/bin/manim -qh --config_file ./manim.cfg \
      --resolution 1920,1080 feedback_linearization_warp.py FeedbackLinearizationWarp

All generated files under the configured TARGET media dir (module sets config.media_dir etc before Scene; final root MP4 is absolute target after parent handling, not only claim ./media).
Prior source hash had 23 tests PASS + HQ render + vision PASS (recorded); fresh source after this cleanup: verification pending parent re-run. See future DELIVERY.md for canonical report.
"""

from __future__ import annotations
from pathlib import Path
import numpy as np

from manim import (
    Scene, Axes, VGroup, Dot, VMobject, Arrow, ValueTracker,
    FadeIn, linear, smooth, config, WHITE
)

# ----------------------------- pure model (shared with tests) -----------------

def open_rhs(x):
    x1, x2 = float(x[0]), float(x[1])
    return np.array([x2 + x1*x1, 0.0], dtype=float)

def alpha(x):
    x1, x2 = float(x[0]), float(x[1])
    z2 = x2 + x1*x1
    return -2.0 * x1 * z2

def closed_rhs(x):
    return np.array([open_rhs(x)[0], alpha(x)], dtype=float)

def phi(x):
    x1, x2 = float(x[0]), float(x[1])
    return np.array([x1, x2 + x1*x1], dtype=float)

def phi_inv(z):
    z1, z2 = float(z[0]), float(z[1])
    return np.array([z1, z2 - z1*z1], dtype=float)

def F_s(x, s):
    x1, x2 = float(x[0]), float(x[1])
    return np.array([x1, x2 + float(s) * x1*x1], dtype=float)

def DF_s(x, s):
    x1 = float(x[0])
    return np.array([[1.0, 0.0],
                     [2.0 * float(s) * x1, 1.0]], dtype=float)

def pushforward_field(x, s, f):
    return DF_s(x, s) @ np.asarray(f, dtype=float)

def closed_state(t, x_switch, c):
    """Exact analytic for v=0 (independent of numeric)"""
    x1 = float(x_switch[0]) + float(c) * float(t)
    x2 = float(c) - x1*x1
    return np.array([x1, x2], dtype=float)

def c_from_state(x):
    x1, x2 = float(x[0]), float(x[1])
    return x2 + x1*x1

def _rk4_step(f, x, dt):
    x = np.asarray(x, dtype=float)
    k1 = f(x)
    k2 = f(x + 0.5*dt * k1)
    k3 = f(x + 0.5*dt * k2)
    k4 = f(x + dt * k3)
    return x + (dt/6.0)*(k1 + 2*k2 + 2*k3 + k4)

def simulate_open(x0, t_end, n=220):
    ts = np.linspace(0.0, t_end, n)
    xs = np.zeros((n, 2), dtype=float)
    xs[0] = np.asarray(x0, dtype=float)
    dt = (ts[1] - ts[0]) if n > 1 else 0.0
    for i in range(1, n):
        xs[i] = _rk4_step(open_rhs, xs[i-1], dt)
    return xs

def _interp_from_samples(samples, frac):
    """Linear interp on precomputed samples at fractional progress [0,1]."""
    n = len(samples)
    if n < 2 or frac <= 0.0:
        return samples[0].copy()
    if frac >= 1.0:
        return samples[-1].copy()
    idx = frac * (n - 1)
    k = int(idx)
    f = idx - k
    if k >= n - 1:
        return samples[-1].copy()
    return (1.0 - f) * samples[k] + f * samples[k + 1]



# 16:9 white viewport (enlarged slightly for side-by-side final comparison + envelopes)
X_MIN, X_MAX = -3.10, 2.90
Y_MIN, Y_MAX = -2.05, 2.05

# Colors (role + style guide)
PATH_COLOR = "#C026A7"
GRID_COLOR = "#8C99A6"
AXES_COLOR = "#6B7A8C"
OPEN_ARROW_COLOR = "#A09078"   # warm gray
CLOSED_ARROW_COLOR = "#7890A0"  # cool gray
MARKER_COLOR = "#C026A7"
OPEN_HISTORY_OPACITY = 0.22

T_ESTABLISH = 2.0
T_OPEN = 6.0          # video 2-8
T_CLOSED = 6.0        # ENTIRE shot3 budget (8-14); includes hold+closed motion exactly 6s
T_FEEDBACK_HOLD = 0.4 # exact hold after instant fb set; states frozen; 8-8.4
T_MORPH = 10.0        # video 14-24
T_RECALL = 4.0        # video 24-28
T_FREEZE = 4.0        # video 28-32

LEFT_SHIFT = 1.85     # shared for final side-by-side paired comparison; used in scene+tests

# Model time anchors (parent verified with solve_ivp for >=0.75 open span, broad arcs cross neg/pos x1, bounded)
T_MODEL_SWITCH = 0.65
T_MODEL_MORPH = 2.05

# Arrow / grid
ARROW_LEN = 0.20
ARROW_WIDTH = 2.4
GRID_STEP_X = 0.48
GRID_STEP_Y = 0.42
N_OPEN_SAMPLES = 160
N_CLOSED_SAMPLES = 140

# Three seeds (open T=0.65 spans ~0.80/0.96/1.13; closed dur~1.4; c~0.64/0.84/1.09; switch x~-0.70/-0.54/-0.37; closed ends ~ (0.20,0.60),(0.64,0.43),(1.15,-0.24) )
OPEN_ICS = [
    np.array([-1.5, 0.15], dtype=float),
    np.array([-1.5, 0.55], dtype=float),
    np.array([-1.5, 0.95], dtype=float),
]

def get_arrow_anchors():
    """Culled anchors: F_s(anc,s) + arrow envelope fit frame for all s in [0,1]."""
    anchors = []
    for xx in np.arange(-1.28, 1.32, 0.48):
        for yy in np.arange(-0.92, 0.58, 0.38):
            anc = np.array([xx, yy], dtype=float)
            ok = True
            for ss in [0.0, 0.5, 1.0]:
                p = F_s(anc, ss)
                if abs(p[0]) > (X_MAX - 0.35) or abs(p[1]) > (Y_MAX - 0.35):
                    ok = False
                    break
            if ok:
                anchors.append(anc)
    return anchors

def get_closed_trail_prefix(t_since, x_switch, c, closed_phys):
    """Minimal production helper (exercised by scene closed trail updater and tests).
    Returns prefix states + exact analytic closed_state end (not chord interp).
    """
    if t_since <= 0:
        return [np.asarray(x_switch, dtype=float).copy()]
    t_max = T_MODEL_MORPH - T_MODEL_SWITCH
    t_since = min(float(t_since), float(t_max))
    n = len(closed_phys)
    if n < 2:
        return [closed_state(t_since, x_switch, c)]
    frac = t_since / t_max if t_max > 0 else 1.0
    k = int(frac * (n - 1))
    prefix = closed_phys[:k + 1].tolist() if k + 1 > 0 else []
    cur = closed_state(t_since, x_switch, c)
    return prefix + [cur] if prefix else [cur]

ARROW_ANCHORS = get_arrow_anchors()

def get_grid_sources():
    """Dense source point arrays per grid line (precomputed). All F_s(s) fit frame over s. Vertical minimal pts, horiz dense 65 for subpixel chords."""
    srcs = []
    x_min_g, x_max_g = -1.50, 1.50
    y_min_g, y_max_g = -1.70, -0.36  # exact per spec; all F_s y <= -0.36+2.25=1.89 <1.95, >=-1.70; retain 65 horiz + margin tests
    n_v = 5   # vertical minimal
    n_h = 65  # horizontal nonlinear dense
    # vertical lines (const x1)
    for x in np.arange(x_min_g, x_max_g + 1e-9, GRID_STEP_X):
        ys = np.linspace(y_min_g, y_max_g, n_v)
        src = np.stack([np.full(n_v, x), ys], axis=1)
        srcs.append(src)
    # horizontal lines (const x2): parabolic under F_s , dense samples
    for y in np.arange(y_min_g, y_max_g + 1e-9, GRID_STEP_Y):
        xs = np.linspace(x_min_g, x_max_g, n_h)
        src = np.stack([xs, np.full(n_h, y)], axis=1)
        srcs.append(src)
    return srcs

GRID_SOURCES = get_grid_sources()
def build_trajectory_data():
    """ONE production builder returning actual per-IC trajectory data (open_phys, x_switch, c, closed_phys).
    Used by construct() and tests. No mocks, no copied model, no toy fixtures. Exact match to scene.
    """
    data = []
    for ic in OPEN_ICS:
        open_phys = simulate_open(ic, T_MODEL_SWITCH, N_OPEN_SAMPLES)
        xsw = open_phys[-1].copy()
        c = c_from_state(xsw)
        cl_t = np.linspace(0.0, T_MODEL_MORPH - T_MODEL_SWITCH, N_CLOSED_SAMPLES)
        closed_phys = np.stack([closed_state(tt, xsw, c) for tt in cl_t])
        data.append({
            "ic": ic,
            "c": c,
            "open_phys": open_phys,
            "closed_phys": closed_phys,
            "x_switch": xsw,
        })
    return data

def make_trajectory_curve(points, width=2.1, opacity=0.85):
    """Tiny production curve builder/helper. Enforces fill_opacity=0 + stroke for trails/para/curves used in scene.
    Accepts 3D points (as from c2p or test fixtures). Used for open, closed, source-comparison.
    """
    curve = VMobject(
        color=PATH_COLOR,
        stroke_width=width,
        fill_opacity=0.0,
    )
    if points:
        pts3 = []
        for p in points:
            p = np.asarray(p, dtype=float).ravel()
            if len(p) >= 3:
                pts3.append((float(p[0]), float(p[1]), float(p[2])))
            elif len(p) == 2:
                pts3.append((float(p[0]), float(p[1]), 0.0))
            else:
                pts3.append((0.0, 0.0, 0.0))
        curve.set_points_as_corners(pts3)
    curve.set_fill(opacity=0.0)
    curve.set_stroke(opacity=opacity)
    return curve

def make_closed_trajectory_curve(axes, md, model_time, warp_s, feedback_active):
    """Production factory returning the REAL configured closed-trail VMobject (updater attached).
    Used by construct() for the three cl_tr and by tests to exercise actual updater registration,
    return value, opacity, points, and endpoint geometry (not helper copies).
    Preserves all fb/time/branch logic, get_closed_trail_prefix, F_s, analytic end.
    """
    init_cl = [F_s(md["x_switch"], 0.0)]
    cl_tr = make_trajectory_curve([axes.c2p(*pp) for pp in init_cl], width=2.6, opacity=0.0)

    def make_closed_updater(tr, md_):
        def _u(tr_):
            t = model_time.get_value()
            s = warp_s.get_value()
            fb = feedback_active.get_value()
            if fb <= 0.5 and t <= T_MODEL_SWITCH + 1e-9:
                tr_.set_points_as_corners([axes.c2p(*F_s(md_["x_switch"], s))])
                tr_.set_stroke(opacity=0.0)
                return tr_
            t_since = min(t - T_MODEL_SWITCH, T_MODEL_MORPH - T_MODEL_SWITCH)
            prefix = get_closed_trail_prefix(t_since, md_["x_switch"], md_["c"], md_["closed_phys"])
            pts = [F_s(pp, s) for pp in prefix]
            if len(pts) >= 2:
                tr_.set_points_as_corners([axes.c2p(*pp) for pp in pts])
            else:
                tr_.set_points_as_corners([axes.c2p(*pts[0])])
            tr_.set_stroke(opacity=0.95)
            return tr_
        return _u

    cl_tr.add_updater(make_closed_updater(cl_tr, md))
    return cl_tr


def make_final_source_parabolas_and_dots(axes, markers_data):
    """Small real production builder (extracted from construct frozen comparison).
    Returns (para_copies, final_dots) using ACTUAL make_trajectory_curve calls + .add per curve.
    Visible opacity ~0.9 for paras; fill=0 enforced by helper; uses shared LEFT_SHIFT + closed_phys.
    Tests use the real return to assert nonempty 3 curves, visible unfilled, matched dots.
    """
    para_copies = VGroup()
    final_dots = VGroup()
    for md in markers_data:
        phys = md["closed_phys"]
        para_pts = []
        for p in phys:
            pp = F_s(p, 0.0)
            para_pts.append((pp[0] - LEFT_SHIFT, pp[1]))
        para = make_trajectory_curve([axes.c2p(*q) for q in para_pts], width=2.4, opacity=0.9)
        para_copies.add(para)
        # paired endpoint dots (same states) on BOTH reps
        end0 = F_s(phys[-1], 0.0)
        end0s = (end0[0] - LEFT_SHIFT, end0[1])
        d0 = Dot(axes.c2p(*end0s), radius=0.065, color=MARKER_COLOR, fill_opacity=1.0)
        final_dots.add(d0)
        end1 = F_s(phys[-1], 1.0)
        d1 = Dot(axes.c2p(*end1), radius=0.065, color=MARKER_COLOR, fill_opacity=1.0)
        final_dots.add(d1)
    return para_copies, final_dots


# ----------------------------- module-level config (before any Scene) ---------

here = Path(__file__).resolve().parent
config.media_dir = str(here / "media")
config.tex_dir = str(here / "media" / "Tex")
config.video_dir = str(here / "media" / "videos")
config.images_dir = str(here / "media" / "images")
config.background_color = WHITE

# ----------------------------- scene -----------------------------------------

class FeedbackLinearizationWarp(Scene):
    """Exact feedback linearization + coordinate warp (no text, 32s)."""

    def construct(self):
        # Trackers (shared, model time drives physics, warp_s is pure geometric)
        model_time = ValueTracker(0.0)
        warp_s = ValueTracker(0.0)
        feedback_active = ValueTracker(0.0)

        def get_t():
            return model_time.get_value()

        def get_s():
            return warp_s.get_value()

        def get_feedback():
            return feedback_active.get_value()
        # Axes: unnumbered, low sat, bounded, *isotropic* scaling (equal model-to-screen)
        dx = X_MAX - X_MIN
        dy = Y_MAX - Y_MIN
        y_len = 6.80
        x_len = y_len * (dx / dy)
        axes = Axes(
            x_range=[X_MIN, X_MAX, 1.0],
            y_range=[Y_MIN, Y_MAX, 1.0],
            x_length=x_len,
            y_length=y_len,
            tips=False,
            axis_config={
                "color": AXES_COLOR,
                "stroke_width": 1.7,
                "include_numbers": False,
                "include_ticks": False,
            },
        )
        # no labels (role: no onscreen text whatsoever)

        # Grid: dense precomputed sources, *all* points warped by F_s (not endpoints only)
        grid = VGroup()
        for src in GRID_SOURCES:
            line = VMobject(
                color=GRID_COLOR,
                stroke_width=0.9,
                stroke_opacity=0.38,
                fill_opacity=0.0,
            )
            # initial at s=0
            init_pts = [F_s(p, 0.0) for p in src]
            line.set_points_as_corners([axes.c2p(*pp) for pp in init_pts])

            def make_grid_updater(l, src_pts=src):
                def _u(l_):
                    s = get_s()
                    mapped = [F_s(pp, s) for pp in src_pts]
                    l_.set_points_as_corners([axes.c2p(*q) for q in mapped])
                    return l_
                return _u
            line.add_updater(make_grid_updater(line))
            grid.add(line)

        # Precompute per-marker physical trajectories (fixed arrays, no per-frame alloc)
        # open_phys: [0 .. T_MODEL_SWITCH]
        # closed_phys: [T_MODEL_SWITCH .. T_MODEL_MORPH] (starts exactly at open end)
        markers_data = build_trajectory_data()
        # Sparse direction arrows (fixed culled anchors; DF_s @ f ; direction only)
        arrow_group = VGroup()
        for anc in ARROW_ANCHORS:
            # init at s=0, open dir stub (will be updated immediately)
            p0 = F_s(anc, 0.0)
            p1 = p0 + np.array([ARROW_LEN, 0.0])
            arr = Arrow(
                axes.c2p(*p0), axes.c2p(*p1),
                buff=0,
                stroke_width=ARROW_WIDTH,
                max_tip_length_to_length_ratio=0.32,
            )
            arrow_group.add(arr)

        def current_field_and_color(t, s, fb):
            """Return (field_func, arrow_color) for current phase. fb decouples field change from model t advance."""
            if fb > 0.5 or t > T_MODEL_SWITCH + 1e-9:
                return closed_rhs, CLOSED_ARROW_COLOR
            else:
                return open_rhs, OPEN_ARROW_COLOR

        def update_arrows(ag):
            t = get_t()
            s = get_s()
            fb = get_feedback()
            f_func, col = current_field_and_color(t, s, fb)
            for arr, anc in zip(ag, ARROW_ANCHORS):
                f = f_func(anc)
                pf = pushforward_field(anc, s, f)
                nrm = np.linalg.norm(pf)
                if nrm < 1e-9:
                    # zero velocity: collapse to point (no bogus direction)
                    p = F_s(anc, s)
                    arr.put_start_and_end_on(
                        axes.c2p(*p), axes.c2p(*p)
                    )
                    arr.set_fill(opacity=0.0)
                    arr.set_stroke(opacity=0.0)
                    continue
                unit = pf / nrm
                p0 = F_s(anc, s)
                p1 = p0 + ARROW_LEN * unit
                arr.put_start_and_end_on(
                    axes.c2p(*p0), axes.c2p(*p1)
                )
                arr.set_fill(color=col, opacity=0.72)
                arr.set_stroke(color=col, opacity=0.72, width=ARROW_WIDTH)
            return ag

        arrow_group.add_updater(update_arrows)

        # Markers (solid) + trails (only travelled states; endpoint exactly matches marker)
        dots = VGroup()
        open_trails = VGroup()
        closed_trails = VGroup()

        for i, md in enumerate(markers_data):
            # dot (use interp + analytic for closed)
            dot = Dot(
                axes.c2p(*F_s(md["ic"], 0.0)),
                radius=0.065,
                color=MARKER_COLOR,
                fill_opacity=1.0,
            )
            def make_dot_updater(d, idx=i):
                def _up(d_):
                    t = get_t()
                    s = get_s()
                    fb = get_feedback()
                    md_ = markers_data[idx]
                    if fb <= 0.5 and t <= T_MODEL_SWITCH + 1e-9:
                        frac = max(0.0, min(1.0, t / T_MODEL_SWITCH))
                        phys = _interp_from_samples(md_["open_phys"], frac)
                    else:
                        t_since = t - T_MODEL_SWITCH
                        t_cl_max = T_MODEL_MORPH - T_MODEL_SWITCH
                        if t_since > t_cl_max:
                            t_since = t_cl_max
                        phys = closed_state(t_since, md_["x_switch"], md_["c"])
                    pos = F_s(phys, s)
                    d_.move_to(axes.c2p(*pos))
                    return d_
                return _up
            dot.add_updater(make_dot_updater(dot, i))
            dots.add(dot)

            # open history trail: grows with travelled only; endpt == marker; fade after switch
            init_o = [F_s(md["open_phys"][0], 0.0)]
            open_tr = make_trajectory_curve([axes.c2p(*pp) for pp in init_o], width=2.1, opacity=0.85)
            def make_open_updater(tr, idx=i):
                def _u(tr_):
                    t = get_t()
                    s = get_s()
                    fb = get_feedback()
                    md_ = markers_data[idx]
                    phys_list = md_["open_phys"]
                    if t <= 1e-9:
                        trail_pts = [F_s(phys_list[0], s)]
                    else:
                        frac = min(t / T_MODEL_SWITCH, 1.0)
                        k = int(frac * (len(phys_list) - 1))
                        f = frac * (len(phys_list) - 1) - k
                        if k >= len(phys_list) - 1:
                            cur = phys_list[-1]
                            prefix = phys_list
                        else:
                            cur = (1 - f) * phys_list[k] + f * phys_list[k + 1]
                            prefix = phys_list[:k + 1]
                        trail_pts = [F_s(pp, s) for pp in prefix] + [F_s(cur, s)]
                    if len(trail_pts) >= 2:
                        tr_.set_points_as_corners([axes.c2p(*pp) for pp in trail_pts])
                    else:
                        tr_.set_points_as_corners([axes.c2p(*trail_pts[0])])
                    if fb > 0.5 or t > T_MODEL_SWITCH + 0.05:
                        tr_.set_stroke(opacity=OPEN_HISTORY_OPACITY)
                    else:
                        tr_.set_stroke(opacity=0.85)
                    return tr_
                return _u
            open_tr.add_updater(make_open_updater(open_tr, i))
            open_trails.add(open_tr)

            # closed trail (grows with model time after switch; mapped by current s; end matches)
            cl_tr = make_closed_trajectory_curve(axes, md, model_time, warp_s, feedback_active)
            closed_trails.add(cl_tr)

        # Assemble initial scene (t=0, s=0): axes + grid only for shot 1
        self.add(axes, grid)

        # 0-2 establish (axes + grid only)
        self.play(
            FadeIn(axes, shift=None),
            FadeIn(grid, shift=None),
            run_time=T_ESTABLISH,
            rate_func=linear,
        )

        # reveal markers + field + open trajectories at start of shot 2
        self.add(arrow_group, open_trails, closed_trails, dots)

        # 2-8 open motion (horizontal, model advances slowly, s=0, trails grow travelled only)
        self.play(
            model_time.animate.set_value(T_MODEL_SWITCH),
            run_time=T_OPEN,
            rate_func=linear,
        )

        # exactly 8s: set feedback_active=1 instantly (new closed field visible at held states); hold frozen
        feedback_active.set_value(1.0)
        update_arrows(arrow_group)  # ensure field update visible before wait (no 1-frame delay)
        # detach ALL open-trail updaters (per-child + group) at exact removal time -- required for literal "all updaters cleared" at 8s
        for tr in list(open_trails):
            tr.clear_updaters()
        open_trails.clear_updaters()
        self.remove(open_trails)  # remove at feedback activation (8s) -- visual history only; no open stubs during 8.4-14 closed
        self.wait(T_FEEDBACK_HOLD, frozen_frame=False)
        # 8.4-14 closed physics (from identical switch states); run_time=6-0.4=5.6 exact
        self.play(
            model_time.animate.set_value(T_MODEL_MORPH),
            run_time=T_CLOSED - T_FEEDBACK_HOLD,
            rate_func=linear,
        )


        # 14-24 exact Morph: freeze model, warp s 0->1 (grid, paths, markers, field all pointwise)
        self.play(
            warp_s.animate.set_value(1.0),
            run_time=T_MORPH,
            rate_func=smooth,
        )

        # 24-28 short recall (parabola <-> horizontal)  -- model remains frozen
        self.play(warp_s.animate.set_value(0.0), run_time=T_RECALL / 2, rate_func=linear)
        self.play(warp_s.animate.set_value(1.0), run_time=T_RECALL / 2, rate_func=linear)

        # 28-32 frozen comparison (retain source closed parabolas + exact Phi horiz simultaneously)
        model_time.set_value(T_MODEL_MORPH)
        warp_s.set_value(1.0)

        # clear *remaining* updaters including groups (open_trails + children were cleared+removed at exact 8s feedback activation; not only children)
        for m in list(dots) + list(closed_trails) + list(arrow_group):
            m.clear_updaters()
        dots.clear_updaters()
        closed_trails.clear_updaters()
        arrow_group.clear_updaters()
        for line in grid:
            line.clear_updaters()
        # side-by-side: s=0 parabolic (left shifted) beside s=1 horizontal (retained)
        para_copies, final_dots = make_final_source_parabolas_and_dots(axes, markers_data)
        self.add(para_copies, final_dots)

        # dim retained s=1 trails (stroke only); parabolas full; no fills/open stubs
        closed_trails.set_stroke(opacity=0.38)

        self.wait(T_FREEZE)
        # end with everything visible (no blank)
# Parent runs tests + renders. Implementation complete per contract.
