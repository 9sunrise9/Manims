#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M11 · distance-versus-time film, the bottom pane of the 1920×2160 composite.

The model is the local-ES nonautonomous model of ``local_exponential_stability``:

    r' = r (r^2 - 1) / (1 + r^2),   r(tau) = radial_flow(r0, tau),
    omega(t) = 1 + 0.35 sin t,      Theta(t0, tau) = tau + 0.35 (cos t0 - cos(t0 + tau)),

and the elapsed clock is the phase-plane clock. The model is imported from the
phase-plane module, so there is exactly one implementation of it; this module
only owns the bottom-pane geometry. Importing it applies the bottom pane size
to the active Manim config, exactly like the phase-plane module applies the
top pane size, so each film renders at its own native resolution.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from manim import (
    WHITE,
    Arrow,
    DashedVMobject,
    Dot,
    MathTex,
    Scene,
    ValueTracker,
    VGroup,
    VMobject,
    config,
    linear,
)

_SOURCE = Path(__file__).with_name("local_exponential_stability.py")
_SPEC = importlib.util.spec_from_file_location("local_es_shared_model", _SOURCE)
_MODEL = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODEL)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# ------------------------------------------------------------------ shared clock
T_STATIC, T_MOTION, T_HOLD = _MODEL.T_STATIC, _MODEL.T_MOTION, _MODEL.T_HOLD
TAU_END = _MODEL.TAU_END
MOTION_RATE = _MODEL.MOTION_RATE

# ------------------------------------------------------------------ model
LAMBDA = _MODEL.LAMBDA
R0 = _MODEL.TRIALS[-1][1]         # the C trial radius of the phase plane
radial_flow = _MODEL.radial_flow

# ------------------------------------------------------------------ pane
PANE_PIXELS = film_utils.BOTTOM_PANE_PIXELS
FRAME_WIDTH = _MODEL.FRAME_WIDTH
BOTTOM_FRAME_HEIGHT = FRAME_WIDTH * PANE_PIXELS[1] / PANE_PIXELS[0]  # 6.0


def apply_pane_size(pixel_width: int, pixel_height: int, preview: bool = False) -> float:
    """Fix the pixel size and model frame of the pane; return its frame height."""
    if preview:
        pixel_width, pixel_height = pixel_width // 2, pixel_height // 2
    config.pixel_width, config.pixel_height = pixel_width, pixel_height
    config.frame_rate = 15 if preview else 30
    config.frame_width = FRAME_WIDTH
    config.frame_height = FRAME_WIDTH * pixel_height / pixel_width
    return config.frame_height


apply_pane_size(*PANE_PIXELS, preview=_MODEL._PREVIEW)

TAU_MIN, TAU_MAX = 0.0, TAU_END
R_MIN, R_MAX = 0.0, 0.52
# The plot keeps the share of the 16×6 pane it had in the old 16×9 film, and
# its width leaves the r label beside the arrow inside the frame.
PLOT_WIDTH, PLOT_HEIGHT = 9.2, 3.9
PLOT_CENTER = np.array([0.0, -0.12, 0.0])
LEFT, RIGHT = -PLOT_WIDTH / 2, PLOT_WIDTH / 2
BOTTOM, TOP = -PLOT_HEIGHT / 2, PLOT_HEIGHT / 2
LABEL_SCALE = 0.86
CURVE_LABEL_SCALE = 0.78

C_BASELINE = film_utils.SLATE
C_ACTUAL = _MODEL.C_STATE
C_AXIS = _MODEL.C_AXIS
C_POINT = C_ACTUAL
Z_BASELINE, Z_ACTUAL, Z_AXIS, Z_POINT, Z_LABEL = 1, 2, 3, 4, 5
AXIS_STROKE, CURVE_STROKE = 2.8, 4.2
DOT_RADIUS = 0.052


def actual_radius(tau: float) -> float:
    return radial_flow(R0, float(tau))


def baseline_radius(tau: float) -> float:
    return R0 * math.exp(-LAMBDA * float(tau))


def _point(tau: float, radius: float) -> np.ndarray:
    x = LEFT + (float(tau) - TAU_MIN) / (TAU_MAX - TAU_MIN) * PLOT_WIDTH
    y = BOTTOM + (float(radius) - R_MIN) / (R_MAX - R_MIN) * PLOT_HEIGHT
    return PLOT_CENTER + np.array([x, y, 0.0])


