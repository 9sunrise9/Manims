# Feedback linearization: closed-loop coordinate warp

## 当前成片

黑色实线保留原轴身份，蓝色虚线直轴在 \(s=1\) 显示。变换段只显示 \(q=F_s(x)\)、当前 \(s\) 和冻结于 \(t=2.65\) 的模型时间。线性坐标端明确显示 \(\dot z_2=v=0\)。网格随 \(F_s\) 变形，背景流线已移除。两段运动均以每视频秒 0.2 模型时间单位推进。

`feedback_linearization_warp.mp4` 与 `FeedbackLinearizationWarp/feedback_linearization_warp.mp4` 逐字节一致。实测 H.264/yuv420p、1920×1080、30 fps、1163 帧、38.766667 s。SHA-256 `1e6db60f523cbc84b6b5fd9f884daa054670f1bb51e91b838531f83ed3ed13b5`。海报取自 33 s，末帧截图取自 38.7 s。

`python -m pytest -q -p no:cacheprovider` 通过 21 项。Manim CE 0.22.0 以 `--disable_caching -r 1920,1080 --fps 30` 重渲染，FFmpeg 全片解码无错。抽查 8、21、33 s 三个阶段。Chromium 以原速播至片尾，无媒体错误，浏览器报告 3 个掉帧。

## 历史版本记录

以下时间表、流线配置与校验值保留供查阅，对应旧版成片。

Manim scene `FeedbackLinearizationWarp` — 欧式闭环抛物相轨经同伦 \(F_s\) 拧成线性坐标中的水平轨。  
正式成片：`feedback_linearization_warp.mp4`（1920×1080、30 fps）。配套：`MATH_DERIVATION.md`、`DEV_NOTES.md`、`REVISION_20261018.md`。  
**勿进 Slidev figures。** 本片 \(v=0\)，不做 \(k\) 增益镇定。

## Exact mathematical contract

\[\dot x=(x_2+x_1^2,u),\quad \Phi(x)=(x_1,x_2+x_1^2),\quad z_2=x_2+x_1^2.\]
With \(\alpha(x)=-2x_1z_2\), \(u=\alpha+v\), and \(v=0\), transformed dynamics are \(\dot z_1=z_2,\dot z_2=0\). Thus \(c=z_2\) is invariant and from \(x(0)=(a,c-a^2)\): \(x_1(t)=a+ct, x_2(t)=c-x_1(t)^2\). Paths are curved parabolic slices in \(x\) and horizontal lines in \(z\).

The main event is \(F_s(x)=(x_1,x_2+s x_1^2)\), \(s:0\to1\). Grid, axes, paths, markers, and the background streamline layer share \(F_s\). The field is integrated as real streamlines of `closed_rhs` in source coordinates; at each frame its geometry is carried by \(F_s\) and its traveling brightness bands use \(\|DF_s(x)f_{\rm closed}(x)\|\). This is the instantaneous pushforward field \(DF_s f_{\rm closed}\); the map-velocity term is intentionally excluded. Physical clock freezes during the homotopy. On-screen text is limited to axis labels \(x_1/x_2\to z_1/z_2\) and the bold fixed relation \(z_1=x_1,\ z_2=x_2+x_1^2\).

## Timeline (video seconds, current source)

| Approx. seconds | Action | Physical clock |
|---|---|---|
| 0–0.5 | Complete axes/grid/formula/field/histories are visible at \(t=0\), held without fade | 0.35 |
| 0.5–0.65 | Pretravel history hold | 0.35 |
| 0.65–5.15 | Closed-loop curved \(x\) motion | 0.35 → 2.65 |
| 5.15–5.65 | Pre-morph hold; formula brightens | Frozen at 2.65 |
| 5.65–21.65 | Dominant continuous coordinate morph | Frozen at 2.65 |
| 21.65–30.65 | Genuine horizontal \(z\) motion; labels → \(z_1,z_2\) | 2.65 → 4.45 |
| 30.65–31.15 | Final hold | 4.45 |

Total expected runtime is approximately **31.15 s** (frame-quantized in the rendered file).

## Visual revision

The prior arrow lattice has been replaced by real closed-loop streamlines. The sparse background retains `cell=(2.15,1.9)`, `key_spacing=.58`, color `#7890A0`, and opacity scale `.34`; it omits trajectory-family keys within `.55`. The local true-flow layer uses `cell=(0.58,0.52)`, `key_spacing=.11`, color `#617381`, opacity scale `.78`, and admits families `.08–.55` away from the trajectory invariants. Both layers enforce a **mapped display-space minimum clearance** of `0.045` Manim scene units: mapped streamline and analytic path polylines are compared using minimum segment-to-segment distance at 101 evenly spaced homotopy values including \(s=0,1\). This is a sampled-grid check, not a continuous-in-\(s\) proof. This is not source-coordinate distance. The bound is approximately 2.7 px at 854×480 and 6.1 px at 1920×1080. Local candidates remain within 1.5 scene units of at least one path family. Behavioral tests quantify local path-sample coverage against sparse-background coverage, verify local sample count, and check every streamline's clearance. Travel-time bands use \(\|DF_s f_{\rm closed}\|\); during the morph this is the instantaneous pushforward field only, excluding \(\partial_sF_s\,\dot s\), with timeline unchanged.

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

Preview (854×480, 15 fps, 470 frames, 31.333333 s) is available at `feedback_linearization_warp_preview.mp4` and `FeedbackLinearizationWarp/feedback_linearization_warp_preview.mp4` (SHA-256 `e507f8b8c40e17b229b6faf34fd986ed8074dc04943c39d286660666839de50c`).

Formal delivery `feedback_linearization_warp.mp4` and `FeedbackLinearizationWarp/feedback_linearization_warp.mp4`: H.264/yuv420p, 1920×1080, 30 fps, 936 frames, 31.2 s; identical SHA-256 `c15576014f581884441d85306257cbdcfe3a810d592103a27f4dedd1793d6f56`. `poster.png` (29.0 s) SHA-256 `99e7a56e778ca01f204c5d6b789a72deffe83592190ea5eca2ac5123d0df4b50`; `final_frame.png` SHA-256 `aad801bb44ae3c3f19ea7d71e49984493877f1a2a12bf6e75a18ee9304097dac`.

The final z segment is genuine model advancement from 2.65 to 4.45 over 9 video seconds (0.2 model units/video second), not a longer static hold. All 19 unit tests pass; the new scene-level timing test binds the actual z-phase plays and model-clock advance to this contract. The 31.2 s formal file decoded without errors. Visual review of the preview found continued motion through the late z phase and all state points inside frame; the \(z_1\) subscript nearly touches the diagonal axis and the parabola clips at the top border during the morph, both unchanged from the prior design and not caused by this timing change.

See `DEV_NOTES.md` for r4–r7 history and preview paths; `MATH_DERIVATION.md` for the locked derivation.
