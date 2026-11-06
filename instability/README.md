# instability — M09: arbitrarily small starts still leave a fixed tolerance disc

**Status: unified-frame rework delivered, measured and HD-visually reviewed; not user
accepted.** The 2026-11-01 unified visual requirements — no bottom time rail, full-frame
low-contrast model-unit grid, native visible arrows near the frame edges with an isotropic
safe body, and a real final state with no white/fade — are implemented in `instability.py`.
The current sources, tests and config, the cold preview and HD renders, the encode/decode,
the full-file playback and the frame-level cuts are recorded in §6b; §6c maps the four user
visual items to the independent HD vision PASS on the current MP4 (SHA-256 `7c24751e…`).
The code review remains scoped to the earlier source/spec and preview render. §8 records
the fresh 2026-11-04 preservation checks and bounded Sol mathematical review of this
unchanged film. No user acceptance is claimed. §6a remains historical evidence only.

## 1. Mathematical contract

One linear model drives all three replays:

\[
\dot z=(0.2\,I+J)z,\qquad J=\begin{bmatrix}0&-1\\1&0\end{bmatrix},\qquad
z(\tau)=e^{0.2\tau}R(\tau)z_0 ,
\]

with \(R(\tau)\) the counter-clockwise rotation by \(\tau\). Therefore

\[
\|z(\tau)\|=\|z_0\|\,e^{0.2\tau}.
\]

The tolerance is fixed at \(\varepsilon_*=0.8\) and never shrinks. Its disc is one
unfilled, dashed gold circle of radius \(\varepsilon_*\) in model units; axes and
origin are dark grey, the state marker and its full past history are solid magenta.

**Quantifier argument (why the film illustrates instability, not one lucky orbit).**
Take \(t_0=0\) and any \(\delta>0\). Choose

\[
r_0=\min\{\delta/2,\,0.4\}>0 .
\]

Then \(0<r_0<\delta\), and with \(z_0=(r_0,0)\),

\[
\|z(\tau)\|=r_0e^{0.2\tau}\ \nearrow\ \infty ,
\qquad
\tau_{\text{touch}}=\frac{\ln(\varepsilon_*/r_0)}{0.2}=5\ln\frac{0.8}{r_0}<\infty ,
\]

and \(\|z(\tau_{\text{touch}})\|=\varepsilon_*\) exactly. So every \(\delta\)-neighbourhood
of the origin contains a start that leaves the fixed \(\varepsilon_*\)-disc in finite
time — the negation of stability at the fixed \(t_0=0\):

\[
\exists\varepsilon_*>0\ \forall\delta>0\ \exists x_0,\ 0<\|x_0\|<\delta,\
\exists\tau\ge0:\ \|X(t_0,\tau,x_0)\|\ge\varepsilon_* .
\]

The \(0.4\) cap only keeps the drawn start inside the viewport; it is not a restriction on
\(\delta\). Because \(t_0\) is fixed at 0, this is plain instability for that \(t_0\), not a
uniform-in-\(t_0\) claim.

**What the three samples do and do not show.** The film replays three concrete radii
\(0.20,\,0.10,\,0.05\) at the same initial phase (positive \(x_1\) axis), each as an
independent experiment from \(t_0=0\):

| start radius | first touch of \(\varepsilon_*=0.8\) | replay ends at \(\tau\) | terminal norm |
|---|---|---|---|
| 0.20 | 6.93147 | 7.5 | 0.8963 |
| 0.10 | 10.39721 | 11.0 | 0.9025 |
| 0.05 | 13.86294 | 14.5 | 0.9087 |

Each replay runs past its own touch time, so no run stops on the boundary, and the smaller
the start the later the exit. Three finite samples are a **picture of the definition, not
a proof**; the argument above is the proof, and the quantifier claim is not derived from
the video.

## 2. Clock contract

One `ValueTracker` (model time \(\tau\)) drives every dynamic object. It is reused for all
three experiments and reset to 0 only while an opaque white rectangle covers the whole
frame, with the superseded replay already removed — so no rendered frame shows a jump.
Those two covers are **inter-replay group resets**, not a film ending. The film now ends
on the frozen nonzero state: the former 19.60–20.10 white segment is merged into the
final hold, so the last state stays visible and frozen at \(\tau=14.5\) until 20.10.

Nominal timeline (video seconds \(s\)):

