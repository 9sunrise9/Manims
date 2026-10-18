# Involutivity Animation - Implementation Plan

## Goal
Deliver standalone render-ready no-text involutivity animation (Involutivity scene) exclusively in /workspace/Manims/involutivity/. 34s seven-stage R3 visualization contrasting involutive (A, closed) vs non-involutive (B, bracket lifts) rank-2 distributions. Follow frozen design exactly. No changes outside target. No text anywhere. Assets and outputs local to target.

## Binding Sources (read first, authoritative)
- /workspace/Manims/ANIMATION_STYLE_GUIDE.md (white bg, restrained frame, colors/layering, no-text, copy recipes adapted)
- /workspace/manims-brief/omp-prompts/02-involutivity.md
- /workspace/manims-brief/involutivity/最终设计.md (r_final, IV1-IV6)
- /workspace/manims-brief/math-contract-tangent-involutivity-20261017.md §片2 (R3 model, A/B fields/bracket/p, spans)
- /workspace/manims-brief/SLIDEV-AUDIT-CHECKLIST-20261017.md IV1–IV6
- Example patterns: Lie_bracket_four_step_motion/lie_bracket_four_step_motion.py (self-contained config, exact flow helpers, A/B, comparison; NOT reuse R2/particles/text/paths)
- chaos_lorenz/lorenz_chaos.py (ThreeDScene/ThreeDAxes/camera patterns; strip text)

## Architecture
- Self-contained single-file involutivity.py (no imports from other scenes/shared).
- Pure math helpers (f1, f2, lie_bracket, get_bases, point_in_span, flow_segment, four_step_endpoints, h2_displacement_approx, build_final_comparison_transforms) using numpy, closed form where possible.
- Scene: class Involutivity(ThreeDScene) with 7-stage timing (boundaries preserved).
- Fixed geometry prebuild (arrows, planes as VMobject/ Polygon or Surface, dots) + minimal updaters for cues.
- Consistent R3 model coords -> screen via fixed ThreeDAxes + camera orientation (documented orthographic-like view for legibility of B tilt +z).
- Colors: f1 green-gray, f2 blue-gray, bracket purple-magenta, main plane #A29E96@0.22, neighbors<=0.12. Layering: frame < neighbors < main_span < fields < soft_cue < bracket.
- Soft 4-step cue (<=3s): exact segment flows for small h, show finite net (not scaled/morphed to bracket). For A: closed/zero. For B: lift visible but cue vanishes before independent analytic bracket grows.
- Exactly 3 sparse separated tiny neighbor spans per A/B (B x-derived tilt). Not leaves.
- p basepoint marker (main), no decoration.
- Final 30-34s: same-scale frozen A/B comparison side-by-side, no motion.
- Preview: INVOLUTIVITY_PREVIEW=1 for low res (no override final).
- Output: media inside target dir via cli; final mp4 local.
- Tests: unittest (not pytest), pure geometry + timing + no-text checks.
- No particles, no foliations, no Frobenius/integrability claims, rank2 always, actual +z bracket only in B.

## File Responsibilities
- involutivity.py: config, pure helpers (f1/f2/bracket/get_bases/point_in_span/flow_segment/four_step_endpoints/h2_approx/build_final_comparison_transforms), Involutivity scene (construct + _build_restrained_frame/_configure_fixed_camera/_build_* helpers), no side effects.
- test_involutivity.py: unittest.TestCase covering frozen values, rank2, plane in/out, cue endpoints (h^2), projection, neighbors (count/opacity/orient/extent), 7-stage timing+cue<=3s, zero Text/Mtex ctors in scene.
- IMPLEMENTATION_PLAN.md: this file (concise, no tracking).
- README.md: render cmds (PATH + venv manim), class, output path, storyboard (7 mirrors + IV1-6 + sparse Delta), params, math docs (A/B/+z/neighbor/exact h2), risks, no Slidev.

