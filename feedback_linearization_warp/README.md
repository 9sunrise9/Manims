# Exact feedback linearization: coordinate warp

A silent, text-free, white-background Manim animation of **state feedback AND a nonlinear coordinate map**. The scene is `FeedbackLinearizationWarp` in `feedback_linearization_warp.py`. Source, tests, media, review images and delivery evidence stay in this directory. No Slidev integration is performed.

For the current rendered artifact, exact commands, exit codes, hashes and independent acceptance reports, see **[DELIVERY.md](DELIVERY.md)**. Historical failed attempts remain under `verification/` and `review/`; they are not the release acceptance record.

## Mathematical contract

\[
\dot x_1=x_2+x_1^2,\qquad \dot x_2=u,
\qquad \Phi(x)=(x_1,x_2+x_1^2).
\]

The inverse is \(\Phi^{-1}(z)=(z_1,z_2-z_1^2)\). With
\[
D\Phi(x)=\begin{pmatrix}1&0\\2x_1&1\end{pmatrix},\quad
\alpha(x)=-2x_1(x_2+x_1^2),\quad \beta=1,\quad u=\alpha+v,
\]
we obtain **exactly**, not by first-order approximation,
\[
\dot z_1=z_2,\qquad
\dot z_2=2x_1(x_2+x_1^2)+u=v.
\]
The animation uses \(v=0\). Open-loop \(u=0\) has horizontal trajectories \(x_2=\text{constant}\). After feedback, \(c=x_2+x_1^2\) is invariant and
\[
x_1(t)=x_{1,\mathrm{switch}}+ct,\qquad x_2(t)=c-x_1(t)^2.
\]
Thus the closed-loop trajectories are parabolic slices in x coordinates and horizontal lines in z coordinates. The change of field is necessary: a coordinate-only morph would not demonstrate this feedback-linearization result.

This is one specific model in a bounded window, not a claim that arbitrary systems are globally feedback-linearizable. The video does not teach relative degree, zero dynamics, Frobenius, backstepping or pole placement.

## Six shots / video and model clocks

| Video seconds | Action | Physical model clock |
|---|---|---|
| 0–2 | Unnumbered axes and bounded grid fade in | 0 |
| 2–8 | Three actual open-loop horizontal trails and solid markers; warm-gray field | 0 → 0.65 |
| 8–8.4 | Feedback switches the field to cool gray; old open histories are cleared and removed | Held at 0.65 |
| 8.4–14 | Three distinct stroke-only closed-loop parabolas grow from the same switch states | 0.65 → 2.05 |
| 14–24 | Same grid samples, closed paths and markers map under \(F_s\) to the z representation | Held at 2.05 |
| 24–28 | Brief geometric recall between curved and straight representations | Held at 2.05 |
| 28–32 | Simultaneous frozen source parabolas and horizontal images, with paired solid endpoint markers | Held at 2.05 |

Seeds are `(-1.5, 0.15)`, `(-1.5, 0.55)`, `(-1.5, 0.95)`. Their feedback-switch invariants are approximately `0.642172`, `0.841863`, `1.085438`.

`model_time` drives physical trajectories; `feedback_active` selects the field; `warp_s` controls geometry. The coordinate homotopy is
\[
F_s(x)=(x_1,x_2+s x_1^2),\qquad 0\le s\le1.
\]
Every retained source sample has the same point correspondence throughout the morph. Vector arrows are based at \(F_s(x)\) and oriented using \(DF_s(x)f(x)\), **not** by mapping finite arrow endpoints. Intermediate homotopy frames are geometric interpolation with the model clock frozen, not a newly asserted physical ODE. The final leftward shift is layout only.

## Rendering and reproduction

Environment used: Python virtual environment `/workspace/.venvs/manim`, Manim Community 0.22.0, NumPy 2.5.4, SciPy 1.18.1; FFmpeg and FFprobe on PATH. `unittest` requires no pytest installation.

Run from `/workspace/Manims/feedback_linearization_warp`:

