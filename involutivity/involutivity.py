"""Involutivity animation: R3 rank-2 distribution closed vs non-closed under Lie bracket.

No visible text, labels, formulas, or annotations anywhere.
All geometry in actual R3 model coordinates. Fixed camera, consistent affine-ish projection via axes.c2p.
Follows frozen design: 34s, exactly 3 sparse neighbors each, soft cue <=3s,
A closed, B +z bracket independent, final same-scale A/B freeze.
All intervals yield integer frames at both 15fps and 30fps.

Binding sources:
- ANIMATION_STYLE_GUIDE.md (white bg, restrained frame, layering)
- manims-brief/involutivity/最终设计.md + math-contract §2 + SLIDEV-AUDIT IV1-IV6
- Lie example for self-contained + exact flow pattern (no R2/particles reused)

Exact local render commands (with PATH; all output/media under target ./media ; no /tmp, no -p, no truncated):
cd /workspace/Manims/involutivity
export PATH=/workspace/.venvs/manim/bin:$PATH
PYTHONDONTWRITEBYTECODE=1 python -B -m unittest test_involutivity -v
INVOLUTIVITY_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 \
  /workspace/.venvs/manim/bin/manim --format mp4 --media_dir ./media \
  involutivity.py Involutivity
PYTHONDONTWRITEBYTECODE=1 \
  /workspace/.venvs/manim/bin/manim --format mp4 --media_dir ./media \
  involutivity.py Involutivity
# (optional) local encode
ffmpeg -y -v error -i ./media/videos/involutivity/1080p30/Involutivity.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an \
  involutivity.mp4

Vector field arrows (_make_arrow3d) are always normalized directions scaled to fixed visual length (not magnitude readouts).
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from manim import *  # noqa: F403  (ThreeDScene, ThreeDAxes, Arrow3D, Dot3D, Polygon, VGroup, FadeIn, FadeOut, GrowFromPoint, Line, Transform, Wait, etc. Text* deliberately never instantiated)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# --- Config: self-contained, local media, preview support (final never overridden) ---
PREVIEW = film_utils.preview_enabled("INVOLUTIVITY_PREVIEW")
config.pixel_width, config.pixel_height, config.frame_rate = (
    film_utils.P960_540_15 if PREVIEW else film_utils.P1920_1080_30
)
config.background_color = film_utils.PAPER
# Keep generated assets inside target dir when cli allows; --media_dir takes precedence for master
config.media_dir = str(Path(__file__).parent / "media")
config.flush_cache = False  # preserve caches across runs if any

# --- Colors per frozen design + style (restrained, low sat) ---
F1_COLOR = "#4A7C59"      # green-gray for f1
F2_COLOR = "#3A5F7A"      # blue-gray for f2
BRACKET_COLOR = film_utils.MAGENTA  # purple-magenta for bracket (B only)
MAIN_PLANE_COLOR = "#A29E96"
FRAME_COLOR = "#66788D"
NEIGHBOR_PLANE_COLOR = "#A29E96"

MAIN_PLANE_OP = 0.22
NEIGHBOR_OP = 0.10  # <=0.12
FIELD_OP = 0.85
CUE_OP = 0.65
BRACKET_OP = 0.92


# --- Exact timing constants (frame-rate friendly; ALL durs*15/*30 int frames eps; sums hit 2/9/13/15/22/30/34; exposed) ---
FRAME_FADE_DUR = 1.8
FRAME_WAIT_DUR = 0.2
A_IN_DUR = 2.2
A_HOLD_DUR = 4.8
CUE_STEP_DUR = 0.6
CUE_GAP_DUR = 1 / 15
CUE_FADE_DUR = 1 / 3
CUE_HOLD_DUR_A = 1.0
A2B_TRANS_DUR = 1.2
A2B_HOLD_DUR = 0.8
B_HOLD_DUR = 7.0
CUE_FADE_DUR_B = 1 / 3
BRACKET_GROW_DUR = 1.4
BRACKET_HOLD_DUR = 2.0
COMP_TRANS_DUR = 1.6
FROZEN_HOLD_DUR = 4.0
# --- Model (per math-contract §2) ---
P_A = np.array([0.0, 0.0, 0.0])
P_B = np.array([1.0, 0.0, 0.0])

# --- Pure helpers (no side effects, testable, exact where possible) ---

def f1(_: Sequence[float]) -> np.ndarray:
    """Constant f1 = (1,0,0) for both A and B."""
    return np.array([1.0, 0.0, 0.0], dtype=float)


def f2(point: Sequence[float]) -> np.ndarray:
    """f2 = (0,1,x) ; for A x term ignored (const case uses separate)."""
    x = float(point[0])
    return np.array([0.0, 1.0, x], dtype=float)


def lie_bracket(_: Sequence[float]) -> np.ndarray:
    """Analytic [f1,f2] = (0,0,1) at any point for the B case (A is 0)."""
    return np.array([0.0, 0.0, 1.0], dtype=float)


def get_bases(case: str, point: Sequence[float]) -> tuple[np.ndarray, np.ndarray]:
    """Return (v1, v2) spanning Delta at point. Rank 2 always."""
    v1 = f1(point)
    if case.upper() == "A":
        v2 = np.array([0.0, 1.0, 0.0], dtype=float)
    else:
        v2 = f2(point)
    return v1, v2


def point_in_span(point: Sequence[float], case: str, p: Sequence[float], tol: float = 1e-9) -> bool:
    """True iff point - p lies in Delta_p span (A: dz==0 xy-plane at p; B at p: dz = p_x * dy where p_x = v2_z)."""
    dp = np.asarray(point, float) - np.asarray(p, float)
    v1, v2 = get_bases(case, p)
    # solve dp = a v1 + b v2 , check residual
    mat = np.stack([v1, v2], axis=1)
    try:
        coef, *_ = np.linalg.lstsq(mat, dp, rcond=None)
        recon = mat @ coef
        return bool(np.linalg.norm(dp - recon) < tol)
    except np.linalg.LinAlgError:
        return False


def flow_segment(case: str, step: int, start: Sequence[float], tau: float) -> np.ndarray:
    """Exact flow segment (constant vel per leg). For B this yields net displacement exactly h**2 * bracket."""
    x, y, z = map(float, start)
    tau = float(tau)
    if case.upper() == "A":
        if step == 0:  # +f1
            return np.array([x + tau, y, z])
        if step == 1:  # +f2
            return np.array([x, y + tau, z])
        if step == 2:  # -f1
            return np.array([x - tau, y, z])
        if step == 3:  # -f2
            return np.array([x, y - tau, z])
    else:  # B: f2_z depends on current x (x fixed during f2 legs)
        if step == 0:  # +f1 , x changes
            return np.array([x + tau, y, z])
        if step == 1:  # +f2 , x fixed -> z += x*tau
            return np.array([x, y + tau, z + x * tau])
        if step == 2:  # -f1
            return np.array([x - tau, y, z])
        if step == 3:  # -f2 , x fixed
            return np.array([x, y - tau, z - x * tau])
    raise ValueError(f"bad step {step} for case {case}")


def four_step_endpoints(case: str, h: float, start: Sequence[float]) -> list[np.ndarray]:
    """Exact 5 positions (start + 4 ends) for soft cue. In B model the net displacement is exactly h**2 bracket."""
    p = np.asarray(start, dtype=float).copy()
    pts: list[np.ndarray] = [p.copy()]
    for s in range(4):
        p = flow_segment(case, s, p, h)
        pts.append(p.copy())
    return pts


def h2_displacement_approx(case: str, h: float, start: Sequence[float]) -> np.ndarray:
    """h**2 [f1,f2] leading term. Exact for finite disp in this B model (linear dependence cancels higher terms)."""
    if case.upper() == "A":
        return np.zeros(3)
    # For B: 4-step net == exactly this (see math-contract); cue visual hint, bracket grown independently after fade
    return (h ** 2) * lie_bracket(start)


def build_final_comparison_transforms(a_group=None, b_group=None, bracket_b=None, camera=None, scale=0.78, sep=6.0):
    """Production builder: uniform scale .78 about each actual pmarker (submobject[3]); translate base to camera-plane target camera.frame_center +/- (sep/2)*camera.get_rotation_matrix().T@[1,0,0].
    Returns (A_final placed copy, B_finaltarget=VGroup(Bcopy,brcopy) placed -- target only never added to canvas).
    Both share camera depth + projected y; common model scale. Used by construct (Transform live B) and tests (no duplicated transform).
    """
    if camera is None:
        raise ValueError("camera required")
    rot_T = camera.get_rotation_matrix().T
    cam_right = rot_T @ np.array([1.0, 0.0, 0.0])
    cam_right /= (np.linalg.norm(cam_right) + 1e-12)
    ctr = np.asarray(getattr(camera, "frame_center", [0.0, 0.0, 0.0]), dtype=float)
    a_target = ctr - (sep / 2) * cam_right
    b_target = ctr + (sep / 2) * cam_right
    a_final = None
    if a_group is not None:
        a_base = np.asarray(a_group.submobjects[3].get_center())
        a_final = a_group.copy()
        a_final.scale(scale, about_point=a_base)
        a_final.shift(a_target - a_base)
    b_final = None
    if b_group is not None and bracket_b is not None:
        b_base = np.asarray(b_group.submobjects[3].get_center())
        bc = b_group.copy()
        brc = bracket_b.copy()
        bb = VGroup(bc, brc)
        bb.scale(scale, about_point=b_base)
        bb.shift(b_target - b_base)
        b_final = bb
    return a_final, b_final

# --- Scene ---

class Involutivity(ThreeDScene):
    """34s standalone involutivity demo. Seven boundaries fixed. No text ever."""

    def construct(self) -> None:
        self.camera.background_color = film_utils.PAPER
        self._configure_fixed_camera()
        # no ambient rotation ever at final

        # mirror1: 0-2 ambient frame (restrained)
        axes = self._build_restrained_frame()
        self.add(axes)
        self.play(FadeIn(axes, run_time=FRAME_FADE_DUR, rate_func=linear))
        self.wait(FRAME_WAIT_DUR)
        assert_scene_time(self, 2.0)

        # prebuild A and B full geometry (projected via axes)
        a_elems = self._build_distribution_group(axes, "A", P_A, main_extent=1.05, neigh_extent=0.32)
        b_elems = self._build_distribution_group(axes, "B", P_B, main_extent=1.05, neigh_extent=0.32)

        # mirror2: 2-9 A main+fields+exactly 3 neigh
        self.play(FadeIn(a_elems, run_time=A_IN_DUR, rate_func=linear))
        self.wait(A_HOLD_DUR)  # reach 9s
        assert_scene_time(self, 9.0)

        # mirror3: 9-13 A soft cue <=3s then closed (no bracket)
        cue_a = self._run_soft_cue(axes, "A", P_A)
        self.play(FadeOut(cue_a, run_time=CUE_FADE_DUR))
        self.wait(CUE_HOLD_DUR_A)  # closed at p, zero
        assert_scene_time(self, 13.0)

        # mirror4: 13-15 fade A->B
        self.play(
            FadeOut(a_elems, run_time=A2B_TRANS_DUR),
            FadeIn(b_elems, run_time=A2B_TRANS_DUR),
            rate_func=smooth,
        )
        self.wait(A2B_HOLD_DUR)
        assert_scene_time(self, 15.0)

        # mirror5: 15-22 B main tilted +fields +3 neigh (x-derived)
        self.wait(B_HOLD_DUR)  # hold the B view
        assert_scene_time(self, 22.0)

        # mirror6: 22-30 B cue<=3s, cue gone, analytic +z bracket grows, trans to comp by 30
        cue_b = self._run_soft_cue(axes, "B", P_B)
        self.play(FadeOut(cue_b, run_time=CUE_FADE_DUR_B))

        bracket_b = self._build_independent_bracket(axes, "B", P_B, length=1.35)
        self.play(self._make_bracket_growth_animation(bracket_b, axes.c2p(*P_B)))
        self.wait(BRACKET_HOLD_DUR)

        # mirror7 prep: live B+bracket under VGroup (remove/re-add same objs, no vis change); use production builder for BOTH panels camera-plane placed (frame_center targets, sep=6)
        self.remove(b_elems, bracket_b)
        live_Bgroup = VGroup(b_elems, bracket_b)
        self.add(live_Bgroup)
        a_final, b_final_target = build_final_comparison_transforms(
            a_group=a_elems, b_group=b_elems, bracket_b=bracket_b, camera=self.camera, scale=0.78, sep=6.0
        )
        self.play(
            FadeOut(axes, run_time=COMP_TRANS_DUR),
            FadeIn(a_final, run_time=COMP_TRANS_DUR),
            Transform(live_Bgroup, b_final_target, run_time=COMP_TRANS_DUR),
            run_time=COMP_TRANS_DUR,
            rate_func=smooth,
        )
        assert_scene_time(self, 30.0)

        # mirror7: 30-34 frozen hold (restored; 4s exactly)
        self.wait(FROZEN_HOLD_DUR)
        assert_scene_time(self, 34.0)
    # --- helpers ---

    def _build_restrained_frame(self) -> ThreeDAxes:
        """Ambient R3 frame: restrained, no ticks/numbers/labels per contract."""
        axes = ThreeDAxes(
            x_range=[-2.1, 2.9, 0.5],
            y_range=[-2.0, 2.0, 0.5],
            z_range=[-1.0, 2.0, 0.5],
            x_length=6.0,
            y_length=4.8,
            z_length=3.9,
            axis_config={
                "color": FRAME_COLOR,
                "stroke_width": 1.1,
                "include_numbers": False,
                "include_ticks": False,
                "tip_width": 0.08,
                "tip_height": 0.08,
            },
        )
        axes.set_opacity(0.28)
        axes.set_z_index(0)
        return axes
    def _configure_fixed_camera(self) -> None:
        """Frozen camera + high focal_distance for near-orthographic projection (used by construct and projection-sep tests)."""
        self.set_camera_orientation(phi=66 * DEGREES, theta=-54 * DEGREES, zoom=0.82)
        if hasattr(self.camera, "focal_distance"):
            self.camera.focal_distance = 10000.0


    def _to_screen(self, axes: ThreeDAxes, pt: Sequence[float]) -> np.ndarray:
        """Consistent projection (for tests linearity + visual)."""
        return axes.c2p(float(pt[0]), float(pt[1]), float(pt[2]))

    def _build_distribution_group(self, axes: ThreeDAxes, case: str, p: np.ndarray, main_extent: float = 1.0, neigh_extent: float = 0.3) -> VGroup:
        """Main span + exactly 2 basis fields + basepoint + exactly 3 sparse neighbors (projected)."""
        v1, v2 = get_bases(case, p)
        main_patch = self._make_span_patch(axes, p, v1, v2, extent=main_extent, opacity=MAIN_PLANE_OP)
        main_patch.set_z_index(2)

        f1a = self._make_arrow3d(axes, p, v1, length=0.82, color=F1_COLOR)
        f2a = self._make_arrow3d(axes, p, v2, length=0.82, color=F2_COLOR)
        f1a.set_z_index(4)
        f2a.set_z_index(4)

        pdot = self._make_basepoint_dot(axes, p)

        # exactly 3 spatially separated, visibly outside main patch silhouette (sparse per IV2/IV3)
        neigh_patches = []
        if case.upper() == "A":
            offsets = [np.array([1.8, 1.1, .06]), np.array([-1.8, -1.1, .06]), np.array([0.72, -1.42, -.364])]
        else:
            # updated for screen-projected separation (from phi66/theta-54 + normalized patch basis); 3 distinct qx tilts ~.1/1.5/2.2, outside main silhouette
            offsets = [np.array([-0.9, -2.02, 1.128]), np.array([0.5, -1.397, -1.266]), np.array([1.2, 1.326, 0.269])]
        for off in offsets:
            q = p + off
            qv1, qv2 = get_bases(case, q)
            npat = self._make_span_patch(axes, q, qv1, qv2, extent=neigh_extent, opacity=NEIGHBOR_OP)
            npat.set_color(NEIGHBOR_PLANE_COLOR)
            npat.set_z_index(1)
            neigh_patches.append(npat)

        g = VGroup(main_patch, f1a, f2a, pdot, *neigh_patches)
        # intentionally no g.set_z_index(family=True) to preserve per-child layers (neigh=1 < main=2 < fields=4 < cue=5 < bracket=8 < dots top)
        return g

    def _make_span_patch(self, axes: ThreeDAxes, center: Sequence[float], v1: np.ndarray, v2: np.ndarray, extent: float = 0.9, opacity: float = MAIN_PLANE_OP) -> Polygon:
        c = np.asarray(center, dtype=float)
        # Normalize ONLY for patch to equal geometric half-extents (A/B same visual size); raw get_bases/model/flow/arrows untouched
        u1 = v1 / (np.linalg.norm(v1) + 1e-12)
        u2 = v2 / (np.linalg.norm(v2) + 1e-12)
        corners = [
            c + extent * (u1 + u2),
            c + extent * (u1 - u2),
            c - extent * (u1 + u2),
            c + extent * (-u1 + u2),
        ]
        pts = [[float(v) for v in self._to_screen(axes, ck)] for ck in corners]
        stroke_w = 0.9 if opacity <= 0.12 else 1.4
        stroke_op = opacity if opacity <= 0.12 else 0.55
        poly = Polygon(
            *pts,
            color=MAIN_PLANE_COLOR,
            fill_opacity=opacity,
            stroke_color=MAIN_PLANE_COLOR,
            stroke_width=stroke_w,
            stroke_opacity=stroke_op,
        )
        return poly

    def _make_arrow3d(self, axes: ThreeDAxes, start: Sequence[float], direction: Sequence[float], length: float = 0.75, color: str = F1_COLOR, opacity: float = FIELD_OP) -> Arrow3D:
        s = np.asarray(start, float)
        d = np.asarray(direction, float)
        d = d / (np.linalg.norm(d) + 1e-12)
        e = s + length * d
        arr = Arrow3D(
            start=[float(x) for x in self._to_screen(axes, s)],
            end=[float(x) for x in self._to_screen(axes, e)],
            color=color,
            stroke_width=0.0,
            thickness=0.03,
            base_radius=0.06,
            height=0.18,
        )
        arr.set_opacity(opacity)
        return arr

    def _make_basepoint_dot(self, axes: ThreeDAxes, p: Sequence[float], color: str = "#333333", radius: float = 0.045) -> Dot3D:
        d = Dot3D(point=[float(x) for x in self._to_screen(axes, p)], radius=radius, color=color, fill_opacity=1.0)
        d.set_z_index(9)
        return d


    def _build_cue_geometry(self, axes: ThreeDAxes, case: str, p: np.ndarray) -> VGroup:
        """Pure (no play/add/wait) geometric builder for soft cue (dot + 4 lines).
        Used by _run_soft_cue for the anim and by geometry unit tests (e.g. family layers) to avoid any render/partial mp4 side effects.
        """
        h = 0.32
        pts = four_step_endpoints(case, h, p)
        dot = self._make_basepoint_dot(axes, pts[0], color="#222222", radius=0.038)
        dot.set_z_index(10)
        cue_lines: list[Line] = []
        for i in range(4):
            start_m = pts[i]
            end_m = pts[i + 1]
            line = Line(
                start=[float(x) for x in self._to_screen(axes, start_m)],
                end=[float(x) for x in self._to_screen(axes, end_m)],
                color=BRACKET_COLOR if case.upper() == "B" else F2_COLOR,
                stroke_width=2.8,
            )
            line.set_opacity(CUE_OP)
            line.set_z_index(5)
            cue_lines.append(line)
        g = VGroup(dot, *cue_lines)
        return g

    def _run_soft_cue(self, axes: ThreeDAxes, case: str, p: np.ndarray) -> VGroup:
        """Short soft 4-step cue using exact flows + Create (full geom init).
        Returns group for later fade (no morph/scale to bracket).
        max_time removed (ignored before); cue timing from module consts only.
        """
        g = self._build_cue_geometry(axes, case, p)
        dot = g.submobjects[0]
        cue_lines = g.submobjects[1:]
        self.add(dot)
        h = 0.32
        pts = four_step_endpoints(case, h, p)
        for i in range(4):
            end_m = pts[i + 1]
            line = cue_lines[i]
            self.play(
                Create(line, run_time=CUE_STEP_DUR, rate_func=linear),
                dot.animate.move_to([float(x) for x in self._to_screen(axes, end_m)]),
                run_time=CUE_STEP_DUR,
                rate_func=linear,
            )
            self.wait(CUE_GAP_DUR)
        # caller fades; cue visual only, independent bracket grown after for B
        return g

    def _build_independent_bracket(self, axes: ThreeDAxes, case: str, p: np.ndarray, length: float = 1.3) -> Arrow3D:
        """True analytic bracket (B only); grown independently after cue vanishes. A has no nonzero."""
        if case.upper() != "B":
            br = Arrow3D(
                start=[float(x) for x in self._to_screen(axes, p)],
                end=[float(x) for x in self._to_screen(axes, p + np.array([0.0, 0.0, 0.01]))],
                color=BRACKET_COLOR,
            )
            br.set_opacity(0.0)
            return br
        br = self._make_arrow3d(axes, p, lie_bracket(p), length=length, color=BRACKET_COLOR, opacity=BRACKET_OP)
        br.set_z_index(8)
        return br

    def _make_bracket_growth_animation(self, bracket_b: Arrow3D, base_point: np.ndarray):
        """Production builder returning the bracket growth animation (GrowFromPoint from exact selected p).

        Called by construct (for the 22-30s B bracket growth).
        Also called by unit tests for regression verifying animation type + basepoint (no render side effects).

        Replaces GrowArrow to fix CE0.22: Arrow3D does not accept scale_tips= passed by GrowArrow.
        GrowFromPoint is generic, grows from caller-specified point (p_B not arrow center).
        """
        return GrowFromPoint(bracket_b, base_point, run_time=BRACKET_GROW_DUR, rate_func=linear)




def assert_scene_time(scene: Scene, expected: float) -> None:
    """Master verification aid. Exact boundary check (7 mirrors). Raises on drift for test enforcement.
    Tolerance <= one rendered frame at lowest fps (1/15) + eps; no drift suppression.
    """
    t = getattr(scene, "time", 0.0)
    tol = 1.0 / 15 + 1e-9
    if abs(t - expected) > tol:
        raise AssertionError(f"scene time drift: got {t:.3f} expected {expected}")
