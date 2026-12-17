# ltv_counterexample — four exact solutions in a time-varying linear system

**Current source:** `LTVCounterexample` in `ltv_counterexample.py`, with a low-contrast model-spaced coordinate grid filling the frame, flowing frozen-field direction cues, a live numeric matrix, coordinate pairs beside the state dots, a 32-seed resampled field, a 32-point formula panel, and independent x/y display scales. The bold-style choices — real `\boldsymbol` point labels at 25 points, `STATE_RADIUS = 0.08`, `HISTORY_STROKE = 4.8`, and background-only label keep-outs clipped at segment level — are carried over unchanged. The 2026-11-01 frame-guideline revision added only the grid layer; that revision has been tested (26 passed), cold-rendered, encoded, fully decoded, played once headless, reviewed on the source/tests and mathematics, and given a scoped seven-frame sampled visual PASS. See section 5.

## 1. Current mathematical and visual contract

The system is \(\dot{x}=\left[\begin{smallmatrix}-1&e^{2t}\\0&-1\end{smallmatrix}\right]x\). The upper-left panel displays the complete symbolic system followed directly by its live numeric matrix, with the `e^{2t}` value slot reserved through 54.60. The symbolic and numeric matrix entries share one type size (`MATRIX_FONT_SIZE = 32`), enlarged from the previous 25 points; no separate \(A\) definition, solution equations, or readout rows are shown.

**Four true model trajectories.** Initial states `(0, +0.1)`, `(0, -0.1)`, `(+0.1, 0)`, and `(-0.1, 0)` retain their exact solutions, age-faded histories, and solid colored dots. Each dot carries its matching-color coordinate pair, drawn in genuinely bold LaTeX (`\boldsymbol{…}` glyphs via `BoldMathTex`/`BoldDecimalNumber`, not a larger roman face) at `POINT_LABEL_FONT_SIZE = 25`. Labels are outward-channelled, clamped within the frame using their measured width/height, and the placement logic accounts for the enlarged upper-left formula panel as well as both axes and histories. The full-motion label-clearance regression, including panel overlap, passes for this revision.

**Instantaneous frozen-time field.** The low-contrast background curves are streamlines of the real frozen field \(A(t)x\) at the current instant — **not** material trajectories. At each physical time \(t\) they are regenerated from the exact frozen integral curve

\[
\exp(qA(t))x_s=e^{-q}\begin{bmatrix}x_{s1}+q e^{2t}x_{s2}\\x_{s2}\end{bmatrix}.
\]

\(q\) is the integration time of the **instantaneous frozen** field, not physical nonautonomous particle time. The half-width is solved per seed and clock time from an arc-length target (`FIELD_ARC_LENGTH = 0.38` model units), capped at `FIELD_Q_MAX = 0.6`; the cap and viewport clip can shorten curves. Thirty-two fixed seeds (8 rows × 4 columns) use columns `x ∈ {-0.32, -0.11, 0.11, 0.32}` and rows `y ∈ {-0.125, -0.095, -0.065, -0.035, 0.035, 0.065, 0.095, 0.125}`. The y rows are resampled to the shortened vertical viewport and leave a central gap around the origin. Each drawn curve carries a faint slate-grey base stroke plus a brighter soft white highlight band (2.8 stroke width, 0.85 opacity, 48 spatial segments, 0.30 band period). Band phase remains \(q-\tau-\phi_i\), with staggered \(\phi_i\): it advances in the downstream frozen-flow direction, not as a material trajectory. The current scene uses different model/display scales vertically and horizontally; arc-length targets remain defined in original model coordinates.

**Background keep-outs.** The field is drawn behind the labels, so pale curves would otherwise run through them. `_sync` places the state dots and coordinate pairs first, then builds the keep-out set from the formula panel plus all four *current-frame* label bounding boxes, each expanded by `LABEL_KEEPOUT_MARGIN = 0.06`, and only then regenerates the field. Masking is segment-level, via one small Liang-Barsky test (`segment_hits_rect`) shared by both consumers: a degenerate segment tests point containment for each sample, a real segment tests the connecting chord. Sampling points inside a keep-out or outside the viewport, **and any chord that would cross a keep-out**, split the streamline into runs, and only the longest run is stroked, so no curve segment is reconnected across a label or the panel. Each highlight-band piece is masked to opacity 0 whenever its drawn chord intersects a keep-out. The mask applies to the background curves and their band pieces only — there is no opaque plate, and no actual trajectory, dot, history, or label is covered.

