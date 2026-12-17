# 对合性与 Frobenius 定理

本目录使用同一组二维常秩分布制作两部三维影片。既有 `../involutivity/` 是另一套历史算例，独立保留。

- **对合性**：从原点依次执行等时长的 `X → Y → −X → −Y`。正例的有限净位移为 `(0, ε·expm1(ε), 0)`，除以 `ε²` 才在极限中得到非零、面内的李括号。反例的有限净位移为 `(0, 0, ε²)`。
- **Frobenius**：此处比较等坐标增量，不是等流时间。正例的两条路径拼出同一张积分曲面 `z=xy`；反例虽有合法的一维积分曲线，两个路径族拼出的候选面均不满足二维切向条件。一般定理的前提为光滑常秩分布。

Slidev 接入目标：`Nonlinear_course/slidev/Lecture7/slides.md` 的既有 6.9、6.10 页面；沿用同章 `animations/` 媒体目录和带 `controls` 的 `<SlidevVideo>`，不新建教学页。

## 复现

从 Manims 根目录运行；依赖 Manim CE 0.22.0、LaTeX、dvisvgm 和 FFmpeg。画面文字全部为 MathTex 公式（左上角固定公式卡片，无中文说明行）。运行前先用 `python -m manim --version` 确认同一解释器能加载 Manim 和它的依赖。若本机仍缺 NetworkX，本次使用的临时依赖目录可在存在时通过 `export PYTHONPATH="/tmp/manims-frobenius-runtime.O1dqQ0${PYTHONPATH:+:$PYTHONPATH}"` 加入；临时目录不存在时应在 Manim 所在环境安装 NetworkX。

```sh
python -m unittest -v frobenius_animations.test_math_cases
python -m manim -r 1920,1080 --fps 30 --media_dir /tmp/involutivity-render \
  frobenius_animations/frobenius_involutivity.py FrobeniusInvolutivity
python -m manim -r 1920,1080 --fps 30 --media_dir /tmp/integrability-render \
  frobenius_animations/frobenius_integrability.py FrobeniusIntegrability
```

并行渲染必须使用独立 `--media_dir`，避免临时 TeX/SVG 文件相互删除。

## 交付检查

数学测试 6 项通过。两部成片均为 1920×1080、30 fps、H.264/yuv420p、无音轨，均通过 `ffmpeg -v error -xerror` 完整解码。面板为左上角纯数学公式卡片（无中文解说行）。抽查了改版后 17 张低清帧；这不等于全速播放审查。

| 影片 | 成片时长 | 帧数 | 海报 PNG（时间码） |
|---|---:|---:|---|
| `frobenius_involutivity.mp4` | 48.000 秒 | 1440 | `frobenius_involutivity_poster.png`（48 秒） |
| `frobenius_integrability.mp4` | 53.000 秒 | 1590 | `frobenius_integrability_poster.png`（52 秒） |
