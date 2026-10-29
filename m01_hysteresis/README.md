# M01 · Hysteresis (Hard nonlinearity)

One video, one knowledge point: **the current input alone does not determine the output — an
internal memory must be kept.** The operator is multivalued; it is *not* a single-valued map
`y = h(u)` and *not* `M_h · sgn(u)`.

| | |
|---|---|
| Scene class | `M01Hysteresis` (`m01_hysteresis/m01_hysteresis.py`) |
| Deliverable video | `m01_hysteresis/m01_hysteresis.mp4` — 1440×1080, 30 fps, 420 frames, 14.000 s, H.264 High / yuv420p, no audio track |
| sha256 (deliverable) | `7c0480dc1c9e14bcf0f399256c2aaa869eea2e60c750c51ba92939adca173260` |
| Intermediate render | `m01_hysteresis/media/videos/m01_hysteresis/1080p30/M01Hysteresis.mp4` (sha256 `0cdd3f7b043e3c856e2757a534ca20e94efcb6fc9b2d692e5a203502345a29cc`) |
| Preview render (corrected source) | `media/videos/m01_hysteresis/720p15/M01Hysteresis.mp4` — 960×720@15 fps, 209 frames, 13.933333 s (low-res preview only; final deliverable verified separately at 1440×1080@30 fps, 420 frames) |
| Tests | `m01_hysteresis/test_m01_hysteresis.py` (`python -m unittest test_m01_hysteresis -v`) |
| Slidev integration | none — not created, not requested |

---

## 1. Binding contract sources

| Source | What it fixes here |
|---|---|
| `/workspace/manims-brief/math-targets-20261029/m01_hysteresis/设计稿.md` (r1.2 storyboard) | shot list, clock contract, identity colours, the red lines |
| `/workspace/manims-brief/math-targets-20261029/_shared/身份色与时间语法-r1.2.md` (r1.2) | identity colour table, the no-word time track, the white-frame hard reset, "static opening / hold do not advance the clock" |
| `/workspace/manims-brief/math-targets-20261029/MATH-EXPRESSION-DESIGN-MERGED-20261029.md` | §1 shared math contract, §2 (L1 p35 · M01) — the authoritative mathematical statement |
| `/workspace/manims-brief/review/math-targets-storyboard-r1.2-math-20261029.md` | mathematician sign-off on the r1.2 storyboard (clock / identity colours accepted) |
| `ANIMATION_STYLE_GUIDE.md` | §2 user defaults (white 2-D, no text by default, complete opening frame, solid state point), §3.1–3.3 (math contract, one model-time clock, layout), §6 acceptance checklist |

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
t(s) = 2*pi                    for s in [12.5, 14.0]     hold + white frame, clock frozen
```

| video second | frame @30 fps | model time | on screen |
|---|---|---|---|
| 0.000 | 0 | `t = 0` | complete opening composition: axes + `u`/`y`, dashed relay, state point at `(u,y) = (-2b, -M_h)`, no-word time track with the progress dot at its left end |
| 1.500 | 45 | `t = 0` | motion starts, progress dot starts moving |
| 4.250 | 127–128 | `t = π/2` | first visit of `u = 0` on the lower branch (`y = -M_h`) |
| 5.167 | **155** | `t = 2π/3` | **jump up** at `u = +b`: frame 154 shows the point on the lower branch, frame 155 shows it already on the upper branch, vertical right edge flashing |
| 7.000 | 210 | `t = π` | input at `u = +2b`, output still `+M_h` |
| 9.733–9.767 | 292–293 | `t = 3π/2` | second visit of `u = 0` on the upper branch; the hollow record pair at `u = 0` fades in |
| 10.667 | **320** | `t = 5π/3` | **jump down** at `u = -b`: frame 319 on the upper branch, frame 320 already on the lower branch, vertical left edge flashing |
| 12.500 | 375 | `t = 2π` | hold begins: end state `u = -2b, y = -M_h`, progress dot at the right end, both record markers visible |
| 13.500 | 405 | `t = 2π` | pure-white hard reset (every mobject removed instantly, no fade) |
| 14.000 | 419 | `t = 2π` | last white frame |

The single `ValueTracker` holding the model time is animated `0 → 2π` with `run_time = 11` and
`rate_func = linear`; the state point, the time-track progress dot, the jump afterimage and the
record markers all read that one tracker. The static opening and the hold do not advance it.

---

## 4. Colours and drawing parameters

| element | colour | line type / size |
|---|---|---|
| background | `#FFFFFF` | flat white |
| axes (`u`, `y`) and the time track | `#333333` | solid, `stroke_width` 2.0 (axes) / 1.2 (track) |
| relay branches **and** threshold edges | `#8C99A6` | dashed, `stroke_width` 2.6, dash 0.24 / gap ratio 0.45 |
| state point | `#C026A7` | filled disc, radius 0.10 |
| time-track progress dot | `#C026A7` | filled disc, radius 0.075 |
| jump afterimage (vertical edge flash) | `#C026A7` | solid vertical line, `stroke_width` 5.0, opacity 0.45 |
| `u = 0` record markers | `#C026A7` | hollow circle, radius 0.16, `stroke_width` 2.5, unfilled, opacity 0.55 |
| axis labels `u`, `y` | `#333333` | `Text`, `font_size` 32, italic |

