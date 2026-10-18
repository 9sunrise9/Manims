# Tangent Bundle — Implementation Report (handoff to orchestrator)

Date: 2026-10-17
Authoring agent: TangentBundleOrchestrator.TangentScene (sub-agent, no sub-agents spawned)
Scope: only files under /workspace/Manims/tangent_bundle/
No edits performed outside this directory.
No builds, renders, tests, linters, or smoke runs executed by this agent.

## Files created / modified (all inside tangent_bundle/)
- `tangent_bundle.py` — primary source, class `TangentBundle(ThreeDScene)`
- `test_tangent_bundle.py` — behavior-focused mathematical + timeline tests (written first)
- `README.md` — usage, render commands, rationale, non-goals, CLI, test commands
- `implementation_report.md` — this file

No other files touched. No root guide, no course tree, no shared helpers moved.

## Geometry / timing choices (directly from signed final design + contract)
- Model: unit sphere radius exactly 1.0 (S² ⊂ R³). Display scaling is only via camera; documented.
- Analytic great-circle: p(θ) = (cos θ, 0, sin θ), θ = 0 before glide, linear ramp during 15–21 s to θ_max=2.0 rad, fixed thereafter.
- Tangent basis: t1 along instantaneous velocity of the chosen great circle, t2 = orthogonal complement (y for this plane; general fallback implemented).
- Disk: local Polygon (50 samples), normal locked to current p, effective radius grows 0→DISK_R only in 5–11 s phase.
- Arrows: two planar Polygons (from fixed local template) of constant display length ARROW_L=0.26 after reveal; always L < disk radius; one along t1 (point color), one along t2 (grey-blue).
- Ghosts (shot 5b): 3 pre-created disks at θ = 0.22/0.50/0.78 × θ_max (fixed positions on traversed arc). Opacity driven only inside [21,23]; pulse ≤0.15; zero outside; no arrows or points attached to ghosts.
- Single ValueTracker (model_time) drives every updater. All objects created once; geometry mutated in place via set_points_as_corners on Polygons.
- Updaters cleared explicitly before final hold (23→27 s).
- Z-order / painting: surface (0), disks+ghosts (1), point (2), arrows (3).
- Camera: fixed orientation (phi=58°, theta=-32°), no ambient rotation, no later camera moves.
- Phase boundaries (video seconds):
  0-2 sphere fade, 2-5 point, 5-11 disk expand, 11-15 arrows, 15-21 glide, 21-23 ghosts, 23-27 frozen hold.
- Total duration 27 s, 1440×1080@30 fps delivery (preview 720×540@15 fps via TANGENT_BUNDLE_PREVIEW=1).
- Colors/opacities/sizes exactly as specified in 最终设计.md.

## Test surface (for independent verification without render)
Module-level pure helpers + production geometry boundaries:
- sphere_point_at(t) → p (unit, fixed endpoint after 23 s)
- make_tangent_basis(p) → (t1, t2) orthonormal, both · p = 0
- disk_radius_at(t), arrow_length_at(t)
- ghost_positions_and_opacities(t) → list of (pos, op) with op≤0.15 and only inside [21,23]
- make_tangent_disk / make_tangent_arrow / update_tangent_disk / update_tangent_arrow (used by scene and tests)
- All phase constants exported (GLIDE_START … HOLD_END etc.)

Tests in `test_tangent_bundle.py` cover (actual objects post-update):
- unit sphere membership
- tangent plane condition + linear independence
- disk after update: closed, coplanar (v-p)·p==0, radius match via get_vertices()
- arrows: endpoints, length, tangency, disk containment, repeated update stability, lin-indep
- ghosts: real disks, op>0 strictly inside window, count 2-3, invisible outside
- timeline non-overlap + exact durations + frozen clock
- z-order constants, clear_updaters, production update boundaries
- two arrows lin-indep

