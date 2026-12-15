# Saddle phase-portrait film — acceptance (course style, 15.0 s)

Film: `linear_singular_point_portraits/saddle/saddle.mp4`
Source: `linear_singular_point_portraits/saddle/saddle.py`
Scene: `SaddlePortrait`
Math/geometry reference (read-only): `/workspace/singular-points/figures/saddle/fig.py` + `fig.png`
Style authority: `omp-briefs/STYLE-R2.md` (M02 course language) and
`/workspace/Manims/ANIMATION_STYLE_GUIDE.md` (2026-11-01 unified-frame defaults);
clock authority: `omp-briefs/CLOCK-R2.md`.

## Clock (r2, unchanged model time)

- Total **15.0 s** at 30 fps = **450 frames**: static **0.5 s** / motion **13.5 s** / hold **1.0 s**.
  - s ∈ [0, 0.5]: frozen at `t_min`. Frame 0 is the complete `t_min` time slice (grid, field, axes, origin; only the two diagonal unstable-ray cores with dots at r≈0.93 and the two earliest-entry dots at the window edge; nothing pre-drawn).
  - s ∈ [0.5, 14.0]: `t(s) = t_min + (s-0.5)/13.5 * (t_max-t_min)`, one `ValueTracker`, `rate_func=linear`.
  - s ∈ [14.0, 15.0]: frozen at `t_max`; phase dots `FadeOut(..., run_time=0.4, rate_func=linear)` over **14.0–14.4 s**, then static.
- Runtime print (recomputed from events, not hardcoded into the animation):
  `t_min = -0.41783 → -0.42`, `t_max = 4.03915 → 4.04`.
- Event definitions unchanged: entry = exact backward crossing of `max(|x1|,|x2|)=3`; exit = exact forward crossing of the same boundary; the two stable-manifold orbits stop at exact `r=2e-3` (entry -0.05068, stop 0.87742). The unstable rays are the exact forward ray only, from `r=0.01`, exiting at `t=ln3=1.098612` at `(±3,∓3)`; no backward integration anywhere on the unstable direction.
- A, ICs (24 unit-circle + 4 exact eigendirections), window `[-3,3]²`, and the from-source-to-sink grammar are untouched.

## Style tokens actually used (M02)

- Background white `#FFFFFF`.
- Axes, axis names, ticks, origin: `#333333`.
- Trajectories, trajectory direction arrows, moving phase dots: `#C026A7`.
- Unit direction field: `#AAB7BD`; geometry still 13×13 minus origin, step 0.5, `hat f = 0.22 * A x / ||A x||` (constant length; max |len-0.22| = 5.551e-17).
- Full-frame background grid: `#D9E0E2`, model step 0.5, stroke 1.1, drawn to the frame edges and cut around text bounding boxes expanded by 0.08 (no opaque plate). The old black lattice dots are not retained (STYLE-R2 allows dropping them).
- Axes: `Line` through the origin with native `add_tip(ArrowTriangleFilledTip)` at both ends; stroke 3.6; tip width 0.26, length 0.21. No L-shaped caps.
- Axis names and tick numerals: Computer Modern math glyphs, `x_1` / `x_2` and `-3,-2,-1,1,2,3` (no 0), `#333333`. Each label is a vector SVG made with matplotlib mathtext (`mathtext.fontset=cm`, `svg.fonttype=path`) and loaded as `SVGMobject`; this image has **no TeX binary**, so literal `MathTex` cannot run, but these are the same Computer Modern math outlines MathTex produces (not upright sans `Text`). Assets live in `assets/`.
- Axis names sit at the positive axis ends (`next_to` the tip, buff 0.12); measured label bounds: x1 right edge ≈1423 px (<1440), x2 top edge ≈31 px (>0). No clipping.
- Trajectory stroke 4.6; direction-arrow shaft 4.0 with filled head; phase-dot radius 0.045; origin dot radius 0.05.
- Layering bottom→top: full-frame grid → unit field → trajectories → direction arrows → axes+ticks+labels → moving dots → origin.
- No title, time bar, equations, eigenvalues, matrix, legend, caption, or end white frame.

## ffprobe (full output in `ffprobe.txt`)

- container mp4, `nb_streams=1` (video only, **no audio**)
- H.264 / AVC High, `yuv420p`
- 1440 × 1440, 30/1 fps
- `duration=15.000000`, `nb_frames=450` (450 = 0.5·30 + 13.5·30 + 0.4·30 + 0.6·30)
- `last_frame.png` is byte-identical to frame 449 (md5 match), extracted with
  `ffmpeg -i saddle.mp4 -vf "select=eq(n\,449)" -vsync 0 -frames:v 1 last_frame.png`.

Frame audit: frames 0–14 are the static `t_min` slice; motion starts at frame 15; frame 419 is the last motion frame; frame 420 is `t_max` and the fade starts; the fade occupies frames 420–431; frames 432–449 are the pure static `t_max` frame; the final frame has no moving dots.

## Key checks

- **Unstable manifold is forward-only.** Both rays are analytic `x(t)=x0·e^t` from the `r=0.01` seed; runtime asserts strictly increasing radius and every animated sample time `>= t_min`. The opening diagonal core is the same ray.
- **Unit field length is constant.** 168 quivers, each exactly 0.22 long; length does not depend on `||A x||`.
- **Converging dots stop at `r=2e-3`** and never vanish at a finite time; they only fade during 14.0–14.4 s.
- **Direction arrows** still follow fig.py's sampled/clipped placement rule: 28 arrows, incoming-branch choices for k = 2,4,5,6,7,8,14,16,17,18,19,20; endpoints match the independently recomputed reference within 4.854e-07.
- **Window/camera:** data window exactly `[-3,3]²`, equal aspect, identity model→scene map, fixed camera; grid and axis tips stay inside the 1440 frame.

## Differences vs the static `fig.png` (this round's required style change)

`compare_last_vs_fig.png` places the last frame (left) beside `fig.png` rescaled to the same data-window scale (right). The following are **required by STYLE-R2**, not defects:

1. Palette: magenta `#C026A7` trajectories/dots and gray-blue `#AAB7BD` field replace the scientific-drawing blue `#1D4ED8` and black field; axes/ticks/origin are `#333333` instead of near-black.
2. Full-frame low-contrast `#D9E0E2` grid replaces the black lattice dots (grid lines are new; dots removed).
3. Axis names/ticks are Computer Modern math glyphs instead of the static figure's smaller DejaVu/mathtext mix; axis names sit at the axis ends.
4. Native triangular axis tips extend to ±3.0; the static figure has plain spine ends.
5. Margins: data window is 6 of 6.9 scene units (0.45-unit ring) versus matplotlib's tight bbox.

Not changed: data window, IC family, field anchor geometry and constant length, trajectory geometry (exact `V diag(e^{λt}) V^{-1} x0`), arrow endpoints/directions, model clock `t_min/t_max`, and motion grammar. No new colors or objects beyond the course style above.

## Files

- `saddle.mp4` — 1440×1440, 30 fps, 15.0 s, H.264/yuv420p, no audio.
- `ffprobe.txt` — full stream/format probe.
- `last_frame.png` — final frame (frame 449), no moving dots.
- `compare_last_vs_fig.png` — last frame vs rescaled `fig.png`.
- `saddle.py` — scene source.
- `assets/*.svg` — Computer Modern math labels (`x1`, `x2`, tick numerals).