| video s | content | model clock |
|---|---|---|
| 0.00 – 1.00 | first replay at rest | \(\tau=0\) |
| 1.00 – 4.75 | experiment 1 | \(\tau=2(s-1.00):0\to7.5\) |
| 4.75 – 5.05 | white reset (group switch) | hidden reset |
| 5.05 – 10.55 | experiment 2 | \(\tau=2(s-5.05):0\to11\) |
| 10.55 – 10.85 | white reset (group switch) | hidden reset |
| 10.85 – 18.10 | experiment 3 | \(\tau=2(s-10.85):0\to14.5\) |
| 18.10 – 20.10 | hold the last nonzero state outside the boundary | frozen at 14.5 |

The rate is 2 model time units per video second in all three replays, so the later escape
is genuinely later in model time, not a slowed film. Per rendered frame during motion the
nominal \(\tau\) step is \(2/30\approx0.06667\). Total nominal duration is 20.10 s
(603 frames at 30 fps). Encoded timing was measured from the current render: the partial
frame counts are 30, 113, 8, 166, 8, 218, 60, giving cut frames 30, 143, 151, 317, 325,
543, 603 and cut times 1.000000 / 4.766667 / 5.033333 / 10.566667 / 10.833333 / 18.100000 /
20.100000 s. The two white resets therefore occupy 8 frames (0.266667 s) instead of the
nominal 0.30 s, and the replays occupy 113 / 166 / 218 frames
(3.766667 / 5.533333 / 7.266667 s). The final hold is 60 frames = 2.000000 s,
18.100000–20.100000 s. Manim's partial-movie metadata reports 3.766016 s for the first
clip; the frame-derived 113/30 = 3.766667 s is used here, not the metadata value.

## 3. Frame, geometry, style

- 1440 × 1080, 30 fps, white background, 4:3; frame 14.4 × 10.8 scene units (100 px/unit).
- **Isotropic** mapping `to_scene(p) = 5.4·p`, shared by grid, boundary, histories and
  markers, so screen angles and distances are model-space angles and distances. The
  scale was raised from 4 to 5.4 to let the body fill the frame; no anisotropy, model
  change, clock extension or extra model time was introduced.
- **Grid:** low-contrast `#E4E9EC` lines of width 0.9 at the lowest layer, on the same
  isotropic mapping, spaced 0.2 model units (1.08 scene units ≈ 108 px) in both
  directions. Vertical lines span exactly the full 10.8-unit frame height and horizontal
  lines exactly the full 14.4-unit frame width, so the guides cover all four edges; grid
  positions themselves are strictly inside the frame. Line end-cap stroke pixels can reach
  the border subpixel/cosmetically (see the vision border note in §6c/§7). There is no text
  panel, so the grid needs no keep-out cut.
- **Axes:** two thin dark-grey (`#333333`) lines of stroke width 2.5 with a small solid
  origin dot; no ticks, no numbers, no text. Native `Line.add_tip` arrowheads
  (length 0.22, width 0.20) sit only at the positive \(x\) and positive \(y\) ends, with
  their apex at +6.95 (x) and +5.15 (y): 0.25 scene units inside the frame edge, so the
  tip envelope is fully visible; the negative ends stay plain shaft ends. The tip apex is
  the line end; the shaft is shortened inward under the tip by Manim's native bookkeeping.
- **Boundary:** dashed gold (`#D39A24`), unfilled, radius `0.8·5.4 = 4.32` scene units,
  96 dashes, fixed for the whole film. **State:** solid magenta `#C026A7` dot (radius
  ≈0.101 scene units) with its complete past history as a magenta polyline
  (stroke 4.6).
- **No in-frame text.** The shared r1.2 grammar permits short axis symbols such as
  \(x_1,x_2\); they are **deliberately omitted** here for this scene's minimal look, not
  withheld for lack of permission. No title, equation, readout, legend, flow field or
  time rail.
- History geometry: 361 analytic samples per replay, revealed only up to the current
  model time, with the **exact current state** (`to_scene(flow(tau, start))`) appended as
  the polyline tip; the marker sits on that same exact point, so tip and dot always agree
  and no future path exists. Between samples the drawn curve is the chord of the analytic
  arc: with \(\Delta\tau\le14.5/360\approx0.0403\) rad and radius ≤ 0.91 model units, the
  largest chord sagitta is about \(1.84\times10^{-4}\) model units ≈
  \(9.9\times10^{-4}\) scene units. A **derived** (not measured) conservative bound on the
  chord-interpolation error is therefore **≤0.104 delivery pixels** at 100 px/unit —
  quoted as ≈0.11 px, not a strict 0.10 px claim. It is a
  sampled chord approximation, not an exact curve. The history is drawn at one constant
  stroke width for its whole length: complete, with no age fading.