```bash
export PATH=/workspace/.venvs/manim/bin:$PATH

/workspace/.venvs/manim/bin/python -m unittest test_feedback_linearization_warp -v

/workspace/.venvs/manim/bin/manim -ql --config_file ./manim.cfg \
  --disable_caching --progress_bar none --format mp4 \
  -o feedback_linearization_warp_preview \
  feedback_linearization_warp.py FeedbackLinearizationWarp

/workspace/.venvs/manim/bin/manim -qh --config_file ./manim.cfg \
  --resolution 1920,1080 --disable_caching --progress_bar none --format mp4 \
  -o /workspace/Manims/feedback_linearization_warp/feedback_linearization_warp.mp4 \
  feedback_linearization_warp.py FeedbackLinearizationWarp
```

`-ql` selects 854×480 at 15 fps; `-qh` selects 1920×1080 at 60 fps, overriding the configured default rate. Preview opening is disabled. Media configuration is established before Scene construction. The canonical final MP4 is at the directory root; the preview and regenerable Manim intermediates use `media/`.

## Implementation and coverage

- Open trajectories: 160 fixed-step RK4 samples, continuously interpolated; tests compare with independent SciPy integration.
- Closed trajectories: 140 analytic samples; the moving marker and partial trail endpoint use the same exact analytic state at fractional model times.
- Curves are stroke-only (`fill_opacity=0`). The real production curve factories are exercised by behavior tests, including updater attachment, opacity, endpoints and final pair construction.
- Nonlinear horizontal grid lines use 65 source samples; vertical lines use 5. The bounded source patch is x in `[-1.5, 1.5]`, y in `[-1.70, -0.36]`.
- The plot window is x in `[-3.1, 2.9]`, y in `[-2.05, 2.05]`, with equal model-to-screen scaling. Arrow anchors are culled for the morph.
- Arrows have fixed display length: **direction only, not speed**. True zero vectors have no displayed direction.
- Removed open-trail updaters are cleared at 8 seconds. Remaining grid, path, marker and field updaters are cleared for the final freeze.
- Tests cover the exact model/feedback signs, inverse map, chain rule, independent open ODE comparison, closed invariants, fractional endpoints, source-point correspondence, sampled geometry bounds, real mobject behavior and a supplementary no-text AST audit.
- Bound tests sample homotopy values; they are not a formal continuum proof or exhaustive pixel inspection. The final-pair data tests primarily check endpoints. Actual visual review and full-file decode evidence are recorded separately in `DELIVERY.md`.

### FL1–FL6 rationale

| Gate | Implementation rationale |
|---|---|
| FL1 | Feedback visibly rearranges the field before the separate exact coordinate morph. |
| FL2 | One named example and finite source/viewport patches; no universal linearizability claim. |
| FL3 | The full nonlinear map and its exact differential are evaluated; no Jacobian approximation replaces the map. |
| FL4 | One feedback-linearization consequence only; no unrelated control-theory detour. |
| FL5 | Open horizontal → closed parabolic → same closed paths mapped to horizontal. |
| FL6 | The derivation above identifies the canceled term and explains why feedback and coordinates must appear together. |

## Files and useful interfaces

- `feedback_linearization_warp.py`: scene and pure mathematical helpers.
- `test_feedback_linearization_warp.py`: 23 standard-library unit/behavior tests.
- `manim.cfg`: supported `[CLI]` configuration; white background, noninteractive preview, local media.
- `feedback_linearization_warp.mp4`, `poster.png` (18 seconds), `final_frame.png`.
- `DELIVERY.md`, `SHA256SUMS`, `verification/`, `review/`: delivery evidence and review material.

Useful helpers: `open_rhs`, `closed_rhs`, `alpha`, `phi`, `phi_inv`, `F_s`, `DF_s`, `pushforward_field`, `closed_state`, `simulate_open`, `build_trajectory_data`, `get_closed_trail_prefix`, `make_trajectory_curve`, `make_closed_trajectory_curve`, and `make_final_source_parabolas_and_dots`.

## Limits

Grid/path segments are dense polygonal approximations; open states additionally use numerical integration/interpolation. Exact model/map evaluation does not mean a continuum is rasterized without sampling. Visual review samples timestamped frames plus an overview, not every decoded frame, and automatic OCR is unavailable on this host. The optional outer controller is intentionally omitted. This delivery does not embed or play the video in Slidev, and it does not certify a theorem about arbitrary nonlinear systems.
