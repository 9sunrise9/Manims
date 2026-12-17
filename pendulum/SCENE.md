# Pendulum — controlled upright balance, then passive return to the bottom

`pendulum.py` renders the lecture's fixed-pivot point-mass pendulum: a passive
launch, a short explicitly controlled hold at the upright equilibrium, a finite
disturbance pulse, and a passive decay to the bottom equilibrium. The scene
replaces the static `figures/danbai.svg` on the Lecture 1 page `0.2 例:线性化`
(Slidev integration is out of scope).

`DESIGN_NOTES.md`（§ pendulum/DESIGN.md） holds the model, the phase table and the visual contract;
`PROGRESS.md`（§ pendulum/SESSION_PROGRESS.md） the session identity and evidence; `decisions.tsv` the
dated decision log.

## Model in one line

```text
m l theta_ddot = -m g sin(theta) - k theta_dot + u + d
```

`m=1`, `l=1.5`, `g=9.81`, `k=1.2`; `theta` from the **downward** vertical; the
normalised damping is `k/(m l) = 0.8`, matching the lecture page. With
`u = d = 0` the equation is exactly the page equation. `u` and `d` are
tangential forces (physical torques `l u`, `l d`). The upright equilibrium is an
unstable saddle held only by control: a 2 s controlled balance, then a 0.2 s
disturbance pulse and a 26 s passive tail. The opening still now lasts 3 s.

## Commands

Run from this directory (`pendulum/`):

```bash
/opt/miniconda3/bin/python3 -B -m pytest test_pendulum.py -v
/opt/miniconda3/bin/python3 -B pendulum_design_calc.py
# from repo root:
/opt/miniconda3/bin/python3 -B tools/render_takes.py --only pendulum --preview
/opt/miniconda3/bin/python3 -B tools/render_takes.py --only pendulum
```

`PENDULUM_PREVIEW=1` selects 700×630@15 (`legacy/pendulum-preview`); otherwise
the module sets 1400×1260@30 (`legacy/pendulum`, 10:9, frame 7.0×6.3). A
`-q`/`--quality` flag overrides the module settings, so the specs below were
measured with `ffprobe`, never inferred from the command line.

## Measured output

`pendulum/pendulum.mp4`

| Property | Measured value |
|---|---|
| Codec / profile | H.264 High, `yuv420p` |
| Resolution | 1400 × 1260 (10:9) |
| Frame rate | 30 fps |
| Frames | 1045 |
| Duration | 34.833333 s |
| Audio | none |
| `ffmpeg -xerror -i … -f null -` | exit 0 (whole-file decode) |

## SHA-256

| File | SHA-256 |
|---|---|
| `pendulum/pendulum.mp4` | `b7e3bbc46ef9ffea7e5c88b42e8a721acfa580aefaceaeb5ffe3ca5ef09801dd` |
| `pendulum.py` | `4aac61f66841141694bd69c853e9afb6e31540c699cf49c0fad854532ca18c8e` |
| `test_pendulum.py` | `e4541eb6cbce8f064dd8e1e7626ac05b1cfb61b54b4f5aec4a3d29ea7fc3c771` |
| `pendulum_design_calc.py` | `da6e069bdc9f8602e518a3573fa2f75fd03651c036d17e21c112c92cddd69d9a` |
| `revised_design_result.json` | `94dc424ed6c2f811dbbedac46a653de0ca125bc678b09f03bc42fbc0152e8a99` |

## Verification performed

- `pytest test_pendulum.py` — 18 passed. Covers the corrected page RHS with
  non-unit length, the event-computed capture, the closed-form balance, release
  tolerances, the pulse window and passive-tail decay, the terminal state,
  signed linear arrow lengths with fixed Manim `tip_length` heads (`0.07` /
  `0.09`, which may extend up to `tip_length` behind the origin when the shaft
  is shorter than the tip), the label set (`l`, `theta`,
  `mg` only), frame containment at the enlarged view, one clock with no
  per-frame integration, the video/model time mapping, and an independent
  physical-torque reference integration.
- Whole-file decode of the final MP4 with `ffmpeg -xerror` — exit 0.
- Keyframes from the final MP4 (`t=0.50, 3.50, 5.80, 8.50, 13.00` s, plus the
  earlier eight-frame pass) inspected: the residual dashed parallelogram lines
  are gone; the velocity, gravity, centripetal and resultant arrows start on
  the bob and follow it; the opening frames are the identical opening still,
  the capture and the shortened balance hold the top, the disturbance ring
  appears inside the pulse window, the pendulum then falls, damps, and ends at
  the computed resting state (`theta ~= 1.4101e-4 rad`,
  `omega ~= 7.32e-6 rad/s`) with no fade or white frame.
- Browser playback of this new render was not observable in the headless session; no end-to-end browser observation exists for this render. Whole-file decode is the evidence below.
- Math verdict: `media/vector-revision-final/math_review.md` (historical render path; not in repo).
- Code review: `media/vector-revision-final/code_review.md` (historical render path; not in repo).

## Known limitations

- The theta indicator and its label fade out for `abs(theta) < 0.15 rad`, where
  the angle between the downward vertical and the rod is degenerate.
- Arrow annotations (`-k theta` on the damping arrow, `F_t` on the resultant) are
  hidden while their arrows are shorter than `ARROW_LABEL_MIN_LENGTH = 0.18`;
  arrow lengths stay linear and signed. Arrowheads use Manim's fixed
  `tip_length` (0.07 for velocity/friction/gravity, 0.09 for the resultant), so
  the visible head keeps that extent even when the shaft is shorter.
- The damping annotation sits next to the moving mass on the side away from the
  rod, the `mg` annotation on the opposite side, and the resultant annotation is
  pushed radially clear, so no two annotations overlap.
- Velocity, resultant/damping/gravity/centripetal and disturbance arrows use
  fixed scales (`VELOCITY_ARROW_SCALE = 0.10`, `FORCE_SCALE = 0.04`,
  `DISTURBANCE_ARROW_SCALE = 0.624`). Each arrow is linear in its own
  quantity, so lengths track that quantity exactly, but lengths are **not**
  comparable across kinds and the figure is not a common-scale force diagram.
  The net-force arrow shows `F_t * direction + centripetal` (`F_t` is the
  tangential resultant including control and disturbance inputs). There is no
  separate control-force arrow: the controller's action is shown by the blue
  pivot cue, the resultant arrow, and the resulting motion.
- The view (`FRAME_HEIGHT = 6.3`, width `7.0`) keeps the display radius `2.3` so the
  longer arrows fit; the circle therefore occupies less of the frame than in
  the previous render.
- Only `l`, `theta` and `mg` are standalone variable labels; `m`, `k` and `g`
  appear only inside the equation notation, without separate labels. The arrow
  annotations are `-k theta` (damping) and `F_t` (tangential resultant).
- The lecture page is internally inconsistent about damping: its governing
  equation implies `k/(m l) = 0.8`, while the state-space matrix at
  `slides.md:494-500` writes `-k/m` (= `1.2`). This scene follows the governing
  equation.

## Provenance

`pendulum/pendulum.mp4` is the current rendered deliverable (re-rendered from
`pendulum.py` `4aac61f6…` via `tools/render_takes.py --only pendulum` after
removing the residual `para_line_1..4` dashed-line objects). Earlier
`media/final/`, `media/preview/`, and `media/vector-revision-*` paths referenced
in `decisions.tsv` / `PROGRESS.md` are historical and were archived outside the
working tree.
