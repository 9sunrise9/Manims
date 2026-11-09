# M07 · The course's moving reference solution becomes the zero equilibrium `x* = 0`

**Notation revision (course-notation cut, 2026-10-31; grid identity updated by the fixed-grid
revision below).** Every on-screen symbol now follows
Lecture 4, slides 294–306: the physical state is `y(t)`, the given reference solution is
`\bar{y}(t)`, the variable change is `x = y - \bar{y}(t)`, and the new zero equilibrium is
`x* = 0`. The previous `z` / `\bar{x}` notation, all Chinese on-screen text, the old-axis
caption, and the Chinese phase cues/conclusion are removed. This is a new notation contract,
not a relabel of the previous cut.

## Authorization and scope

- **HISTORICAL (white-zoom 2.65 / 2.5-2.8):** (the text below this bullet is from an earlier authorization; current cut uses SCALE=3.30 isotropic as documented in the Final verified cut section and the Large-label revision note).
- The user required all video symbols to match the course: physical `y`, reference
  `\bar{y}`, new `x = y - \bar{y}(t)`, new zero `x* = 0`; no `z`, no new `\bar{x}`.
- No Chinese text is allowed in any frame. All `Text` objects, cue builders, the old-axis
  caption and the Chinese conclusion were deleted; every remaining annotation is `MathTex`
  (plus `DecimalNumber` readout digits).
- The 20.5 s clock, model, initial state `y(0)=(1.6,0.2)`, reference unit circle, transformed state bounds, histories, readouts (current-display coordinates), and formula stages are unchanged.
- Scope is only `moving_reference/`. No git/index/stash/Slidev/shared-file changes were made.

**Fixed transformed grid revision (2026-11-01).** The screen carries two explicit grid identities:
the moving physical paper `P_s(p)=E(p-a(s))` and the fixed new-coordinate lattice `E(u)`. Before
5 s the physical grid is the only grid. Across the whole 5–9 s morph (`η=0→1`) both grids remain
visible using distinct muted colours and a smoothly ramped shared visibility floor with
complementary linear handover shares. Their opacities sum to `0.32+F(η)` (up to `0.48`); each is
at least `0.16` from `s=5.1` through `s=8.9` inclusive. The physical grid is blue-grey `#8C99A6`;
fixed grid is muted warm rust `#A15B4A`. Both use the same 0.5-step spacing and 1.4 stroke width.
At 9 s the old grid is hidden and the new grid is fully visible and stationary through 19 s and
the hold. The new grid's zero lines coincide with the fixed `x_1,x_2` axes at `C=(0,0)`. Old
physical axes retain their ghost translation `-a(s)` after 9 s. Model, clock, histories, readouts
and formulas are unchanged.
**HISTORICAL (Large-label tight-view / c091 cut — superseded; see the Final verified cut at EOF for current).** Uniform isotropic `SCALE` raised from 2.65 to 3.3. ... (rest of this paragraph and following delivered-artifact block are historical only)
**Delivered artifact**
- `moving_reference.mp4` (root) + `media/large-label-tight-view/moving_reference.mp4`
- SHA-256 `a7dc05a351428fa7f1907ac21cebd9afbc71d80f30ed15d3992d643ff2c0520b`
- 1440×1080@30, 20.500 s, H.264 High yuv420p, crf18 preset-slow, 725566 B
- Keyframes: `media/large-label-tight-view/keyframes/{frame_0,frame_3.5,frame_5.3,frame_7,frame_9,frame_14,frame_end}.png`


Model rate `c = 8/13` model units per video second, `t* = 3c = 24/13 ≈ 1.846154`.

| Video time | Model time | Display behavior |
|---|---|---|
| 2–5 s | `c(s-2): 0 -> t*` | True physical motion of the same reference and state; old axes and old grid fixed (`a=0`); readouts update; faint true physical histories. Formula A. |
| 4.6–5.0 s | `<= t*` | Pre-morph physical histories fade to nothing; none remain at 5 s. |
| 5–9 s | `t*` frozen | One coordinate-only morph `\eta=(s-5)/4`: physical paper, old axes, old labels and the old physical grid translate by `-\eta\bar{y}(t*)`; the same reference marker travels to the centered `C`; the state marker follows `E(y(t*)-\eta\bar{y}(t*))`. New `x_1,x_2` *axes* fade in (full stroke ≈6.4 s), but the new `x_1,x_2` *labels* stay hidden for the whole `w_\eta` morph and fade in only after `\eta=1` (`s=9.0–9.4`), because the displayed chart during the morph is still `w_\eta=y-\eta\bar{y}(t*)`. Old axes fade to ≈0.22 ghost. The moving old grid and fixed centered new-coordinate grid cross-fade across the whole morph (`\eta=0→1`), with a smoothly ramped floor of 0.16 for each across the inner 95%; total opacity is `0.32+F(\eta)` (maximum 0.48). No history. Readouts switch to `w_\eta(y(t*))`, `w_\eta(\bar{y}(t*))`; formula B. |
| 9–19 s | `t*+c(s-9): t* -> 8` | Same solution continues at `8/13`. Reference stays exactly at `C`; state is `E(x(t))`; only the old ghost axes continue by `-\bar{y}(t)`; the new-coordinate grid is fully visible and stationary at `E(u)`, aligned with the fixed axes. True new-coordinate history grows only from `q=t*`. Readouts `x(t)`, `x*=(0,0)`; formula C. |
| 19–20.5 s | 8 | Real final state held; the fixed new grid and axes remain stationary; no white tail; formula D is only `\bar{y}(t)\mapsto x^*=0`. |

## Mathematical contract

```text
J = [[0,-1],[1,0]],  B = -0.3 I + J
r(t) = \bar{y}(t) = (cos t, sin t)
g(t,y) = B y + 0.3 r(t) = (-0.3 I + J)y + 0.3 r(t)
\dot{\bar{y}} = g(t,\bar{y}) = J \bar{y} = \dot{r}(t)
y(t) = \bar{y}(t) + exp(-0.3 t) R(t) x0,   x0 = (0.6, 0.2)
x(t) = y(t) - \bar{y}(t) = exp(-0.3 t) R(t) x0
\bar{g}(t,x) = g(t, x + \bar{y}(t)) - \dot{\bar{y}}(t)
\bar{g}(t,0) = g(t,\bar{y}(t)) - \dot{\bar{y}}(t) = 0
```

The reference is a genuine solution of `\dot{y}=g(t,y)`, so `x ≡ 0` is a solution of
`\dot{x}=\bar{g}(t,x)`: a zero equilibrium in the new coordinates. The film writes
`\bar{g}(t,0)=g(t,\bar{y}(t))-\dot{\bar{y}}(t)=0`; it never writes the misleading
`\dot{x}(0)=0`. The final separation is nonzero:

```text
||x(8)|| = sqrt(0.4) · exp(-2.4) ≈ 0.0573751  ->  ~0.189 scene units (~19.17 px at SCALE 3.30)
x(8) ≈ (-0.0259, 0.0512),   \bar{y}(8) ≈ (-0.1455, 0.9894),   x* = 0 exactly (current SCALE 3.30)
```

## Display map and object identities

Fixed isotropic embedding `E(v) = C + σ v`, `C=(0,0)` (the exact camera origin), `σ=3.30`.
Translation and grid handover:

```text
a(s) = 0                    (s < 5)
η(s) = clip((s-5)/4, 0, 1)
F(η) = 0.16 · S(clip(min(η/0.025, (1-η)/0.025), 0, 1)),   S(r)=3r²-2r³
old opacity = F + (0.32-F) · (1-η); new opacity = F + (0.32-F) · η
```

| Object | Mapping | Identity |
|---|---|---|
| old physical grid, full-viewport 0.5-step lattice | `P_s(p) = E(p - a(s))` | muted blue-grey `#8C99A6`; follows `-η\bar{y}(t*)` in the morph, then is fully hidden at `η=1` (9 s) |
| new coordinate grid, same 0.5-step lattice/style | fixed `E(u)`; zero lines at `C` | muted warm rust `#A15B4A`; visible at least at the shared 0.16 floor from `s=5.1` through `s=8.9`, then fully visible and **stationary** from 9 s through the hold; never follows `\bar{y}(t)` |
**Two-ended axis-tip revision (2026-11-02, final verified cut).** Native start tips were added to the
old `y_1,y_2` axes and fixed `x_1,x_2` axes. `old_tip_boxes` now maps per axis (`x` and `y`
indexed independently; `get_tips()` returns `[positive, start]`), so every old tip is gated
by its own positive/start geometry instead of a flattened positive-then-start list.

Root cause: index 1 of the flattened list was the x-axis start-tip box, so the old y2
positive tip was cleared against the wrong box and stayed visible on the live readout and
formula panels near hold (s≈16); the same wrong box kept the old shafts from reaching the
native arrowhead base at s=16.0. Start tips are gated independently from their raw geometry
(panel/frame clearance, ghost alpha), and old physical shafts are carved via `shaft_text`
(live text/panels plus the old ghost's own tips; never the new endpoint tips, plus the hold
extras at/after MOTION_END_S) while grids keep carving `text_boxes` that include the new
endpoint tips.

