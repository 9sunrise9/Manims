"""Stable-focus phase portrait, animated: ẋ = A x on [-3, 3]².

A = [[1, -2], [4, -3]],  λ = -1 ± 2i,  counterclockwise inward spiral.
Seven unit-circle initial conditions θ_k = 2π(k + 1/2)/7.  The phase points
start at the exact window entries |x_i| = 3 (all top/bottom edges) and stop at
r = 2e-3.  Model time runs linearly across the shared video marks
0.5 s → 14.0 s; the static first slice is t = t_min and the hold is t = t_max.

Style: lesson identity palette from phase_plane/m02_phase_plane.py — white page,
#333333 axes/labels/origin, #C026A7 orbits and phase points, #AAB7BD unit
field, #D9E0E2 full-frame 0.5-unit grid; native filled axis tips.

Reproduce (the TeX shims supply pdflatex/dvisvgm on this machine;
1440x1440 at 30 fps is assigned in this module):
    PATH=/tmp/texshim:$PATH /workspace/.venvs/manim/bin/manim \
        --format mp4 \
        --media_dir /tmp/sf_render stable_focus.py StableFocus
"""
from __future__ import annotations

import numpy as np
from manim import *  # noqa: F403

# This machine has no TeX distribution. The render command puts small
# pdflatex/dvisvgm shims (tectonic + pdftocairo) on PATH, so MathTex emits
# the same Computer Modern glyph paths a normal LaTeX install would.
TEX_TEMPLATE = TexTemplate(tex_compiler="pdflatex", output_format=".pdf")

# ---------------------------------------------------------------------------
# Output and frame
# ---------------------------------------------------------------------------
config.pixel_width = 1440
config.pixel_height = 1440
config.frame_rate = 30
FRAME = 6.9  # model units visible; data window 6 leaves 0.45 units per side
config.frame_width = FRAME
config.frame_height = FRAME
config.background_color = "#FFFFFF"

# ---------------------------------------------------------------------------
# Lesson identity palette (phase_plane/m02_phase_plane.py)
# ---------------------------------------------------------------------------
AXIS_COLOR = "#333333"      # axes, ticks, labels, origin
FIELD_COLOR = "#AAB7BD"     # unit direction field
ORBIT_COLOR = "#C026A7"     # trajectories, trajectory arrows, phase points
GRID_COLOR = "#D9E0E2"      # full-frame background grid

# ---------------------------------------------------------------------------
# Locked system and drawing parameters (from fig.py / the brief)
# ---------------------------------------------------------------------------
A = np.array([[1.0, -2.0], [4.0, -3.0]], dtype=float)
I2 = np.eye(2)
B = (A + I2) / 2.0  # e^{At} = e^{-t} (cos 2t I + sin 2t B), B² = -I
OMEGA = 2.0

WINDOW = 3.0
STOP_R = 2e-3
N_TRAJ = 7
GRID_STEP = 0.5
ARROW_LEN = 0.22
TRAJ_STROKE = 2.5          # 5.2 px at 1440 / 6.9, matches TRAJ_LW=1.7 at 200 dpi
Q_SHAFT_STROKE = 1.92      # 4.0 px, matches quiver width=0.0032 of 6 data units
Q_HEAD_AXIS = 0.069        # 3.6 × 0.0032 × 6 data units
Q_HEAD_WIDTH = 0.069
ARROW_TARGET_R = 1.85
ARROW_WALK = 0.28
ARROW_HEAD_LEN = 0.105
ARROW_HEAD_WIDTH = 0.090
TRAJ_SAMPLES = 1600

# Pixel-calibrated scene sizes (1440 px / 6.9 units = 208.7 px per unit).
ORIGIN_DOT_R = 0.040
PHASE_DOT_R = 0.030
AXIS_STROKE_WIDTH = 3.6
TICK_LEN = 0.089
TICK_STROKE = 3.6
TICK_FONT_SIZE = 30
AXIS_FONT_SIZE = 33
AXIS_HALF = 3.02            # axis tip apex; leaves room for x_1/x_2 in frame
AXIS_TIP_WIDTH = 0.26
AXIS_TIP_LENGTH = 0.21
GRID_STROKE_WIDTH = 1.1
TEXT_CLEARANCE = 0.10

# Layer order: base -> grid -> field -> trajectories -> arrows -> axes/labels
# -> phase points -> origin.
Z_GRID = -1
Z_FIELD = 0
Z_TRAJ = 1
Z_TRAJ_ARROW = 2
Z_AXES = 3
Z_LABEL = 4
Z_DOT = 5
Z_ORIGIN = 6

# Video clock (r2 shared segment order, per-film linear model time)
S_STATIC_END = 0.5
S_MOTION_END = 14.0
S_TOTAL = 15.0
FADE_DURATION = 0.4




