# Tangent Bundle Correction Report v2 (TangentVisibleFiberFix)

Date: 2026-10-17
Agent: TangentBundleOrchestrator.TangentVisibleFiberFix (fresh correction run; no prior agent reuse)
Scope: ONLY /workspace/Manims/tangent_bundle/ (no other dirs, no guides, no commits, no runs)

## Bounded corrections implemented (addressed ALL visual + false test assumptions)

- Sphere: resolution (60,120) restrained low-cost (avoids 240x480 oversample cost ~115k faces) + shade_in_3d + stroke=0/checker=False + updater. Reduces distracting mesh texture safely.
- Camera: fixed phi=50*DEGREES, theta=-60*DEGREES (from prior 58/-32). Better projection: avoids early edge-on disk (p·view balanced), keeps arrows distinct across glide/hold. No camera motion.
- Arrows: local template w=0.038, hw=0.115 (shaft ~0.02, head ~0.06 model after *L=0.26). Clear heads, dual visible, contrast color #4A5A6A. All verts inside disk. Full opacity=1.0 for t>=11 through 27 (arrow fix preserved). Fixed tail/tip test assumptions.
- Disk/ghosts: exact tangent plane (no DISK_RADIAL_LIFT/offset: center at p, (v-p)·p==0 strictly for live+ghosts). Subtle rim (DISK 1.5/<=0.18; GHOST 2.5/<=0.25 rim for silhouette, fill<=0.08 driven by identical [21,23] pulse envelope, zero outside) + ghost r=DISK_R*0.85 for spatial sep/countability at <=0.08 fill (caps for fill+rim respected). Rim/contrast for low-fill visibility without alpha raise or geo violation. Ghosts disk-only, 3 distinct on past arc.
- Z/paint: disk created+added before point (point after), arrows last; z preserved. 3D shade order respected by add sequence + z.
- Updates/make: rim set in make/update; arrow update clean.
- Ghost updater: rim decoupled for higher outline contrast at low fill.
- No storyboard/alpha/times/math/sequence/oneclock/localfiber changes.
- No global plane/field/transport etc.
## Changed paths (all inside tangent_bundle/)
- tangent_bundle.py (full corrected source)
- test_tangent_bundle.py (full honest rewrite)
- README.md (colors, notes, v2 mention)
- correction_report_v2.md (this; new)

## Geometry / view / render choices
- Geometry: unit S2, analytic p(theta), local basis (t1 great-circle vel, t2 ortho), Polygon 50-corner disk, 7-corner fixed-template arrows (no Arrow3D), fixed ghost pos + op pulse only. Exact Tp plane: no radial offset on any disk (center p, (v-p)·p=0).
- View: fixed camera (no motion) phi=50 theta=-60 zoom=1.0 (chosen to satisfy non-edge disk 5-15s + dual arrow legibility + final fiber clean).
- Render: unchanged 27s 1440x1080@30 (PREVIEW 720x540@15), frame_width=4.8, white, exact phases, one tracker, clear_updaters+wait freeze at 23.
- Rim: production used (not test-only); fill+rim caps .18/.08 (ghosts) enforced in code (ghost rim envelope-driven + boosted for silhouette at low fill, main rim hidden pre-reveal).
- Arrow lengths fixed ARROW_L=0.26; tangency (·p=0) and containment preserved.
- Radial lift (0.018) removed in this correction pass to restore strict tangent-plane math (prior intermediate had offset disks).
## Recommended verification commands (orchestrator/parent to run)
(Exact, from inside tangent_bundle/; no change)
```bash
# syntax only (optional)
python -c "import ast; ast.parse(open('tangent_bundle.py').read()); print('py ok')"

# tests (no render)
python -m unittest -v test_tangent_bundle.py

# preview (headless, absolute -o, topic/media)
PATH=/workspace/.venvs/manim/bin:$PATH \
TANGENT_BUNDLE_PREVIEW=1 \
manim --format mp4 --renderer cairo --media_dir topic/media \
  -o /workspace/Manims/tangent_bundle/tangent_bundle_preview.mp4 \
  tangent_bundle.py TangentBundle

# delivery
PATH=/workspace/.venvs/manim/bin:$PATH \
manim --format mp4 --renderer cairo --media_dir topic/media \
  -o /workspace/Manims/tangent_bundle/tangent_bundle.mp4 \
  tangent_bundle.py TangentBundle

# post: ffprobe + frame extract + vision on evidence/ (parent)
# preserve all prior evidence/*.log
```

## Unverified risks (after edits; parent to verify)
- Pixel legibility of wider arrows + rim at 1440/ preview res (3D projection).
- Exact countability of 2-3 ghosts at 0.15 + r=0.78* + rim in final frames (view dependent).
- Depth sort of point over disk + arrows under 3D camera shade_in_3d (add order + z used).
- No regression on tangency/coplanarity (math preserved, tests use real objects).
- Final MP4: frame count 810, encoding, no text, freeze exactly 4s with no motion.
- Contact sheet / vision pass (disk readable 6-15s, two arrows, 21-23 ghosts distinct gone by 23, final two arrows).
- All TB1-TB6 still hold.

## Evidence of bounded scope
- Read design/contract/vision/corrected logs/source/tests before edits.
- Read Manim three_dimensions.py / polygram.py for API (Sphere/Surface stroke/checker, get_*_anchors).
- No subagents, no root edits, no run of build/test/render/lint.
- All changes use production paths (make/update called by construct + tests).
- Returned: this report + source/tests/README updated.

Ready for parent verification only.