**Detached-arrow repair (2026-11-02, independent review D1).** Code review found three
narrow windows where the old y-axis positive arrow stayed visible while a live text box cut
its shaft below the arrow base, so the arrow floated detached from the ghost frame:
s≈4.185–4.23 (the `\bar{y}(t)` label, gap up to 0.571 units ≈ 58 px), s≈9.005–9.035 and
s≈18.79–18.995 (the `x^*=(0,0)` label, gaps up to 0.482 and 0.371 units). Every other old
endpoint (old x1 positive/start, old y2 start) stayed joined at all sampled times.

Fix: an old endpoint arrow is now whole-hidden when a live text keepout cuts the shaft
*through* the arrow base (`shaft_cut_detaches_tip`: the keepout cut interval must contain
the arrow's base coordinate along the shaft). A keepout that only cuts the shaft further
inwards leaves the run next to the arrow intact, and plain overlap does not count either,
because the ghost's own axis label always overlaps its arrow while the shaft still reaches
the base. The arrow's own keepout is excluded. Ghost alpha, frame/panel clearance, the
targeted positive-y2 hold rule and the `shaft_text`/`text_boxes` carve split are unchanged,
and no trajectory, clock or model value changed.

Measured scope (0.005 s sweep, guard disabled vs enabled): only the old y2 positive arrow
changes, and only in the three windows s≈4.185–4.23, s≈9.005–9.035, s≈18.79–18.995; no
visible endpoint is left detached anywhere else. Independent mathematician sign-off: the
hidden arrow is visually required because the shaft carve splits through the base, so the
guard is kept, and the old positive-tip visibility contract was updated to
`inside and not on a panel and the shaft still reaches the arrow base`. That clause is
evaluated counterfactually with the arrow's own keepout restored (a hidden arrow stops
carving, so measuring the post-hide runs would falsely report it joined).

Focused behavior (coder): `CoordinateGeometryContractTest` (13 tests) and
`CarvedQuietZoneContractTest` (13 tests) — **26 focused tests** (`Ran 26 tests in 119.909s — OK`).
Full suite from the repository root:
`PYTHONPATH=/Users/firstblood/Documents/Code.nosync/Manims/moving_reference PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference`
— **49 tests passed** in 143.221s.
RED evidence on the pre-D1 code: `Ran 1 test in 0.585s — FAILED (failures=1)`,
`test_visible_old_shaft_runs_reach_their_native_arrowhead_base` at s=4.185
(`run_far=4.03615379498399` vs required `4.526770391324847`); that test now samples the three
D1 windows and both endpoints of each old axis, and
`test_old_axis_tip_and_label_are_wholly_hidden_when_outside_frame` carries the new shaft-reach
clause (its own RED was `Ran 26 tests in 116.540s — FAILED (failures=1)` at s=18.9625).
Earlier RED evidence on the pre-repair code: `Ran 4 tests in 7.525s — FAILED (failures=4)`
covering test_visible_old_shaft_runs_never_enter_live_text_boxes (s=5.3),
test_visible_old_shaft_runs_reach_their_native_arrowhead_base (s=16.0),
test_no_visible_old_ghost_tip_enters_a_live_panel_near_hold (s≈16),
test_old_axis_tip_and_label_are_wholly_hidden_when_outside_frame (s≈16.14).
The final render, media, review and playback evidence is recorded in the Final verified cut block
at EOF. The 2026-11-01 rust render and its hashes below remain historical evidence for that earlier
cut; they are not artifacts of the current source.

| old axes `y_1,y_2`, native tips, long extents derived from frame | `P_s`; origin at `E(-a)` | old physical frame; dark before the morph, ≈0.22 ghost afterward; labels move with its tips |
| reference marker (one object) | `E(\bar{y}(τ)-a)` | `E((1-η)\bar{y}(t*))` in the morph, exactly `C` afterward |
| state marker | `E(y(τ)-a)` | `E(y-η\bar{y}(t*))` in the morph, `E(x(τ))` afterward |
| pre history | `E(y(q))`, `E(\bar{y}(q))`, `0<=q<=τ` | true physical history, faded out 4.6–5.0 s |
| post history | `E(x(q))`, `t*<=q<=τ` | true new-coordinate history only; no shifted old history |
Both grids share the same 0.5-step lattice and 1.4 stroke width, and each covers the full
viewport (old grid coverage holds under its translation). Across the morph, their opacities are
`F+(0.32-F)(1-η)` and `F+(0.32-F)η`; the shared floor `F` ramps over `η∈[0,0.025]` and
`[0.975,1]` with the smoothstep defined above. Both grids are at least 0.16 for `s=5.1–8.9`
(inclusive) and their combined opacity is `0.32+F` (up to 0.48), the accepted density rise.
At `η=0`, old/new are exactly 0.32/0; at `η=1`, they are exactly 0/0.32, with no positional
snap. The new grid's central vertical/horizontal lines coincide with the fixed `x_1,x_2` axes
at `C=(0,0)`. New axes are centered there, with tips near the frame edge; they use the same
unit size and native tips when visible. Old axes keep their own `-a(s)` ghost translation after
9 s. The zoomed composition brings the initial state closer to the right edge and reduces
surrounding whitespace while preserving all model values, clock and notation.

## Readouts, labels, formulas

Two-row readouts are top-left, three decimals, prebuilt, and show the **current display
coordinates**, not physical coordinates after the morph:

| Phase | Row 1 | Row 2 |
|---|---|---|
| 0–5 s | `y(t)=(...)` | `\bar{y}(t)=(...)` |
| 5–9 s | `w_\eta(y(t*))=(...)` | `w_\eta(\bar{y}(t*))=(...)` |
| 9–20.5 s | `x(t)=(...)` | `x*=(0,0)` (static exact zero) |

The morph labels make the display chart explicit: `w_\eta(\bar{y}(t*))=(1-\eta)\bar{y}(t*)`
reaches zero at `\eta=1`, so the readout never falsely labels the physical `\bar{y}` as zero.
Physical time is frozen 5–9 s; the readout changes only because `\eta` changes. After 9 s the
reference readout is the static zero equilibrium `x*=(0,0)`, while `x(t)` updates.

Point labels: before the morph `y(t)`, `\bar{y}(t)`; after the morph `x(t)`, `x*=0`. Axis labels: old `y_1,y_2`, new `x_1,x_2`. (No white backing plates; carving only.)

Formula panel (fixed left zone, prebuilt, `MathTex` only):

- A 0–5 s: `\dot{y}=g(t,y)`, `\dot{\bar{y}}=g(t,\bar{y})`
- B 5–9 s: `t=t*`, `w_\eta=y-\eta\bar{y}(t*)`
- C 9–19 s: `x=y-\bar{y}(t)`,
  `\dot{x}=g(t,x+\bar{y}(t))-\dot{\bar{y}}(t)\triangleq\bar{g}(t,x)`,
  `\dot{\bar{y}}(t)=g(t,\bar{y}(t))`,
  `\bar{g}(t,0)=g(t,\bar{y}(t))-\dot{\bar{y}}(t)=0`
- D 19–20.5 s: `\bar{y}(t)\mapsto x^*=0` (the only closing text)

No Chinese cues, no `z`, no new `\bar{x}`, no dashed orbit circle, no progress rail, no white
ending, no camera move, no replay, and no stability-equivalence conclusion.

## Design record

- **Why the course notation:** the user required every symbol to match Lecture 4. The new
  `x` is the variable-change state, so the old `z` notation and the new `\bar{x}` label are
  gone; `\bar{y}` is reserved for the physical reference solution.
- **Why the old axes keep native tips and the new frame is fixed:** the old frame remains a
  moving physical object with its own tips and labels; the new frame is fixed at screen center
  and has the same overall dimensions. Their motion distinguishes the physical paper from the
  final coordinates.
- **Why the morph readouts use `w_\eta`:** during the frozen morph the displayed reference
  is `(1-\eta)\bar{y}(t*)`, not the physical `\bar{y}(t*)`. Naming `w_\eta` avoids claiming
  the physical reference is zero before the new frame is complete.
- **Why the post readout is `x*=(0,0)`:** after the morph the same reference marker is the
  zero equilibrium in the new coordinates; the exact static zero is the mathematical point.
- **Why the grids use two identities:** the new grid is the new coordinate identity `E(u)`, so
  it must be stationary and aligned with the fixed axes; the old grid is physical paper
  `E(p-a(s))`, so it moves while the physical frame is being translated. A single grid cannot be
  both. Distinct muted colours identify the physical blue-grey `#8C99A6` lattice and fixed
  warm-rust `#A15B4A` lattice. Across `η=0→1` the shared smoothstep floor `F(η)` ramps over
  `η∈[0,0.025]` and `[0.975,1]`, reaching 0.16 for `s=5.1–8.9` inclusive. A complementary
  linear split above that floor keeps both grids visible while the paper translates. Total
  opacity is `0.32+F` (maximum 0.48), a small accepted density rise. Exact endpoint opacities
  remain old/new `0.32/0` at 5 s and `0/0.32` at 9 s. Old **axes** keep moving as a ghost to mark
  the physical frame.
