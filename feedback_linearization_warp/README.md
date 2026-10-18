# Feedback linearization: closed-loop coordinate warp

Text-free Manim scene `FeedbackLinearizationWarp` in `feedback_linearization_warp.py`. The revised preview is separate from the historical root `feedback_linearization_warp.mp4`, `poster.png`, and `final_frame.png`; those files do not evidence the revised scene. No Slidev integration or final render is claimed.

## Exact mathematical contract

\[\dot x=(x_2+x_1^2,u),\quad \Phi(x)=(x_1,x_2+x_1^2),\quad z_2=x_2+x_1^2.\]
With \(\alpha(x)=-2x_1z_2\), \(u=\alpha+v\), and \(v=0\), transformed dynamics are \(\dot z_1=z_2,\dot z_2=0\). Thus \(c=z_2\) is invariant and from \(x(0)=(a,c-a^2)\): \(x_1(t)=a+ct, x_2(t)=c-x_1(t)^2\). The paths are curved parabolic slices in x and horizontal lines in z.

The main event is \(F_s(x)=(x_1,x_2+s x_1^2)\), \(s:0\to1\). The same grid/path points and markers are mapped continuously; arrows use \(DF_s(x)f_{closed}(x)\). The physical clock is frozen throughout the homotopy. A brief frozen-state comparison changes open to closed vector-field arrows, then restores the closed field before motion. No open-loop trajectory is drawn. Grid and arrow anchors are culled against their full homotopy and arrow-length envelopes. Seeds span both signs of \(x_1\) and obey \(x_2(0)=c-a^2\).

## Timeline (video seconds)

| Approx. seconds | Action | Physical clock |
|---|---|---|
| 0–0.5 | Axes/grid establish; exact curved history already initialized at first displayed frame | 0.48 |
| 0.5–0.65 | Pretravel history hold | 0.48 |
| 0.65–1.15 | Frozen-state open-field then closed-field comparison | 0.48 |
| 1.15–6.15 | Closed-loop curved x motion | 0.48 → 1.25 |
| 6.15–22.15 | Dominant continuous coordinate morph | Frozen at 1.25 |
| 22.15–26.15 | Genuine horizontal z motion | 1.25 → 1.60 |
| 26.15–26.65 | Final hold; updater-driven effects frozen | 1.60 |

The short initial history is true pretravelled closed motion, sampled from the exact analytic solution. The homotopy is geometric, not an additional physical ODE.

## Preview and tests

From this directory:

```bash
/workspace/.venvs/manim/bin/python -m unittest test_feedback_linearization_warp -v
PATH=/workspace/.venvs/manim/bin:$PATH manim -ql --config_file ./manim.cfg feedback_linearization_warp.py FeedbackLinearizationWarp
```

Revised preview: `/workspace/Manims/feedback_linearization_warp/media/videos/FeedbackLinearizationWarp.mp4`. Manim and full-file FFmpeg decode exited 0. FFprobe reports H.264/yuv420p, 854×480, 15 fps, 398 frames, 26.533333 s (the timeline above is nominal before frame quantization). Independent visual review passed, with faint gray guides/field arrows noted as a contrast risk. Full verification details and review status: [REVISION_20261018.md](REVISION_20261018.md). The historical root video is not the revised preview.

Behavior tests cover feedback cancellation, exact closed states, curved opening, intermediate homotopy correspondence, differential pushforward, straight z motion, full sampled bounds for grid/path/arrows, and the production trail updater through the final z endpoint. No AST-only source-text assertions are used.
