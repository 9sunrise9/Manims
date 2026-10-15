# 李括号四步流动动画

本目录交付一个 50 秒、三段式、16:9 单一 Manim 场景。画面严格无文字：不显示标题、坐标标签、数字、步骤符号、公式、注释或字幕；公式与模型说明仅记录在本 README。动画保留白底、蓝色 \(X\)、橙色 \(Y\)、灰色无标记坐标轴、金色状态点、无箭头轨迹、场箭头、局部速度箭头和洋红残差向量。没有音轨，也未修改或复制任何 Slidev 文件。

## 数学模型与精确流

从 \(p_0=(0,0)\) 依次按 \(+X,+Y,-X,-Y\) 流动，每步数学流动时间 \(t=1\)。视频秒数不是数学时间：每个 3 秒步长槽使用一个线性进度，前 2.6 秒完成该步精确流动，最后 0.4 秒保持精确端点；状态点、当前轨迹段端点和局部速度箭头共享同一解析进度状态。

- **A，常值场**：\(X=(1,0)\)、\(Y=(0,1)\)。端点依次为 \((0,0),(1,0),(1,1),(0,1),(0,0)\)，所以 \(\Delta p=0\)，且 \([X,Y](p_0)=DY\cdot X-DX\cdot Y=(0,0)\)。
- **B，仿射场**：\(X=(1,0)\)、\(Y=(0,1+0.6x)\)。端点依次为 \((0,0),(1,0),(1,1.6),(0,1.6),(0,0.6)\)，所以 \(\Delta p=(0,0.6)\)，且 \([X,Y](p_0)=(0,0.6)\)。本仿射例对任意步长 \(t\) 的解析净位移为 \(t^2[X,Y](p_0)\)。

`flow_segment` 按每一段的闭式流计算位置，不用欧拉步进。沿当前 \(+X/-X\) 段，\(X\) 速度恒为 \((\pm1,0)\)；沿当前 \(+Y/-Y\) 段，\(x\) 固定，所以 \(Y\) 速度也恒定。线性段内插因此就是该向量场的精确流。测试会检查两种场的端点、中点、李括号、任意 \(t\) 的净位移，以及解析轨迹导数与实际有符号场的一致性。

背景中各有 30 个固定二维场箭头：蓝色 \(X\) 与橙色 \(Y\) 网格交错排列，背景箭头始终指向正向。\(Y\) 箭头不归一化，长度共用同一比例并反映真实速度；仿射网格覆盖 \(x<0,x=0,x>0\)。10 个全局和 4 个局部 FlowTracer 使用同一解析流、0.12 模型单位的短线段及低于轨迹/状态点的图层；描边宽 3.2、运动中峰值不透明度 0.96/0.98，使短线可与较淡的固定箭头区分。每个 0.42 进度周期最多存活 0.22，接近运动端点短暂淡出，并在每个 0.4 秒保持及 Part C 前停用。动态局部速度箭头尾端与金色点中心重合，负向控制时反向；仿射场在 \(x=1\) 的 \(+Y\) 箭头是 \(x=0\) 的 \(-Y\) 箭头长度的 1.6 倍。

Part A 的闭合由路径回到原点及原点环脉冲表达；Part B 的非闭合由实际端点、轨迹和零端点缓冲的洋红残差向量表达。Part C 只显示同尺度的两组几何图形，不叠加标题、面板名、步骤符号或公式。下式是本 README 中的数学说明，**不显示在视频画面**：
\[
\Delta p=t^2[X,Y](p_0)+O(t^3).
\]
其中 \(t\) 是模型步长，不是 MP4 播放秒数；每步模型时间为 \(t=1\)。仿射例对任意步长的精确净位移为 \(t^2[X,Y](p_0)\)。一般渐近式不表示所有非恒定场都有非零净位移。

## 50 秒画面结构

| 视频区间 | 内容 |
|---|---|
| 0–3 s | 坐标轴、固定正向场箭头、原点环与状态点淡入 |
| 3–15 s | 常值场按 \(+X,+Y,-X,-Y\) 闭合；四步各为 2.6 s 线性运动 + 0.4 s 端点保持 |
| 15–20 s | 原点环轻脉冲；闭合轨迹静止保持 |
| 20–23 s | 橙色背景 \(Y\) 场由常值平滑变为随位置变化，旧轨迹淡出 |
| 23–35 s | 仿射场的四步不闭合运动；四步各为 2.6 s 线性运动 + 0.4 s 端点保持 |
| 35–40 s | 突出两段轨迹、显示实际终点并生长零端点缓冲的残差向量，随后稳定保持 |
| 40–45 s | 同尺度双面板平滑呈现，仅显示闭合与不闭合的几何结果 |
| 45–50 s | 双面板及轨迹静止保持 |

成片固定为 1920×1080、30 fps、1500 帧、50.000000 秒、H.264 `yuv420p`、无音轨、MP4 faststart。主场景坐标等比缩放；Part C 左右面板共用同一比例。动画运动只由线性进度驱动，淡入/强调仅作用于非运动视觉层。

## 构建

从本目录执行：