**Coordinate grid.** A single low-contrast grid layer sits below the frozen field (`GRID_Z = 0.15`, `FIELD_Z = 0.5`), the axes, the histories and the state dots. Its lines are spaced `GRID_SPACING_MODEL = 0.02` model units in *both* x and y and mapped through the same `to_scene` used by every other object, so the screen spacing differs between the two directions — that non-square screen grid is the already-approved scene-specific anisotropy, not an accidental stretch, and the grid shares the axis mapping rather than forcing square cells. Vertical lines span the full `frame_height` and horizontal lines the full `frame_width`; a line that would land exactly on the border is omitted so it is not half-clipped, leaving at most one grid spacing between the outermost line and the edge. Style is `GRID_COLOR = "#D6DBDD"`, `GRID_STROKE = 1.0`, `GRID_OPACITY = 0.9`.

**Grid masking.** Dynamic text must never be covered by grid lines, and no opaque backdrop is used. `_sync` first places the dots, the coordinate pairs and the axes, then passes the *current-frame* bounding boxes of the formula panel, the four coordinate pairs and the two axis names to `_update_grid`. Each straight grid line is clipped exactly by `grid_visible_runs`: every box is first expanded by `LABEL_KEEPOUT_MARGIN` in **both** x and y, then `rect_clip_interval` (the Liang-Barsky interval now shared with `segment_hits_rect`) yields one parameter interval per expanded box; the intervals are merged and the *complement* is returned. Expanding in both dimensions before clipping is what gives a line running parallel to a text edge the same clearance as one crossing it — padding only along the line would leave a parallel neighbour with zero perpendicular gap. Every visible run is drawn, not just the longest one — for a straight grid line the longest-run rule would leave text-free stretches of that line blank. Because label positions move with the clock, the grid geometry changes every frame; it lives inside the same `rig.group` updater as the field, histories and dots (`_build_rig` syncs once before installing it), so the initial frame is already masked and Cairo re-evaluates later frames instead of caching a stale grid.

## 2. Frame, axes, and clock

- 1440×1080 at 30 fps (4:3), white background, no audio.
- Centered origin; horizontal mapping remains 15 scene units/model unit and vertical mapping is independently chosen so the visible model range is `y ∈ [-0.14, 0.14]`. The screen-axis lengths stay fixed at 13.10 and 9.82 scene units, with 42-point mathematical labels.
- **Scene-specific display exception:** independent x/y display scales intentionally distort model-space angles and aspect ratios; coordinates, trajectories, and the differential equation remain in their original model units. Distances or shapes inferred from screen pixels are not model-isotropic.
- Point markers and histories were strengthened in this revision: `STATE_RADIUS = 0.08` and `HISTORY_STROKE = 4.8`. Dot colours, model, clock, axis lengths, formula panel and background are unchanged; no progress rail or blank/white frame was added.
- Histories are precomputed from the exact solution and revealed to the single physical clock; each current dot and adjacent coordinate pair are evaluated directly from that solution. Point-label state/bold glyphs are prewarmed before the first wait.
- The coordinate grid is the 2026-11-01 addition. Apart from adding that layer this revision changed no frame content — no progress rail, no white-frame ending, and the axes keep their native tips at `AXIS_X_HALF = 6.55` / `AXIS_Y_HALF = 4.91`; the tail remains a 1.7 s hold on the real final state (total 7.4 s, 222 frames), and the trajectories keep their original on-screen size. Everything in that list is contained in the fresh full render described in section 5; nothing is reused footage or left unrendered.

`DecimalNumber` formats values into single-character glyphs stored in Manim's shared cache. Its numeric matrix slot is fixed-width by initializing at 54.60 and right-aligning updates. The implementation prewarms `0-9`, `+`, `-`, `.`, and `,` for both the plain panel cache and a separate bold point-label cache before the first wait, so no glyph is compiled mid-motion.

## 4. Commands

`manim.cfg` routes video, images, TeX and text caches through `{media_dir}`. Commands used for the current checks and render:

```bash
cd ltv_counterexample
/opt/miniconda3/bin/python3 -m pytest . -q -p no:cacheprovider
/opt/miniconda3/bin/python3 -m manim --media_dir ./media/grid_frame_final --disable_caching \
  ltv_counterexample.py LTVCounterexample
ffmpeg -v error -y -i media/grid_frame_final/videos/LTVCounterexample.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart \
  ltv_counterexample.mp4
ffmpeg -v error -xerror -i ltv_counterexample.mp4 -f null -
ffmpeg -v error -y -i ltv_counterexample.mp4 -vf 'select=eq(n\,103)' -frames:v 1 poster.png
ffmpeg -v error -y -i ltv_counterexample.mp4 -vf 'select=eq(n\,221)' -frames:v 1 final_frame.png
```

## 5. Current delivery evidence

Every hash, count and measurement below is actual for the current source and its 2026-11-01 grid revision. Each line states the kind of check that produced it; none of them is a full human viewing, a zero-dropped-frames claim, an exhaustive frame-by-frame collision proof, or user acceptance. The visual review is a scoped PASS over seven sampled stills, not an exhaustive per-frame check.

