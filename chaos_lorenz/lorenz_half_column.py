"""Half-column Lorenz scene following the lecture figure (no labels).

Fresh reconstruction of the current Lorenz model from
chaos_lorenz/lorenz_chaos.py with the lecture hudie.png viewpoint
(phi = 60°, theta = -60°) and the slides' initial conditions
(1, 2, 3) vs (1.5, 2, 3).  Not a reproduction of the
historical source.
"""

import sys
from pathlib import Path

from manim import *
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ── Color scheme (unified pure white canvas, restrained accents) ─────────
BG     = film_utils.PAPER
C_BLUE = "#286DB4"
C_RED  = "#C23B4A"
C_GRAY = "#77828B"

# ── Half-column format: export params live in export.py ─────────────────
FRAME_HEIGHT = 9.88
film_utils.apply_scene_export(Path(__file__), "LorenzHalfColumn")

# Lecture hudie.png view; frame centre keeps the axis/trail composition centered.
CAMERA_PHI = 60 * DEGREES
CAMERA_THETA = -60 * DEGREES
FRAME_CENTER = np.array([-0.03443915, -0.01893328, 0.10941638])


def lorenz_deriv(s, sigma=10.0, R=28.0, B=8.0 / 3.0):
    x, y, z = s
    return np.array([sigma * (y - x), x * (R - z) - y, x * y - B * z])


class LorenzHalfColumn(ThreeDScene):
    def construct(self):
        self.camera.background_color = BG
        self.set_camera_orientation(
            phi=CAMERA_PHI,
            theta=CAMERA_THETA,
            frame_center=FRAME_CENTER,
        )

        axes = ThreeDAxes(
            x_range=[-25, 25, 10],
            y_range=[-35, 35, 10],
            z_range=[0, 55, 10],
            x_length=5.0,
            y_length=5.4,
            z_length=2.7,
            axis_config={
                "color": C_GRAY,
                "stroke_width": 1.8,
                "include_tip": True,
                "tip_width": 0.17,
                "tip_height": 0.17,
                "include_ticks": False,
            },
        )
        axes.scale(1.7)
        self.add(axes)

        initial_conditions = (
            (np.array([1.0, 2.0, 3.0]), C_RED),
            (np.array([1.5, 2.0, 3.0]), C_BLUE),
        )
        dt = 0.005
        for initial_state, color in initial_conditions:
            dot = Dot3D(radius=0.045, color=color)
            dot.state = initial_state.copy()
            dot.trace_points = [axes.c2p(*dot.state)]
            dot.move_to(dot.trace_points[0])

            trail = VMobject(stroke_color=color, stroke_width=3.5)
            trail.set_points_as_corners(dot.trace_points)
            trail.set_z_index(-1)

            def advance_state(mob, frame_dt, axes=axes, dt=dt):
                steps = max(1, int(np.ceil(frame_dt / dt)))
                step_dt = frame_dt / steps
                for _ in range(steps):
                    state = mob.state
                    k1 = lorenz_deriv(state)
                    k2 = lorenz_deriv(state + 0.5 * step_dt * k1)
                    k3 = lorenz_deriv(state + 0.5 * step_dt * k2)
                    k4 = lorenz_deriv(state + step_dt * k3)
                    mob.state = state + (step_dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
                    mob.trace_points.append(axes.c2p(*mob.state))
                mob.move_to(mob.trace_points[-1])

            dot.add_updater(advance_state)
            trail.add_updater(lambda mob, dot=dot: mob.set_points_as_corners(dot.trace_points))
            self.add(dot, trail)
        self.wait(27)
