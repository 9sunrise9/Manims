# 反馈线性化拧曲动画 — 开发笔记

与同目录 `feedback_linearization_warp.py`、正式片 `feedback_linearization_warp.mp4`、推导 `MATH_DERIVATION.md` 配套。  
仓：`9sunrise9/Manims`，路径 `feedback_linearization_warp/`。**勿进 Slidev figures。**

## 叙事定稿（r7）

用户拍板：**不做 \(k\) 反馈镇定**，聚焦「推到过程」——坐标变换 / 精确线性化如何把欧式弯曲相轨拧到线性坐标水平轨。

画面顺序：

1. 建立轴/网格/公式，已有预行弯曲史  
2. 欧式 \(x\) 空间闭环抛物轨加长推进  
3. 短暂停顿：左上 \(z_1=x_1,\ z_2=x_2+x_1^2\) 略提亮（物理钟仍冻）  
4. 主导 Morph：\(F_s\)，\(s:0\to1\)（约 16 s），物理钟冻结  
5. \(s=1\) 后 \(z\) 水平推进；轴标 \(x_1,x_2\to z_1,z_2\)

已删除：开↔闭环场箭闪切、`feedback_active`、开环场色。场箭始终为 `closed_rhs` 的微分推前。

## 修订摘要 r4–r7

| 版 | 要点 |
|---|---|
| **r4** | Morph 时横纵轴随 \(F_s\) 拧；网格铺满源矩形；纵轴 \(x=0\) 几何不变 |
| **r5** | `GRID_Y_MIN=Y_MIN-X_MAX²` 下扩；轴尖+标注；相轨加长；向量场全幅格点 |
| **r6** | 左上固定公式；开场欧式轨加长加快（模型开场端点 2.65）；种子微调 |
| **r7** | 去场切换；`T_PRE_MORPH_HOLD`；叙事改为推到过程；无 \(k\)；正式 1080 本笔记交付 |

更细证据见 `REVISION_20261018.md`。

## 关键常量（r7）

| 符号 | 值 |
|---|---|
| 视口 | \([X_{\min},X_{\max}]\times[Y_{\min},Y_{\max}]=[-3.1,3.1]\times[-2.2,2.2]\) |
| `GRID_Y_MIN` | \(-11.81\) |
| `SEEDS` | `(-1.6,0.70)`, `(-0.85,0.78)`, `(1.10,-0.72)` |
| 视频相位 | establish 0.5 + pretravel 0.15 + opening 4.5 + pre-morph hold 0.5 + morph 16 + z 4 + freeze 0.5 ≈ **26.15 s**（帧量化后略差） |
| 模型时间 | opening → 2.65；morph/hold 冻；z → 3.15 |

## 验收命令

在目录 `feedback_linearization_warp/` 下：

```bash
# 单测（期望 14 passed）
/workspace/.venvs/manim/bin/python -m unittest test_feedback_linearization_warp -v

# 低清预览（854×480 @15）
PATH=/workspace/.venvs/manim/bin:$PATH \
  manim -ql --config_file ./manim.cfg \
  feedback_linearization_warp.py FeedbackLinearizationWarp

# 正式 1080（cfg：1920×1080 @30；勿加 -ql）
PATH=/workspace/.venvs/manim/bin:$PATH \
  manim --format mp4 --config_file ./manim.cfg \
  feedback_linearization_warp.py FeedbackLinearizationWarp

# 成片落到根目录交付名（ffmpeg 再编码，与 involutivity 惯例一致）
ffmpeg -y -v error \
  -i ./media/videos/FeedbackLinearizationWarp.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an \
  feedback_linearization_warp.mp4

ffprobe -v quiet -print_format json -show_format -show_streams \
  feedback_linearization_warp.mp4
```

说明：本目录 `manim.cfg` 已设 `pixel_width=1920`、`pixel_height=1080`、`frame_rate=30`；`-ql` 会覆盖成预览规格。输出默认 `media/videos/FeedbackLinearizationWarp.mp4`（本 cfg 的 `video_dir`），再拷/再编码为根目录同名交付片。

## 预览路径（gitignore，一般不推仓）

| 版 | 路径 |
|---|---|
| r4 | `review/preview_r4/feedback_linearization_warp_preview_r4.mp4` |
| r5 | `review/preview_r5/feedback_linearization_warp_preview_r5.mp4` |
| r6 | `review/preview_r6/feedback_linearization_warp_preview_r6.mp4` |
| r7 | `review/preview_r7/feedback_linearization_warp_preview_r7.mp4` |

预览与 `**/review/`、`*_preview*.mp4` 在仓 `.gitignore` 中。

## 交付物（本回合）

- 源码 / 测试：`feedback_linearization_warp.py`，`test_feedback_linearization_warp.py`
- 正式片：`feedback_linearization_warp.mp4`（1080）
- 文档：`MATH_DERIVATION.md`，`DEV_NOTES.md`，`REVISION_20261018.md`
- **不做**：第二片（线性化后 \(k\) 反馈 + \(\Phi^{-1}\) 拉回欧式）；不进 Slidev

## 后续（用户已口头点题，另开任务）

同例设计线性化后的反馈控制，得闭环状态轨；在 \(z\) 中画闭环轨再 \(\Phi^{-1}\) 变回欧式空间，作为**另一动画**。

## 正式 1080 交付记录（2026-10-18）

- 测试：14 passed（渲前）。
- 渲染：`manim --format mp4 --config_file ./manim.cfg feedback_linearization_warp.py FeedbackLinearizationWarp`，约 714.6 s，exit 0。
- 根目录成片：`feedback_linearization_warp.mp4`
  - FFprobe：H.264 / yuv420p / **1920×1080** / **30 fps** / **786** 帧 / **26.200000 s**
  - SHA-256：`8ae46f99fc0cdcffe337590cbcba9944ac3088e2226f7d8c20ff47de0fa8aecf`
- 中间件：`media/videos/FeedbackLinearizationWarp.mp4`（gitignore）。
- 未进 Slidev；第二片未做。