```bash
# 低清预览（960×540、15 fps）；输出在独立临时目录，不覆盖成片
LIE_BRACKET_PREVIEW=1 PYTHONDONTWRITEBYTECODE=1 \
  manim --format mp4 --media_dir /tmp/lie_bracket_dynamic_preview \
  lie_bracket_four_step_motion.py LieBracketFourStepMotion

# 正式 Manim 源渲染（1920×1080、30 fps）
PYTHONDONTWRITEBYTECODE=1 manim --format mp4 \
  --media_dir /tmp/lie_bracket_dynamic_render \
  lie_bracket_four_step_motion.py LieBracketFourStepMotion

# 最终 H.264 / yuv420p / faststart / 静音 MP4
ffmpeg -y -v error \
  -i /tmp/lie_bracket_dynamic_render/videos/lie_bracket_four_step_motion/1080p30/LieBracketFourStepMotion.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an \
  lie_bracket_four_step_motion.mp4

# 所有 PNG 均从最终 MP4 的具体帧提取；帧索引为 30 fps
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,60)' -fps_mode passthrough -frames:v 1 keyframes/stage_02s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,210)' -fps_mode passthrough -frames:v 1 keyframes/stage_07s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,390)' -fps_mode passthrough -frames:v 1 keyframes/stage_13s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,540)' -fps_mode passthrough -frames:v 1 keyframes/stage_18s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,660)' -fps_mode passthrough -frames:v 1 keyframes/stage_22s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,840)' -fps_mode passthrough -frames:v 1 keyframes/stage_28s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1020)' -fps_mode passthrough -frames:v 1 keyframes/stage_34s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1140)' -fps_mode passthrough -frames:v 1 keyframes/stage_38s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1440)' -fps_mode passthrough -frames:v 1 keyframes/stage_48s.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,225)' -fps_mode passthrough -frames:v 1 keyframes/tracer_visibility_07s5.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,855)' -fps_mode passthrough -frames:v 1 keyframes/tracer_visibility_28s5.png
ffmpeg -y -v error -pattern_type glob -i 'keyframes/stage_*.png' \
  -filter_complex 'scale=640:360,tile=3x3' -frames:v 1 keyframes/contact_sheet_3x3.png

# Existing scene-specific stills and poster alias, also sourced from the MP4
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,599)' -fps_mode passthrough -frames:v 1 keyframes/part_a_closed.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1199)' -fps_mode passthrough -frames:v 1 keyframes/part_b_nonclosed.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1499)' -fps_mode passthrough -frames:v 1 keyframes/part_c_comparison.png
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1499)' -fps_mode passthrough -frames:v 1 lie_bracket_four_step_motion_final.png

PYTHONDONTWRITEBYTECODE=1 python3 -B verify_lie_bracket_four_step_motion.py
PYTHONDONTWRITEBYTECODE=1 python3 -B test_verifier_failure.py
```

Manim may add TeX cache entries under `media/Tex`; existing cache files are retained. No preview output or temporary scripts are written into this directory.

## Current delivery and verification

`lie_bracket_four_step_motion.mp4` is the final encoded 1920×1080 H.264 `yuv420p` video. `ffprobe` reports 30/1 fps, 1500 frames, 50.000000 s and video-only streams; MP4 top-level boxes are `ftyp, moov, free, mdat` with `moov` before `mdat`. The complete file decodes successfully.

The low-resolution preview was rendered and visually inspected, then all nine requested teaching moments (2, 7, 13, 18, 22, 28, 34, 38 and 48 s) were extracted from the final MP4 and reviewed in the 3×3 contact sheet and the three scene keyframes. The delivered video has no on-screen writing; the shared-scale diagrams, closed loop, affine residual and endpoint marker remain visible without labels or formula overlays. Full-resolution OCR in Tesseract page modes 6 and 11 found no text in the isolated Part C heading/formula bands; pixel checks of those same bands are blank.

`PYTHONDONTWRITEBYTECODE=1 python3 -B verify_lie_bracket_four_step_motion.py` reports **68 PASS, 0 FAIL**. Checks include exact endpoints, midpoints, signed-field derivatives, brackets and model-time displacement for both cases; fixed-field directions and true speed lengths; local-arrow length/sign semantics; tracer pool size, exact motion and hold deactivation; visible off-path orange tracer pixels at 7.5 s (475) and 28.5 s (393), with zero at 5.8 s and 28.8 s; zero-progress trail hiding; shared-progress dot/trail/control-arrow alignment; no transient orange marks in the Part C comparison; equal comparison scale and zero-buffer residual endpoints; no-text source/OCR/pixel checks; codec, 1500 frames, duration, silence, faststart and full decode; hidden future path, static final hold, and exact MP4-frame identity of delivered images.

`PYTHONDONTWRITEBYTECODE=1 python3 -B test_verifier_failure.py` reports **PASS** for the verifier’s expected missing-video failure path.

### MP4-derived images

- `keyframes/stage_02s.png` (frame 60)
- `keyframes/stage_07s.png` (frame 210)
- `keyframes/stage_13s.png` (frame 390)
- `keyframes/stage_18s.png` (frame 540)
- `keyframes/stage_22s.png` (frame 660)
- `keyframes/stage_28s.png` (frame 840)
- `keyframes/stage_34s.png` (frame 1020)
- `keyframes/stage_38s.png` (frame 1140)
- `keyframes/stage_48s.png` (frame 1440)
- `keyframes/contact_sheet_3x3.png` (the nine stage images tiled without extra captions)
- `keyframes/part_a_closed.png` (frame 599)
- `keyframes/part_b_nonclosed.png` (frame 1199)
- `keyframes/part_c_comparison.png` (frame 1499)
- `lie_bracket_four_step_motion_final.png` (poster, frame 1499)
- `keyframes/tracer_visibility_07s5.png` (frame 225; active-motion visibility check)
- `keyframes/tracer_visibility_28s5.png` (frame 855; late-motion visibility check)

### Tracer visibility before/after

These uncropped, unannotated full-resolution frames compare the prior render with the current MP4 at matching playback times:

- Before: `keyframes/tracer_visibility_before_07s5.png`, `keyframes/tracer_visibility_before_28s5.png`
- After: `keyframes/tracer_visibility_07s5.png`, `keyframes/tracer_visibility_28s5.png`