- **Why histories fade and restart:** translating the whole physical history by the current
  `a(s)` would display `E(y(q)-a(s))`; after 9 s, `a(s)=\bar{y}(t)`, so it would show
  `E(x(q)+\bar{y}(q)-\bar{y}(t))`, not the true new-coordinate history `E(x(q))`. Fading the
  physical history and growing only `E(x(q))`, `q>=t*`, is the honest option.
- **Why no Chinese:** the user required math-only frames. The formula panel carries the phase
  identity; no cue or conclusion text is needed.

## Source and regression contracts

- `moving_reference.py`: exact model and analytic solution; one video-time clock; static /
  pre-motion / frozen morph / continuation / hold phases; fixed centered `x` axes; two explicit
  grid identities (moving physical `P_s` in `#8C99A6`, fixed `E(u)` in `#A15B4A`) cross-fading
  across `η=0→1` with shared `F(η)` reaching 0.16 over `s=5.1–8.9` inclusive; total opacity
  `0.32+F` (maximum 0.48); exact old-only/new-only endpoints; native-tipped `y` axes; true pre/post
  histories; current-display readouts; prebuilt annotations; one common updater owner.
- `test_moving_reference.py`: model and timeline; coordinate geometry; old-axis motion; both-grid
  coverage and spacing; simultaneous grid ink at interior samples; exact endpoints and palette;
  floor >=0.16 at selected samples; dense opacity-profile comparisons including endpoint and
  ramp-boundary samples; fixed-grid geometry; histories, readouts, formulas and lifecycle guards.
- Tests assert rendered/mathematical behavior and course content, not source-code text pins.

Run from `moving_reference/`:

```bash
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference -v
```
```bash
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference -v
```
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/course-notation/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

## HISTORICAL artifact evidence (course-notation cut)

- Source SHA-256: `cd0926dc41c2a82d82cca0cbf299e939a20c60a034737150df597bc086181aee`
- Test SHA-256: `362cb1afa899258864fd4491ab3d134a82dbbdcc50faa4b365f9e1add3051edc`
- Tests: `PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference -v`
  — **25 tests PASS** on the final source/test after the coherent edit. The suite covers the
  course formulas, current-display readouts, frozen physical time, post `x*=(0,0)`, old tip
  motion, centered long new axes, no tip/label clipping, panel quiet zones, histories, core
  clock, no `Text` objects, and one common updater.
- Render: Manim Community v0.22.0, H.264, `crf=18`, `preset=slow`, `--disable_caching`,
  written to `media/course-notation/` from one 1080p core render.
- `ffprobe`: H.264 High / yuv420p / 1440×1080 / 30 fps / 615 frames / 20.500 s /
  2,963,663 bytes / video only (no audio).
- Full decode: `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -` — exit 0, no error
  output.
- Root MP4 SHA-256: `bef978e805bf3b0cbcb8404c9f1e501696666baa062ab3e05ff9436459ae2042`
- Root preview `moving_reference_preview.png` (14.0 s) SHA-256:
  `a89638d6b47fab2df52fbd04ce3d8008b5faa56e75ce1425c5ceda009238d72c`
- Root hold `moving_reference_hold.png` (final frame, 20.467 s) SHA-256:
  `d84cdc0a4ab79f6fa00db83bbbb9995de80cfd6b8dd204dea56113abae0417dc`
- `media/course-notation/keyframes/` contains actual phase samples:
  - `frame_0.png` `f57f09ae510689deb80c530d4aa6967fb4c3b925449d97bc22f2e8e9193e7c6e`
  - `frame_3.5.png` `22c5f7cf02fc1f202ea3451d71798c0e6bb3030ef9ed9f4b9f492d2e2d0765b0`
  - `frame_5.3.png` `4e533a9c3ac0e0199ae26ec1c45f05eae9c53b6fecbf1ad54936a29506532351`
  - `frame_7.png` `0f8110f19d7536a74bcd9f970ed20734814a00e9d7670b82ed4975334b661e6d`
  - `frame_9.png` `57e2378b04e3e9c2d34b27baa6da4c120584dcbba699d07252e884366bb75ed6`
  - `frame_14.png` `a89638d6b47fab2df52fbd04ce3d8008b5faa56e75ce1425c5ceda009238d72c`
    (byte-identical to the root preview)
  - `frame_20.467.png` `d84cdc0a4ab79f6fa00db83bbbb9995de80cfd6b8dd204dea56113abae0417dc`
    (byte-identical to the root hold)
- Center check: the new `x_1,x_2` axes intersect at `C=(0,0)`, the exact camera center
  (719.5, 539.5) in the 1440×1080 raster, by construction and by the geometry tests. On the
  actual 14 s frame the dark new axes cross at the center and the reference marker sits on
  that origin; the old `y` axes are the offset ghost.
- Phase checks from the actual 1080p frames: 0 s shows only the old `y` frame and physical
  readouts; 5.3 s shows the morph readouts `w_\eta(...)` with both old (dark, moving) and new
  (fading in) axes; 7 s shows the new dark axes with the old ghost; 9 s shows the post readout
  `x(t)`, `x*=(0,0)` and formula C; 14 s shows the same solution with the reference at zero
  and the old paper/ghost displaced; the final frame shows formula D only.
- Non-blocking layout note: at 9 s and the hold, the faint 0.22 `y_2` ghost glyph grazes the
  fixed `x_2` vertical stroke; the dark new axis remains visible, and no panel or tip is
  clipped. `agent://CourseNotationVision` acknowledged this as non-blocking after inspecting
  the seven actual frames; no rework was performed. At 14 s the ghost label is clear.

## Review record and playback scope

- Code review: `agent://CourseNotationReview` — **PASS** (source/test behavior, geometry,
  histories, readouts, lifecycle).
- Math/film review: `agent://CourseNotationMath` — **PASS** (course notation, formula stages,
  display map, readout semantics). The README history rationale was corrected after this
  review; the readout contract (physical pre, current display coordinates in morph/post) was
  already accurate and is unchanged.
- Vision review: `agent://CourseNotationVision` — **PASS** on 7 actual frames
  (0/3.5/5.3/7/9/14/20.467 s): centered long `x_1,x_2` axes, moving tipped `y_1,y_2` axes,
  readouts, formulas and panels. It acknowledged the non-blocking `y_2` ghost-glyph graze and
  required no rework.
- Parent probe: `ffprobe` and full `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -`
  decode exit 0 on the current root MP4 `bef978...`: 20.500 s / 615 frames / 1440×1080 @30 /
  no audio.
- Playback scope: **no new playback was performed for this course-notation revision**, and no
  current playback claim is made. Historical prior playback belongs only to the earlier
  centered-zero-frame cut (its own normal-speed/headless playback verification); that evidence
  is not reused for the current MP4.

**Historical status at the course-notation cut:** film/math/code/vision PASS; no new playback was
performed for that cut.

## White-zoom composition revision (2026-10-31)

Pure white background, uniform isotropic scale 2.65 (within 2.5–2.8), new axes derived from frame margins and extending near edges, old axes likewise long with native tips (whole-or-hidden edge policy for translated old tips/labels below), small quiet-zone adjustment for top-left legibility. Model, initial conditions y0=(1.6,0.2), clock 20.5 s / 615 frames, course notation y/¯y/x/x*=0, histories, readouts and formulas are unchanged.

**Render (one coherent edit + core render only):**
```
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/enlarged-white-coordinates --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/enlarged-white-coordinates/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

- 26 tests PASS (isotropy, current-display maps, endpoint clearance, full-viewport grid, axes near frame edges with margin, readout quiet zone; old literal range pins removed).
- ffprobe: 1440×1080 30 fps 615 frames 20.500 s H.264 yuv420p.
- Full decode `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -` : exit 0.
- Root MP4 SHA-256: `3fd8162af5b0aa9cddff19163309eaf78e3d6273c50ea29ba9863a1ce4e1190d`
- Root preview (14 s) SHA-256: `2ba8d47c181097166f92aea01297465c84bcb2e14534c45620f37b45ee97013f`
- Root hold (final) SHA-256: `073caa23619ba2ff2d2332f1ac2307e7490e35e1d33ff329acf8b8ceb9e89372`
- Keyframes (0/3.5/5.3/7/9/14/end) written under `media/enlarged-white-coordinates/keyframes/`.
- Background verified pure white via panel backings + config assertion; no tinted panels.
- Independent vision review of this first white-zoom cut returned NEEDS_FIX (old-chart clipping at the
  right edge, C1/C2); the bounded review-fix pass below supersedes this render for delivery.

### Review-fix pass (2026-10-31, after `agent://ZoomedCompositionVision` NEEDS_FIX)

Vision passed the white/zoom composition but found the translated old physical chart clipped at the right
frame edge: `y_1` label sliced at 7 s and end, old `x_1` arrowhead cut at 9 s. Bounded fix, no model/scale/
new-axis-length change:

