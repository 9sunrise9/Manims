"""A single phase-plane view of Van der Pol limit-cycle attraction."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import *
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

config.pixel_width, config.pixel_height, config.frame_rate = film_utils.P1440_1080_30
config.background_color = WHITE
config.frame_width, config.frame_height = film_utils.FRAME_CLASSIC
T_END = 40.0
APPROACH_END = 26.0
VIDEO_DURATION = 40.0
FINAL_HOLD = 1.0
SAMPLES = 4001
RTOL = 1e-10
ATOL = 1e-12
INITIALS = ((0.25, 0.0), (-1.0, -0.5), (3.0, 0.0), (-3.0, 0.0),
            (0.0, 3.0), (0.0, -3.0), (-3.0, 3.0))
LAUNCH_TIMES = tuple(np.linspace(0.0, 14.0, len(INITIALS)))
SAMPLE_TIMES = np.linspace(0.0, T_END, SAMPLES)
C_AXIS = film_utils.AXIS_INK
C_FIELD = film_utils.SLATE
C_TRAJECTORY = film_utils.MAGENTA
C_CYCLE = "#C6A45B"




OP_FIELD_BASE = 0.13
OP_FIELD_BAND = 0.26
W_FIELD_BASE = 1.4
W_FIELD_BAND = 1.3

DENSITY_SWITCH_TIME = 30.0
DENSITY_SCALE_AFTER_SWITCH = 4.0
LAUNCH_HOLD = 1.0


def field_density_scale(scene_time: float) -> float:
    """Relative field-line density before and after the convergence beat."""
    return DENSITY_SCALE_AFTER_SWITCH if scene_time >= DENSITY_SWITCH_TIME else 1.0


def field_streamlines(dense: bool = False) -> list[tuple[np.ndarray, np.ndarray]]:
    """Integrate bounded Van der Pol branches at normal or denser seed spacing."""
    traces = []
    def exits_view(_time: float, state: np.ndarray) -> float:
        return min(3.95 - abs(state[0]), 3.20 - abs(state[1]))
    exits_view.terminal = True
    exits_view.direction = -1
    base_x = (-3.6, -2.4, -1.2, 1.2, 2.4, 3.6)
    base_v = (-2.4, -0.8, 0.8, 2.4)
    seed_xs = tuple(sorted(set(base_x + ((-3.0, -1.8, -0.6, 0.6, 1.8, 3.0) if dense else ()))))
    seed_vs = tuple(sorted(set(base_v + ((-1.2, -0.4, 0.4, 1.2) if dense else ()))))
    for seed_x in seed_xs:
        for seed_v in seed_vs:
            if not dense and (seed_x not in base_x or seed_v not in base_v):
                continue
            if dense and seed_x in base_x and seed_v in base_v:
                continue
            seed = np.array([seed_x, seed_v], dtype=float)
            backward = solve_ivp(vdp_rhs, (0.0, -3.0), seed, t_eval=np.arange(-0.06, -3.001, -0.06),
                                 events=exits_view, max_step=0.06, rtol=2e-5, atol=2e-7)
            forward = solve_ivp(vdp_rhs, (0.0, 8.0), seed, t_eval=np.arange(0.06, 8.001, 0.06),
                                events=exits_view, max_step=0.06, rtol=2e-5, atol=2e-7)
            back_y = np.asarray(backward.y, dtype=float)
            if back_y.size == 0:
                back_y = np.empty((2, 0))
            elif back_y.ndim == 1:
                back_y = back_y.reshape((2, -1))
            bp = np.concatenate((np.asarray(backward.y_events[0]).reshape((-1, 2)), back_y[:, ::-1].T))
            bt = np.concatenate((np.asarray(backward.t_events[0]), backward.t[::-1]))
            fp = np.concatenate((np.asarray(forward.y).T, np.asarray(forward.y_events[0]).reshape((-1, 2))))
            ft = np.concatenate((forward.t, np.asarray(forward.t_events[0])))
            points = np.concatenate((bp, seed[None, :], fp))
            times = np.concatenate((bt, [0.0], ft))
            if len(points) > 2:
                traces.append((points, times))
    return traces


def field_segment_profile(model_times: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Precompute segment midpoints and endpoint envelope for a fixed trace."""
    mids = 0.5 * (model_times[:-1] + model_times[1:])
    span = float(model_times[-1] - model_times[0])
    segment_count = len(mids)
    positions = np.linspace(0.0, span, segment_count)
    ramp = np.clip(np.minimum(positions, span - positions)
                   / max(0.1 * span, 1e-12), 0.0, 1.0)
    envelope = ramp * ramp * (3.0 - 2.0 * ramp)
    return mids, envelope


