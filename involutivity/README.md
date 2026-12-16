# Involutivity (R³ rank-2 distribution involutivity)

Standalone no-text Manim animation. 34 s. White background. Exactly one knowledge point: closedness of distribution under Lie bracket (`X,Y ∈ Δ ⇒ [X,Y] ∈ Δ`).

**Zero visible writing anywhere**: no `Text`, `MathTex`, `Tex`, labels, titles, formulas, subtitles, annotations, ticks, or numbers.

All assets, media, outputs, tests, docs stay inside this directory. No Slidev integration, no shared outputs, no changes outside `/workspace/Manims/involutivity/`.

## Binding / Frozen Design
- `ANIMATION_STYLE_GUIDE.md`
- `manims-brief/omp-prompts/02-involutivity.md`
- `manims-brief/involutivity/最终设计.md` (r_final)
- `manims-brief/math-contract-tangent-involutivity-20261017.md` (piece 2)
- `manims-brief/SLIDEV-AUDIT-CHECKLIST-20261017.md` (IV1–IV6)

Master signs "发现不了问题" after r3.

## Math Model (actual R³, rank 2 throughout)
**A (involutive / closed)**:
- `f₁ = (1,0,0)`, `f₂ = (0,1,0)`
- `[f₁,f₂] = 0`
- At any `p`: `Δ_p = span{e₁,e₂}` (xy-plane)
- Finite 4-step displacement closes (net ≈ 0)

**B (non-involutive)**:
- `f₁ = (1,0,0)`, `f₂ = (0,1,x)`
- `[f₁,f₂] = (0,0,1)`
- At `p=(1,0,0)`: `Δ_p = span{(1,0,0),(0,1,1)} = {(a,b,b)}`
- `+z` direction is **out of the plane** (visible lift)

**Why A/B contrast**:
- Closed (A) shows bracket stays in plane → expectation.
- Non-closed (B) shows bracket lifts out → geometric witness of failure of involutivity.
- Only B can visually "leave the sheet" because ambient dim > rank(Δ).

**Why +z is out of B plane**:
- At `p=(1,0,0)` any vector in Δ_p satisfies `z = 1·y`.
- `(0,0,1)` has y=0 but z=1 ≠ 0, hence not in span. The arrow visibly exits the tilted patch.

**Finite displacement = exact h² bracket (this model)**:
- The 4-step cue (small `h`) produces net displacement = exactly `h² [f₁,f₂]` for B (higher-order terms cancel in linear f2 case).
- Cue is **soft visual hint only** (≤3 s). It is **never morphed or scaled** into the analytic bracket.
- After cue vanishes, B grows the true independent analytic `+z` bracket (shared pivot with B geometry in final comparison).
- Documented in code/tests/README.

**Neighbor spans (sparse Δ_p field)**:
- Distribution = map `p ↦ Δ_p` (not "one arrow pair story").
- Exactly **3** spatially separated tiny patches per side (A and B).
- B patches use their local `x` for tilt (`v₂_z = x`); layout chosen for screen-projected separation in fixed view (distinct qx ~0.1/1.5/2.2).
- Opacity ≤0.12, materially smaller extent, **never dense enough to resemble leaves/integral surfaces**.
- No Frobenius / integrability / foliation claims (red line per design).
## 34 s Seven-Stage Structure (boundaries fixed)
| Stage | Video time | Content (no text) | Design mapping |
|-------|------------|-------------------|----------------|
| 1 | 0–2 s | White bg + restrained ambient R³ frame fade-in | Ambient R³ |
| 2 | 2–9 s | **A**: main span + f1/f2 fields + **exactly 3** tiny faint separated neighbor spans | IV2 (every point a subspace); main focus at p |
| 3 | 9–13 s | A brief soft 4-step cue (≤3 s) → closed/zero at p. **No nonzero bracket arrow** | IV5 (cue≠def); IV1 (closed) |
| 4 | 13–15 s | A fades to B | A/B对照 |
| 5 | 15–22 s | **B**: main tilted span + fields + **exactly 3** tiny neighbors (tilt = actual local x) | IV2 + IV4 (rank2); B geometry correct |
 | 6 | 22–30 s | B soft cue (≤3 s) disappears; independent analytic `+z` bracket grows from p; live B group transformed (no dup) to right panel of same-scale A/B comparison by 30 s | IV1 (lift); cue not bracket |
 | 7 | 30–34 s | Frozen clean same-scale A/B comparison (no motion/effects); camera-plane placement using builder (frame_center +/- sep/2 * rot.T) for matching depth/height/scale; axes faded | IV1 (A stays / B lifts); IV3 (no leaves) |

