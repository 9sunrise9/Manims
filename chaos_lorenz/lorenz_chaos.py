"""Lorenz two-state live-trail scene with no rendered explanatory text."""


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
FG     = "#30343B"
C_BLUE = "#286DB4"
C_RED  = "#C23B4A"
C_GRAY = "#77828B"

# ── Composition: 3:2 canvas around the projected attractor ──────────────
# Projected content (both trails, axes, tips and labels) spans 9.08 x 6.45
# frame units; this frame leaves ~0.71 horizontal and ~0.28 vertical units.
FRAME_HEIGHT = 7.0
config.pixel_width, config.pixel_height = 1200, 800
config.frame_rate = 30
config.frame_height = FRAME_HEIGHT
config.frame_width = FRAME_HEIGHT * config.pixel_width / config.pixel_height
# Camera aim point that centres the projected attractor in that frame
# (solved against the renderer's projection: 0.70 horizontal, 0.28 vertical).
FRAME_CENTER = np.array([-0.021134, 0.185133, 0.274309])



# ── Lorenz integration ───────────────────────────────────────────
def lorenz_deriv(s, sigma=10.0, R=28.0, B=8.0 / 3.0):
    x, y, z = s
    return np.array([sigma * (y - x), x * (R - z) - y, x * y - B * z])



class LorenzChaos(ThreeDScene):
    def construct(self):
        self.camera.background_color = BG
        self.set_camera_orientation(
            phi=62 * DEGREES,
            theta=-45 * DEGREES,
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
        # Enlarge the complete oblique composition while preserving room for
        # the outer lobe and the z-axis tip/label.
        axes.scale(1.7)
        label_offset = 0.14
        labels = VGroup(
            MathTex("x", color=FG, font_size=34).move_to(axes.x_axis.get_end() + RIGHT * label_offset),
            MathTex("y", color=FG, font_size=34).move_to(axes.y_axis.get_end() + UP * 0.49 + RIGHT * 0.29),
            MathTex("z", color=FG, font_size=34).move_to(axes.z_axis.get_end() + OUT * label_offset),
        )
        self.add(axes)
        self.add_fixed_orientation_mobjects(*labels)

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