- **Edge policy (whole-or-hidden):** old axis **lines** still leave the viewport naturally (no clamping, no
  direction/location falsification), but the native old-chart **arrow tip** and its **associated axis
  label + white backing** are each drawn only when their full bounding box lies inside the camera with a
  small 0.08 scene-unit margin; otherwise that tip/label/backing is hidden wholly rather than sliced. The
  natural fade opacity (1.0 pre-morph → 0.22 ghost) is preserved whenever visible, so the original tips
  remain visible at the opening and early morph while in bounds.
- Formula C's backing extends **only its left edge** (to the frame margin) so the ghost axis line cannot
  emerge as a false leading minus next to the derivation; formula text anchor, text size, and backing right
  edge are unchanged.
- New behavioral guard `test_old_axis_tip_and_associated_label_are_wholly_hidden_when_outside_frame`
  samples 81 video times and asserts full-inside-or-wholly-hidden for every old tip and label; plus
  `test_formula_c_backing_extends_left_edge_without_moving_or_resizing_formula`.

Fresh evidence from one core render into the unique `media/enlarged-white-reviewed/`:

```
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/enlarged-white-reviewed --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/enlarged-white-reviewed/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

- **28 tests PASS** (26 previous + the two new guards).
- Source SHA-256: `a853860cee06242eb6dcf43c839e1782f777a46035d0bd23277c82878228e6d5`; test SHA-256:
  `0150f45468a1cc2ed4f4b25faacea628e9e3d1a36fc348b506341e369d319f23`.
- `ffprobe`: H.264 / yuv420p / 1440×1080 / 30 fps / 615 frames / 20.500 s / 2,006,749 bytes.
- Full decode `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -`: exit 0.
- Root MP4 SHA-256: `55a1040de88853c308ca1407d328ad277ee215589ef64fdc8a784b499293d505`
- Root preview (14 s) SHA-256: `c0d8bf59365abb4a87fec026766b13b60a05136abdf91e3fffad50060496bf20`
- Root hold (20.466 s) SHA-256: `299986ec25284a8b0e324f1bf1c15ef4721929e11159bbd0b6f81472fcd2fc61`
- Keyframes in `media/enlarged-white-reviewed/keyframes/`:
  `frame_0.png` `e66a47cc6e091ba12f7c38c58be6543c0399d2f77599e207d5e5b57fd84cb83f`,
  `frame_3.5.png` `52a836a98bc955b8590eb3656824053b4ee26e6f238b1bb242a0e9879a4dcd08`,
  `frame_5.3.png` `509a4d108b549774749c3fc370a44dbf6d2c8db68c6e050b12682347df2d8194`,
  `frame_7.png` `4611269f39e1fd5210c4a9782e1ffcf26eed3d14fd4a989d7fe9876683c20aa4`,
  `frame_9.png` `5ca3ca872b9569464e1ffcd62df8e6431701b9796d8ee60e57f35106c697e5cd`,
  `frame_14.png` `c0d8bf59365abb4a87fec026766b13b60a05136abdf91e3fffad50060496bf20` (byte-identical to the root preview),
  `frame_end.png` `299986ec25284a8b0e324f1bf1c15ef4721929e11159bbd0b6f81472fcd2fc61` (byte-identical to the root hold).
- Raster edge check on those 7 actual frames: the 12 px right-edge strip contains **no dark ink**
  (dark-pixel count 0 in every frame), so no sliced ghost glyph or arrowhead remains; ghost grid lines
  still reach the edge naturally.
- **Independent vision review: PASS** — `agent://ZoomedCompositionVision` on the 7 actual frames
  (0/3.5/5.3/7/9/14/end) of this reviewed render: C1/C2 resolved and no introduced regression.
- Parent re-check: full `ffmpeg -v error -xerror` decode exit 0 and root MP4 SHA-256
  `55a1040de88853c308ca1407d328ad277ee215589ef64fdc8a784b499293d505` confirmed.
- **Scope and claims:** bounded layout-only change (white background, isotropic zoom, frame-derived axes,
  whole-or-hidden old tip/label policy, left-only formula backing). No new mathematics, no model/clock/
  notation change, and **no full playback claim** for this cut.

## Fixed transformed grid revision (2026-11-01) — actual evidence

One coherent source/test edit, then one core render into the unique
`media/fixed-transformed-grid/`:

```
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/fixed-transformed-grid --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/fixed-transformed-grid/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

- **29 tests PASS** (`PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest
  test_moving_reference -v`), including the new both-grid coverage/isotropy/axis-alignment
  contract and the handover contract: actual old-grid points move by `P_s` during the morph,
  old/new opacities sum to `GRID_OPACITY` at every sampled time, the new grid geometry is
  bit-stable at 9/14/19/20.467 s, the old grid is hidden post-9, and the core clock/model tests
  are unchanged.
- Source SHA-256: `b11bdc92b8b01fa0450df29525ed11be47ea68513dedc3f8489b8cdb9588b53c`
- Test SHA-256: `adf0215f19ede8ccccc85734744db1ff907194257899f07d5d54263d782d0f3b`
- `ffprobe`: H.264 High / yuv420p / 1440×1080 / 30 fps / 615 frames / 20.500 s /
  1,350,926 bytes / video only.
- Full decode `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -`: exit 0.
- Root MP4 SHA-256: `711d8df1e58dde9aee10bc4703210380d88fa63d0840d988957c1c0f587dcd14`
- Root preview (14 s) SHA-256: `8cb6c6a67caf4ef759a7fae49416b88229227a935b7b156016c5abe3f97caf59`
- Root hold (20.466 s) SHA-256: `8f56d5c8f73610604ae3f64d4105d90a2f294d2a0e7cc23b44b8ae933184e6e4`
- Keyframes in `media/fixed-transformed-grid/keyframes/`:
  `frame_3.5.png` `52a836a98bc955b8590eb3656824053b4ee26e6f238b1bb242a0e9879a4dcd08`,
  `frame_5.3.png` `509a4d108b549774749c3fc370a44dbf6d2c8db68c6e050b12682347df2d8194`,
  `frame_7.png` `71bed7cfb0c741aa5db5fd3598e8904c3cf0de534e346d2111e0e4edc76e7eaf`,
  `frame_8.4.png` `a175b3665aa3d974ee32b40bcbf325c1e5fbe3de3b754943919262e8726d5b70`,
  `frame_9.png` `1fccd689df7883bd9e0ec6c5176a5db46a09925c998d97e7affc59012afc824f`,
  `frame_14.png` `8cb6c6a67caf4ef759a7fae49416b88229227a935b7b156016c5abe3f97caf59`
  (byte-identical to the root preview),
  `frame_19.png` `4d75b0683dc513055814730bb9288b185ba9dad4dfd87cfc9132ee0156aeef99`,
  `frame_end.png` `8f56d5c8f73610604ae3f64d4105d90a2f294d2a0e7cc23b44b8ae933184e6e4`
  (byte-identical to the root hold).
- Actual-raster grid checks: the right-middle region (rows 400–700, columns 900–1300) is
  identical across 9/14/19/end to within 1–2 pixels differing by >8 grey levels (codec noise),
  so the new grid is stationary after the handover; the same region at 8.4 s differs from 9 s
  in 3753 pixels (>8 levels) and carries 7596 sub-250 grey pixels versus 5345 at 9 s, showing
  the two-grid cross-fade is genuinely in progress at 8.4 s and has collapsed to one grid at
  9 s. Pre-morph frames 3.5/5.3 s are byte-identical to the previously reviewed cut, as
  expected because `a(s)=0` and the new grid is still invisible there.
- **Review record — scoped GRID acceptance: PASS** (`agent://FixedGridVision`): the old grid
  moves during the morph; the 7.6–9 s handover is complementary with no jump and no lasting
  double-grid; the new grid is fixed at 9/14/19/end and C-aligned; white viewport and math
  panels PASS. This PASS is scoped to the grid-handover request only.
- **Inherited finding, not a grid regression:** the same vision review returned overall
  `NEEDS_FIX` solely for the pre-existing old `y_2` / new `x_2` label overlap at 5–5.45 s.
  Those frames are byte-identical to the prior accepted cut, so this is inherited, not caused
  by the grid change. It is recorded here as a pre-existing non-blocking issue for this
  GRID-ONLY request; no overall PASS is claimed and the finding is not discarded. No label
  cleanup code or re-render was performed because it was not requested.
- Parent confirmation: full `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -`
  decode exit 0 on root MP4 SHA-256 `711d8df1e58dde9aee10bc4703210380d88fa63d0840d988957c1c0f587dcd14`.
  **No new full-playback or independent math-review claim is made for this cut.**

## Large-label tight-view revision (2026-11-01) — implementation and evidence

**Scope.** One bounded layout revision of the same film: bigger point labels, a tighter
isotropic coordinate view, and the 2026-11-01 unified frame rules (no bottom rail, low-contrast
full-viewport grid, axes with full tips near the edges, no ending blank). Model, initial state,
clock, notation, readouts, formula stages, the fixed new grid and the `η=0.65→1` handover are
unchanged.

**Actual parameter change (not a nominal-only edit).**