## Render / test commands (documented for orchestrator)
See README.md (updated for headless PATH prefix, absolute -o to topic/*.mp4, --media_dir topic/media, no -p, no copy step).

## Unverified risks / items the orchestrator should run
- 3D disk fill + polygon arrow head rendering / depth ordering on sphere at the chosen camera angle (1440×1080).
- Exact pixel appearance of ghost opacity pulse inside the 2 s window.
- Whether Polygon.set_points_as_corners + set_fill behaves correctly for translucent 3D disks in current Manim CE.
- Final MP4 container/encoding: H.264 High, yuv420p, 1440×1080@30, 810 frames, no audio, `ffmpeg -xerror` clean decode.
- Frame centering / sphere size + disk margin with frame_width=4.8 (visual envelope check at start/mid/end).
- No stray updaters or camera motion in final 4 s hold (visual freeze check).
- Arrow tips remain strictly inside current disk for all frames of glide (geometry + pixel).
- Ghost count exactly 2–3 and no arrows/points on ghosts.
- Zero on-screen text/axes/labels (text search on decoded frames or visual).
- All TB1–TB6 items from SLIDEV-AUDIT-CHECKLIST still satisfied after implementation.
- Still exports (if needed): tangent_bundle_poster.png / tangent_bundle_final.png via manim -s.

## Notes for reviewer / vision agent
- Implementation is intentionally boring: shared tracker + stable mutation + analytic param.
- All storyboard numbers, colors, order, ghost rules, no-text rule taken verbatim from the signed 最终设计.md (r3, mathematician sign-off).
- No design decisions were invented; only mechanical translation of the approved spec.
- Tests were authored first; this report explicitly states that no execution occurred in the producing run.

Ready for orchestrator render + independent reviewer + vision pass.

## Correction Report (TangentCorrectedScene — all reviewer findings addressed)

Date: 2026-10-17
This run performed only edits (no execution of tests/renders/builds per assignment).

### Reviewer findings addressed (one coherent pass, no symptom workarounds)
- P0: zero-duration move_camera removed. Replaced by set_camera_orientation (matching working sibling patterns). Fixed initial camera to phi=58°, theta=-32° (xz near arc middle + moderate y component) for disk/arrow legibility through full 0–2 rad glide and 23–27 hold.
- P1 disk/ghost vertices: replaced raw set_points(np.array) with production set_points_as_corners + closed vertex list. make_* and update_* now use corner-path API. Tests assert on actual .get_vertices() post-update.
- P1 Arrow3D stale: removed Arrow3D entirely. Arrows are now Polygon from fixed local template, transformed each frame via current p + basis (along + width_dir). update_tangent_arrow fully controls points. No reliance on Line3D.start metadata. Stable object identity.
- P1 timeline/tracker: replaced final model_time.animate play + wait(0.1) with clear_updaters() then exact self.wait(HOLD_END - GHOST_END). Clock remains fixed at 23 during 4 s hold; no tracker advance, no extra time.
- P2 sphere grid: Sphere constructor omits all stroke_*; update_sphere sets only fill opacity. No patch strokes or checkerboard.
- Camera composition: adjusted as above (implementation choice only; storyboard unchanged).
- Tests: full rewrite. Removed ALL assertTrue(True), fallback imports, _safe_call, skips, mirrored @staticmethod wrappers + class consts on TangentBundle, test-only scaffolding. All tests now direct import. Tests create real mobjects (make_*), apply repeated production update_* calls, inspect .get_vertices(), endpoints, lengths, tangency (dot p ==0), coplanarity, radius, closure, containment, ghost op >0 strictly inside [21,23] for 2-3 objects, z-order consts, clear_updaters, clock fixed (no animate). Helpers (make/update) are production-used boundaries, not test-only. Disk-normal test expanded to full geometry coverage. No test passes if geometry/wiring missing.

### Source / math choices (boring, from contract + design + style guide)
- Model: unit sphere r=1.0 exactly. p(theta) = (cos theta, 0, sin theta), theta ramp only in [15,21].
- Basis: t1 = normalized velocity of great circle for this param; t2 ortho (y fallback general).
- Disk: 50-corner local Polygon, normal locked = p, r_eff from phase ramp only.
- Arrows: 7-corner polygon (shaft+head) from fixed local template (unit then *L); width uses tangent ortho. Separate for each basis dir.
- Ghosts: 3 fixed-p disks created once via make (no point/arrow); points never mutated; single updater (on ghosts[0]) does opacity only inside window (peak <=0.15).
- Central clock: all dynamic reads from one ValueTracker. Ghost geo calc eliminated (fixed). Updater attachment centralized for ghosts.
- Freeze: clear_updaters on all fiber objects; wait (no tracker animate).
- Camera: set_ (no play). Sphere: fill only.
- One tracker, zero text/axes/grids, Z order, colors, phases, GHOST_COUNT=3 exactly per design.
- No parallel transport, no ambient field, no global plane, no connection.

### What tests now exercise (actual objects + boundaries)
- Timeline phases exact, non-overlap, 27 s.
- sphere_point_at unit + fixed endpoint.
- make_tangent_basis unit + perp.
- disk: after update_tangent_disk: verts, closed, (v-p)·p==0, ||v-p||==r_eff (multiple t).
- arrows: after update: start/end, ||end-p||==L, (end-p)·p==0, containment <=disk r, repeated updates stable, two dirs lin-indep (gram>0.9).
- ghosts: real make + op update: count 2-3, op>0 strictly in window, <=0.15, =0 outside, fixed pos unit.
- survival repeated updates for disk+arrows.
- z const order.
- frozen clock + clear_updaters on real mobj.
- production update/make boundaries present and callable.
- All without any render or helper-only shallow checks.

### Recommended orchestrator commands (after landing)
(Use exactly; absolute -o eliminates copy; topic/ paths per assignment; headless no -p.)

Preview:
PATH=/workspace/.venvs/manim/bin:$PATH \
TANGENT_BUNDLE_PREVIEW=1 \
manim --format mp4 --renderer cairo --media_dir topic/media \
  -o /workspace/Manims/tangent_bundle/tangent_bundle_preview.mp4 \
  tangent_bundle.py TangentBundle

Final:
PATH=/workspace/.venvs/manim/bin:$PATH \
manim --format mp4 --renderer cairo --media_dir topic/media \
  -o /workspace/Manims/tangent_bundle/tangent_bundle.mp4 \
  tangent_bundle.py TangentBundle

Tests:
python -m unittest -v test_tangent_bundle.py

Preserve evidence/ logs. Update implementation_report only with facts after your runs.

### Verified vs unverified (accurate)
- Source now implements all specified reviewer corrections + exact acceptance (27s, phases, one tracker, no text, Z, colors, ghosts disk-only <=0.15, frozen).
- Unverified (orchestrator must): visual legibility at chosen camera, 3D fill/Arrow-head appearance (now polygon), pixel ghost pulse, full MP4 decode/frames, no occlusion at end hold, exact 810 frames etc.
- No claims of "tests passed" or "preview succeeded" here.

All changes confined to tangent_bundle/. Complete.