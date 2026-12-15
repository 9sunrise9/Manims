"""Saddle phase portrait:  xdot = A x  on [-3, 3] x [-3, 3].

Geometry companion of /workspace/singular-points/figures/saddle/fig.py, drawn in
the course (M02) visual language: white ground, full-frame #D9E0E2 grid,
#AAB7BD unit field, #C026A7 trajectories/dots, #333333 axes and Computer
Modern math labels.  Everything is analytic (x(t) = V diag(e^{lambda t})
V^{-1} x0); brentq is used only for entry / exit / convergence events.  The
unstable manifold rays are never integrated backward: they are the exact
forward ray from a tiny seed.

Render (1440x1440 at 30 fps is assigned in this module):
    /workspace/.venvs/manim/bin/manim --disable_caching --format=mp4 \
        saddle.py SaddlePortrait
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pathlib import Path

import numpy as np
from manim import (
    RIGHT,
    UP,
    ArrowTriangleFilledTip,
    Dot,
    FadeOut,
    Line,
    Polygon,
    Scene,
    SVGMobject,
    ValueTracker,
    VGroup,
    VMobject,
    config,
    linear,
)
from scipy.optimize import brentq

# ---------------------------------------------------------------------------
# Render configuration: square 1440 px frame, data window [-3, 3]^2 is six
# scene units, so the model -> scene map is the identity and each side keeps
# (6.9 - 6) / 2 = 0.45 scene units of margin for ticks and axis labels.
# ---------------------------------------------------------------------------
config.pixel_width = 1440
config.pixel_height = 1440
config.frame_rate = 30
config.frame_width = 6.9
config.frame_height = 6.9

WHITE = "#FFFFFF"
AXIS = "#333333"      # axes, axis names, ticks, origin
ORBIT = "#C026A7"     # trajectories, direction arrows, phase dots
FIELD = "#AAB7BD"     # unit direction field
GRID_COLOR = "#D9E0E2"  # full-frame background grid

A = np.array([[-2.0, -3.0], [-6.0, -5.0]], dtype=float)
WINDOW = 3.0
N_TRAJ = 24
GRID_STEP = 0.5
ARROW_LEN = 0.22
ORIGIN_STOP = 2e-3
N_SAMPLES = 1200

# M02-matched weights and tip geometry at 1440 x 1440, frame 6.9.
AXIS_SW = 3.6
AXIS_TIP_W = 0.26
AXIS_TIP_L = 0.21
ORBIT_SW = 4.6
ORBIT_ARROW_SW = 4.0
FIELD_SW = 1.8
GRID_SW = 1.1
TICK_SW = 2.6
GRID_CLEAR = 0.08

ORIGIN_DOT_R = 0.05
PHASE_DOT_R = 0.045

QUIVER_HEAD_LEN = 0.080
QUIVER_HEAD_HALF_WIDTH = 0.0345

TICK_LEN = 0.10
AXIS_LABEL_H = 0.18
TICK_LABEL_H = 0.134
FRAME_HALF = config.frame_width / 2.0
ASSET_DIR = Path(__file__).resolve().parent / "assets"

R_SEED = 0.01  # fig.py seed: 5 * ORIGIN_STOP
T_MIN = -0.41783087019603166
T_MAX = 4.039145343285496
T_STABLE_STOP = 0.8774191505914482


# Arrow endpoint reference, independently recomputed from fig.py's
# add_direction_arrow on its 400-back + 399-forward sampled clipped paths.
# Columns: x_tail, y_tail, x_head, y_head.  Order: 24 ordinary ICs, the two
# stable-manifold extras (1,2), (-1,-2), then the two unstable rays.
REF_ARROWS = np.array(
    [
        [1.309994, -1.307245, 1.510528, -1.509652],
        [1.308918, -1.308427, 1.512767, -1.512613],
        [1.169376, 1.433585, 1.049785, 1.176545],
        [1.307906, -1.307906, 1.516219, -1.516219],
        [0.769520, 1.685534, 0.641345, 1.432309],
        [0.549595, 1.766324, 0.418308, 1.518813],
        [0.350331, 1.816664, 0.213203, 1.569940],
        [0.205024, 1.840617, 0.064848, 1.597817],
        [0.174372, 1.840291, 0.029959, 1.592393],
        [-1.309812, 1.308053, -1.510181, 1.509619],
        [-1.309432, 1.303516, -1.506267, 1.504354],
        [-1.310739, 1.304670, -1.510006, 1.508067],
        [-1.309994, 1.307245, -1.510528, 1.509652],
        [-1.308918, 1.308427, -1.512767, 1.512613],
        [-1.169376, -1.433585, -1.049785, -1.176545],
        [-1.307906, 1.307906, -1.516219, 1.516219],
        [-0.769520, -1.685534, -0.641345, -1.432309],
        [-0.549595, -1.766324, -0.418308, -1.518813],
        [-0.350331, -1.816664, -0.213203, -1.569940],
        [-0.205024, -1.840617, -0.064848, -1.597817],
        [-0.174372, -1.840291, -0.029959, -1.592393],
        [1.309812, -1.308053, 1.510181, -1.509619],
        [1.309432, -1.303516, 1.506267, -1.504354],
        [1.310739, -1.304670, 1.510006, -1.508067],
        [0.824057, 1.648114, 0.691122, 1.382245],
        [-0.824057, -1.648114, -0.691122, -1.382245],
        [1.317974, -1.317974, 1.535654, -1.535654],
        [-1.317974, 1.317974, -1.535654, 1.535654],
    ]
)


# ---------------------------------------------------------------------------
_VALS, _VECS = np.linalg.eig(A)
_ORDER = np.argsort(_VALS.real)
_VALS = np.real(_VALS[_ORDER])
_VECS = np.real(_VECS[:, _ORDER])
_VINV = np.linalg.inv(_VECS)


def flow(t: float, x0: np.ndarray) -> np.ndarray:
    """Exact solution x(t) = V diag(e^{lambda t}) V^{-1} x0."""
    return _VECS @ (np.exp(_VALS * t) * (_VINV @ x0))


def flow_many(ts: np.ndarray, x0: np.ndarray) -> np.ndarray:
    coeff = _VINV @ x0
    vals = np.exp(np.outer(ts, _VALS)) * coeff[None, :]
    return vals @ _VECS.T


def max_abs_boundary(t: float, x0: np.ndarray, lim: float = WINDOW) -> float:
    z = flow(t, x0)
    return max(abs(z[0]), abs(z[1])) - lim


def boundary_crossing(
    x0: np.ndarray, entering: bool, lim: float = WINDOW
) -> float:
    """First crossing of |x1| = lim or |x2| = lim in the requested direction.

    entering=True  -> crossing from outside to inside (entry time).
    entering=False -> crossing from inside to outside (exit time).
    """
    sign_from, sign_to = (1, -1) if entering else (-1, 1)
    ts = np.linspace(-8.0, 8.0, 32001)
    m = np.array([max_abs_boundary(t, x0, lim) for t in ts])
    s = np.sign(m)
    for i in range(len(ts) - 1):
        if s[i] == sign_from and s[i + 1] == sign_to:
            return float(
                brentq(lambda t: max_abs_boundary(t, x0, lim), ts[i], ts[i + 1])
            )
    raise RuntimeError(f"no boundary crossing ({entering=}, {lim=}) for x0={x0}")


def initial_conditions() -> np.ndarray:
    theta = 2.0 * np.pi * (np.arange(N_TRAJ) + 0.5) / N_TRAJ
    circle = np.column_stack([np.cos(theta), np.sin(theta)])
    extra = np.array(
        [[1.0, -1.0], [-1.0, 1.0], [1.0, 2.0], [-1.0, -2.0]], dtype=float
    )
    return np.vstack([circle, extra])


def verify_eigenstructure() -> None:
    if not np.allclose(_VALS, [-8.0, 1.0], atol=1e-12):
        raise AssertionError(f"unexpected eigenvalues: {_VALS}")
    u_unstable = _VECS[:, 1] / np.linalg.norm(_VECS[:, 1])
    u_stable = _VECS[:, 0] / np.linalg.norm(_VECS[:, 0])
    target_unstable = np.array([1.0, -1.0]) / np.sqrt(2.0)
    target_stable = np.array([1.0, 2.0]) / np.sqrt(5.0)
    if abs(abs(float(np.dot(u_unstable, target_unstable))) - 1.0) > 1e-10:
        raise AssertionError(
            f"lambda=1 eigendirection is {_VECS[:, 1]}, expected +-(1,-1)"
        )
    if abs(abs(float(np.dot(u_stable, target_stable))) - 1.0) > 1e-10:
        raise AssertionError(
            f"lambda=-8 eigendirection is {_VECS[:, 0]}, expected +-(1,2)"
        )


# ---------------------------------------------------------------------------
# Orbits
# ---------------------------------------------------------------------------
@dataclass
class Orbit:
    kind: str  # "ordinary" | "stable" | "ray"
    x0: np.ndarray
    t_in: float
    t_end: float
    pts: np.ndarray
    times: np.ndarray
    traj_full: VMobject = field(repr=False)
    traj: VMobject = field(repr=False)
    dot: Dot = field(repr=False)
    arrow: VGroup | None = field(default=None, repr=False)
    t_vis: float = 0.0
    r_exit: float = 0.0

    # -- geometry ---------------------------------------------------------
    def position(self, t: float) -> np.ndarray:
        if self.kind == "ray":
            r = min(np.sqrt(2.0) * np.exp(t), self.r_exit)
            return r * (self.x0 / np.linalg.norm(self.x0))
        return flow(min(max(t, self.t_in), self.t_end), self.x0)

    def alpha(self, t: float) -> float:
        if self.kind == "ray":
            r = min(np.sqrt(2.0) * np.exp(t), self.r_exit)
            return (r - R_SEED) / (self.r_exit - R_SEED)
        return (min(max(t, self.t_in), self.t_end) - self.t_in) / (
            self.t_end - self.t_in
        )

    # -- per-object sync (each object owns a small updater) ---------------
    def sync_traj(self, t: float) -> None:
        a = self.alpha(t)
        if a <= 1e-9:
            self.traj.set_stroke(ORBIT, width=ORBIT_SW, opacity=0)
        else:
            self.traj.pointwise_become_partial(self.traj_full, 0, a)
            self.traj.set_stroke(ORBIT, width=ORBIT_SW, opacity=1)

    def sync_dot(self, t: float) -> None:
        # 1e-7 absorbs the brentq-level difference between the two centrally
        # symmetric orbits that share the earliest entry time, so both are
        # visible on the opening t_min slice.
        if t < self.t_in - 1e-7:
            self.dot.set_opacity(0)
        else:
            self.dot.set_opacity(1)
            p = self.position(t)
            self.dot.move_to([p[0], p[1], 0])

    def sync_arrow(self, t: float) -> None:
        if self.arrow is not None:
            self.arrow.set_opacity(1 if t >= self.t_vis else 0)

    def sync(self, t: float) -> None:
        self.sync_traj(t)
        self.sync_dot(t)
        self.sync_arrow(t)


def make_path(points: np.ndarray, color: str = ORBIT, width: float = ORBIT_SW) -> VMobject:
    mob = VMobject(stroke_color=color, stroke_width=width, fill_opacity=0)
    mob.set_points_as_corners(np.column_stack([points, np.zeros(len(points))]))
    return mob


def build_arrow(start: np.ndarray, end: np.ndarray) -> VGroup:
    """Course-style direction arrow along +t, magenta, filled head."""
    d = end - start
    length = float(np.linalg.norm(d))
    u = d / length
    perp = np.array([-u[1], u[0]])
    head_len = min(0.13, 0.45 * length)
    head_half = 0.055
    base = end - head_len * u
    shaft = VMobject(stroke_color=ORBIT, stroke_width=ORBIT_ARROW_SW, fill_opacity=0)
    shaft.set_points_as_corners(
        np.array([[start[0], start[1], 0.0], [base[0], base[1], 0.0]])
    )
    head = Polygon(
        [end[0], end[1], 0.0],
        [base[0] + head_half * perp[0], base[1] + head_half * perp[1], 0.0],
        [base[0] - head_half * perp[0], base[1] - head_half * perp[1], 0.0],
        color=ORBIT,
        fill_color=ORBIT,
        fill_opacity=1,
        stroke_width=0,
    )
    return VGroup(shaft, head)

FIG_ARROW_LIM = WINDOW + 0.15
FIG_ARROW_SAMPLES = 400


def _intersect_square(p0: np.ndarray, p1: np.ndarray, lim: float):
    """Intersection of segment p0->p1 with the square boundary (fig.py)."""
    x0, y0 = p0
    dx, dy = p1 - p0
    ts = []
    if dx != 0:
        for edge in (-lim, lim):
            t = (edge - x0) / dx
            if 0.0 <= t <= 1.0:
                y = y0 + t * dy
                if -lim - 1e-12 <= y <= lim + 1e-12:
                    ts.append(t)
    if dy != 0:
        for edge in (-lim, lim):
            t = (edge - y0) / dy
            if 0.0 <= t <= 1.0:
                x = x0 + t * dx
                if -lim - 1e-12 <= x <= lim + 1e-12:
                    ts.append(t)
    if not ts:
        return None
    return p0 + min(ts) * (p1 - p0)


def clip_path(
    xs: np.ndarray, ys: np.ndarray, ts: np.ndarray, x0: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """fig.py's clip_to_window, also returning the matching model times."""
    inside = (np.abs(xs) <= WINDOW + 1e-12) & (np.abs(ys) <= WINDOW + 1e-12)
    out_x: list[float] = []
    out_y: list[float] = []
    out_t: list[float] = []
    for i in range(len(xs)):
        p = np.array([xs[i], ys[i]])
        if i == 0:
            if inside[i]:
                out_x.append(p[0])
                out_y.append(p[1])
                out_t.append(ts[i])
            continue
        p_prev = np.array([xs[i - 1], ys[i - 1]])
        if inside[i - 1] and inside[i]:
            out_x.append(p[0])
            out_y.append(p[1])
            out_t.append(ts[i])
        elif inside[i - 1] and not inside[i]:
            hit = _intersect_square(p_prev, p, WINDOW)
            if hit is not None:
                lo, hi = sorted((ts[i - 1], ts[i]))
                th = float(
                    brentq(lambda t: max_abs_boundary(t, x0, WINDOW), lo, hi)
                )
                out_x.append(hit[0])
                out_y.append(hit[1])
                out_t.append(th)
            break
        elif (not inside[i - 1]) and inside[i]:
            hit = _intersect_square(p_prev, p, WINDOW)
            if hit is not None:
                lo, hi = sorted((ts[i - 1], ts[i]))
                th = float(
                    brentq(lambda t: max_abs_boundary(t, x0, WINDOW), lo, hi)
                )
                out_x.append(hit[0])
                out_y.append(hit[1])
                out_t.append(th)
            out_x.append(p[0])
            out_y.append(p[1])
            out_t.append(ts[i])
    return np.array(out_x), np.array(out_y), np.array(out_t)