| Item | Before | Now |
|---|---|---|
| uniform `SCALE` | 2.65 | **3.30** |
| displayed half-range `x_1` (model units) | 2.4495 | **1.9670** |
| displayed half-range `x_2` (model units) | 1.7786 | **1.4283** |
| point-label font (`y(t)`, `\bar{y}(t)`, `x(t)`, `x^*=0`) | 25 | **36** |
| measured `y(t)` / `\bar{y}(t)` ink | 0.399 × 0.259 | **0.574 × 0.374** scene units |
| measured `x(t)` ink | 0.410 × 0.259 | **0.591 × 0.374** scene units |
| measured `x^*=0` ink | 0.725 × 0.197 | **1.044 × 0.284** scene units |
| grid quiet-zone pad / run slots | none (white plates) | **0.10** scene units / **5** runs per lattice line |

The axes keep their frame-derived pixel length (`half-range · SCALE = 6.4911 / 4.7133` scene on
both sides), so raising `SCALE` tightens the displayed model range without shortening the axes;
the unit size stays one isotropic `SCALE` for both axes and both coordinate identities
(`unit_size == 3.30` asserted). At the frame's 101.25 px/unit, the point labels are 58–106 px
wide by 28–38 px high (measured from the built mobjects, not from nominal font size).

**Grid quiet zones: carving instead of white plates.** Every white rectangle is gone
(`test_no_opaque_white_plate_exists_in_the_scene`). Both grids are drawn from precomputed
screen-aligned lattice runs: per frame `grid_runs` splits each lattice line around the *active*
text boxes — the current readout block, the current formula stage, every visible point label and
every visible axis label — each expanded by `QUIET_PAD = 0.10`. `place_grid` then fills a
fixed pool of `GRID_RUN_SLOTS = 5` preallocated `Line` slots per lattice line; unused slots
collapse to zero length and zero opacity. Measured on the final source, the worst case needs 4
runs, so the pool never truncates. Carving only removes lattice ink: the two outermost runs of
every line still reach past both frame edges
(`test_both_grids_cover_the_viewport_with_uniform_isotropic_spacing`), and a sampled sweep
asserts that no visible grid run enters any live text box
(`test_grid_is_carved_around_every_live_text_box`). Nothing else was given a mask, so motion
curves, ghost axes and dots are never cut by a plate.

**Label placement.** Point labels use the corner of the point's own quadrant (`UP+RIGHT`,
`UP+LEFT`, `DOWN+LEFT`, `DOWN+RIGHT`) at `POINT_LABEL_BUFF = 0.12`, so a label can never sit
across the fixed axes; the previous `y(t)` over the fading pre-history at 4.6–5.0 s is gone. The
post `x^*=0` label is anchored at a fixed box corner `(0.15, 1.00)` from the origin — clear of the
converging spiral, of the state label in every quadrant and of both dark axes — instead of the old
`DOWN+LEFT` position that sat on the post trajectory. Old ghost axis labels moved to `UP` / `LEFT`
at `OLD_LABEL_BUFF = 0.22`, which removes the inherited old `y_2` / new `x_2` clash.

Run from `moving_reference/`:

```bash
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference -v
```

Render (one coherent edit, one core render, unique scene-owned tree):

```bash
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/large-label-tight-view --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/large-label-tight-view/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

**Actual results.**

- **37 tests PASS** (`Ran 37 tests in 54.447s`), including the new carved-quiet-zone sweeps, the
  run-slot bound, the point-label frame/axis/dot/history contracts, the axis-label separation
  guard and the unified-frame structural guard (no stray rail line, no stray dot, no `Text`).
- Render: Manim Community v0.22.0, 1080p30, H.264 `crf=18`, `preset=slow`, `--disable_caching`,
  72 s wall clock, written to `media/large-label-tight-view/`.
- Source SHA-256 `2382b5c9c6b881a8cf68733a124e443f07fa6fcfacea33e32433a4fd74d27f2f`;
  test SHA-256 `3c2a6582537c6ab99d3fe30a4d210d7ac9c2fd653ad8374864a8883214368f1b`.
- `ffprobe`: H.264 High / yuv420p / 1440×1080 / 30 fps / 615 frames / 20.500 s / 1,301,605 bytes /
  video only.
- Full decode `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -`: exit 0.
- Root MP4 SHA-256 `c091a3c9c56bf790df5a17b92b1101aafbe4d92c4abe68ff474fd7fabe7ef578`.
- Root preview (14.000 s) SHA-256 `3ca7a0332ee51b1af7ba6add049fb96dbad50233efb448fbabe98130e763c012`.
- Root hold (final frame, 20.467 s) SHA-256 `778ae7cc94d68acf2d8b567bdb277e8223443536e3cf5bcd099f09c55a5e8514`.
- `media/large-label-tight-view/keyframes/` (actual phase samples):
  `frame_0.png` `0fa9b1899085c56fc7932575e84264b02ac7b832eff7af56d001ba6886d1331e`,
  `frame_3.5.png` `8852ca123adf4138da6979ec98552b12dac1bdc68fbdbb19711bd18dc59b3f74`,
  `frame_5.3.png` `64d5cc4bfffe247459cf3af7add54008205b1c167ebd68d86e6f047d1404e325`,
  `frame_7.png` `6483bd543da1cb707b87fc4c86525ae76f9d49986521e000c5da445a428cb1b2`,
  `frame_9.png` `b11c7d81e7c7640f1b18ceb8a4d44feab29db22a775bdf7a6776a45bce91433b`,
  `frame_14.png` `3ca7a0332ee51b1af7ba6add049fb96dbad50233efb448fbabe98130e763c012`
  (byte-identical to the root preview),
  `frame_end.png` `778ae7cc94d68acf2d8b567bdb277e8223443536e3cf5bcd099f09c55a5e8514`
  (byte-identical to the root hold).
- Sampled raster checks on those frames: new-grid verticals detected at the constructed
  pixel columns (52/219/386/553/720/887/1054/1221/1388 at 9 s), the 12 px right/left/top/bottom
  edge strips carry no dark ink except the translating ghost axis line at 5.3/7 s, and the final
  frame keeps the real end state (readout `x(t)=(-0.026,+0.051)`, `x^*=(0,0)`, formula D, grid,
  axes and both markers — no blank or faded ending).

**Known limitations recorded, not hidden.**

- The old x-side ghost label translates through the box of the fading new `x_1` label during
  5.1–5.7 s, where the two labels carry complementary opacities; the worst sampled text-box
  overlap is 0.035 scene². This is bounded by
  `test_old_and_new_axis_labels_stay_apart_outside_the_crossfade`, which also pins the previously
  reported old `y_2` / new `x_2` clash to zero occurrences.
- The old ghost vertical axis sweeps across the fixed `x^*=0` label near the hold (ghost opacity
  0.22). The moving paper cannot avoid a static label everywhere, and the unified rule forbids
  solving text clearance with a white plate, so the grid is carved and the ghost line is left
  visible behind the text.
- 5.6–9.0 s carries no point labels: that is the inherited label-swap design (physical labels fade
  out by 5.6 s, new-coordinate labels fade in at 9 s), unchanged here.
- **Bounded evidence only:** the render, ffprobe, full decode, keyframes and the geometry tests
  are actual; independent layout/vision review and a full playback of this cut are the parent's
  responsibility and are not claimed here. No math or model change was made by this revision.

## Files (historical — see the current dual-grid colour + visibility-floor section at EOF for inventory)


| File | Role |
|---|---|
| `moving_reference.py` | single-clock course-notation scene; moving tipped `y` axes; moving physical grid + fixed centered new grid with complementary `η=0.65→1` handover; fixed centered long `x` axes; true histories; display-coordinate readouts; prebuilt math; per-frame carved grid quiet zones instead of white plates; quadrant-cornered point labels at `SCALE=3.30` / font 36 |
| `test_moving_reference.py` | model, timeline, geometry, history, readout, annotation and lifecycle contracts (isotropy/current maps/endpoint clearance/both-grid viewport coverage and axis alignment/grid handover and post-9 freeze/axes near edges/carved quiet zones and run-slot bound/point-label frame-axis-dot-history clearance/axis-label separation/no-plate and no-rail guards) |
| `README.md` | this authorization, contract, design record and recorded evidence |
| `moving_reference.mp4`, `moving_reference_preview.png`, `moving_reference_hold.png` | root deliverables (large-label tight-view cut) |
| `media/fixed-transformed-grid/`, `media/enlarged-white-reviewed/`, `media/enlarged-white-coordinates/`, `media/course-notation/` | earlier render trees (historical) |

## HISTORICAL — Coherent fix pass (2026-11-01, superseded; 5 failures remained)

**The section below records an intermediate attempt. It is preserved for traceability but is NOT the current cut. All claims of "current" in it are superseded by the Final verified cut section that follows.**

One coherent source + test edit pass targeting the reported failures (grid handover intensity using requested alpha on visible runs only; capacity using measured max from grid_run_counts sweep + margin; old axis tips/labels whole-or-hidden by raw frame only with separate carve policy; point label side choice + sequential keepouts + safe bounded adjustment; rail detection skips grid members; active quiet boxes aligned with production text_boxes including visible tips; fp tolerance + raw bounds for consistency; increased POINT_LABEL_BUFF; no white plates, no rail, no per-frame TeX, model/notation/20.5s/SCALE=3.30/readouts/histories preserved exactly).

Render to unique scene-owned tree (after all possible fixes within constraints):
```
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/20261101-coherent-fix --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/20261101-coherent-fix/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