| Item | SHA-256 / details |
|---|---|
| `ltv_counterexample.py` | `2435530005d279b4358db0b02f834b5b6fb4d91d1d662f466b0592052fb538df` |
| `test_ltv_counterexample.py` | `2031025fe6b7fa4e084d1d29f1b6d702787c99684397508251f1420708a16a34` |
| `ltv_counterexample.mp4` | `12d99a818d6730d72b94ff2ac7d86066be1b0af22c611677af7a7b5be8c95e48`; 1,131,900 bytes; H.264 High / yuv420p; 1440×1080 at 30 fps; 7.4 s, 222 frames; no audio |
| `poster.png` (frame 103) | `58e849e942668f54ea81f6172c21930f1a65f7353f4d3372e0a2573326fa2945` |
| `final_frame.png` (frame 221) | `655f07c47ab394d71537bd9cbcf7018a1b86a3fa42e51a2bf550d1f3095b4afa` |
| `media/grid_frame_final/` | cold `--disable_caching` render directory of this source |
| `media/grid_frame_final_review/` | frames 000, 036, 070, 103, 150, 171 and 221 (= 0, 1.2, 2.333, 3.433, 5.0, 5.7 and 7.367 s), pixel-identical to the current film |

- **Tests:** 26 passed in 100.62 s. An earlier iteration of this revision reported 23 passed and 1 failed — the grid perpendicular-clearance case — and the fix (expanding each text box in both x and y before clipping, instead of padding only along the line) is what the current source and this pass cover.
- **Render:** actual cold full render to `media/grid_frame_final/` with `--disable_caching`. Every TeX write still happens before the first wait, so no glyph is compiled on the per-frame path.
- **Encode and decode:** `libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart`; the full `ffmpeg -xerror` decode exited 0. `ffprobe` confirmed H.264 High / yuv420p, 1440×1080 at 30 fps, 7.4 s, 222 frames, 1,131,900 bytes, no audio.
- **Playback:** a normal-speed headless browser played 0 → 7.4 s with `ended=true`, `error=null`, `playbackRate=1` and wall time 7407.8 ms, then the tab was closed. This is not a full human-playback conclusion and not a zero-dropped-frames claim.
- **Frame criteria confirmed by the sampled visual review (the four 2026-11-01 points):** (1) no bottom time rail, start/end ticks, progress dots or end cap; (2) the low-contrast model-spaced grid fills the frame and is cut around the live text boxes — boxes are expanded in both dimensions before clipping, so a grid line running parallel to a text edge keeps the same gap as one crossing it — while the grid shares `to_scene`, so the non-square screen cells remain the approved anisotropy rather than a stretch; (3) axis geometry is unchanged and included in the fresh full render: the existing native `Arrow` tips stay at `AXIS_X_HALF = 6.55` / `AXIS_Y_HALF = 4.91`, near the frame edge and unclipped; (4) the tail is a 1.7 s hold on the real final state — no white or blank ending, total 7.4 s / 222 frames unchanged.
- **Reviews (all three scoped PASS):** source/test review PASS after two fixes (agent `M05Review`); mathematician PASS (agent `M05Math`); sampled visual PASS (agent `M05Vision`) over the seven stills above, which are the actual current film and were checked at 1× and 6× for all four criteria plus grid legibility. Two minor observations are recorded and neither is a criterion failure: 1 px polyline notches that show when zoomed 6× but read smoothly at normal size, and a flat field truncation / angular stub near the rose label during 5–5.7 s that comes from the inherited field masking, not from the grid layer. Text clearance is still defined by the source's whole-bounding-box keep-outs; the review's per-glyph or pixel-axis readings are not restated here and are not the authority. These remain findings on sampled frames plus the source, not a claim about viewer comprehension of the whole clip, and none of them implies user acceptance.
- **Historical only:** `media/bold_clean/` with `media/bold_clean_review/` belongs to the previous grid-less revision (film `1ba685bc…`, poster `817c95c2…`, final frame `7e16b839…`, 1,092,919 bytes, 20 tests); `media/grid_frame/` is a **cancelled partial run** of this grid round — it was stopped before producing a finished film and is not a historical deliverable; earlier trees `media/bold_states_final/`, `media/vertical_range/`, `media/bold_states/` and `media/denser_field/` (with their `*_review/` siblings and hashes) are older still. None of those hashes, frame sets, counts or review findings is evidence for the current source.

All implementation, test and documentation work stayed inside `ltv_counterexample/`: the 2026-11-01 grid round changed the scene source, its test file, this README and the render artifacts only. No shared guide, design document, other scene, global configuration, git operation or Slidev page was touched. The verification results above were produced by the parent run and are recorded here without extension: seven sampled review frames are not an exhaustive per-frame check, the playback record is not a zero-dropped-frames or human-viewing claim, and none of the scoped reviews implies user acceptance.