def fig_arrow_path(orbit: "Orbit") -> tuple[np.ndarray, np.ndarray]:
    """Reproduce fig.py's sampled + clipped polyline (400 back + 400 fwd).

    Only arrow placement uses this sampling; the animated trajectory stays the
    exact analytic 1200-point time-uniform path.
    """
    n = FIG_ARROW_SAMPLES
    if orbit.kind == "ray":
        unit = orbit.x0 / np.linalg.norm(orbit.x0)
        seed = R_SEED * unit
        tf1 = boundary_crossing(seed, entering=False, lim=FIG_ARROW_LIM)
        ts = np.linspace(0.0, tf1, n)
        pts = flow_many(ts, seed)
        ts_model = ts + float(np.log(R_SEED / np.sqrt(2.0)))
        # Model-time root evaluation: flow(t, sqrt(2)*unit) = seed * e^t.
        x0 = np.sqrt(2.0) * unit
    else:
        tb0 = boundary_crossing(orbit.x0, entering=True, lim=FIG_ARROW_LIM)
        tf1 = (
            boundary_crossing(orbit.x0, entering=False, lim=FIG_ARROW_LIM)
            if orbit.kind == "ordinary"
            else orbit.t_end
        )
        tb = np.linspace(tb0, 0.0, n)
        tf = np.linspace(0.0, tf1, n)[1:]
        ts_model = np.concatenate([tb, tf])
        pts = flow_many(ts_model, orbit.x0)
        x0 = orbit.x0
    px, py, pt = clip_path(pts[:, 0], pts[:, 1], ts_model, x0)
    return np.column_stack([px, py]), pt