# ---------------------------------------------------------------------------
# Exact flow (analytic; no numerical integration error)
# ---------------------------------------------------------------------------
def flow(t: float, x0: np.ndarray) -> np.ndarray:
    c, s = np.cos(OMEGA * t), np.sin(OMEGA * t)
    return np.exp(-t) * (c * x0 + s * (B @ x0))


def flow_series(t: np.ndarray, x0: np.ndarray) -> np.ndarray:
    t = np.asarray(t, dtype=float)
    c, s = np.cos(OMEGA * t), np.sin(OMEGA * t)
    e = np.exp(-t)
    return np.outer(e * c, x0) + np.outer(e * s, B @ x0)


def _bisect(f, a: float, b: float) -> float:
    fa = f(a)
    for _ in range(80):
        mid = 0.5 * (a + b)
        fm = f(mid)
        if (fa > 0.0) == (fm > 0.0):
            a, fa = mid, fm
        else:
            b = mid
    return 0.5 * (a + b)


def entry_time(x0: np.ndarray) -> float:
    """First crossing of max(|x1|, |x2|) = 3 when integrating backwards."""
    inside = 0.0
    outside = 0.0
    t = 0.0
    while t > -4.0:
        t -= 0.001
        if np.max(np.abs(flow(t, x0))) > WINDOW:
            outside = t
            break
        inside = t
    return _bisect(
        lambda u: np.max(np.abs(flow(u, x0))) - WINDOW, inside, outside
    )


def stop_time(x0: np.ndarray) -> float:
    """First crossing of ||x|| = 2e-3 when integrating forwards."""
    below = 0.0
    above = 0.0
    t = 0.0
    while t < 12.0:
        t += 0.001
        if np.linalg.norm(flow(t, x0)) < STOP_R:
            below = t
            break
        above = t
    return _bisect(
        lambda u: np.linalg.norm(flow(u, x0)) - STOP_R, below, above
    )


def initial_conditions() -> np.ndarray:
    theta = 2.0 * np.pi * (np.arange(N_TRAJ) + 0.5) / N_TRAJ
    return np.column_stack([np.cos(theta), np.sin(theta)])


def arrow_geometry(ts: np.ndarray, pts: np.ndarray) -> dict | None:
    """Same placement rule as fig.py add_direction_arrow."""
    radius = np.hypot(pts[:, 0], pts[:, 1])
    idx = int(np.clip(int(np.argmin(np.abs(radius - ARROW_TARGET_R))), 1, len(pts) - 3))
    walked = 0.0
    j = idx
    while j < len(pts) - 1 and walked < ARROW_WALK:
        walked += float(np.hypot(*(pts[j + 1] - pts[j])))
        j += 1
    if walked < 0.08:
        return None
    if np.max(np.abs(np.vstack([pts[idx], pts[j]]))) > WINDOW - 0.05:
        return None
    return {
        "tail": pts[idx].copy(),
        "head": pts[j].copy(),
        "appear": float(ts[j]),
    }


def build_orbit(x0: np.ndarray) -> dict:
    t0 = entry_time(x0)
    t1 = stop_time(x0)
    ts = np.linspace(t0, t1, TRAJ_SAMPLES)
    pts = flow_series(ts, x0)
    return {
        "x0": x0,
        "t0": t0,
        "t1": t1,
        "ts": ts,
        "pts": pts,
        "arrow": arrow_geometry(ts, pts),
    }


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def _three(points: np.ndarray) -> np.ndarray:
    return np.column_stack([points, np.zeros(len(points))])


def make_arrow(
    tail: np.ndarray,
    head: np.ndarray,
    color: str,
    shaft_stroke: float,
    head_len: float,
    head_width: float,
) -> VGroup:
    """Line plus filled triangular head, apex at `head`."""
    delta = head - tail
    length = float(np.linalg.norm(delta))
    unit = delta / length
    base = head - head_len * unit
    perp = np.array([-unit[1], unit[0]])
    shaft = Line(
        _three(tail[None, :])[0],
        _three(base[None, :])[0],
        color=color,
        stroke_width=shaft_stroke,
        buff=0,
    )
    tip = Polygon(
        _three((base + 0.5 * head_width * perp)[None, :])[0],
        _three((base - 0.5 * head_width * perp)[None, :])[0],
        _three(head[None, :])[0],
        color=color,
        fill_opacity=1.0,
        stroke_width=0,
    )
    return VGroup(shaft, tip)


def build_vector_field() -> VGroup:
    group = VGroup()
    coords = np.arange(-WINDOW, WINDOW + 1e-9, GRID_STEP)
    for gx in coords:
        for gy in coords:
            point = np.array([gx, gy])
            direction = A @ point
            norm = float(np.linalg.norm(direction))
            if norm < 1e-12:
                continue
            direction /= norm
            group.add(
                make_arrow(
                    point,
                    point + ARROW_LEN * direction,
                    FIELD_COLOR,
                    Q_SHAFT_STROKE,
                    Q_HEAD_AXIS,
                    Q_HEAD_WIDTH,
                )
            )
    group.set_z_index(Z_FIELD)
    return group


