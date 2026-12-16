# M01 · Hysteresis (Hard nonlinearity)

One video, one knowledge point: **the current input alone does not determine the output — an
internal memory must be kept.** The operator is multivalued; it is *not* a single-valued map
`y = h(u)` and *not* `M_h · sgn(u)`.

| | |
|---|---|
| Scene class | `M01Hysteresis` (`hysteresis/m01_hysteresis.py`) |
| Source status | the source implements the 2026-11-01 unified framing rule — full-frame low-contrast grid, both axes extended out to the frame's inner margin (§7.13) — on top of the hold-to-the-last-frame ending (§7.10), the axis arrowheads (§7.11) and the −0.25 scene-unit composition shift (§7.12). This build was rendered, encoded, decoded, played back once and reviewed: source review PASS, frame-level vision review PASS, and a bounded source-level mathematical final review PASS (`M01MathFinal`: analytic drive / right-continuous thresholds / the single 11 s linear clock / the two `u = 0` records / isotropic mapping / two-frame afterimage that is not an intermediate output). That math verdict covers the source only, not the video. No native-player playback and no dropped-frame instrumentation. |
| Delivered video | `hysteresis/m01_hysteresis.mp4` — 1440×1080, 30 fps, 420 frames, 14.000 s, H.264 / yuv420p, single video stream, no audio track; contains the background grid and the longer axes of §7.13. |
| sha256 (deliverable) | `c9a8c4c178335b929f9a76c1f8210c5b9653d10273199b407ac3eac517cef2a5` |
| sha256 (source / tests) | `m01_hysteresis.py` `42af3b2abf143b60250cb739973e7d137209ac4b297a560741431e5b32abc757`, `test_m01_hysteresis.py` `b093c1bf9f94a829d231762ce3a45adfd3285f8a6006eb2181d485d4593f9edc` |
| Renders | master `hysteresis/media/videos/m01_hysteresis/1080p30/M01Hysteresis.mp4` (intermediate, hash not recorded); preview `hysteresis/media/videos/m01_hysteresis/720p15/M01Hysteresis.mp4`. No re-render after the test-only fix (PROGRESS.md § hysteresis/README.md § 8. Development record) — the MP4 above is still the file the reviews in PROGRESS.md § hysteresis/README.md § 6. Verification looked at |
| Tests | `hysteresis/test_m01_hysteresis.py` — **26 tests (19 behavioural + 7 geometry/mapping), OK, exit code 0** (PROGRESS.md § hysteresis/README.md § 6. Verification) |
| Poster / thumbnail | none — this scene has no root-linked thumbnail and none was created |
| Slidev integration | none — not created, not requested |

---

## 1. Binding contract sources

| Source | What it fixes here |
|---|---|
| `docs/math-targets-20261029/r1.2/hysteresis/设计稿.md` (r1.2 storyboard) | shot list, clock contract, identity colours, the red lines |
| `docs/math-targets-20261029/r1.2/_shared/身份色与时间语法-r1.2.md` (r1.2) | identity colour table, "static opening / hold do not advance the clock". Its white-frame hard reset and its no-word progress track are **superseded by the user's 2026-11-01 unified framing rule** (`ANIMATION_STYLE_GUIDE.md` §2), which is now the default for this film too: no bottom time track, no white/blank ending (§7.1, §7.10), a full-frame low-contrast grid and axes running out near the frame edges (§7.13) |
| `/workspace/manims-brief/math-targets-20261029/MATH-EXPRESSION-DESIGN-MERGED-20261029.md` (external, not in this checkout) | §1 shared math contract, §2 (L1 p35 · M01) — the authoritative mathematical statement |
| `/workspace/manims-brief/review/math-targets-storyboard-r1.2-math-20261029.md` (external, not in this checkout) | mathematician sign-off on the r1.2 storyboard (clock / identity colours accepted) |
| `ANIMATION_STYLE_GUIDE.md` | §2 user defaults (white 2-D, no text by default, complete opening frame, solid state point), the 2026-11-01 unified framing rule and the M01 scene bullets, §3.1–3.3 (math contract, one model-time clock, layout and the grid/arrow geometry detail), §6 acceptance checklist, §7 log entries `M01-20261029-STYLE`, `M01-20261029-HOLDEND`, `M01-20261029-ARROWSHIFT` |
| `M01MathFinal` (Sol, bounded source-level mathematical final review of this build, PROGRESS.md § hysteresis/README.md § 6. Verification) | the analytic drive `u(t) = −2cos t`, right-continuous thresholds at `u = ±b`, the single 11 s linear model clock, the two genuine `u = 0` outputs, the isotropic `to_scene` mapping, and the two-frame afterimage as a marker rather than an intermediate output. **Source only — it does not cover the rendered video** |


