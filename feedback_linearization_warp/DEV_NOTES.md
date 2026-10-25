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
| 视频相位 | establish 0.5 + pretravel 0.15 + opening 4.5 + pre-morph hold 0.5 + morph 16 + z 9 + freeze 0.5 ≈ **31.15 s**（帧量化后略差） |
| 模型时间 | opening → 2.65；morph/hold 冻；z → 4.45（变换后推进 1.8 个模型时间单位） |

## 验收命令

在目录 `feedback_linearization_warp/` 下：

```bash
python3 -m unittest test_feedback_linearization_warp -v  # 19 tests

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

## 当前改造（瞬时推前流场与排版）

- 坐标关系改为 `MathTex`，共享 `BOLD_TEX_TEMPLATE`，字号 `FORMULA_FONT_SIZE=32`；去除此前的小字号、浅色 `Text` 样式。
- 画幅坐标框放大至 `12.7×7.4`，轴线 `2.8`、网格 `1.7`、网格透明度 `.34`，状态点半径 `.105`。用户反馈 z 平面仿真时间太短；变换后真实运动段从 `T_MODEL_MORPH=2.65` 延长至 `T_MODEL_END=4.45`，视频时长 `T_Z=9s`（此前一轮为 `4.25`/`8s`）。仿真速率保持 `0.2` 模型时间单位/视频秒不变，因此本轮是**真实模型推进**（2.65 → 4.45，1.8 个模型时间单位），不是用静帧 hold 顶替运动。所有种子终点保持在可见 \(z_1\) 范围内。
- 本轮时间线（用户明确批准）：z 水平运动段 **21.65–30.65 s**，模型钟 2.65 → 4.45；末帧静置 **30.65–31.15 s**；标称全片约 **31.15 s**、正式片按30 fps量化为 **31.2 s / 936帧**。模型时间↔视频时间映射为 0.2 模型时间单位/视频秒，z 段全程是真实模型推进，不用静帧 hold 代替运动。预览、正式片、海报与末帧均已重渲并核对，19项单测全部通过；具体规格与哈希见本节下方。
- 删除箭头格场，改由 `_shared/mapped_flow_field.py` 生成闭环 RHS `closed_rhs` 的 RK4 真流线；每条源流线通过当前 `F_s` 映射。每帧由映射弧长与局部 \(\|DF_s f\|\) 重算 \(\tau=\int d\ell/\|DF_s f\|\)，亮带由原有模型时钟驱动。该契约是瞬时推前场，明确不包含 \((\partial F_s/\partial s)\dot s\)。
- 保留稀疏背景种子 `cell=(2.15,1.9)`，另加局部真实流线层 `cell=(1.0,.9)`，按 `key_spacing=.22` 加密，并取距轨迹不变量 `.08–.55` 的候选家族。对两层每条实际流线另测显示空间 clearance：流线与每条解析相轨分别经 \(F_s\)+`Axes.c2p` 变换，在包含端点的101个等距 \(s\in[0,1]\) 样本上，计算精确线段对线段最小距离；仅接受至少 `.045` Manim 场景单位（854×480约2.7 px，1920×1080约6.1 px）的线。这是采样网格上的检测值，不是连续 \(s\) 下界证明。实现预先映射并复用全部相轨的101组折线；每条待检流线按线段 AABB 的保守距离下界分块筛除不可能成为最短间隙的线段对，再精算余下线段对，几何结果与阈值不变。局部线仍限制在1.5场景单位内，保持贴近轨迹的密度。
- 当前预览：H.264/yuv420p、854×480、15 fps、470 帧、31.333333 s，两个预览副本 SHA-256 均为 `e507f8b8c40e17b229b6faf34fd986ed8074dc04943c39d286660666839de50c`。当前正式片：H.264/yuv420p、1920×1080、30 fps、936 帧、31.2 s；输出与两个正式副本 SHA-256 均为 `c15576014f581884441d85306257cbdcfe3a810d592103a27f4dedd1793d6f56`。`poster.png` 取自 29.0 s（SHA-256 `99e7a56e778ca01f204c5d6b789a72deffe83592190ea5eca2ac5123d0df4b50`），`final_frame.png` 为末帧（SHA-256 `aad801bb44ae3c3f19ea7d71e49984493877f1a2a12bf6e75a18ee9304097dac`）。正式 MP4 全片 FFmpeg 解码通过。