Scene scale: `SCALE = 2.2` scene units per model unit, origin at the frame centre; `u`-axis from
`u = -2.8` to `+2.8`, `y`-axis from `y = -1.9` to `+1.9`; the no-word time track sits at
`y = -4.7` scene units and spans the same width as the `u`-axis. `LaTeX` is not installed in this
environment, so the labels are Pango `Text`, not `MathTex`.

---

## 5. Render commands (exact)

From `/workspace/manims-wt/math-targets-m01-m03/m01_hysteresis`:

```bash
export PATH=/workspace/.venvs/manim/bin:$PATH
source ../.manim-env.sh
```

Preview only — fast iteration, **not** the deliverable:

```bash
M01_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 manim -ql --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis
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

## 6. Verification actually performed

* `python -m unittest test_m01_hysteresis -v` → **14 tests, OK, exit code 0** (right-continuity at
  both switches with exact thresholds in `sigma_of_t`, 5e-10 pre-switch values remain on the old
  state, two-valued output on a 20 001-sample grid, no `y = 0`, the two `u = 0` visits giving
  `∓M_h`, the same input reached on both branches giving two outputs, the clock map and its
  freezing outside the motion segment).
* `manim --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis` → exit code 0.
* `ffmpeg -y -i .../M01Hysteresis.mp4 -c:v libx264 ... m01_hysteresis.mp4` → exit 0 (re-encode).
* `ffprobe` on `m01_hysteresis.mp4`: `h264` / High / `yuv420p`, `1440×1080`, `30/1` fps,
  `duration=14.000000`, `nb_read_frames=420`.
* Preview (from corrected source, low-res only): `M01_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 manim -ql --format mp4 --media_dir ./media m01_hysteresis.py M01Hysteresis` → exit code 0.
* `ffprobe` on `media/videos/m01_hysteresis/720p15/M01Hysteresis.mp4`: 960×720, 15/1 fps, 209 frames, duration 13.933333 s. (Short by one frame due to lower-fps Manim bookkeeping; this is preview only — final deliverable remains the separately verified 1440×1080@30 fps, 420 frames, 14.000000 s.)
* Frame extraction and visual inspection of frames 0, 44, 154, 155, 157, 292, 293, 319, 320,
  322, 374, 375, 404, 405, 419 (all inspected):
  * frame 0 already shows the complete composition (axes, labels, dashed relay, state point at
    the start, time track) — no fade-in sequence;
  * frame 154: point on the lower branch, no flash; frame 155: point already on the upper branch
    at `u = +b` with the right vertical edge flashing — the transition is a teleport, no slanted
    edge, no intermediate level;
  * frames 319/320: the same downward, point already back on the lower branch at frame 320;
  * frames 292–296: the hollow record pair appears at `u = 0` (both outputs on the same
    vertical line) and persists through the hold;
  * frame 404 still shows the scene; frames 405…419 are pure white (0 non-white pixels).
* A pixel-level sweep of all 420 frames: the detected state-point position matches the
  closed-form `u(t), y(t)` to within 3 px on every frame where the flash does not overlap the
  point, and the point is never between the two branches (no intermediate output level).
* The jump afterimage was measured to be on for exactly three frames after each switch
  (155–157 and 320–322) and off on every other frame.

These checks cover the rendered frames; they are not a proof of the underlying mathematics
(that remains with the mathematician), and no visual review of the whole playback was performed
beyond the sampled key frames.

---

## 7. Known deliberate choices / deviations

1. **Three-frame vertical afterimage.** The design稿 allows a 1–2 frame afterimage so the
   instantaneous jump is legible. Here the *exact* vertical threshold edge (`u = ±b`,
   `y = -M_h … +M_h`) is flashed in the state colour `#C026A7` at opacity 0.45 for three frames
   after each switch. It is always exactly vertical, always at the edge position, and never an
   interpolated or moving dot — the jump itself remains a teleport between two frames.