def build_layers(tau: ValueTracker):
    x_axis = Arrow(
        PLOT_CENTER + np.array([LEFT, BOTTOM, 0.0]),
        PLOT_CENTER + np.array([RIGHT, BOTTOM, 0.0]),
        buff=0, color=C_AXIS, stroke_width=AXIS_STROKE, tip_length=0.20,
    )
    y_axis = Arrow(
        PLOT_CENTER + np.array([LEFT, BOTTOM, 0.0]),
        PLOT_CENTER + np.array([LEFT, TOP, 0.0]),
        buff=0, color=C_AXIS, stroke_width=AXIS_STROKE, tip_length=0.20,
    )
    axes = VGroup(x_axis, y_axis).set_z_index(Z_AXIS)
    baseline_points = [
        _point(float(u), baseline_radius(float(u)))
        for u in np.linspace(TAU_MIN, TAU_END, 401)
    ]
    baseline_geometry = VMobject(color=C_BASELINE, stroke_width=CURVE_STROKE)
    baseline_geometry.set_points_as_corners(baseline_points)
    baseline = DashedVMobject(
        VMobject(color=C_BASELINE, stroke_width=CURVE_STROKE).set_points_as_corners(baseline_points),
        num_dashes=46, dashed_ratio=0.58,
    ).set_z_index(Z_BASELINE)
    baseline.full_curve = baseline_geometry
    actual_curve = VMobject(color=C_ACTUAL, stroke_width=CURVE_STROKE)
    initial_point = _point(0.0, actual_radius(0.0))
    actual_curve.set_points_as_corners([initial_point, initial_point])
    actual_curve.set_z_index(Z_ACTUAL)
    endpoint = Dot(initial_point, radius=DOT_RADIUS, color=C_POINT)
    endpoint.set_z_index(Z_POINT)

    def update(group) -> None:
        now = tau.get_value()
        count = max(2, int(math.ceil(400 * now / TAU_END)) + 1)
        actual_curve.set_points_as_corners([
            _point(float(u), actual_radius(float(u)))
            for u in np.linspace(0.0, now, count)
        ])
        endpoint.move_to(_point(now, actual_radius(now)))

    dynamic = VGroup(actual_curve, endpoint)
    dynamic.actual_curve = actual_curve
    dynamic.endpoint = endpoint
    dynamic.add_updater(update)
    update(dynamic)
    static = VGroup(axes, baseline)
    static.axes = axes
    static.baseline = baseline
    return static, dynamic


def build_labels(static, dynamic, tau: ValueTracker) -> VGroup:
    """Axis, baseline and actual-radius labels, with the latter tracking its endpoint."""
    x_label = MathTex(r"\tau", color=C_AXIS).scale(LABEL_SCALE)
    x_label.move_to(PLOT_CENTER + np.array([RIGHT - 0.42, BOTTOM - 0.30, 0.0]))
    y_label = MathTex(r"r=\|z\|", color=C_AXIS).scale(LABEL_SCALE)
    y_label.move_to(PLOT_CENTER + np.array([LEFT - 0.40 - y_label.width / 2, TOP - 0.60, 0.0]))
    baseline_label = MathTex(r"0.46e^{-0.6\tau}", color=C_BASELINE).scale(CURVE_LABEL_SCALE)
    baseline_label.move_to(PLOT_CENTER + np.array([RIGHT - 1.25, TOP - 0.18, 0.0]))
    actual_label = MathTex(r"r(\tau)", color=C_ACTUAL).scale(CURVE_LABEL_SCALE)
    labels = VGroup(x_label, y_label, baseline_label, actual_label)
    for label in labels:
        label.set_z_index(Z_LABEL)

    def update(_group) -> None:
        now = tau.get_value()
        point = dynamic.endpoint.get_center()
        baseline_y = _point(now, baseline_radius(now))[1]
        # Keep the actual-curve label clear of both the true and dashed curves.
        label_y = max(point[1], baseline_y) + actual_label.height / 2 + 0.14
        actual_label.move_to(np.array([
            point[0] + actual_label.width / 2 + DOT_RADIUS + 0.12,
            label_y,
            point[2],
        ]))
    labels.add_updater(update)
    update(labels)
    labels.x_axis_label = x_label
    labels.y_axis_label = y_label
    labels.baseline_label = baseline_label
    labels.actual_label = actual_label
    return labels


def _play_clock(scene: Scene, tau: ValueTracker) -> None:
    scene.wait(T_STATIC)
    scene.play(tau.animate.set_value(TAU_END), run_time=T_MOTION, rate_func=linear)
    scene.wait(T_HOLD)


class LocalExponentialDistance(Scene):
    """Actual norm and fixed exponential reference on a shared Tau clock.

    Composite bottom pane: 1920×720 pixels, model frame 16×6.
    """

    PANE_PIXELS = PANE_PIXELS

    def __init__(self, *args, **kwargs) -> None:
        apply_pane_size(*self.PANE_PIXELS, preview=_MODEL._PREVIEW)
        super().__init__(*args, **kwargs)

    def construct(self) -> None:
        apply_pane_size(*self.PANE_PIXELS, preview=_MODEL._PREVIEW)
        self.camera.background_color = WHITE
        tau = ValueTracker(0.0)
        static, dynamic = build_layers(tau)
        labels = build_labels(static, dynamic, tau)
        self.add(tau, static, dynamic, labels)
        _play_clock(self, tau)