## 4. Commands used for this delivery

`manim.cfg` routes video, images, TeX, text and partial-movie caches through
`{media_dir}`; the module pins the delivery spec, and `INSTABILITY_PREVIEW=1` switches to
720 × 540 at 30 fps with identical timings. All rework output belongs under
`media/unified_20261101/{preview,delivery,review}`; do not use `/tmp`. Run from
`instability/`:

```bash
/opt/miniconda3/bin/python3 -m pytest . -q -p no:cacheprovider
INSTABILITY_PREVIEW=1 /opt/miniconda3/bin/python3 -m manim \
  --media_dir ./media/unified_20261101/preview --disable_caching instability.py Instability
/opt/miniconda3/bin/python3 -m manim \
  --media_dir ./media/unified_20261101/delivery --disable_caching instability.py Instability
ffmpeg -v error -y -i media/unified_20261101/delivery/videos/Instability.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart \
  instability.mp4
ffmpeg -v error -xerror -i instability.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames \
  -show_entries format=duration,size -of default=noprint_wrappers=1 instability.mp4
mkdir -p media/unified_20261101/review/delivery media/unified_20261101/review/preview
ffmpeg -v error -y -i instability.mp4 \
  -vf "select='eq(n,0)+eq(n,140)+eq(n,146)+eq(n,311)+eq(n,321)+eq(n,545)+eq(n,580)+eq(n,602)'" \
  -fps_mode vfr media/unified_20261101/review/delivery/frame_%02d.png
ffmpeg -v error -y -i media/unified_20261101/preview/videos/Instability.mp4 \
  -vf "select='eq(n,0)+eq(n,140)+eq(n,146)+eq(n,311)+eq(n,321)+eq(n,545)+eq(n,580)+eq(n,602)'" \
  -fps_mode vfr media/unified_20261101/review/preview/frame_%02d.png
shasum -a 256 instability.py test_instability.py manim.cfg instability.mp4
```

The keyframe indices are the measured cut-adjacent frames n = 0, 140, 146, 311, 321, 545,
580, 602 for both the delivery and preview renders. No poster or thumbnail existed at the
repository root; the extracted review frames under `media/unified_20261101/review/` are the
current visual artifacts and act as the delivery/preview thumbnails.

## 5. Test coverage

`test_instability.py` asserts behaviour rather than source text (10 tests):

- the analytic flow satisfies the ODE (central difference vs. `rhs`) and the norm law;
- the flow is a semigroup, and the origin is an equilibrium (`flow(tau,0)=0`, `rhs(0)=0`);
- the quantifier step: for \(\delta\in\{10^{-1},10^{-6},10^{-80}\}\), \(r_0=\min(\delta/2,0.4)\)
  is positive, below \(\delta\), and touches \(\varepsilon_*\) exactly at `touch_time`;
- the three sample radii exit in increasing order, each end strictly after its touch and
  strictly outside \(\varepsilon_*\);
- the shared mapping is isotropic (mapped length is `SCALE` times model length for
  axis-aligned and diagonal vectors), and every sampled history point plus the marker
  radius stays inside the frame; each endpoint still clears the boundary by the marker
  diameter converted through `SCALE`;
- sampled histories span \(\tau=0\) to the replay end, start at the requested radius and
  end outside the boundary;
- the grid uses one model-unit spacing (`SCALE·GRID_STEP`) in both directions, its
  position set stays strictly inside the frame while its vertical/horizontal lines span
  the full frame height/width;
- each axis carries exactly one native tip at its positive end, the tip apex is the axis
  end, and the tip envelope lies inside the frame with the 0.2-unit inset;
- the timeline keeps the exact motion intervals and shared rate, and
  `white_intervals()` is exactly the two group resets `((4.75,5.05),(10.55,10.85))` —
  there is no closing white interval;
- a scene-lifecycle probe checks the observable schedule: exactly one `ValueTracker`, the
  first replay present **before** the 1 s opening hold, the three motion durations and end
  clocks (3.75/5.5/7.25 s to 7.5/11/14.5), the 1.0/0.30/0.30/2.0 s waits, exactly two
  added white covers (both before the last replay), no rectangle left in the scene at the
  end, the final replay group still present, and the final clock left at 14.5 during the
  closing 2.0 s hold.

