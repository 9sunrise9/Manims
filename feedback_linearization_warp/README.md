# Feedback linearization: closed-loop coordinate warp

Manim scene `FeedbackLinearizationWarp` — 欧式闭环抛物相轨经同伦 \(F_s\) 拧成线性坐标中的水平轨。  
正式成片：`feedback_linearization_warp.mp4`（1920×1080、30 fps）。配套：`MATH_DERIVATION.md`、`DEV_NOTES.md`、`REVISION_20261018.md`。  
**勿进 Slidev figures。** 本片 \(v=0\)，不做 \(k\) 增益镇定。

## Exact mathematical contract

\[\dot x=(x_2+x_1^2,u),\quad \Phi(x)=(x_1,x_2+x_1^2),\quad z_2=x_2+x_1^2.\]
With \(\alpha(x)=-2x_1z_2\), \(u=\alpha+v\), and \(v=0\), transformed dynamics are \(\dot z_1=z_2,\dot z_2=0\). Thus \(c=z_2\) is invariant and from \(x(0)=(a,c-a^2)\): \(x_1(t)=a+ct, x_2(t)=c-x_1(t)^2\). Paths are curved parabolic slices in \(x\) and horizontal lines in \(z\).

The main event is \(F_s(x)=(x_1,x_2+s x_1^2)\), \(s:0\to1\). Grid, axes, paths, and markers share \(F_s\); arrows use \(DF_s(x)f_{\mathrm{closed}}(x)\). Physical clock freezes during the homotopy. On-screen text is limited to axis labels \(x_1/x_2\to z_1/z_2\) and the fixed formula \(z_1=x_1,\ z_2=x_2+x_1^2\).

## Timeline (video seconds, r7)

| Approx. seconds | Action | Physical clock |
|---|---|---|
| 0–0.5 | Axes/grid/formula establish; curved history already initialized | 0.35 |
| 0.5–0.65 | Pretravel history hold | 0.35 |
| 0.65–5.15 | Closed-loop curved \(x\) motion | 0.35 → 2.65 |
| 5.15–5.65 | Pre-morph hold; formula brightens | Frozen at 2.65 |
| 5.65–21.65 | Dominant continuous coordinate morph | Frozen at 2.65 |
| 21.65–25.65 | Genuine horizontal \(z\) motion; labels → \(z_1,z_2\) | 2.65 → 3.15 |
| 25.65–26.15 | Final hold | 3.15 |

## Commands

```bash
/workspace/.venvs/manim/bin/python -m unittest test_feedback_linearization_warp -v

# Preview (854×480 @15)
PATH=/workspace/.venvs/manim/bin:$PATH \
  manim -ql --config_file ./manim.cfg \
  feedback_linearization_warp.py FeedbackLinearizationWarp

# Formal 1080 (cfg: 1920×1080 @30)
PATH=/workspace/.venvs/manim/bin:$PATH \
  manim --format mp4 --config_file ./manim.cfg \
  feedback_linearization_warp.py FeedbackLinearizationWarp

ffmpeg -y -v error \
  -i ./media/videos/FeedbackLinearizationWarp.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an \
  feedback_linearization_warp.mp4
```

See `DEV_NOTES.md` for r4–r7 history and preview paths; `MATH_DERIVATION.md` for the locked derivation.
