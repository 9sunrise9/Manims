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
`PYTHONPATH=~/Documents/Code.nosync/Manims/moving_reference PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference`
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

## Final verified cut — bidirectional-axis revision (2026-11-02)

### Source and tests

- Current source `moving_reference.py` SHA-256: `f0eb43612c45eb8a3efa7361a03d5fe84f409e6d7635df4785d98dc610ae197c`.
- Current test `test_moving_reference.py` SHA-256: `797fa464d6aaff7820e2b5f49746bf9c0645ae89b8adf3e0f92bf6e5d3536c35`.
- Focused axis/carving behavior: `CoordinateGeometryContractTest` (13 tests) +
  `CarvedQuietZoneContractTest` (13 tests), **26 focused tests**.
- Full suite from the repository root:
  `PYTHONPATH=~/Documents/Code.nosync/Manims/moving_reference PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m unittest test_moving_reference`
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