def arrow_endpoints(pts: np.ndarray, times: np.ndarray) -> tuple | None:
    """fig.py add_direction_arrow rule, applied to a sampled path."""
    if len(pts) < 4:
        return None
    r = np.hypot(pts[:, 0], pts[:, 1])
    idx = int(np.argmin(np.abs(r - 1.85)))
    idx = int(np.clip(idx, 1, len(pts) - 3))
    acc = 0.0
    j = idx
    while j < len(pts) - 1 and acc < 0.28:
        acc += float(np.hypot(*(pts[j + 1] - pts[j])))
        j += 1
    if acc < 0.08:
        return None
    if max(
        abs(pts[idx, 0]),
        abs(pts[idx, 1]),
        abs(pts[j, 0]),
        abs(pts[j, 1]),
    ) > WINDOW - 0.05:
        return None
    return idx, j, float(times[j])


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------
class SaddlePortrait(Scene):
    def construct(self) -> None:
        self.camera.background_color = WHITE
        verify_eigenstructure()

        # ---------------- data -------------------------------------------
        ic = initial_conditions()
        orbits: list[Orbit] = []

        # 24 ordinary orbits: unit-circle ICs, in at the window, out again.
        for x0 in ic[:N_TRAJ]:
            t_in = boundary_crossing(x0, entering=True)
            t_out = boundary_crossing(x0, entering=False)
            ts = np.linspace(t_in, t_out, N_SAMPLES)
            orbits.append(
                Orbit("ordinary", x0, t_in, t_out, flow_many(ts, x0), ts,
                      None, None, None)  # type: ignore[arg-type]
            )
        # 2 stable manifold orbits: in from the window, stop at r=2e-3.
        for x0 in ic[N_TRAJ + 2 : N_TRAJ + 4]:
            t_in = boundary_crossing(x0, entering=True)
            t_stop = float(
                brentq(lambda t: np.linalg.norm(flow(t, x0)) - ORIGIN_STOP, 0.0, 10.0)
            )
            ts = np.linspace(t_in, t_stop, N_SAMPLES)
            orbits.append(
                Orbit("stable", x0, t_in, t_stop, flow_many(ts, x0), ts,
                      None, None, None)  # type: ignore[arg-type]
            )
        # 2 unstable manifold rays: exact forward ray only, from r=0.01,
        # sampled uniformly in radius so partial-by-index == partial-by-radius.
        for x0 in ic[N_TRAJ : N_TRAJ + 2]:
            unit = x0 / np.linalg.norm(x0)
            r_exit = WINDOW * np.sqrt(2.0)  # |x1| = 3 on x2 = -x1
            rs = np.linspace(R_SEED, r_exit, N_SAMPLES)
            ts_ray = np.log(rs / np.sqrt(2.0))
            orbits.append(
                Orbit("ray", x0, 0.0, float(np.log(3.0)), rs[:, None] * unit,
                      ts_ray, None, None, None)  # type: ignore[arg-type]
            )
            orbits[-1].r_exit = r_exit

        t_min = min(o.t_in for o in orbits if o.kind in ("ordinary", "stable"))
        t_max = max(o.t_end for o in orbits if o.kind == "ordinary")
        for o in orbits:
            if o.kind == "ray":
                o.t_in = t_min

        # ---------------- diagnostics ------------------------------------
        n_ord = sum(o.kind == "ordinary" for o in orbits)
        n_st = sum(o.kind == "stable" for o in orbits)
        n_ray = sum(o.kind == "ray" for o in orbits)
        print(f"[eig] lambda = {_VALS[0]:.6f} (stable, v=(1,2)), "
              f"{_VALS[1]:.6f} (unstable, v=(1,-1))")
        print(f"[clock] t_min = {t_min:.5f}  -> {t_min:.2f}")
        print(f"[clock] t_max = {t_max:.5f}  -> {t_max:.2f}")
        print(f"[classes] ordinary={n_ord} stable_manifold={n_st} "
              f"unstable_rays={n_ray}")
        stable = [o for o in orbits if o.kind == "stable"]
        print(f"[stable] entry t = {stable[0].t_in:.5f}, "
              f"r=2e-3 at t = {stable[0].t_end:.5f}")
        assert abs(t_min - T_MIN) < 1e-4, t_min
        assert abs(t_max - T_MAX) < 1e-4, t_max
        assert abs(stable[0].t_end - T_STABLE_STOP) < 1e-4, stable[0].t_end

        # ---------------- unit direction field ---------------------------
        grid_vals = np.arange(-WINDOW, WINDOW + 1e-9, GRID_STEP)
        quivers = VGroup()
        quiver_lengths = []
        for x1 in grid_vals:
            for x2 in grid_vals:
                p = np.array([x1, x2])
                if np.hypot(x1, x2) < 1e-12:
                    continue
                f = A @ p
                fhat = ARROW_LEN * f / np.linalg.norm(f)
                quiver_lengths.append(float(np.linalg.norm(fhat)))
                u = fhat / np.linalg.norm(fhat)
                perp = np.array([-u[1], u[0]])
                apex = p + fhat
                base = apex - QUIVER_HEAD_LEN * u
                shaft = VMobject(
                    stroke_color=FIELD, stroke_width=FIELD_SW, fill_opacity=0
                )
                shaft.set_points_as_corners(
                    np.array([[p[0], p[1], 0.0], [base[0], base[1], 0.0]])
                )
                head = Polygon(
                    [apex[0], apex[1], 0.0],
                    [base[0] + QUIVER_HEAD_HALF_WIDTH * perp[0],
                     base[1] + QUIVER_HEAD_HALF_WIDTH * perp[1], 0.0],
                    [base[0] - QUIVER_HEAD_HALF_WIDTH * perp[0],
                     base[1] - QUIVER_HEAD_HALF_WIDTH * perp[1], 0.0],
                    color=FIELD,
                    fill_color=FIELD,
                    fill_opacity=1,
                    stroke_width=0,
                )
                quivers.add(VGroup(shaft, head))
        quiver_dev = float(np.max(np.abs(np.array(quiver_lengths) - ARROW_LEN)))
        print(f"[field] quivers = {len(quivers)}, "
              f"max |len-0.22| = {quiver_dev:.3e}")

        # ---------------- dynamic objects --------------------------------
        arrow_boxes: list[np.ndarray] = []
        for o in orbits:
            o.traj_full = make_path(o.pts)
            o.traj = make_path(o.pts)
            o.dot = Dot(radius=PHASE_DOT_R, color=ORBIT)
            o.dot.set_stroke(width=0)
            o.dot.set_fill(ORBIT, opacity=1)
            # Arrow placement follows fig.py's sampled + clipped path, not the
            # animation path: argmin |r-1.85| is sampling-sensitive and the
            # reference picks the incoming crossing for 12 of the 24 orbits.
            arrow_pts, arrow_times = fig_arrow_path(o)
            ep = arrow_endpoints(arrow_pts, arrow_times)
            if ep is not None:
                idx, j, _ = ep
                tail = arrow_pts[idx]
                head = arrow_pts[j]
                arrow_boxes.append(np.concatenate([tail, head]))
                # Visibility time from the animation path: first point that
                # reaches the arrow's forward endpoint.
                dist = np.linalg.norm(o.pts - head[None, :], axis=1)
                k = int(np.argmin(dist))
                assert dist[k] < 1e-2, dist[k]
                o.t_vis = float(o.times[k])
                o.arrow = build_arrow(tail, head)

        arrow_count = sum(o.arrow is not None for o in orbits)
        print(f"[arrows] {arrow_count} (expected 28)")
        assert arrow_count == 28, arrow_count
        assert len(arrow_boxes) == 28
        arrow_dev = float(np.max(np.abs(np.array(arrow_boxes) - REF_ARROWS)))
        print(f"[arrows] max endpoint deviation vs fig.py table = "
              f"{arrow_dev:.3e}")
        assert arrow_dev < 1e-3, arrow_dev

        # Unstable-ray checks: forward-only exact ray, monotonically outward.
        for o in orbits:
            if o.kind != "ray":
                continue
            radii = np.hypot(o.pts[:, 0], o.pts[:, 1])
            assert np.all(np.diff(radii) > 0), "ray radius not strictly increasing"
            anim_mask = o.times >= t_min - 1e-12
            anim_t = o.times[anim_mask]
            anim_r = radii[anim_mask]
            assert np.all(np.diff(anim_r) > 0), "animated ray radius not increasing"
            assert anim_t[0] >= t_min - 1e-12, "ray sample before t_min"
            print(f"[ray] x0={o.x0}, r {radii[0]:.4f}->{radii[-1]:.4f} "
                  f"(strictly increasing); animated t in "
                  f"[{anim_t[0]:.4f}, {anim_t[-1]:.4f}], t_min={t_min:.4f}")

        # ---------------- axes, ticks, math labels, full-frame grid -------
        axes = VGroup()
        for start, end in [([-WINDOW, 0.0, 0.0], [WINDOW, 0.0, 0.0]),
                           ([0.0, -WINDOW, 0.0], [0.0, WINDOW, 0.0])]:
            line = Line(start, end, color=AXIS, stroke_width=AXIS_SW)
            line.add_tip(
                tip_shape=ArrowTriangleFilledTip,
                tip_length=AXIS_TIP_L,
                tip_width=AXIS_TIP_W,
            )
            line.add_tip(
                tip_shape=ArrowTriangleFilledTip,
                tip_length=AXIS_TIP_L,
                tip_width=AXIS_TIP_W,
                at_start=True,
            )
            axes.add(line)

        ticks = VGroup()
        for v in [-3.0, -2.0, -1.0, 1.0, 2.0, 3.0]:
            ticks.add(
                Line([v, 0.0, 0.0], [v, -TICK_LEN, 0.0],
                     color=AXIS, stroke_width=TICK_SW),
                Line([0.0, v, 0.0], [-TICK_LEN, v, 0.0],
                     color=AXIS, stroke_width=TICK_SW),
            )

        tick_assets = {-3.0: "n3", -2.0: "n2", -1.0: "n1",
                       1.0: "p1", 2.0: "p2", 3.0: "p3"}

        def math_label(key: str, height: float) -> SVGMobject:
            # Computer Modern math glyphs as vector paths.  This is the
            # on-image equivalent of MathTex; this image has no TeX binary.
            glyphs = SVGMobject(str(ASSET_DIR / f"{key}.svg"))
            glyphs.set_color(AXIS)
            glyphs.scale_to_fit_height(height)
            return glyphs

        tick_labels = VGroup()
        for v in [-3.0, -2.0, -1.0, 1.0, 2.0, 3.0]:
            lab = math_label(tick_assets[v], TICK_LABEL_H)
            lab.move_to([v, -0.215, 0])
            tick_labels.add(lab)
            lab = math_label(tick_assets[v], TICK_LABEL_H)
            lab.move_to([-0.16 - lab.width / 2, v, 0])
            tick_labels.add(lab)

        x1_label = math_label("x1", AXIS_LABEL_H)
        x1_label.next_to([WINDOW, 0.0, 0.0], RIGHT, buff=0.12)
        x2_label = math_label("x2", AXIS_LABEL_H)
        x2_label.next_to([0.0, WINDOW, 0.0], UP, buff=0.12)
        axis_labels = VGroup(x1_label, x2_label)

        origin_dot = Dot(radius=ORIGIN_DOT_R, color=AXIS)
        origin_dot.set_stroke(width=0)

        # Low-contrast grid across the full frame, cut around text bboxes
        # (M02 rule: bbox expanded by GRID_CLEAR, no opaque backing plate).
        blockers = [
            (
                mob.get_left()[0] - GRID_CLEAR,
                mob.get_bottom()[1] - GRID_CLEAR,
                mob.get_right()[0] + GRID_CLEAR,
                mob.get_top()[1] + GRID_CLEAR,
            )
            for mob in [*axis_labels, *tick_labels]
        ]

        def free_spans(fixed: float, lo: float, hi: float, vertical: bool):
            blocked = []
            for left, bottom, right, top in blockers:
                if vertical:
                    if left <= fixed <= right:
                        blocked.append((max(bottom, lo), min(top, hi)))
                elif bottom <= fixed <= top:
                    blocked.append((max(left, lo), min(right, hi)))
            blocked.sort()
            spans = []
            cursor = lo
            for start, stop in blocked:
                if stop <= cursor:
                    continue
                if start > cursor:
                    spans.append((cursor, start))
                cursor = max(cursor, stop)
            if cursor < hi:
                spans.append((cursor, hi))
            return spans

        grid = VGroup()
        k_lo = int(np.ceil(-FRAME_HALF / GRID_STEP))
        k_hi = int(np.floor(FRAME_HALF / GRID_STEP))
        for k in range(k_lo, k_hi + 1):
            if k == 0:
                continue
            x = k * GRID_STEP
            for y0, y1 in free_spans(x, -FRAME_HALF, FRAME_HALF, vertical=True):
                if y1 - y0 > 1e-6:
                    grid.add(Line((x, y0, 0.0), (x, y1, 0.0)))
            y = k * GRID_STEP
            for x0, x1 in free_spans(y, -FRAME_HALF, FRAME_HALF, vertical=False):
                if x1 - x0 > 1e-6:
                    grid.add(Line((x0, y, 0.0), (x1, y, 0.0)))
        grid.set_stroke(color=GRID_COLOR, width=GRID_SW)
        print(f"[grid] segments = {len(grid)}")

        # ---------------- layering ---------------------------------------
        self.add(grid)
        self.add(quivers)
        for o in orbits:
            self.add(o.traj)
        for o in orbits:
            if o.arrow is not None:
                self.add(o.arrow)
        self.add(axes)
        self.add(ticks)
        self.add(tick_labels)
        self.add(axis_labels)
        for o in orbits:
            self.add(o.dot)
        self.add(origin_dot)

        # ---------------- clock ------------------------------------------
        clock = ValueTracker(t_min)
        for o in orbits:
            o.traj.add_updater(lambda m, orbit=o: orbit.sync_traj(clock.get_value()))
            o.dot.add_updater(lambda m, orbit=o: orbit.sync_dot(clock.get_value()))
            if o.arrow is not None:
                o.arrow.add_updater(
                    lambda m, orbit=o: orbit.sync_arrow(clock.get_value())
                )

        # Sync once so the very first rendered frame is the t_min slice.
        for o in orbits:
            o.sync(t_min)

        self.add(clock)
        self.wait(0.5)
        self.play(clock.animate.set_value(t_max), run_time=13.5, rate_func=linear)

        # Hold: fade the moving phase dots (14.0-14.4 s, linear), leaving
        # trajectories, direction arrows, field, grid, axes and origin dot.
        for o in orbits:
            o.sync(t_max)
            o.dot.clear_updaters()
        self.play(
            *[FadeOut(o.dot) for o in orbits], run_time=0.4, rate_func=linear
        )
        self.wait(0.6)


__all__ = ["SaddlePortrait"]