**Disclosed test boundaries.** The history test validates the precomputed sample range
(`0…tau_end`); it does not directly inspect the per-frame updater slice. The lifecycle
probe stubs `play`/`wait`/`add`, so it verifies the schedule, cover count and
single-tracker wiring, not Manim's animation machinery or the rendered pixels. The real
render, decode and playback in §6b are what cover those paths.

## 6. Evidence

### 6a. Historical delivery — superseded, not current evidence

The following results belong to the **previous cut** (no grid, no tips, `SCALE=4`,
closing white segment) and are archived as history only. They must not be quoted as the
state of the current source.

This historical entry is retained only as history. It does not describe the current source,
it is not a claim that the old video was user-approved, and its hashes and PASS results must
not be reused as current evidence.

| item | measured value (historical) |
|---|---|
| tests | `8 passed in 0.54s` |
| preview render | 720 × 540, 30 fps, cold render, exit 0 |
| delivery render | 1440 × 1080, 30 fps, cold render, exit 0 |
| encode / decode | `libx264 -crf 18 -preset slow -pix_fmt yuv420p -an`; full `ffmpeg -xerror` decode exit 0 |
| `instability.mp4` | H.264 High, yuv420p, 1440 × 1080, 30/1 fps, 603 frames, 20.100000 s, 174,541 bytes, one video stream, no audio |
| historical source | `instability.py` SHA-256 `c7762aca26380d54a27dc10b45c815f5d1ac89bf206e24150a4d8d9f6336ff4f` |
| historical tests | `test_instability.py` SHA-256 `c7f2842dc09aeccf40ac00bd239450be264a12f73a57e2aabdc60bbb17ff848e` |
| historical MP4 | SHA-256 `682eeb449e142466e2edcfe1fb8ae47c735cdf733709acce198f79ed7ef153e2` |
| playback | Chromium natural 1× full play: `duration 20.1`, `currentTime 20.1`, `ended true`, `error null` (quality readout unavailable: `{}`) |
| reviews | code / mathematics / vision all PASS **on that historical MP4**, scoped as stated then; not user approval |

The historical vision review inspected frames n = 0, 140, 146, 311, 321, 540, 580, 600
and raster-scanned the 603-frame file; its white ranges (143–150, 317–324, 588–602) and
its sampled-frame observations describe the **old** timeline and do not apply to the
current build. The old README's scoped-PASS wording, its derived ≤0.08 px chord bound and
its per-frame cut table are likewise historical.

### 6b. Current rework — measured evidence

Delivered from the current files. Hashes are actual `shasum -a 256` values; file facts are
from `ffprobe`; timing is derived from partial frame counts, not from nominal assumptions.

| item | measured value (current) |
|---|---|
| tests | `10 passed in 0.73s` |
| preview render | 720 × 540, 30 fps, cold render, exit 0 |
| delivery render | 1440 × 1080, 30 fps, cold render, exit 0 |
| encode / decode | `libx264 -crf 18 -preset slow -pix_fmt yuv420p -an`; full `ffmpeg -xerror` decode exit 0 |
| `instability.mp4` | H.264 High, yuv420p, 1440 × 1080, 30/1 fps, 603 frames, 20.100000 s, 263,020 bytes, one video stream, no audio |
| deliverable path | `/Users/firstblood/Documents/Code.nosync/Manims/instability/instability.mp4` |
| `instability.py` | SHA-256 `5b50a998b6f00f8ca39def66d5d1b7fe14bcca63a7858055a01e134f178a729b` |
| `test_instability.py` | SHA-256 `392bc84e4e2c61692d3c1f0ae02238b060e9c9941e06f625e783fbbe123277f4` |
| `manim.cfg` | SHA-256 `edda54f225ec1594d0759e32059f55d91762bd846c96984ad62bd5e9bc420a43` |
| `instability.mp4` | SHA-256 `7c24751e9601fd2768547643203f95817312dad01730ec1ed7bfe5eb26a6b243` |
| playback | browser natural 1× full play of the current MP4: `duration 20.1`, `currentTime 20.1`, `ended true`, `error null`, width 1440, height 1080. The headless player counter reports `totalVideoFrames 608`, **dropped 5**, while `ffprobe` and the full decode report 603 frames — both readings are kept as measured, and neither is a zero-drop claim |
| frame cuts | partial counts 30/113/8/166/8/218/60 → frames 30/143/151/317/325/543/603 → 1.000000/4.766667/5.033333/10.566667/10.833333/18.100000/20.100000 s; final hold 18.1–20.1 s |
| keyframes | `media/unified_20261101/review/{delivery,preview}/`, 8 frames each at n = 0, 140, 146, 311, 321, 545, 580, 602 |
| hold sample | mean RGB difference over hold frames 545→602 = 0.0939446/255; last non-white fraction below 240 = 0.0223598 |
| reviews | Code review (`agent://InstabilityUnifiedReview`) **PASS**, scoped to source/spec and the preview render only. Vision review (`agent://InstabilityUnifiedVision`) **PASS** on the current HD MP4 SHA-256 `7c24751e…`, with byte-exact PNG↔MP4 index mapping verified for both the preview and HD frame sets. No user acceptance and no mathematical sign-off are claimed. |

