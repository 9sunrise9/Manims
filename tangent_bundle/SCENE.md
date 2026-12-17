# tangent_bundle — Tangent Bundle (T-127 / T-128 visual asset)

Single-knowledge-point Manim animation for the tangent bundle on S².

**Primary deliverable**
- `tangent_bundle.py` → class `TangentBundle`
- Final MP4: `tangent_bundle/tangent_bundle.mp4`
- Preview MP4: `tangent_bundle/tangent_bundle_preview.mp4`
- Tests: `test_tangent_bundle.py`
- This README + `implementation_report.md` + `correction_report_v2.md`

**Scope (exactly one idea)**
- T(M) = ⋃_p T_p(M)
- T_p is a 2-dimensional vector space at each p
- A vector field is a section: X_p ∈ T_p(M)
- Video contains zero text, zero formulas, zero subtitles.

## Why this design (rationale, TB6)

| Element        | Reason (from 最终设计.md + math contract 片1) |
|----------------|-----------------------------------------------|
| S² ⊂ R³ (unit) | Tangent condition v·p = 0 is visually obvious. |
| Local disk     | T_p attached at p. Global plane would falsify. |
| Two arrows     | dim T_p = 2. Constant display length shows plane. |
| Great-circle glide + attached fiber | Section X_p ∈ T_p travels with p. |
| Shot 5b (21–23 s, 2–3 faint ghosts) | TB1 union intuition; disk-only ghosts; return to single fiber. |
| No text / no formulas | Definitions in Slidev. |

**Red lines (never crossed)**
- No arrow leaves its tangent disk.
- No global plane covering the sphere.
- No single arrow pretending to be the whole T_p.
- No parallel transport, connection, Lie bracket, Frobenius, distribution, or R³ ambient decoration.
- No titles, labels, equations, or subtitles in the video.

## Timing (27 s total, 1440×1080@30 fps, 4:3, white)

0–2   sphere fades in  
2–5   point appears  
5–11  local disk expands at p  
11–15 two short lin-indep arrows appear inside disk  
15–21 p glides on great circle; disk + arrows follow  
21–23 (5b) 2–3 faint ghosts along traversed arc (≤2 s, opacity pulse to 0.15) then gone  
23–27 frozen clean single fiber (all updaters cleared before hold)

Colors (exact):
- Surface: #8C99A6
- Point: #C026A7
- Disk: #A29E96 @0.18 (subtle rim width=1 opacity<=0.18; fill cap respected)
- Ghosts: #A29E96 @<=0.15 (r=0.85* for visibility; rim w=1.5 driven by same [21,23] envelope max 0.15, zero outside)
- Arrows: point color + darker muted slate-grey (#4A5A6A)

Painting order: surface, (ghost)disks, point, arrows.

## Render commands (run from inside tangent_bundle/; use venv PATH, absolute -o, no copy)

```bash
# Preview (720×540 @15 fps, fast, headless)
PATH=/workspace/.venvs/manim/bin:$PATH \
TANGENT_BUNDLE_PREVIEW=1 \
manim --format mp4 --renderer cairo --media_dir topic/media \
  -o /workspace/Manims/tangent_bundle/tangent_bundle_preview.mp4 \
  tangent_bundle.py TangentBundle

# Delivery (1440×1080 @30 fps)
PATH=/workspace/.venvs/manim/bin:$PATH \
manim --format mp4 --renderer cairo --media_dir topic/media \
  -o /workspace/Manims/tangent_bundle/tangent_bundle.mp4 \
  tangent_bundle.py TangentBundle
```

## Tests (math + timeline + actual mobject geometry after updates, no render)

```bash
python -m unittest test_tangent_bundle.py
# or
python test_tangent_bundle.py
```

These tests import production geometry helpers and update boundaries directly. They create mobjects, apply updates, and assert on get_vertices(), endpoints, coplanarity, opacities, z, updaters, timeline using real ValueTracker. Written before full impl.

**Explicit statement:** No red/green execution, no manim render, no build occurred in the session that produced this code. Orchestrator performs verification.

## Implementation notes

- Exactly one ValueTracker (model_time).
- Analytic great-circle.
- Stable geometry via make_* + update_* boundaries using set_points_as_corners on Polygons (disks + arrows); ghosts fixed pos + opacity only, updater attached once.
- No Arrow3D (avoids stale start metadata); arrows are planar Polygons from fixed local template (wider shaft/head model units).
- Updaters cleared before final hold; clock frozen (wait, not animate on tracker).
- Sphere: explicit stroke_width=0, stroke_opacity=0, checkerboard_colors=False + updater enforcement (no wireframe).
- Camera fixed (phi=50° theta=-60° for balanced non-edge disk + arrow legibility).
- Disk/ghost: subtle rim (fill+rim alphas exactly capped at design 0.18/0.15; main rim hidden before reveal; ghost rim by identical 21-23 envelope).
- Ghosts: radius for spatial separation + count at opacity 0.15.
- Unit sphere model r=1; uniform display scaling.
- All numbers/colors/timings/z from signed final design.
- Add order adjusted for 3D paint (disk before point).

See `implementation_report.md` and `correction_report_v2.md`.

## Non-goals

- Any text or annotation
- Parallel transport
- Lie bracket / involutivity
- Global vector field
- Camera motion

## References (read-only)

- `/workspace/manims-brief/tangent_bundle/最终设计.md`
- `/workspace/manims-brief/math-contract-tangent-involutivity-20261017.md` (片1)
- `/workspace/manims-brief/SLIDEV-AUDIT-CHECKLIST-20261017.md` (TB1–TB6)
- `/workspace/Manims/ANIMATION_STYLE_GUIDE.md`

All work confined to `/workspace/Manims/tangent_bundle/`.