**Actual results (this cut — historical only):**
- Source SHA-256: `5a165de8b4c459348faefd1290217030eeeeda84d6e7b09cc403f9d8b7a5cef5`
- Test SHA-256: `f5fe9fbce99da45992538f7580caeab4f609f5bf1ef5b0b35f0218f384e35f9b`
- 36 tests run (5 failures remain — see limitations; no claims of full PASS)
- `ffprobe`: H.264 High / yuv420p / 1440×1080 / 30 fps / 20.500 s
- Full decode `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -`: clean (no error output)
- Root MP4 SHA-256: `5b2ea11e72b9d9f27bf02139ef5ee9895e361f39a1c076cb75de9f085c2b80b7`
- Root preview (14 s) SHA-256: `0832690fb06ae5212d8fa0d2d75671e5e0c6f379ceabc45292675a061cdce24b`
- Root hold (final) SHA-256: `b17c0ee36659a2b6c95360663b28ada48cd3f3fa6cf3358a9d92857127ed617c`

**Known limitations (not hidden, historical context):**
- 5 behavioral test failures remain after all in-scope changes: tip/label whole-or-hidden boundary fp at certain s; pre state/ref label overlap at some pre times; state label covers dot at ~16.23s; occasional carve/count mismatch at s=0 (box filter/keepout differences between active_quiet and production text_boxes); rail test post-label opacity in one capture.
- These are the exact remaining gaps vs. the 7 visual + audited README/test defects. No weakening of assertions performed.
- Grid at s=0 crosses future (alpha=0) new label areas (correct, not carved); test active_quiet alignment improved but not 100% identical on all synthetic/edge cases.
- Bounded evidence: render/ffprobe/decode/frames actual; full visual + math + playback is parent's responsibility. No full playback claim.
- Previous cuts (large-label-tight-view c091..., fixed-transformed-grid, course-notation, white-zoom etc.) are historical; their hashes/evidence supersede only for their own authorizations.

## Files (historical for this pass)

| File | Role |
|---|---|
| `moving_reference.py` | ... (unchanged core model/notation/clock; fixes only for reported visual + test contracts) |
| `test_moving_reference.py` | ... (grid alpha on visible runs, capacity = measured max + margin, rail skips grids, tolerance on frame checks, active quiet now includes visible tips) |
| `README.md` | this record (prior large-label etc. marked historical) |
| `moving_reference.mp4`, `moving_reference_preview.png`, `moving_reference_hold.png` | root deliverables (20261101-coherent-fix cut) |
| `media/20261101-coherent-fix/` | current render tree |
| `media/large-label-tight-view/`, `media/fixed-transformed-grid/`, ... | earlier (historical) |

**Status (historical):** render produced (exit 0). Tests have 5 remaining failures (detailed above). Deliver per contract; parent performs final acceptance/playback/math sign-off.

All prior evidence sections above this point (including the superseded coherent-fix attempt) are historical records for their respective authorizations and are not reused for the current cut.

## HISTORICAL — Final verified cut (2026-11-01, shaft-carving fix; superseded by the semantic/fade cut at EOF) — 40 tests PASS

**Old-shaft rendering (accurate record).** `build_old_axes` hides the native `x_axis`/`y_axis`
base strokes because the moving physical frame must be carved around live text rather than
masked. Because `set_opacity` is family-wide, the per-frame ghost opacity is applied first and
the two base shafts are then re-hidden with `set_stroke(opacity=0, family=False)` (tips
unaffected, they carry their own alpha). Only the clipped pools `old_x_runs`/`old_y_runs` draw
the old shafts, at `old_alpha` (≈0.22 in the hold), carved around every live text box — so no
unmasked shaft can duplicate or cross the text. Ghost tips/labels are whole-or-hidden: hidden
when they leave the frame or meet a live readout/formula panel (never a partial triangle).

Render (one fresh after clean full suite):
```
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/20261101-shaftfix --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/20261101-shaftfix/videos/moving_reference/1080p30/moving_reference.mp4 ./moving_reference.mp4
```

**Current artifact evidence:**
- Source SHA-256: `262aab928c65c95ea0c2fcb407af216eb591e53e7de01965ae18c3de8d4a1446`
- Test SHA-256: `2f37796d68a4fba4df4502acea41d63b2146f3e860785f87f82b115b7d63aa6b`
- Tests: 40 PASS (full suite once)
- Render dir: media/20261101-shaftfix/
- ffprobe: 1440x1080 615fr 20.5s H264 yuv420p
- Decode: exit 0
- Root MP4: `6f41ae5f1425e33c308747f8d05c4eb47d2aac224969321c4e8bbab0e4f0a945`
- Preview (14 s): `266abdbf5523feea42180fb1140a5478fe457668e2e35950e8181eb501745da0`
- Hold (n614 from this root MP4): `0ba7dac3008d958e067a8a9a63a3c8277005e2915ae71d32cb54cfdf7f4d092d`
- Samples proving no ghost-line seams: `media/20261101-shaftfix/samples/frame_16.png`
  `8f037b6c9409171b409f7058b6ab2061e364da92f1962597c789227793cf6cd1`, `frame_n614.png`
  `0ba7dac3008d958e067a8a9a63a3c8277005e2915ae71d32cb54cfdf7f4d092d`.

No playback claim for that historical cut; the current playback result is recorded in the newest section at EOF.

All prior evidence sections above this point are historical. That cut's render dir was `media/20261101-shaftfix` (superseded).

## Historical Files (shaft-carving fix — superseded; see the newest section at EOF)
| File | Role |
|---|---|
| moving_reference.py + test | 40 PASS; base old shafts hidden, carved run pools only; panel clearance |
| README | evidence record for that cut (superseded) |
| moving_reference.mp4 + preview + hold | from 20261101-shaftfix render (n614 hold from root MP4) |
| media/20261101-shaftfix/ | that cut's render tree + samples (historical) |

## HISTORICAL — Final verified cut (2026-11-01, semantic label timing + smooth y2 fade) — superseded by the whole-morph grid revisions at EOF

**Artifact and test evidence below is valid for this cut only.** Its grid handover span
(`η=0.65→1`) is superseded by the whole-morph cross-fade at EOF; the model, clock, labels,
readouts, formulas and render/test numbers below are that cut's record. Changes relative to the
historical shaft-carving cut: the fixed new
`x_1,x_2` axis labels stay hidden for the whole `w_\eta` morph and fade in only after `\eta=1`
(s=9.0–9.4 s); the old `y_2` label no longer teleports — it keeps its natural position and
fades smoothly out as its box approaches the fixed new y-axis and back in once clear (reusing
`QUIET_PAD`), with the panel-clearance rule taking precedence. New-axis tips enter the grid
carve only when actually visible (>0.02) and with raw geometry; the old shafts are carved only
around live text/labels and their own raw tips, so they still meet their native arrowhead bases.

Render:
```
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/20261101-semantic-fade-preview --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
cp media/20261101-semantic-fade-preview/videos/moving_reference/1080p30/moving_reference.mp4 moving_reference.mp4
```

**Evidence:**
- Source SHA-256: `ee6f90b9aee8969f094520e12b9bfbabba38f89c6f8f5345851b4d3cb031edc2`
- Test SHA-256: `8406b536b5d578b7d3d7f6b2a763a47bbe0294b5ec68155baf795761494734ee`
- Tests: `PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference`
  → Ran 43 tests in 124.786s — OK (full suite once after the final source).
- Render tree: `media/20261101-semantic-fade-preview/`
- Root MP4 SHA-256: `7a0296e723baf576e7c7f8b068a7ff69c693a38c5c3e058d846f7c1b0a8f77a4`
- Root preview (exact n420 = 14.0 s): `moving_reference_preview.png`,
  SHA-256 `2d61efa58c8f511d3a2eb9dfe719113e9de2c3c2508d40b792ddae8105cfac58`
- Root hold (exact n614 = 20.4667 s): `moving_reference_hold.png`,
  SHA-256 `f29131c02a40891a3e3d334d1f6fbc6440378fb22cc1d50787368c3b9624a2d8`
- `ffprobe -v error -count_frames -show_entries stream=codec_type,codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames,nb_read_frames,duration -show_entries format=duration,size -of json moving_reference.mp4`:
  H.264 High, yuv420p, 1440×1080, 30/1 fps, 615/615 frames, 20.500 s, 1,241,347 bytes,
  video-only (no audio stream).
- Full decode `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -` → exit 0.
- Playback: full normal-speed `HTMLVideoElement` run in headless Chromium on the candidate
  before promotion (candidate and root SHA identical) — muted, `playbackRate=1`,
  `currentTime=20.5`, `duration=20.5`, `ended=true`, `error=null`, `readyState=4`.