## Schedule (34.0s exact, 7 boundaries preserved)
- mirror1 0–2s: ambient R3 frame fade-in (restrained, no ticks/numbers)
- mirror2 2–9s: A main span + f1/f2 fields + exactly 3 tiny faint sep. neighbors
- mirror3 9–13s: A soft 4-step cue (<=3s) then closed/zero at p (no bracket arrow)
- mirror4 13–15s: A fade to B
- mirror5 15–22s: B main tilted span + fields + exactly 3 tiny neighbors (x-derived)
- mirror6 22–30s: B soft cue (<=3s) vanish, analytic +z bracket grow from p, to same-scale A/B comp by 30s
- mirror7 30–34s: frozen clean same-scale A/B comparison (no effects)
Exact sub-durations (module consts; frame-int at 15/30 fps):
0-2: 1.8+0.2; 2-9:2.2+4.8; 9-13:4*(0.6+1/15)+1/3+1.0; 13-15:1.2+0.8; 15-22:7.0;
22-30:4*(0.6+1/15)+1/3+1.4+2.0+1.6; 30-34:4.0 .
Substep times may adjust within bounds; 7 boundaries fixed.
## Master Verification Commands (run after settle, no coder exec)
```bash
cd /workspace/Manims/involutivity
export PATH=/workspace/.venvs/manim/bin:$PATH

# unit tests (real geometry + schedule consts + no-text)
PYTHONDONTWRITEBYTECODE=1 python -B -m unittest test_involutivity -v

# low-res preview (optional, 960x540 15fps; no -p)
INVOLUTIVITY_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 \
  /workspace/.venvs/manim/bin/manim -ql --format mp4 --media_dir ./media \
  involutivity.py Involutivity

# final render (1920x1080 30fps, local media tree)
PYTHONDONTWRITEBYTECODE=1 \
  /workspace/.venvs/manim/bin/manim --format mp4 --media_dir ./media \
  involutivity.py Involutivity

# (optional) local encode for convenience deliverable
ffmpeg -y -v error -i ./media/videos/involutivity/1080p30/Involutivity.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an \
  involutivity.mp4

# suggested frame checks (master)
ffmpeg -y -v error -i involutivity.mp4 -vf 'select=eq(n\,60)' -frames:v 1 stage_02s.png
# ... analogous for 7 boundaries, cue ends, final
ffprobe -v quiet -print_format json -show_format -show_streams involutivity.mp4
```
Evidence links (prior independent): 17 tests OK evidence/final_unittest.json; preview exit0 evidence/preview_render_final_layout.{json,log}; 960x540 34s 510fr 209544B evidence/preview_final_ffprobe.json + media/.../540p15/Involutivity.mp4; vision PASS evidence/preview_visual_review.md; SHA a8d8907fd9db924b6efb3dcfdba44847d70477d55e77b9c84e13a13c2aae2d66. Full1920 not run. Current: closing 3 test/doc gaps (source only). Concerns in README.

## Risks / Open (for master)
- View angle choice for B legibility (fixed in code, master visual review).
- Exact plane patch rendering (Polygon vs thin surface) for visibility without text.
- Cue path visibility vs main fields (z/layer).
- Media dir always local ./media via cli; source config respected when no cli override.
- Unittest (real geometry/schedule) must pass before any render.
- Assigned model: xai-oauth/grok-build (as specified).

All per contract: correctness then maintainability; no avoidable alloc in hot; ground in bindings.

## Corrections Implemented (actual preview NEEDS_FIX; per context)
- 34s final hold + source structure test restored.
- Live B direct transform (VGroup scale+shift) eliminates duplicate B in trans.
- Camera plane placement with rot.T for same uniform scale / depth / height side-by-side (A/B base aligned in cam, no pixel anisotropic).
- Patch normalization (unit v only in ctor) for equal extents.
- B offsets updated for projected sep + distinct x.
- Arrow3D stroke=0 + thickness/tips; axes fade at comp; projected tests added.
- Docs (README/REPORT/PLAN) updated with finite patch norm / view / projection / local cmds.
Preserved: exact timings, 3 sparse, GrowFromPoint, live base_top anchor, no text, no exec by this.

## Revised-review fixes (applied; actual implemented)
- Arrow3D: base_radius=0.06, height=0.18 (not tip_*); fields+bracket construct.
- build_final_comparison_transforms now (a_group, b_group, bracket_b, camera, scale=0.78, sep=6.0); returns A_final placed + B_finaltarget placed copies using camera.frame_center +/- ... ; construct uses remove+live_Bgroup VGroup + Transform(live, target) + FadeIn(A_final) no pre scale/delta missing.
- Membership docstring + p_x!=1 test added.
- Non-tautological projection test at nonbasis pt using _to_screen + affine.
- Neighbor test: no try/except, polygon SAT sep on proj polys (pairwise + outside), A offsets adjusted for sparse.
- Docs updated truthfully with fixed params + camera-plane placement. No verification executed.
Preserved frozen 34s, 3 tiny faint sparse, no text, timings, GrowFromPoint, base_top.