Finite patch normalization used for equal geometric extents (unit basis in patch ctor only). Vector arrows normalized dirs fixed visual length.

Corrections applied (actual-preview): live no-dup B trans via remove/VGroup/Transform, camera same-scale/depth placement via production builder (sep=6.0, frame_center), A offset adjust for sparse, patch norm, Arrow3D base_radius=0.06/height=0.18, 34s hold+source guard, polygon-sep tests, membership doc+test, non-taut proj test, docs.
IV6 covered in this README + `最终设计.md` + `PROGRESS.md`（§ involutivity/IMPLEMENTATION_PLAN.md）.

```bash
cd /workspace/Manims/involutivity
export PATH=/workspace/.venvs/manim/bin:$PATH

# 1. Unit tests (real geometry + timing consts + no-text)
PYTHONDONTWRITEBYTECODE=1 python -B -m unittest test_involutivity -v

# 2. Low-res preview (optional; no -p desktop playback)
INVOLUTIVITY_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 \
  /workspace/.venvs/manim/bin/manim --format mp4 --media_dir ./media \
  involutivity.py Involutivity

# 3. Final 1920×1080 30 fps (local media; cli --media_dir takes precedence over source)
PYTHONDONTWRITEBYTECODE=1 \
  /workspace/.venvs/manim/bin/manim --format mp4 --media_dir ./media \
  involutivity.py Involutivity

# 4. (optional) encode convenience copy of final local deliverable
ffmpeg -y -v error \
  -i ./media/videos/involutivity/1080p30/Involutivity.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an \
  involutivity.mp4

# 5. Optional frame grabs for evidence (master)
ffmpeg -y -v error -i involutivity.mp4 -vf 'select=eq(n\,60)' -fps_mode passthrough -frames:v 1 stage_02s.png
# ... repeat for boundaries 9s(270),13s(390),15s(450),22s(660),30s(900),34s(1020)
ffprobe -v quiet -print_format json -show_format -show_streams involutivity.mp4
```

Source / class:
- `involutivity.py:Involutivity`
- Expected final: `involutivity/involutivity.mp4` (1920×1080, 30 fps, 34 s, video-only)

- Cue line visibility vs main fields depends on exact z/layer + opacity; soft by design.
- Media dir: source + cli `--media_dir ./media` ; final uses local only.
- Tests cover math + schedule consts + built geometry; actual render timing/appearance is master responsibility.
- No subagent dispatch, no builds/tests/renders performed by implementer.
- Assigned route: xai-oauth/grok-build (explicit).

- CE0.22 fixes implemented (no behavior change): GrowArrow -> GrowFromPoint(bracket, exact c2p(*P_B) base) via shared production builder (for render + test); anchor test now uses live .base_top.get_center() (with baseline+post-shift checks) due to cached get_start staleness on Arrow3D after VGroup transforms. Regression test for builder type+basepoint added (render-free). 34 s schedule, neighbor layout, math model, frame counts all frozen.
- Actual-preview NEEDS_FIX corrections: final 34s hold+source guard; live B no-dup direct transform (remove+ VGroup + Transform to target, no second B); cam-plane placement via production builder(camera, frame_center targets, sep=6.0, uniform .78 about actual pmarker); A offsets for clear sparse; Arrow3D base_radius=0.06 height=0.18 (stroke=0 thickness=0.03); polygon separating tests + mean/normal; membership doc+px!=1 test; non-tautological proj affine test; axes fade at trans; docs updated with actual params/placement. All other preserved.

## Evidence (post-master; closing test/doc review gaps; source only)
- 17 unittests OK exit0: evidence/final_unittest.json
- master preview cmd exit0: evidence/preview_render_final_layout.json + evidence/preview_render_final_layout.log
- preview 960x540 H264@15fps 510fr 34s 209544B: media/videos/involutivity/540p15/Involutivity.mp4 ; evidence/preview_final_ffprobe.json
- visual preview PASS (IV1-IV6/sparse/no-dup/scale/depth): evidence/preview_visual_review.md
- source SHA256: 65ca9fbad3a71ebdc4ed6eb06556f3612c96a299596e9d6a191988f0d26c99a6
- full 1920x1080 render: NOT YET EXECUTED (do not claim passed; main to run after review close)
- stage: source+test+doc only, review coverage gaps addressed (no unrun PASS claims)
All per contract. Frozen design, no scope creep.