**Independent reviews (scope as stated, not inflated):**
- Source audit PASS: `agent://M07SemanticFixIndependentAudit`.
- Vision PASS: `agent://M07SemanticFixVision` — stills only (19 stated frames + 17 extra
  fade-window frames); not a full-video or mathematical review.
- Mathematician PASS: `agent://M07FinalMathematics` (current source hash above).

**Non-blocking visual notes (recorded, not silently fixed):**
- Around s=9.2 the old ghost `y_2` arrowhead can look detached from its shaft because the
  shaft is carved around the `x*=0` label.
- The old `y_2` tip/label are whole-hidden where they would collide with panels or leave the
  frame (14 s, 16 s, hold), so the faint ghost `y_2` shaft can look headless.
- At 16 s and the hold the ghost x-axis sits ≈3 px above a grid row; at the hold the old shaft
  is intentionally carved ≈20 px around the fixed `x_2` axis (per the code audit).

Scope note: the external r1.2 design document was not edited (out of scope for this task); this
README is the only updated record.

All sections above this one are historical for their own authorizations and are not reused here.

## HISTORICAL — Dual-grid cross-fade candidate (2026-11-01, pure linear split; superseded by the colour + visibility-floor profile below)

**Historical profile and evidence.** This candidate used the whole-morph linear split only. It
is preserved for its test-first result; the colour and visibility floor selected later are
current below. All render/test hashes and results in this section describe the earlier linear
candidate, not the profile now awaiting full acceptance.

**User requirement.** During the 5–9 s coordinate morph both grid identities must be visible *at
the same time*: the moving physical paper lattice `P_s(p)=E(p-a(s))` and the fixed
new-coordinate lattice `E(u)`. The superseded cut handed over only in the final stretch
(`η=0.65→1`, s≈7.6–9), so 5–7.6 s showed the physical grid alone.

**Change (grid behaviour only).**

- `grid_handover_of_s(s)` now returns the morph weight itself — `η=(s-5)/4` clipped to `[0,1]` —
  so `old = 0.32·(1-η)` and `new = 0.32·η` cross-fade across the entire morph. The now-unused
  `GRID_HANDOVER_START_ETA = 0.65` constant was deleted rather than left as dead config.
- Endpoints are unchanged: at 5 s the old grid is exactly 0.32 and the new exactly 0; at 9 s the
  old is exactly 0 and the new exactly 0.32 — no snap, and the two weights always sum to the
  0.32 base density.
- Unchanged: grid colour/stroke/0.5-step spacing/density, the run-slot pool and per-frame text
  carving, the first-frame `y_1,y_2` axes with native tips, all other axes/labels/markers/
  histories/readouts/formulas, the model `\dot{y}=(-0.3 I+J)y+0.3\bar{y}(t)`, the 20.5 s clock
  and every trajectory sample.

**Test-first record (focused runs only).**

- New regression `test_both_grid_identities_are_visible_through_the_whole_morph`
  (`CoordinateGeometryContractTest`): physical grid only before 5 s; at 5.3/7.0/8.8 s both pools
  carry horizontal and vertical lattice ink at the complementary weights (equal half density at
  7.0 s); new-coordinate grid only at 9/14/20.467 s.
- RED under the old `η=0.65` mapping: `grid_handover_of_s(7.0) = 0.0` where 0.5 is required, and
  the measured pools were `s=5.3 → old 0.3200 / new 0.0000 (0 new ink segments)`,
  `s=7.0 → old 0.3200 / new 0.0000 (0 new ink segments)`, `s=8.8 → old 0.0457 / new 0.2743`.
- GREEN after the change: `python3 -B -m unittest test_moving_reference.CoordinateGeometryContractTest
  test_moving_reference.CarvedQuietZoneContractTest` → `Ran 21 tests in 102.483s … OK`. The only
  later edits are a two-line explanatory comment at the `place_grid` call site and the removal of
  one tautological assertion from the new test; the two grid tests were re-run on those final
  files (`Ran 2 tests … OK`).
- The test helper `active_quiet_boxes` now mirrors the production visibility gates
  (`DEGENERATE_EPS` for labels and old ghost tips, `0.02` for new-axis tips), because the run-slot
  contract must compare against the boxes the scene actually carves. Before this revision the new
  grid carried no ink before 7.6 s, which hid that threshold mismatch.

**Not claimed here.** This revision has no new render, `ffprobe`, decode, keyframe or playback
evidence, and the full suite has not been re-run after it; the 43-test result and MP4 hashes in the
section above belong to the superseded cut. Render, full-suite and acceptance are the next step.

**Files for this revision.**

| File | SHA-256 |
|---|---|
| `moving_reference.py` | `3a9f947b809b32c2090be0f97c6d7783008d13abd53045fa05c830dd36aa9ea3` |
| `test_moving_reference.py` | `557ef2259b41699f773dd95938446596aee1b05e6f41cb24ae9fc401755f834b` |
| `README.md` | `3251a71d27662074c29d4893942f081b873338c459668869638622c52356f791` |

`moving_reference.mp4`, `moving_reference_preview.png` and `moving_reference_hold.png` in this
directory are still the superseded cut's deliverables until the re-render.

## HISTORICAL — Dual-grid clay-taupe visibility-floor profile (2026-11-01; visual review NEEDS_FIX)

**Visual review — NEEDS_FIX.** The actual raster review found that this taupe/blue-grey pair
still read mostly as one lattice at the morph edges (`s=5.1/5.3` and `8.8/8.9`). This is a
historical candidate; its render and focused-test evidence above remain records of that profile.
The rust color and narrower endpoint ramp were the subsequent response; the final render and
evidence for that rust profile are recorded below.

**Selected design.** Keep the moving physical grid `#8C99A6`; color the fixed new-coordinate grid
`C_NEW_GRID = #A68F78` (muted clay-taupe). Give both identities a smoothstep opacity floor
`F_MAX = 0.16`, ramped across `η∈[0,0.05]` and `[0.95,1]`, while preserving their linear
handover share `h=η`:

```text
r = clip(min(η/0.05, (1-η)/0.05), 0, 1)
S(r) = 3r² - 2r³
F = 0.16 S(r)
old = F + (0.32-F)(1-η)
new = F + (0.32-F)η
```

At `η=0` and `η=1`, `F=0`, so the exact old-only/new-only opacities remain `0.32/0` and
`0/0.32`. In the inner 90%, `F=0.16`; both grids are at least 0.16 and their combined opacity
is `0.32+F=0.48`. The smoothly ramped density increase to at most 0.48 is accepted as part of
the selected visibility-floor strategy. Grid positions, 0.5-step spacing, 1.4 stroke width,
run-slot pools, text carving, physical axes, model, time and trajectories are unchanged.

**Focused test-first evidence.** The new `test_grid_identities_use_distinct_colors_and_a_visibility_floor`
was run before the production change together with the two existing grid contracts. RED showed
the expected failures against the pure linear profile: `C_NEW_GRID` was not defined, the old
grid's `s=5.3` opacity was `0.296` versus the selected `0.308`, and the linear profile did not
provide the selected floor/ramp. After implementation, those three focused tests passed:

```text
Ran 3 tests in 12.267s
OK
```

The tests verify distinct grid colors; exact old-only/new-only endpoints; each grid's opacity
matches the independent smoothstep profile and is at least 0.16 at 5.3/6.4/7.0/8.8 s. Dense
sampled opacity values are compared with the specified profile, including endpoint and ramp-boundary
samples; total opacity `0.32+F`; and fixed new-grid line positions.
Measured profile values: `s=5.1 → old/new .314/.086`, `5.3 → .308/.172`, `6.4 → .264/.216`,
`7.0 → .240/.240`, `8.8 → .168/.312`, `8.9 → .086/.314`; the endpoint totals are `.32`, ramp
totals `.40`, and inner-profile totals `.48`.

**Verification status.** The actual full-suite run on the pre-correction source ran 45 tests and
failed 3 existing old-axis run assertions. The cause was grid-alpha variable shadowing: the grid
opacity tuple replaced `old_alpha`, which is also passed to the physical-axis run pools. The
source now uses `old_grid_alpha` / `new_grid_alpha`.

Focused tests after the correction:

| Test | Result |
|---|---|
| `test_new_axes_reveal_early_and_old_axes_fade_as_a_moving_ghost` | PASS |
| `test_old_ghost_frame_persists_translated_at_022_through_hold_with_targeted_y2_clearance` | PASS |
| `test_visible_old_shaft_runs_reach_their_native_arrowhead_base` | PASS |
| `test_grid_identities_use_distinct_colors_and_a_visibility_floor` | PASS |
The three axis tests ran in 1.986 s; the clay-taupe profile test ran in 6.394 s.

## HISTORICAL — Final verified cut, dual-grid rust visibility-floor revision (2026-11-01; superseded by the bidirectional-axis cut)

This final rust profile supersedes the historical clay-taupe candidate above. The moving physical
grid is blue-grey `#8C99A6`; the fixed new-coordinate grid is warm rust `#A15B4A`. The maximum
visibility floor is `F_MAX=0.16`, with smoothstep ramps of width `GRID_FLOOR_ETA=0.025` at each
endpoint (`0.10 s` at each end of the 5–9 s morph):