def field_segment_strokes(profile: tuple[np.ndarray, np.ndarray], clock_time: float,
                          phase: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """Return per-segment width and opacity for a fixed integrated trace."""
    mids, envelope = profile
    crest = (1.0 + np.cos(2.0 * np.pi * (mids - clock_time - phase))) / 2.0
    widths = W_FIELD_BASE + W_FIELD_BAND * crest * envelope
    opacities = envelope * (OP_FIELD_BASE + OP_FIELD_BAND * crest)
    return widths, opacities


def vdp_rhs(_t: float, state: np.ndarray) -> tuple[float, float]:
    x, v = state
    return v, -(x * x - 1.0) * v - x


def integrate_vdp(initial: tuple[float, float]) -> np.ndarray:
    solution = solve_ivp(vdp_rhs, (0.0, T_END), initial, method="DOP853",
                         t_eval=SAMPLE_TIMES, rtol=RTOL, atol=ATOL)
    if not solution.success or solution.y.shape != (2, SAMPLES):
        raise RuntimeError(f"Van der Pol integration failed: {solution.message}")
    return solution.y.T


def last_complete_cycle(path: np.ndarray) -> np.ndarray:
    peaks = np.flatnonzero((path[1:-1, 0] > path[:-2, 0]) &
                           (path[1:-1, 0] >= path[2:, 0])) + 1
    if peaks.size < 2:
        raise RuntimeError("Van der Pol integration did not contain a complete cycle")
    return path[peaks[-2]:peaks[-1] + 1]




class LimitCycleAttraction(Scene):
    def construct(self) -> None:
        self.camera.background_color = WHITE

        axes = Axes(x_range=[-4.1, 4.1, 1], y_range=[-3.5, 3.5, 1],
                    x_length=9.0, y_length=7.0, tips=True,
                    axis_config={"color": C_AXIS, "stroke_width": 2.5,
                                 "include_numbers": False, "include_ticks": False})
        x_label = MathTex("x", color=C_AXIS, font_size=36).next_to(axes.x_axis.get_end(), RIGHT, buff=0.12)
        v_label = MathTex(r"\dot{x}", color=C_AXIS, font_size=36).next_to(axes.y_axis.get_end(), UP, buff=0.12)

        self.clock = ValueTracker(0.0)
        clock = self.clock
        for dense, traces in ((False, field_streamlines()),
                              (True, field_streamlines(dense=True))):
            for index, (points, flow_times) in enumerate(traces):
                pieces = VGroup()
                phase = index * 0.73
                for start, end in zip(points[:-1], points[1:]):
                    piece = Line(axes.c2p(*start), axes.c2p(*end), color=C_FIELD,
                                 stroke_width=W_FIELD_BASE)
                    piece.set_fill(opacity=0.0)
                    pieces.add(piece)

                profile = field_segment_profile(flow_times)

                def advance_line(mob, stroke_profile=profile, line_phase=phase,
                                 is_dense=dense):
                    widths, opacities = field_segment_strokes(
                        stroke_profile, clock.get_value(), line_phase)
                    visible = (not is_dense or
                               field_density_scale(clock.get_value()) >= DENSITY_SCALE_AFTER_SWITCH)
                    for piece, width, opacity in zip(mob, widths, opacities):
                        piece.set_stroke(width=float(width),
                                         opacity=float(opacity) if visible else 0.0)

                pieces.add_updater(advance_line)
                advance_line(pieces)
                self.add(pieces)
        self.axes = axes
        self.add(axes, x_label, v_label)
        paths = [integrate_vdp(initial) for initial in INITIALS]
        reference_index = INITIALS.index((3.0, 0.0))
        cycle = last_complete_cycle(paths[reference_index])
        limit_cycle = VMobject(color=C_CYCLE, stroke_width=4.8).set_fill(opacity=0.0).set_z_index(4)
        limit_cycle.set_points_as_corners([axes.c2p(x, v) for x, v in cycle])
        limit_cycle.close_path()
        self.add(limit_cycle)

        self.state_markers = []
        for path, initial, launch_time in zip(paths, INITIALS, LAUNCH_TIMES):
            history = VMobject(color=C_TRAJECTORY, stroke_width=3.4).set_z_index(3)
            history.set_fill(opacity=0.0).set_stroke(opacity=0.75)
            marker = Dot(axes.c2p(*initial), radius=0.095, color=C_TRAJECTORY).set_z_index(6)

            def update_marker(mob, trajectory=path, trajectory_launch=launch_time):
                scene_time = clock.get_value()
                if scene_time < trajectory_launch:
                    mob.set_opacity(0.0)
                    return
                mob.set_opacity(1.0)
                elapsed = max(0.0, scene_time - trajectory_launch - LAUNCH_HOLD)
                state = np.array([np.interp(elapsed, SAMPLE_TIMES, trajectory[:, axis])
                                  for axis in range(2)])
                mob.move_to(axes.c2p(*state))

            def update_history(mob, trajectory=path, trajectory_launch=launch_time):
                elapsed = max(0.0, clock.get_value() - trajectory_launch - LAUNCH_HOLD)
                if clock.get_value() <= trajectory_launch + LAUNCH_HOLD:
                    mob.set_stroke(opacity=0.0)
                    return
                mob.set_stroke(opacity=0.75)
                last = min(int(elapsed / T_END * (SAMPLES - 1)), SAMPLES - 1)
                mob.set_points_as_corners([axes.c2p(*state) for state in trajectory[:last + 1]])
            history.add_updater(update_history)
            marker.add_updater(update_marker)
            self.state_markers.append(marker)
            self.add(history, marker)

        self.play(clock.animate.set_value(T_END), run_time=VIDEO_DURATION, rate_func=linear)
        self.wait(FINAL_HOLD)