def build_axes() -> tuple[VGroup, VGroup]:
    x_axis = Line(
        [-AXIS_HALF, 0, 0], [AXIS_HALF, 0, 0],
        color=AXIS_COLOR, stroke_width=AXIS_STROKE_WIDTH, buff=0,
    )
    y_axis = Line(
        [0, -AXIS_HALF, 0], [0, AXIS_HALF, 0],
        color=AXIS_COLOR, stroke_width=AXIS_STROKE_WIDTH, buff=0,
    )
    for axis in (x_axis, y_axis):
        axis.add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH)
    spines = VGroup(x_axis, y_axis)
    spines.set_z_index(Z_AXES)

    ticks = VGroup()
    labels = VGroup()
    for value in (-3, -2, -1, 1, 2, 3):
        ticks.add(Line([value, 0, 0], [value, -TICK_LEN, 0],
                       color=AXIS_COLOR, stroke_width=TICK_STROKE, buff=0))
        ticks.add(Line([0, value, 0], [-TICK_LEN, value, 0],
                       color=AXIS_COLOR, stroke_width=TICK_STROKE, buff=0))
        labels.add(
            MathTex(str(value), font_size=TICK_FONT_SIZE, color=AXIS_COLOR,
                    tex_template=TEX_TEMPLATE).move_to([value, -0.27, 0])
        )
        labels.add(
            MathTex(str(value), font_size=TICK_FONT_SIZE, color=AXIS_COLOR,
                    tex_template=TEX_TEMPLATE).move_to([-0.19, value, 0],
                                                       aligned_edge=RIGHT)
        )

    x1 = MathTex(r"x_1", font_size=AXIS_FONT_SIZE, color=AXIS_COLOR,
                 tex_template=TEX_TEMPLATE)
    x1.move_to([AXIS_HALF + 0.05, 0.0, 0.0], aligned_edge=LEFT)
    x2 = MathTex(r"x_2", font_size=AXIS_FONT_SIZE, color=AXIS_COLOR,
                 tex_template=TEX_TEMPLATE)
    x2.move_to([0.0, AXIS_HALF + 0.05, 0.0], aligned_edge=DOWN)
    labels.add(x1, x2)
    ticks.set_z_index(Z_AXES)
    labels.set_z_index(Z_LABEL)
    return VGroup(spines, ticks), labels


def _free_spans(
    fixed: float,
    lo: float,
    hi: float,
    blockers: list[tuple[float, float, float, float]],
    vertical: bool,
) -> list[tuple[float, float]]:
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


def build_grid(labels: VGroup) -> VGroup:
    """Low-contrast 0.5-unit grid across the frame, clipped around text."""
    half = FRAME / 2.0
    blockers = [
        (
            mob.get_left()[0] - TEXT_CLEARANCE,
            mob.get_bottom()[1] - TEXT_CLEARANCE,
            mob.get_right()[0] + TEXT_CLEARANCE,
            mob.get_top()[1] + TEXT_CLEARANCE,
        )
        for mob in labels
    ]
    segments = VGroup()
    count = int(np.floor(half / GRID_STEP))
    for k in range(-count, count + 1):
        if k == 0:
            continue  # axes sit on x=0 and y=0
        pos = k * GRID_STEP
        for y0, y1 in _free_spans(pos, -half, half, blockers, vertical=True):
            if y1 - y0 > 1e-6:
                segments.add(Line((pos, y0, 0.0), (pos, y1, 0.0)))
        for x0, x1 in _free_spans(pos, -half, half, blockers, vertical=False):
            if x1 - x0 > 1e-6:
                segments.add(Line((x0, pos, 0.0), (x1, pos, 0.0)))
    segments.set_stroke(color=GRID_COLOR, width=GRID_STROKE_WIDTH)
    segments.set_z_index(Z_GRID)
    return segments


def build_origin() -> Dot:
    dot = Dot([0.0, 0.0, 0.0], radius=ORIGIN_DOT_R, color=AXIS_COLOR,
              fill_opacity=1.0, stroke_width=0)
    dot.set_z_index(Z_ORIGIN)
    return dot