The hold figure is pixel-level codec/measurement noise, not a mathematical proof that the
model clock is frozen; the lifecycle test and the source clock contract are what establish
the frozen hold. Raw numbers are in
`media/unified_20261101/review/delivery_evidence.json`. No poster or thumbnail exists at
the repository root; the extracted keyframes under `media/unified_20261101/review/` are the
current visual artifacts and act as the delivery/preview thumbnails.

### 6c. Acceptance status — user visual items

The four 2026-11-01 unified visual requirements, verified by the independent HD vision review
on the current MP4 (SHA-256 `7c24751e…`). The review checked keyframes n = 0, 140, 146, 311,
321, 545, 580, 602 (byte-exact PNG index mapping for both preview and HD) and also
raster-scanned all 603 HD frames.

| # | user visual item | status / evidence |
|---|---|---|
| 1 | No bottom time rail — no bottom axis, ticks, endpoint caps or progress points | **PASS** — no horizontal bottom ink found |
| 2 | Full-frame low-contrast model-unit grid | **PASS** — 108 px pitch at HD reaching all four borders; grid ink ≈245/255 vs axis ≈51/255 (≈1.10:1 hierarchy) |
| 3 | Native visible axis arrows near the frame edges, isotropic mapping, body safely inside | **PASS** — tips complete, apexes at HD x = 1413 / y = 26 (0.25-unit inset); ε circle ≈867 px; no ink touches the border across the full 603-frame scan, minimum margin 42 px at HD; first frame complete |
| 4 | Last frame is the real state, no white/fade, 2.0 s hold | **PASS** — only two white runs (frames 143–150 and 317–324), none after; frame 602 has content and the hold is frozen; terminal marker envelope ≈0.915 > ε ≈0.803, final endpoint 71 px from the top edge |

The review additionally read model start radii ≈0.199 / 0.1006 / 0.0496 and terminal radii
≈0.896 / 0.907 / 0.915, with each later start escaping later and ε fixed at ≈0.803. These
are pixel-readback marker-envelope values; the analytic centre norms in §1
(0.8963 / 0.9025 / 0.9087) are unchanged.

**Non-blocking vision observations and limits.** Grid ink at ≈245/255 is the low end of the
intended low contrast and may read as faint on a poor projector; the experiment-3 peak frames
537–541 pass ≈14 px (HD) below the arrowhead base with no overlap; the experiment-2 end
(frame 316) is the closest border approach at 42 px; grid strokes at the border are
subpixel/cosmetic; preview strokes are half-density, so stroke judgements should use HD. The
headless player counter's 608 total / 5 dropped is a player-side artifact while `ffprobe` and
the full decode agree on 603 frames — both are kept, and no zero-drop claim is made. These
findings are a scoped visual review, not whole-film mathematical proof and not user
acceptance.

## 7. Risks and open points

- **Verification scope.** Tests, cold preview and HD renders, encode/full-decode, a
  natural-speed full playback and the independent HD vision review have all been measured
  (§6b/§6c). Vision is scoped to the current MP4 for the four user visual items; the code
  review is scoped to source/spec plus the preview render. Nothing here is a full
  mathematical proof or user acceptance.
- **Encoded timing is frame-quantised** (§2): measured cuts are 1.000000 / 4.766667 /
  5.033333 / 10.566667 / 10.833333 / 18.100000 / 20.100000 s from partial frame counts
  30/113/8/166/8/218/60. The two resets last 8 frames instead of the nominal 9, and the
  partial-movie metadata's 3.766016 s is not used in place of the frame-derived 3.766667 s.
- **No closing white segment** by design: the last 2.0 s (18.10–20.10) is a frozen hold of
  the nonzero end state. A cut to white there would contradict the current contract; the
  two remaining white intervals are group switches only.