2. **The dashed relay edges double as the threshold levels.** The vertical edges of the
   rectangle *are* the switching thresholds `u = ±b`, so one dashed object carries both meanings
   (relay edge + threshold) and no extra threshold line is drawn on top of it. There is no
   separate grey threshold overlay.
3. **Hollow `u = 0` record markers.** At the second visit of `u = 0` (`t = 3π/2`) two unfilled,
   semi-transparent `#C026A7` circles (radius 0.16) fade in, one at `(0, -M_h)` and one at
   `(0, +M_h)` — the two output values recorded at the *same* input, stacked on the same
   vertical line `u = 0`. They are **records of two real visits of this run** (the multivalued
   nature of the operator), not a prediction, not an average, and not a dead zone. Both stay
   visible through the hold and disappear with the white frame.
4. **Upper branch extended to `u = +2b` (deviation from the frozen drawing text).** The frozen
   visual text draws the upper branch from `u = -b` to `u = +b` only. The drive reaches
   `u = +2b` at `t = π` while the output stays at `+M_h` (the relay is saturated there), so
   drawing the upper branch only as far as `+b` would leave the live state point visibly off the
   drawn curve and would misrepresent the operator. The branch is therefore drawn from `u = -b`
   to `u = +2b`, exactly mirroring the lower branch, which is drawn from `u = -2b` to `u = +b`
   as specified. The rectangle `[-b, b] × [-M_h, M_h]` still reads as a complete closed
   rectangle, and no red line is affected.
5. **Preview resolution 960×720@15 instead of 960×540@15.** The preview switch changes only
   pixel size and frame rate, but keeps the 4:3 aspect ratio so the preview frames the scene
   exactly like the master; at 16:9 the bottom time track would be cropped out of the preview.
6. **Machine-precision snap confined to render updater.** The pure model function
   `sigma_of_t(t)` implements exact comparisons (`t >= T_SWITCH_UP and t < T_SWITCH_DOWN`).
   Only `update_state_point` (and derived flash timing) snaps the incoming tracker
   time using `RENDER_ULP_SNAP` which is 2 ULPs at the down-switch value and ~4 ULPs
   at the up-switch value due to different float spacing; the ValueTracker at 30 fps
   can land ~1 ULP below on the nominal switch frame. The snap is confined to
   rendering, never model semantics. Any tolerance for flash visibility is isolated
   to display timing only. The mathematical contract and all behavioural tests use
   strict thresholds; 5e-10 pre-switch values are required to stay on the old state.
   (Old 1e-9 global guard removed.)
7. **No title, formula or sentence.** The two axis names `u` and `y` are the only glyphs; the
   knowledge point is carried by the geometry and the path, as the shared "默认无字" ruling and
   the M01 red lines require.