Red lines honoured (design稿 §红线):

* the operator is never drawn or described as a single-valued `y = h(u)` or `M_h·sgn(u)`;
* the jump is never a finite-slope slanted edge, and the relay is never a smoothed ellipse/lens
  (it is a closed rectangle plus the two branch extensions);
* the memory band is never drawn as a zero-output dead zone — there is no `y = 0` segment;
* the jump never becomes a ramp that fabricates intermediate output levels;
* no title, formula, subtitle, tick number or sentence ever appears on screen. The only two
  glyphs are the axis names `u` and `y` (allowed by the shared "允许短符号 `u,y`" ruling).

---

## 2. The model

Normalised relay (`b = 1`, `M_h = 1`):

* input drive `u(t) = -2·b·cos(t)`, model time `t ∈ [0, 2π]`;
* internal memory `σ(t) ∈ {-1, +1}`, output `y(t) = M_h·σ(t)`;
* touching the threshold switches, and the output is **right-continuous**.

Closed-form switching rule (the only place the switching times are written down):

```
sigma(t) = +1   for  2*pi/3 <= t < 5*pi/3
sigma(t) = -1   for  t <  2*pi/3   or  t >= 5*pi/3
```

Consequences that must be visible in the rendered frames:

| model time | input `u` | output `y` | event |
|---|---|---|---|
| `t = 0` | `-2b` | `-M_h` | start on the lower branch, left of the relay |
| `t = π/2` | `0` | `-M_h` | first visit of `u = 0` (lower branch) |
| `t = 2π/3` | `+b` | `+M_h` | **instantaneous jump up** at the right threshold edge |
| `t = π` | `+2b` | `+M_h` | the input reaches its maximum while the output stays saturated |
| `t = 3π/2` | `0` | `+M_h` | second visit of `u = 0` (upper branch) — same input, other output |
| `t = 5π/3` | `-b` | `-M_h` | **instantaneous jump down** at the left threshold edge |
| `t = 2π` | `-2b` | `-M_h` | end state, back on the lower branch |

Invariants: `y ∈ {+M_h, -M_h}` at every instant; the output never takes a value strictly between
`-M_h` and `+M_h`; the jump is instantaneous (the point teleports between two adjacent frames),
never a sweep of intermediate levels.

The model functions are pure and live at module level in `m01_hysteresis.py`, so the test module
imports them instead of re-implementing them:
`u_of_t(t)`, `sigma_of_t(t)`, `y_of_t(t)`, `t_of_s(s)`, `s_of_t(t)`, `to_scene(u, y)`.

---

## 3. Clock contract (video second `s` ↔ model time `t`)

```
t(s) = 0                       for s in [0.0, 1.5]      static opening, clock frozen
t(s) = 2*pi*(s - 1.5)/11       for s in [1.5, 12.5]     strictly linear motion
t(s) = 2*pi                    for s in [12.5, 14.0]     hold to the last frame, clock frozen
```

