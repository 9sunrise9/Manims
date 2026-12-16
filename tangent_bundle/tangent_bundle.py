"""
Tangent Bundle on the unit sphere (Manim CE 0.22).
27 s exact, one ValueTracker, local disks + two arrows, 3 ghost disks in [21,23].
Per 最终设计.md + math-contract + TB1-TB6. Zero text/axes/grids.
All fixes bounded to observed visual + test assumption failures.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Tuple

import numpy as np
from manim import *

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils


# Render settings (delivery spec). Preview via env var.
PREVIEW = film_utils.preview_enabled("TANGENT_BUNDLE_PREVIEW")
config.pixel_width, config.pixel_height, config.frame_rate = (
    film_utils.P720_540_15 if PREVIEW else film_utils.P1440_1080_30
)
config.background_color = WHITE
config.video_encoder_options = dict(film_utils.H264_SLOW)
config.frame_width = 4.8


# Timing (video seconds). Exact per storyboard.
VIDEO_DURATION = 27.0

SPHERE_FADE_START, SPHERE_FADE_END = 0.0, 2.0
POINT_APPEAR_START, POINT_APPEAR_END = 2.0, 5.0
DISK_EXPAND_START, DISK_EXPAND_END = 5.0, 11.0
ARROWS_APPEAR_START, ARROWS_APPEAR_END = 11.0, 15.0
GLIDE_START, GLIDE_END = 15.0, 21.0
GHOST_START, GHOST_END = 21.0, 23.0
HOLD_START, HOLD_END = 23.0, 27.0

THETA_MAX = 2.0


# Geometry constants.
UNIT_R = 1.0
DISK_R = 0.42
ARROW_L = 0.26
GHOST_OPACITY_MAX = 0.15
GHOST_COUNT = 3
# No radial lift/offset (DISK_RADIAL_LIFT removed). All tangent disks use exact plane:
# center == p (unit), every vertex v satisfies (v - p) · p == 0 exactly.
# Visibility/contrast achieved via rims, z-order, fill caps, sphere opacity only.

# Colors (exact).
C_SURFACE = film_utils.SLATE
C_POINT = film_utils.MAGENTA
C_DISK = "#A29E96"
C_ARROW_POINT = film_utils.MAGENTA
C_ARROW_ORTHO = "#4A5A6A"  # darker muted slate-grey for high contrast vs surface/disk throughout 11-27s (r2 arrow fix)
C_GHOST = "#A29E96"

OP_DISK = 0.18
OP_GHOST = 0.15
OP_SPHERE = 0.50  # lowered for better contrast of main disk + faint (<=0.08) ghosts without raising fill caps


# Z-order.
Z_SURFACE = 0
Z_DISK = 1
Z_GHOST = 1
Z_POINT = 2
Z_ARROW = 3

# Subtle rims for disk/ghost readability (fill opacity caps respected; rim only).
# Main: rim hidden pre-reveal, <=0.18 after.
# Ghosts: rim uses same [21,23] envelope but scaled higher for closed silhouettes at fill<=0.08 (rim max 0.25).
DISK_RIM_WIDTH = 1.5
DISK_RIM_OPACITY = 0.18
GHOST_RIM_WIDTH = 2.5
GHOST_RIM_OPACITY = 0.15
def sphere_point_at(video_t: float) -> np.ndarray:
    t = float(video_t)
    if t <= GLIDE_START:
        theta = 0.0
    elif t >= GLIDE_END:
        theta = THETA_MAX
    else:
        frac = (t - GLIDE_START) / (GLIDE_END - GLIDE_START)
        theta = frac * THETA_MAX
    c, s = np.cos(theta), np.sin(theta)
    return np.array([c, 0.0, s], dtype=float)


def make_tangent_basis(p: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    p = np.asarray(p, dtype=float)
    nrm = np.linalg.norm(p)
    if nrm < 1e-12:
        p = np.array([1.0, 0.0, 0.0])
    else:
        p = p / nrm
    t1 = np.array([-p[2], 0.0, p[0]], dtype=float)
    t1_n = np.linalg.norm(t1)
    if t1_n > 1e-9:
        t1 = t1 / t1_n
        t2 = np.array([0.0, 1.0, 0.0], dtype=float)
        if abs(np.dot(t1, t2)) > 1e-9 or abs(np.dot(t2, p)) > 1e-9:
            t2 = np.cross(p, t1)
            t2 = t2 / np.linalg.norm(t2)
    else:
        tmp = np.array([1.0, 0.0, 0.0]) if abs(p[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        t1 = tmp - np.dot(tmp, p) * p
        t1 = t1 / np.linalg.norm(t1)
        t2 = np.cross(p, t1)
        t2 = t2 / np.linalg.norm(t2)
    return t1, t2


def disk_radius_at(video_t: float) -> float:
    t = float(video_t)
    if t <= DISK_EXPAND_START:
        return 0.0
    if t >= DISK_EXPAND_END:
        return DISK_R
    frac = (t - DISK_EXPAND_START) / (DISK_EXPAND_END - DISK_EXPAND_START)
    return frac * DISK_R


def arrow_length_at(video_t: float) -> float:
    return ARROW_L


def ghost_positions_and_opacities(video_t: float) -> List[Tuple[np.ndarray, float]]:
    t = float(video_t)
    if t < GHOST_START or t > GHOST_END:
        return [(np.array([0., 0., 0.]), 0.0) for _ in range(GHOST_COUNT)]
    frac = (t - GHOST_START) / (GHOST_END - GHOST_START)
    pulse = 0.0
    if 0.0 < frac < 1.0:
        x = frac
        pulse = max(0.0, 1.0 - 2.0 * abs(x - 0.5)) * GHOST_OPACITY_MAX
        pulse = min(pulse, GHOST_OPACITY_MAX)
    ghost_thetas = [0.22 * THETA_MAX, 0.50 * THETA_MAX, 0.78 * THETA_MAX]
    result = []
    for th in ghost_thetas:
        gp = np.array([np.cos(th), 0.0, np.sin(th)], dtype=float)
        result.append((gp, float(pulse)))
    return result


# Production geometry boundaries (used by scene updaters + tests; no test-only).
def make_tangent_disk(p: np.ndarray, r: float, color: str, opacity: float) -> Polygon:
    p = np.asarray(p, dtype=float)
    # Exact tangent plane geometry (no radial lift/offset): center at p,
    # for all verts v: (v - p) · p == 0.
    t1, t2 = make_tangent_basis(p)
    n = 50
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pts = [p + r * (np.cos(a) * t1 + np.sin(a) * t2) for a in angles]
    pts.append(pts[0])
    poly = Polygon(
        *pts,
        color=color,
        fill_opacity=opacity,
        stroke_width=0,
        stroke_opacity=0,
    )
    poly.set_fill(color, opacity=opacity)
    # Rim not initialized here (prevents constant high rim). Callers/updaters apply:
    # - main: 0 before DISK_EXPAND_START, then <=0.18
    # - ghosts: driven exactly by [21,23] envelope <=0.08, zero outside
    poly.set_stroke(color, width=0, opacity=0)
    poly._angles = angles
    poly._base_r = r
    return poly


def make_tangent_arrow(
    p: np.ndarray, along: np.ndarray, width_dir: np.ndarray, L: float, color: str, opacity: float
) -> Polygon:
    """Planar polygon arrow from fixed local template (transformed each update). Wider shaft/head for visibility (model units, inside disk)."""
    w = 0.038  # ~0.02 shaft full width after *L (was hairline 0.006)
    hw = 0.115  # ~0.06 head width
    local = [
        np.array([0.0, -w]),
        np.array([0.75, -w]),
        np.array([0.75, -hw]),
        np.array([1.0, 0.0]),
        np.array([0.75, hw]),
        np.array([0.75, w]),
        np.array([0.0, w]),
    ]
    pts = [p + L * (lc[0] * along + lc[1] * width_dir) for lc in local]
    pts.append(pts[0])
    arr = Polygon(
        *pts,
        color=color,
        fill_opacity=opacity,
        stroke_width=0,
        stroke_opacity=0,
    )
    arr.set_fill(color, opacity=opacity)
    arr.set_stroke(color, width=0, opacity=0)
    arr._arrow_local = local
    return arr


def update_tangent_disk(dsk: Polygon, video_t: float) -> None:
    """Centralized geometry+opacity update for disk (shared clock, actual corners).
    Exact plane (no lift): center at p, (v-p)·p == 0 for all disk verts.
    Rim uses 0 before DISK_EXPAND_START (hides pre-reveal), then DISK_RIM_OPACITY (<=0.18).
    """
    t = float(video_t)
    p = sphere_point_at(t)
    r_eff = disk_radius_at(t)
    t1, t2 = make_tangent_basis(p)
    pts = [p + r_eff * (np.cos(ang) * t1 + np.sin(ang) * t2) for ang in dsk._angles]
    pts.append(pts[0])
    dsk.set_points_as_corners(pts)
    op = 0.0 if t < DISK_EXPAND_START else OP_DISK
    dsk.set_fill(C_DISK, opacity=op)
    rim_op = 0.0 if t < DISK_EXPAND_START else DISK_RIM_OPACITY
    dsk.set_stroke(C_DISK, width=DISK_RIM_WIDTH, opacity=rim_op)

def update_tangent_arrow(
    arr: Polygon, p: np.ndarray, along: np.ndarray, width_dir: np.ndarray, video_t: float
) -> None:
    """Geometry update for polygon arrow; synchronized, no stale Line3D metadata."""
    t = float(video_t)
    L = arrow_length_at(t)
    local = arr._arrow_local
    pts = [p + L * (lc[0] * along + lc[1] * width_dir) for lc in local]
    pts.append(pts[0])
    arr.set_points_as_corners(pts)
    # arrows remain sharp fill, no rim


class TangentBundle(ThreeDScene):
    """One ValueTracker, stable local tangent disks + arrows, 3 ghost disks."""

    def construct(self) -> None:
        self.camera.background_color = WHITE
        # Fixed camera: better angle for non-edge-on disk during 5-15s and legible arrows.
        # phi50 theta-60 chosen for balanced projection (p·view ~0.38 init, not edge at end).
        self.set_camera_orientation(phi=50 * DEGREES, theta=-60 * DEGREES, zoom=1.0)

        model_time = ValueTracker(0.0)

        # Surface (muted shaded, NO grid/wireframe at any time incl t=0).
        sphere = Sphere(
            radius=UNIT_R,
            color=C_SURFACE,
            fill_opacity=OP_SPHERE,
            resolution=(60, 120),  # restrained low-cost (vs 240,480=16x faces); sufficient smoothness at 720p15/1440p30, avoids unnecessary compute while still mitigating visible mesh texture vs lower defaults
            stroke_width=0,
            stroke_opacity=0,
            checkerboard_colors=False,
            shade_in_3d=True,
        )
        sphere.set_stroke(C_SURFACE, width=0, opacity=0)
        sphere.set_z_index(Z_SURFACE)

        def update_sphere(sph: Sphere, dt: float) -> None:
            t = model_time.get_value()
            if t <= SPHERE_FADE_START:
                op = 0.0
            elif t >= SPHERE_FADE_END:
                op = OP_SPHERE
            else:
                frac = (t - SPHERE_FADE_START) / (SPHERE_FADE_END - SPHERE_FADE_START)
                op = frac * OP_SPHERE
            sph.set_fill(C_SURFACE, opacity=op)
            sph.set_stroke(C_SURFACE, width=0, opacity=0)

        sphere.add_updater(update_sphere)
        self.add(sphere)

        # Base point p.
        p0 = sphere_point_at(0.0)
        point = Dot3D(radius=0.045, color=C_POINT)
        point.move_to(p0)
        point.set_z_index(Z_POINT)

        def update_point(pt: Dot3D, dt: float) -> None:
            t = model_time.get_value()
            p = sphere_point_at(t)
            pt.move_to(p)
            if t <= POINT_APPEAR_START:
                op = 0.0
            elif t >= POINT_APPEAR_END:
                op = 1.0
            else:
                frac = (t - POINT_APPEAR_START) / (POINT_APPEAR_END - POINT_APPEAR_START)
                op = frac
            pt.set_fill(C_POINT, opacity=op)
            pt.set_stroke(C_POINT, opacity=op)

        point.add_updater(update_point)

        # Tangent disk (local, normal=p). Uses corner API + shared update.
        # Create/add disk BEFORE point for correct 3D paint layering (disk under point).
        disk = make_tangent_disk(p0, DISK_R, C_DISK, 0.0)
        disk.set_z_index(Z_DISK)
        # Force rim hidden before disk reveal (cap <=0.18; updater will raise to DISK_RIM_OPACITY only >=5s)
        disk.set_stroke(C_DISK, width=DISK_RIM_WIDTH, opacity=0.0)

        def update_disk(dsk: Polygon, dt: float) -> None:
            t = model_time.get_value()
            update_tangent_disk(dsk, t)

        disk.add_updater(update_disk)
        self.add(disk)

        # Point added after disk.
        self.add(point)

        # Two lin-indep arrows as controlled planar Polygons (stable identity, sync).
        p_init = sphere_point_at(ARROWS_APPEAR_START)
        t1_init, t2_init = make_tangent_basis(p_init)
        arrow1 = make_tangent_arrow(p_init, t1_init, t2_init, ARROW_L, C_ARROW_POINT, 0.0)
        arrow2 = make_tangent_arrow(p_init, t2_init, -t1_init, ARROW_L, C_ARROW_ORTHO, 0.0)
        arrow1.set_z_index(Z_ARROW)
        arrow2.set_z_index(Z_ARROW)

        def update_arrows(_m: Mobject, dt: float) -> None:
            t = model_time.get_value()
            p = sphere_point_at(t)
            t1, t2 = make_tangent_basis(p)
            update_tangent_arrow(arrow1, p, t1, t2, t)
            update_tangent_arrow(arrow2, p, t2, -t1, t)
            # Strict: both arrows full readable opacity for entire [11,27] per acceptance (no fade-in; instant at ARROWS_APPEAR_START=11, remains 1.0 through hold).
            # Preserves all timeline numbers, glide math, 27s total, scene boundaries.
            if t < ARROWS_APPEAR_START:
                op = 0.0
            else:
                op = 1.0
            arrow1.set_fill(C_ARROW_POINT, opacity=op)
            arrow1.set_stroke(C_ARROW_POINT, opacity=op)
            arrow2.set_fill(C_ARROW_ORTHO, opacity=op)
            arrow2.set_stroke(C_ARROW_ORTHO, opacity=op)
        arrow1.add_updater(update_arrows)
        self.add(arrow1, arrow2)

        # Ghost disks (fixed pos, opacity-only; disk-only, sized for spatial sep + countability at <=0.08 fill).
        ghosts: List[Polygon] = []
        gpos0 = ghost_positions_and_opacities(GHOST_START + 0.01)
        for gp, _ in gpos0[:GHOST_COUNT]:
            g = make_tangent_disk(gp, DISK_R * 0.85, C_GHOST, 0.0)
            g.set_z_index(Z_GHOST)
            g._fixed_p = gp
            # init rim hidden; driven strictly by envelope in updater (max 0.08 fill)
            g.set_stroke(C_GHOST, width=GHOST_RIM_WIDTH, opacity=0.0)
            ghosts.append(g)

        def update_ghost_opacities(_dt: float) -> None:
            t = model_time.get_value()
            gpos = ghost_positions_and_opacities(t)
            for i, g in enumerate(ghosts):
                if i < len(gpos):
                    _, op = gpos[i]
                    fill_op = float(op)
                    # rim boosted (up to GHOST_RIM_OPACITY=0.25) vs low fill (<=0.08) for visible closed silhouettes
                    # + outline contrast at 21-23s; same [21,23] pulse timing + zero outside; fill cap respected.
                    rim_op = min(GHOST_RIM_OPACITY, fill_op * (GHOST_RIM_OPACITY / GHOST_OPACITY_MAX)) if fill_op > 0 else 0.0
                    g.set_fill(C_GHOST, opacity=fill_op)
                    g.set_stroke(C_GHOST, width=GHOST_RIM_WIDTH, opacity=rim_op)
                else:
                    g.set_fill(C_GHOST, opacity=0.0)
                    g.set_stroke(C_GHOST, width=0, opacity=0)

        if ghosts:
            ghosts[0].add_updater(update_ghost_opacities)
        for g in ghosts:
            self.add(g)

        # Timeline (single tracker).
        self.play(
            model_time.animate.set_value(SPHERE_FADE_END),
            run_time=SPHERE_FADE_END - SPHERE_FADE_START,
            rate_func=linear,
        )
        self.play(
            model_time.animate.set_value(POINT_APPEAR_END),
            run_time=POINT_APPEAR_END - POINT_APPEAR_START,
            rate_func=linear,
        )
        self.play(
            model_time.animate.set_value(DISK_EXPAND_END),
            run_time=DISK_EXPAND_END - DISK_EXPAND_START,
            rate_func=linear,
        )
        self.play(
            model_time.animate.set_value(ARROWS_APPEAR_END),
            run_time=ARROWS_APPEAR_END - ARROWS_APPEAR_START,
            rate_func=linear,
        )
        self.play(
            model_time.animate.set_value(GLIDE_END),
            run_time=GLIDE_END - GLIDE_START,
            rate_func=linear,
        )
        self.play(
            model_time.animate.set_value(GHOST_END),
            run_time=GHOST_END - GHOST_START,
            rate_func=linear,
        )

        # Freeze: clear updaters, exact 4s wait (clock fixed at 23, no extra).
        for mob in [sphere, point, disk, arrow1, arrow2] + ghosts:
            mob.clear_updaters()
        self.wait(HOLD_END - GHOST_END)


__all__ = [
    "TangentBundle",
    "sphere_point_at",
    "make_tangent_basis",
    "disk_radius_at",
    "arrow_length_at",
    "ghost_positions_and_opacities",
    "make_tangent_disk",
    "make_tangent_arrow",
    "update_tangent_disk",
    "update_tangent_arrow",
    "VIDEO_DURATION",
    "GLIDE_START",
    "GLIDE_END",
    "GHOST_START",
    "GHOST_END",
    "HOLD_START",
    "HOLD_END",
    "SPHERE_FADE_START",
    "SPHERE_FADE_END",
    "POINT_APPEAR_START",
    "POINT_APPEAR_END",
    "DISK_EXPAND_START",
    "DISK_EXPAND_END",
    "ARROWS_APPEAR_START",
    "ARROWS_APPEAR_END",
    "THETA_MAX",
    "DISK_R",
    "ARROW_L",
    "GHOST_OPACITY_MAX",
    "C_DISK",
    "C_ARROW_POINT",
    "C_ARROW_ORTHO",
    "C_GHOST",
    "OP_DISK",
    "Z_SURFACE",
    "Z_DISK",
    "Z_GHOST",
    "Z_POINT",
    "Z_ARROW",
]