def build_trajectory() -> VMobject:
    mob = VMobject(color=ORBIT_COLOR, stroke_width=TRAJ_STROKE)
    mob.set_fill(opacity=0)
    mob.set_z_index(Z_TRAJ)
    return mob


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------
class StableFocus(Scene):
    def construct(self) -> None:
        self.camera.frame_width = FRAME
        self.camera.frame_height = FRAME
        self.camera.frame_center = np.zeros(3)

        orbits = [build_orbit(x0) for x0 in initial_conditions()]
        t_min = min(orbit["t0"] for orbit in orbits)
        t_max = max(orbit["t1"] for orbit in orbits)
        print(
            f"[stable-focus] t_min={t_min:.2f} t_max={t_max:.2f} "
            f"span={t_max - t_min:.2f}"
        )
        for index, orbit in enumerate(orbits):
            p = flow(orbit["t0"], orbit["x0"])
            print(
                f"  traj {index}: entry t={orbit['t0']:.2f} "
                f"at ({p[0]:+.2f},{p[1]:+.2f}); stop t={orbit['t1']:.2f}"
            )

        clock = ValueTracker(0.0)

        def model_time() -> float:
            s = clock.get_value()
            if s <= S_STATIC_END:
                return t_min
            if s >= S_MOTION_END:
                return t_max
            return t_min + (s - S_STATIC_END) / (
                S_MOTION_END - S_STATIC_END
            ) * (t_max - t_min)

        clock = ValueTracker(S_STATIC_END)
        spines, labels = build_axes()
        self.add(build_grid(labels), build_vector_field())

        trajectory_mobs = []
        arrow_mobs = []
        phase_dots = []
        for orbit in orbits:
            trajectory = build_trajectory()
            self.add(trajectory)
            trajectory_mobs.append(trajectory)

            arrow_info = orbit["arrow"]
            if arrow_info is not None:
                arrow = make_arrow(
                    arrow_info["tail"],
                    arrow_info["head"],
                    ORBIT_COLOR,
                    TRAJ_STROKE,
                    ARROW_HEAD_LEN,
                    ARROW_HEAD_WIDTH,
                )
                arrow.set_z_index(Z_TRAJ_ARROW)
                self.add(arrow)
                arrow_mobs.append((arrow, arrow_info["appear"]))
            else:
                arrow_mobs.append((None, 0.0))

            dot = Dot(
                _three(orbit["pts"][0][None, :])[0],
                radius=PHASE_DOT_R,
                color=ORBIT_COLOR,
                fill_opacity=1.0,
                stroke_width=0,
            )
            dot.set_z_index(Z_DOT)
            self.add(dot)
            phase_dots.append(dot)

        self.add(spines, labels, build_origin(), clock)

        def update_trajectory(mob: VMobject, orbit: dict) -> None:
            t_cur = model_time()
            if t_cur < orbit["t0"]:
                mob.set_stroke(opacity=0)
                return
            count = int(np.searchsorted(orbit["ts"], t_cur, side="right"))
            if count >= len(orbit["ts"]):
                points = orbit["pts"]
            else:
                current = flow(t_cur, orbit["x0"])[None, :]
                points = np.vstack([orbit["pts"][:count], current])
            if len(points) < 2:
                mob.set_stroke(opacity=0)
                return
            mob.set_stroke(opacity=1)
            mob.set_points_as_corners(_three(points))

        def update_phase_dot(mob: Dot, orbit: dict) -> None:
            t_cur = model_time()
            if t_cur < orbit["t0"]:
                mob.set_opacity(0)
                return
            position = flow(min(t_cur, orbit["t1"]), orbit["x0"])
            mob.move_to(_three(position[None, :])[0])
            # Do not touch opacity once the hold FadeOut owns it.
            if clock.get_value() < S_MOTION_END:
                mob.set_opacity(1)

        def update_arrow(mob, appear: float) -> None:
            mob.set_opacity(1.0 if model_time() >= appear - 1e-9 else 0.0)

        for orbit, trajectory in zip(orbits, trajectory_mobs):
            trajectory.add_updater(
                lambda mob, orbit=orbit: update_trajectory(mob, orbit)
            )
        for orbit, dot in zip(orbits, phase_dots):
            dot.add_updater(lambda mob, orbit=orbit: update_phase_dot(mob, orbit))
        for arrow, appear in arrow_mobs:
            if arrow is not None:
                arrow.add_updater(
                    lambda mob, appear=appear: update_arrow(mob, appear)
                )

        # Apply the t = t_min slice before the first rendered frame.
        for trajectory, orbit in zip(trajectory_mobs, orbits):
            update_trajectory(trajectory, orbit)
        for dot, orbit in zip(phase_dots, orbits):
            update_phase_dot(dot, orbit)
        for arrow, appear in arrow_mobs:
            if arrow is not None:
                update_arrow(arrow, appear)

        self.wait(S_STATIC_END)
        self.play(
            clock.animate.set_value(S_MOTION_END),
            run_time=S_MOTION_END - S_STATIC_END,
            rate_func=linear,
        )
        self.play(
            FadeOut(VGroup(*phase_dots)),
            run_time=FADE_DURATION,
            rate_func=linear,
        )
        self.wait(S_TOTAL - S_MOTION_END - FADE_DURATION)