| video second | frame @30 fps | model time | on screen |
|---|---|---|---|
| 0.000 | 0 | `t = 0` | complete opening composition: full-frame background grid (§7.13), axes + `u`/`y` with an arrowhead on each positive end (§7.11, axes extended to the frame margin in §7.13), whole composition 0.25 scene units below centre (§7.12), solid relay rectangle with its two branch extensions, state point at `(u,y) = (-2b, -M_h)` |
| 1.500 | 45 | `t = 0` | motion starts |
| 4.250 | 127–128 | `t = π/2` | first visit of `u = 0` on the lower branch (`y = -M_h`) |
| 5.167 | **155** | `t = 2π/3` | **jump up** at `u = +b`: frame 154 shows the point on the lower branch, frame 155 shows it already on the upper branch, vertical right edge flashing |
| 7.000 | 210 | `t = π` | input at `u = +2b`, output still `+M_h` |
| 9.700–9.800 | 291–294 | `t = 3π/2` | second visit of `u = 0` on the upper branch; **both** hollow records at `u = 0` fade in together, symmetric about `s = 9.75` |
| 10.667 | **320** | `t = 5π/3` | **jump down** at `u = -b`: frame 319 on the upper branch, frame 320 already on the lower branch, vertical left edge flashing |
| 12.500 | 375 | `t = 2π` | hold begins: end state `u = -2b, y = -M_h`, both record markers visible |
| 14.000 | 419 | `t = 2π` | **last frame**: the hold has simply continued — same relay, same point on the lower branch, both records visible, no white reset |

The single `ValueTracker` holding the model time is animated `0 → 2π` with `run_time = 11` and
`rate_func = linear`; the state point, the jump afterimage and the record markers all read that
one tracker. The static opening and the hold do not advance it. The closing image is the end
state held to the last frame — the 2026-11-01 default of no blank closing frame (§7.10).

---

## 4. Colours and drawing parameters

| element | colour | line type / size |
|---|---|---|
| background | `#FFFFFF` | flat white |
| axes (`u`, `y`) | `#333333` | solid, `stroke_width` 3.0; a filled triangular arrowhead on the **positive** end of each axis (`AXIS_TIP_LENGTH` = `AXIS_TIP_WIDTH` = 0.35 scene units ≈ 35 px), apex on the axis end point |
| relay rectangle **and** branch extensions (the vertical edges are the threshold levels) | `#8C99A6` | solid, `stroke_width` 4.0 |
| state point | `#C026A7` | filled disc, radius 0.16 |
| jump afterimage (vertical edge flash) | `#C026A7` | solid vertical line, `stroke_width` 7.0, opacity 0.45, on for exactly 2 master frames from the jump frame |
| `u = 0` record markers | `#C026A7` | two hollow circles, radius 0.24, `stroke_width` 3.0, unfilled, opacity 0.55, fading in together |
| axis labels `u`, `y` | `#333333` | `Text`, `font_size` 52, italic; `u` above the right axis end (`U_LABEL_OFFSET = 0.34` scene units), `y` right of the top axis end (`Y_LABEL_OFFSET = 0.42` scene units, so the glyph clears the up-arrowhead) |
| background grid (§7.13) | `#DFE4E7` | one `Line` per model multiple of `GRID_STEP = 0.5` model unit (= 1.4 scene units ≈ 142 px), `stroke_width` 1.0, solid, drawn under everything; vertical lines span the full frame height, horizontal lines the full width |

Scene scale: `SCALE = 2.8` scene units per model unit, **the same factor in `u` and `y`** (no
anisotropic stretch). Under the 2026-11-01 unified framing rule the axes now run out to the
frame's inner margin (§7.13): `u`-axis from `u = -2.40` to `+2.40` (scene `x = ±6.72`, 0.391
units ≈ 40 px to the left and right frame edge) and `y`-axis from `y = -1.70` to `+1.75`
(scene `y = -5.01` … `+4.65` after the vertical offset; 0.323 units ≈ 33 px below and 0.683
units ≈ 69 px above the frame edge). The subject keeps its size: the closed relay rectangle
measures 566 × 566 px on the delivered frame (`M01FrameVision`, PROGRESS.md § hysteresis/README.md § 6. Verification), and its two branch
extensions stretch the drawing to 1134 px wide (78.8 % of the frame width); the axes are now
1361 px (`u`) and 978 px (`y`) long, the state disc is 32 px across and each hollow record
49 px across. The
scene draws **no bottom time track and no progress dot** — that is the 2026-11-01 default, not a
scene exception (§7.1). `LaTeX` is not installed in this environment, so the labels are Pango
`Text`, not `MathTex`.