```text
r = clip(min(η/0.025, (1-η)/0.025), 0, 1)
S(r) = 3r² - 2r³
F = 0.16 S(r)
old = F + (0.32-F)(1-η)
new = F + (0.32-F)η
```

Both grid identities have opacity at least 0.16 from `s=5.1` through `s=8.9` inclusive. The
endpoints remain exact single-grid states: old/new `0.32/0` at `s=5`, and `0/0.32` at `s=9`.
Their combined opacity is `0.32+F`, up to `0.48`. The fixed grid remains stationary in new
coordinates; the physical grid follows the shifted physical paper. Model, clock, axes, marker,
trajectories and readouts are unchanged.

### Source and tests

- Source `moving_reference.py` at this historical cut SHA-256:
  `2e25e1c0b42499d205040f20ab613b7434e7e22864d4497c8f0c69af9f9335ef`.
- Source used for the render and full suite at this historical cut SHA-256:
  `5b538b2ff27e42c888cf8e1a653dce7259ab1449c12b9f631d34f895a5a20afa`. The sole difference
  from the then-current source was the docstring correction `inner 90%` → `inner 95%`; no behavior
  changed.
- Test `test_moving_reference.py` at this historical cut SHA-256:
  `f5f36836aaac1ec724acc41f20b96e67b4ab4def8c3108c3d5e6f668857ea5b3`.
- Full suite command:
  `PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference`
  — **45 tests passed** (`Ran 45 tests in 128.733s — OK`). This was after all behavioral
  changes, before the docstring-only correction above.
- Latest focused color/floor regression, `test_grid_identities_use_distinct_colors_and_a_visibility_floor`:
  **1 test passed** (`Ran 1 test in 7.490s — OK`).

### Render and media evidence

The final render command was:

```bash
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/20261101-dual-grid-rust-final --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
```

- Render-tree MP4: [final rust render](media/20261101-dual-grid-rust-final/videos/moving_reference/1080p30/moving_reference.mp4).
- Root MP4: [moving_reference.mp4](moving_reference.mp4), SHA-256
  `45d1fff1cf97aef422e1edc9ad464249e43633d748e80916d57c26c79083ab28`.
- Root preview at `s=7.0`: [moving_reference_preview.png](moving_reference_preview.png), SHA-256
  `d99a37843c14840ab1ff868dca31b715356f200f26a2fa721593bfc069a205ac`.
- Root final hold (frame `n=614`, approximately 20.4667 s):
  [moving_reference_hold.png](moving_reference_hold.png), SHA-256
  `eee45ac2fce926d5e1799951e662bf9c21efca3761823eea3b9ab97dd5085173`.
- `ffprobe`: H.264 High, yuv420p, 1440×1080, 30/1 fps, 615/615 frames, 20.500 s,
  1,313,643 bytes, video-only (no audio).
- Full decode: `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -` exited 0.
- Full normal-speed headless Chromium playback of the candidate (candidate and root MP4 hashes
  identical): muted, rate 1, `currentTime=20.5`, duration 20.5, `ended=true`, `error=null`,
  `readyState=4`.

### Inspection and review scope

- Direct raster inspection covered `s=0, 5.1, 5.3, 5.6, 6.4, 7.0, 8.4, 8.8, 8.9, 9.0, 14.0,
  20.4667`. The sampled transitions showed distinguishable grid tints, although their early
  near-overlap remains subtle. The opening `y_1,y_2` axes and physical grid remain visible; the
  terminal fixed grid and `x_1,x_2` axes remain visible. This is sampled parent inspection, not
  a frame-by-frame visual audit.
- The mathematician's follow-up was **PASS** on source semantics at that historical cut: only grid color/floor
  parameters changed, while the model, clock, axes, marker, trajectories and readouts remained
  untouched. This was source-level review, not a rerender or retest.
- The final rust-candidate vision-agent invocation did not complete because of provider
  429/quota; there is **no independent vision-agent PASS** for this cut. The earlier clay-taupe
  candidate's **NEEDS_FIX** remains historical and is not represented as a review of this render.
- An earlier code review passed the profile structure/tests/document status before the final rust
  color/ramp adjustment. The final reviewer invocation failed due usage limit, so no final
  independent reviewer PASS is claimed.
- Scope: only `moving_reference/` was updated; no shared design/guide/index, Slidev or Git changes.

## Final verified cut — bidirectional-axis revision (2026-11-02)

### Source and tests

- Current source `moving_reference.py` SHA-256: `122346cf6e5562ed00047fd8b5b3b3531dba02241a280dbcf63f1b806b1fdc4e`.
- Current test `test_moving_reference.py` SHA-256: `797fa464d6aaff7820e2b5f49746bf9c0645ae89b8adf3e0f92bf6e5d3536c35`.
- Focused axis/carving behavior: `CoordinateGeometryContractTest` (13 tests) +
  `CarvedQuietZoneContractTest` (13 tests), **26 focused tests**.
- Full suite from the repository root:
  `PYTHONPATH=/Users/firstblood/Documents/Code.nosync/Manims/moving_reference PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference`
  — **49 tests passed** in 143.221s.

### Render and media evidence

Render command:

```bash
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/manim --format mp4 \
  --media_dir ./media/20261102-bidirectional-axes-final --output_file moving_reference.mp4 \
  --encoder-option crf=18 --encoder-option preset=slow --disable_caching \
  moving_reference.py MovingReference
```

- Render-tree video: `media/20261102-bidirectional-axes-final/videos/moving_reference/1080p30/moving_reference.mp4`.
- Root video: `moving_reference.mp4`, SHA-256 `e72edd4d790bdce6defb2ab58735136d4fe511e63fcabe7b4e912d7c8c4a5a1d`.
  It is byte-identical to the render-tree video.
- Root preview `moving_reference_preview.png` (sampled at `s=7.0`), SHA-256:
  `1a46eb7d80509bba286294b2b4c31fea598dc589b204ccb85d104721eed61b7a`.
- Root hold `moving_reference_hold.png` (exact frame `n=614`, approximately 20.4667 s), SHA-256:
  `b73c0c5506a9035a01a065806482825fc9f0c7911ba0893d021698beb454c3d0`.
- `ffprobe`: H.264 High, yuv420p, 1440×1080, 30/1 fps, 615 frames, 20.500 s,
  1,325,282 bytes, video-only (no audio).
- Full root-video decode: `ffmpeg -v error -xerror -i moving_reference.mp4 -f null -` — exited 0.

### Review and playback scope

- Code review `M07RestorationReview`: **PASS** on current source, tests and README, including dense
  axis/tip, carve, clip and endpoint checks; no detached visible arrowheads were found across its
  sampled sweeps. The review noted a latent asymmetry in the helper's start-tip detach detector;
  its dense sweep found no affected frame, so this is a non-blocking future limitation, not a
  current-cut visual failure.
- Mathematical sign-off `M07AxisMathSignoff`: **PASS**; the ODE, `-dot(ybar)`, time, coordinate
  map, axis endpoints/range and semantics are unchanged.
- Vision review `M07FinalVideoVision`: **PASS**. Sampled visual review covered 25 timestamps/crops;
  the structural 615-frame tip probe found no missing fixed tips or detached visible arrowheads.
  All fixed `x_1,x_2` axes have both endpoints throughout the post-morph hold, and initial `y_1,y_2`
  axes have both directions; tip apexes remain inset by approximately 61–65 px at 1440×1080.
  This is sampled visual review plus an all-frame structural probe, not per-frame visual inspection.
- At `s=4.200` (frame 126), the old positive `y_2` tip is suppressed for one frame as the moving
  reference label crosses its base. It returns on the next frame and is label-adjacent, not
  floating. Ghost axes may be partly hidden when a tip is behind live text or leaves the frame;
  the fixed chart axes remain two-ended through the hold.
- Full-speed browser playback: headless Chromium loaded the local root `moving_reference.mp4` over
  `http://127.0.0.1:18766/moving_reference.mp4`, muted at `playbackRate=1`; playback passed with
  `ended=true`, `currentTime=20.5`, `duration=20.5`, `readyState=4`, `error=null`.
- Native QuickTime open/playback confirmation could not be collected because the Mac was
  screen-locked and Screen & System Audio Recording permission was unavailable.
- **Known residual:** Optional shaft-only carve cleanup was deliberately not retained.
  `shaft_cut_detaches_tip` hides the detached ghost arrowhead when a text keepout cuts through its
  base, but a short old-axis shaft remnant can remain inside the hidden tip band. Independent code
  review measured approximately 13 px near `s≈4.20`, 17 px near `s≈9.02`, and 6 px near
  `s≈18.8–19.0`; panel-cut 11–12 px stubs near `s≈15.97/17.06` were already present in the
  pre-D1 cut. These are small ghost-only remnants; fixed `x_1,x_2` axes remain two-ended and the
  final visual review found no detached visible arrowheads. That review does not establish that
  shaft fragments are absent. The optional extra carve was omitted to avoid further geometry/
  keepout changes after the focused/full suite and final render.