- **Boundary margins are non-blocking.** Every replay ends with the marker outside the fixed
  ε disc (analytic centre norms 0.8963–0.9087; HD vision read the terminal marker envelope at
  ≈0.915 against ε ≈0.803), and the HD review found no clipping or border contact. The
  current user requirement preserves the physical motion intervals and total duration, so
  extending the third replay's \(\tau\) is **not authorized**; a margin concern would be a
  separate design change, not something applied inside this delivery.
- **Grid/tip raster state.** HD vision measured the grid at 108 px pitch reaching all four
  borders, grid/axis ink ≈245/255 vs ≈51/255, and the native tips complete at the 0.25-unit
  inset (HD apexes x = 1413 / y = 26); no ink touches the border in the 603-frame scan.
  Residual risk: grid ink at the low end of low contrast may be faint on poor projectors,
  and border grid strokes are subpixel/cosmetic. The grid deliberately has no text keep-out
  because the scene has no text.
- **History is a chord approximation** of the analytic spiral at 361 samples per replay
  (≤0.0403 rad per segment; **derived** bound ≤0.104 px, quoted ≈0.11, at 100 px/unit);
  the tip is exact. Stroke width is constant over the whole history — complete, no age
  fading.
- **Design sources.** `docs/math-targets-20261029/r1.2/m08_16_definition_cluster/设计稿.md`,
  `docs/math-targets-20261029/r1.2/_shared/身份色与时间语法-r1.2.md`, and the repository
  root `ANIMATION_STYLE_GUIDE.md` §2/§3.3/§7 `STYLE-20261101-UNIFIED-FRAME` define the
  unified visual contract. The older `MATH-EXPRESSION-DESIGN-MERGED-20261029.md` note from
  the historical README is retained as history.
- **Persistent deliverables and repository scope.** The sole persistent scope is
  `instability/` (source, tests, configuration, README) plus artifacts under
  `media/unified_20261101/`. The prior reviewer's `/tmp` temporary-frame exception belongs
  to the **historical** delivery and is not a current claim. No shared guide, other scene,
  global configuration, git index, branch, stash, commit, push or Slidev work is part of
  this change.

## 8. Nonautonomous teaching review, 2026-11-04

Decision. Retain this film and its autonomous model. Fixed-start-time instability is
already sufficient to negate stability. Replacing the carrier solely to add a time
argument would not improve that claim. This film does not represent a system stable at
every fixed initial time but not uniformly stable.

The source, test file and MP4 are unchanged from §6b. The current MP4 SHA-256 remains
`7c24751e9601fd2768547643203f95817312dad01730ec1ed7bfe5eb26a6b243`.
This run did not render a replacement or claim to add visible nonautonomous content.

Fresh checks in this run:

- `PYTHONDONTWRITEBYTECODE=1 python -m pytest . -q -p no:cacheprovider` with the existing
  `/opt/miniconda3/bin/python3` interpreter returned `10 passed in 1.37s`.
- Full `ffmpeg -v error -xerror -i instability.mp4 -f null -` decode returned exit 0.
- `ffprobe` measured H.264 High, yuv420p, 1440×1080, 30 fps, 603 frames, 20.1 s,
  263020 bytes and no audio.
- Natural-speed browser playback reached `ended=true`, `error=null`, `currentTime=20.1`.
  The browser reported 607 presented frames and 0 dropped frames for this run. Its
  presentation counter is separate from the encoded 603-frame count.
- Fresh vision review passed on five newly extracted frames n=0,140,316,545,602.
  It checked fixed tolerance, decreasing initial radii, visible escape, grid and arrows,
  no text or time rail, and the nonzero final hold. It did not inspect group cuts or
  verify every encoded frame.
- Sol mathematician `ClusterMathContract`, reporting runtime `openai-codex/gpt-6.1-sol`,
  re-read the current source, checked its actual hash and inspected eight current HD
  keyframes. Its bounded PASS covers the exact flow, fixed-start quantifiers and sampled
  film meaning. It is not a full-time pixel or continuous-playback certification.

Playback and new keyframes are under `media/nonautonomous_20261104/review/`.
The shared coordination record is
`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/nonautonomous-groups-20261104/`.
Its `m09-retained-math-review.md` and `m09-retained-vision-review.md` preserve the current
review scopes. M11, M13 and M14 changes remain independently owned and independently
verified. M15, M16 and a separate non-US counterexample are not claimed as delivered here.