Vertical placement (§7.12): the model origin is **not** at the frame centre. `to_scene` adds
`SCENE_Y_OFFSET = -0.25` scene units, so the whole composition — axes, arrowheads, labels,
grid, relay, state point, afterimage and records — sits 0.25 units (≈ 25 px) below centre.
Read-only bounding-box probe of the current source (mobjects built, nothing rendered), in scene
units inside a frame of half-width 7.111 and half-height 5.333: `u`-axis at `y = -0.25` (ink
`y ∈ [-0.425, -0.075]` including the tip's width), `y`-axis ink `y ∈ [-5.01, +4.65]`, lowest ink
`y = -5.01` (0.323 units ≈ 33 px free below, plus half a stroke), highest ink the `y` label at
`y = +4.885` (0.448 units ≈ 45 px free above). Nothing is clipped. Sizes, aspect ratio and every
model-space relation are unchanged: the relay still spans `u = ±2b`, `y = ±M_h`, the thresholds
stay at `u = ±b`.

Axis arrowheads (§7.11): `Line.add_tip` places the tip apex exactly on the axis end point and
shortens the shaft to the tip base, so the drawn extent is exactly `U_AXIS_RANGE` /
`Y_AXIS_RANGE`: the `u`-axis ends at `u = +2.40` (scene `x = +6.72`), the `y`-axis at
`y = +1.75` (scene `y = +4.65`). Each tip is a filled `ArrowTriangleFilledTip` in `#333333`
(no stroke) measuring 0.35 × 0.35 scene units = 35.4 × 35.4 px, with its base at scene
`x = +6.37` (`u = +2.275`) / `y = +4.30` (`y = +1.625`); the negative ends carry no tip. Label
ink from the same read-only probe: `u` at `x ∈ [+6.564, +6.876]` (0.235 units ≈ 24 px inside the
right edge), `y ∈ [-0.074, +0.254]`; `y` at `x ∈ [+0.257, +0.583]`, `y ∈ [+4.415, +4.885]`
(0.448 units ≈ 45 px inside the top edge). The `y` glyph's leftmost ink is 0.082 scene units
(≈ 8 px) right of the tip's rightmost corner — the anchor was moved from 0.34 to
`Y_LABEL_OFFSET = 0.42` for exactly that separation. Under the `u` glyph the tip's upper edge is
only 0.078 above the axis line where the glyph starts, i.e. ≈ 10 px of real vertical clearance;
that relation is unchanged from the approved earlier build (the glyph and that tip corner are
0.0009 apart in raw bounding boxes, but the corner sits 0.19 units left of the glyph's first ink
column, where the tip has already tapered by ~0.10 units).

Background grid (§7.13): `GRID_STEP = 0.5` model unit through the same `to_scene` mapping, so
the lattice is 1.4 scene units (≈ 142 px) in both directions; the lattice positions inside the
frame are `u ∈ {-2.5, …, 2.5}` and `y ∈ {-1.5, …, 1.5}`, minus the two lines at `u = 0` /
`y = 0`, which are left to the axes that sit exactly on them — 10 vertical and 6 horizontal
lines. Vertical lines run `y ∈ [-5.333, +5.333]`, horizontal lines `x ∈ [-7.111, +7.111]` —
flush with all four frame edges. The vertical line nearest the `u` glyph (`u = +2.5`) is split
around that glyph's bounding box expanded by `GRID_LABEL_CLEARANCE = 0.18` scene units, so the
grid is 17 line segments in total; no opaque backing plate is drawn. Grid colour `#DFE4E7`,
`stroke_width` 1.0. Measured on the delivered frame (`M01FrameVision`, PROGRESS.md § hysteresis/README.md § 6. Verification): visible pitch
141.8 px in both directions, grid luminance 244.7–246.0 on white 255.

---

## 5. Render commands (exact)

From `hysteresis/` in this checkout. The environment is the project conda install — Manim
Community 0.22.0, with `manim` and `python3` both resolving to `/opt/miniconda3/bin`. No
virtualenv and no `.manim-env.sh` are involved.

Tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest test_m01_hysteresis -v
```

Preview only — fast iteration, **not** the deliverable:

```bash
M01_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 manim --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis
```

Final deliverable:

```bash
PYTHONDONTWRITEBYTECODE=1 manim --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis
```

Re-encode to the delivered file (H.264 / yuv420p / crf 18 / preset slow / no audio):

```bash
ffmpeg -y -i media/videos/m01_hysteresis/1080p30/M01Hysteresis.mp4 \
       -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart \
       m01_hysteresis.mp4
```

The module-level `config` pin (1440×1080@30, 4:3 with `frame_width = 14.2222…`,
`frame_height = 10.6666…`) overrides `-qh`/`-ql`; the `M01_PREVIEW=1` switch is the only way to
get the small preview. `config.media_dir` points inside this directory.

---


## 7. Known deliberate choices / deviations

1. **No bottom time track (now the 2026-11-01 default, no longer a scene exception).** The r1.2
   time grammar `身份色与时间语法-r1.2.md` §2 specified a no-word time track with a small
   progress dot. The user's 2026-11-01 unified framing rule (`ANIMATION_STYLE_GUIDE.md` §2)
   removed that track for every new or re-cut film, so the track, its start tick, its end cap and
   the progress dot are deleted together with their constants, builder and updater — here as
   everywhere else. The main composition is unchanged by that removal (no repositioning, no
   rescaling of axes, relay or state point), and the frame carries no bottom track and no
   progress dot. The clock is still readable from the motion itself and from the fixed
   1.5 s / 11 s / 1.5 s shot structure.
2. **Two-frame vertical afterimage.** The design稿 allows a 1–2 frame afterimage so the
   instantaneous jump stays legible. Here the *exact* vertical threshold edge (`u = ±b`,
   `y = -M_h … +M_h`) is flashed in the state colour `#C026A7` at opacity 0.45 for exactly two
   master frames, counted from the frame that already shows the jump (155–156 and 320–321 at
   30 fps). The on/off decision is quantised to the master frame index, so it needs no time
   tolerance. The afterimage is always exactly vertical, always at the edge position, and never
   an interpolated or moving dot — the jump itself remains a teleport between two frames.
3. **The solid relay edges double as the threshold levels.** The vertical edges of the rectangle
   *are* the switching thresholds `u = ±b`, so one solid object carries both meanings (relay edge
   + threshold) and no extra threshold line is drawn on top of it. There is no separate grey
   threshold overlay.
4. **Hollow `u = 0` record markers.** At the second visit of `u = 0` (`t = 3π/2`) two unfilled,
   semi-transparent `#C026A7` circles (radius 0.24) fade in, one at `(0, -M_h)` and one at
   `(0, +M_h)` — the two output values recorded at the *same* input, stacked on the same
   vertical line `u = 0`. They are **records of two real visits of this run** (the multivalued
   nature of the operator), not a prediction, not an average, and not a dead zone. Both share
   one fade window centred on `s = 9.75` (9.700–9.800), so they appear in lockstep, stay visible
   through the hold — to the very last frame, since there is no white reset (§7.10). Each ring
   encloses the state disc on the frame where the point sits on it (ring inner edge ≈ 0.225 scene
   units, disc radius 0.16), so the record never hides the point.
5. **Upper branch extended to `u = +2b` (deviation from the frozen drawing text).** The frozen
   visual text draws the upper branch from `u = -b` to `u = +b` only. The drive reaches
   `u = +2b` at `t = π` while the output stays at `+M_h` (the relay is saturated there), so
   drawing the upper branch only as far as `+b` would leave the live state point visibly off the
   drawn curve and would misrepresent the operator. The branch is therefore drawn from `u = -b`
   to `u = +2b`, exactly mirroring the lower branch, which is drawn from `u = -2b` to `u = +b`
   as specified. The rectangle `[-b, b] × [-M_h, M_h]` still reads as a complete closed
   rectangle, and no red line is affected.
6. **Preview resolution 960×720@15 instead of 960×540@15.** The preview switch changes only
   pixel size and frame rate, but keeps the 4:3 aspect ratio so the preview frames the scene
   exactly like the master; a 16:9 preview would crop the bottom of the frame.
7. **Machine-precision snap confined to the render updater.** The pure model function
   `sigma_of_t(t)` implements exact comparisons (`t >= T_SWITCH_UP and t < T_SWITCH_DOWN`).
   Only `update_state_point` snaps the incoming tracker time using `RENDER_ULP_SNAP`, which is
   2 ULPs at the down-switch value and ~4 ULPs at the up-switch value due to different float
   spacing; the ValueTracker at 30 fps can land ~1 ULP below on the nominal switch frame. The
   snap is confined to rendering, never model semantics. The afterimage needs no tolerance at
   all: its window is quantised to the master frame index. The mathematical contract and all
   behavioural tests use strict thresholds; 5e-10 pre-switch values are required to stay on the
   old state. (Old 1e-9 global guard removed.)
8. **No title, formula or sentence.** The two axis names `u` and `y` are the only glyphs; the
   knowledge point is carried by the geometry and the path, as the shared "默认无字" ruling and
   the M01 red lines require.
9. **Solid relay, larger subject, heavier marks (approved restyle).** The user approved a styling
   pass on this scene: the relay outline and its two branch extensions are drawn as **solid**
   lines instead of dashes (the r1.2 storyboard says 虚线), the axes and the relay are thicker,
   the state disc, the hollow records and the two axis labels are larger, and the whole subject
   is enlarged inside the same 4:3 frame while the axis surplus is shortened. Geometry stays in
   exact model coordinates (`u = -2b … +2b`, `y = ±M_h`, thresholds at `u = ±b`) and the same
   `SCALE` applies to `u` and `y`, so nothing is stretched. The clock, the shot lengths, the
   two-frame afterimage and the record fade window are unchanged by that restyle. (The ending was
   later changed from the white reset to a hold to the last frame — a separate, also approved
   change, §7.10.) The relay colour stays the frozen identity `#8C99A6`; it is not darkened, so
   the solid rectangle still reads as the operator and not as a second pair of axes.
10. **No white-frame ending (now the 2026-11-01 default, no longer a scene exception).** The r1.2
    storyboard and the shared time grammar end the film with a pure-white hard reset from
    `s = 13.5` to `14.0`. The user rejected that ending and later made "no blank/white closing
    frame" global (`ANIMATION_STYLE_GUIDE.md` §2): the closing image must stay the scene.
    `HOLD_S` is therefore `1.5` s, the hold runs `12.5 → 14.0`, and `WHITE_S`, the
    `self.remove(*self.mobjects)` reset and their comments are deleted; the final frame (419)
    shows the end state — point back on the lower branch at `(u, y) = (-2b, -M_h)`, both
    `u = 0` records visible. Nothing else changes: the model, the `t(s)` map, the motion segment
    `1.5 → 12.5` (linear, `run_time = 11`), the 420-frame / 14.000 s envelope, the afterimage
    windows and all geometry/style parameters are untouched, and the frame still carries no
    bottom track. The clock simply stays frozen at `t = 2π` for 1.5 s instead of 1.0 s + 0.5 s of
    white.

11. **Axis arrowheads on the positive ends (approved, then extended in §7.13).** The user asked
    for an arrowhead at the right end of the `u`-axis and at the top end of the `y`-axis, with
    the rest of the frame unchanged and no new text. The two axis `Line`s therefore call the
    native `Line.add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH)`; the default
    `ArrowTriangleFilledTip` is used, so each tip is a filled triangle in the axis colour
    `#333333` with no stroke. `add_tip` puts the apex exactly on the line's end point and
    shortens the shaft to the tip base, so the arrow grows **inward** and the drawn extent stays
    exactly what `U_AXIS_RANGE` / `Y_AXIS_RANGE` say — since §7.13 that is `u = +2.40`
    (scene `x = +6.72`) and `y = +1.75` (scene `y = +4.65`), 1361 px / 978 px long, still
    `stroke_width` 3.0, with only the shaft's positive end pulled back by 0.35 scene units. The
    negative ends stay plain. `AXIS_TIP_LENGTH` and `AXIS_TIP_WIDTH` are both 0.35 scene units
    ≈ 35 px, the Manim default arrow-tip size, chosen so the head reads clearly against the 3.0
    axis, the 4.0 relay and the 52 pt labels. No text, tick, legend or track is added.

12. **Whole composition shifted down 0.25 scene units (approved).** The user asked to shrink the
    **bottom** whitespace a little. Before this change the drawing had ≈ 1.27 scene units
    (≈ 129 px) of free space below it and ≈ 1.04 units above, because the top is occupied by the
    `y` arrowhead and its label. Rather than move individual objects, one constant
    `SCENE_Y_OFFSET = -0.25` is added inside `to_scene`, which **every** drawn element already
    goes through — the axes and their tips, both labels, the grid, the relay, the state point,
    the jump afterimage and the record circles — so the whole composition drops by the same 0.25
    units (≈ 25 px, ~2.4 % of the frame height) and nothing shifts relative to anything else.
    Sizes, the uniform `SCALE`, the model-space geometry, the clock, the ending and every
    stroke/size constant are unchanged; only the vertical placement differs, and the shift is
    applied in the mapping rather than by moving a finished group, so the three updaters (state
    point, afterimage, records) stay consistent with the static objects by construction.
    **Historical measurement of the previous build** (read-only bounding-box probe, before
    §7.13): lowest ink `y = -4.310`, highest ink `y = +4.045`, against frame half-height 5.333 —
    ≈ 1.02 units below and ≈ 1.29 above. The current source's probe values after the §7.13 axis
    extension are in §4 (lowest ink `y = -5.01`, highest `y = +4.885`); the offset constant
    itself is unchanged.

13. **Full-frame grid and axes out to the frame margin (2026-11-01 unified rule).** Two of the
    four clauses of `ANIMATION_STYLE_GUIDE.md` §2 are implemented here: (a) a low-contrast
    coordinate grid at `GRID_STEP = 0.5` **model** unit, drawn through the same `to_scene`
    mapping as every other object, so the lattice is 1.4 scene units (≈ 142 px) in both
    directions, and running flush to all four frame edges (vertical lines span the full frame
    height, horizontal lines the full width); the two lattice lines at `u = 0` / `y = 0` are
    left to the axes, which sit exactly on them and are drawn on top. The one lattice line that
    would cross the `u` glyph is split around that glyph's own bounding box expanded by
    `GRID_LABEL_CLEARANCE = 0.18` scene units (≈ 18 px); no opaque backing plate is used, so the
    grid reads as the background rather than as a panel edge. Because the branches sit at
    `y = ±M_h` and the relay edges at `u = ±b`, those lattice lines are hidden under the relay
    stroke where the operator is drawn and continue faintly beyond it — ordinary lattice
    behaviour, not extra threshold or branch lines. Colour `#DFE4E7`, `stroke_width` 1.0,
    `z_index` −1. (b) Both axes extended out to the frame's inner margin:
    `u ∈ [-2.40, +2.40]` (scene `x = ±6.72`, 0.391 units ≈ 40 px to each side edge) and
    `y ∈ [-1.70, +1.75]` (scene `y = -5.01 … +4.65`, 0.323 units ≈ 33 px below and 0.683 units
    ≈ 69 px above), with the native tips unchanged in size and fully inside the frame. The `y`
    label anchor moved from 0.34 to `Y_LABEL_OFFSET = 0.42` scene units so the now higher
    arrowhead no longer grazes the glyph (≈ 8 px clearance to its rightmost corner); the `u`
    label keeps `U_LABEL_OFFSET = 0.34`. Unchanged: the uniform `SCALE = 2.8`, the relay
    rectangle and branch extensions, the state disc, the records, the afterimage, colours,
    stroke widths, label size, the model, the clock, the shot lengths and `SCENE_Y_OFFSET`. The
    values above are read-only bounding-box / geometry probes of the source; the rendered build
    (PROGRESS.md § hysteresis/README.md § 6. Verification) confirms them at the pixel level — visible lattice pitch 141.8 px in both directions,
    `u` tip 40 px from the right edge, `y` tip 69 px from the top, `u` glyph 24 px inside the
    right edge, `y` glyph 45 px below the top, relay rectangle 566 × 566 px, grid luminance
    244.7–246.0 on white 255.
