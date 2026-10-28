# 交互式 Manim 幻灯片使用说明

## 安装 manim-slides

```bash
pip install manim-slides
```

## 生成交互式幻灯片

须在 `Manims/achieve/` 目录下执行（`manim-slides render` 会写入 `./slides/`）：

```bash
manim-slides render --CE -- lyapunov/Laypnuov.py LyapunovGuidance2DSlide
```

或者使用质量参数：

```bash
manim-slides render --CE -- lyapunov/Laypnuov.py LyapunovGuidance2DSlide -ql  # 低质量，快速预览
manim-slides render --CE -- lyapunov/Laypnuov.py LyapunovGuidance2DSlide -qh  # 高质量（1920×1080@60，课件实际使用）
```

> **版本注意**：manim-slides 5.7.0 与 Manim 0.22.0 不兼容，`Slide.__init__` 会写
> `config["write_to_movie"]`、渲染结束前会写 `config["max_files_cached"] = inf`，
> 而这两个配置项在 0.22 中已移除/收紧，直接运行会抛
> `AttributeError: type object 'ManimConfig' has no attribute 'write_to_movie'`。
> 在版本对齐前，请用 `LyapunovGuidance2DVideo`（普通 Scene）渲染相平面动画页：
> `manim --resolution 1920,1080 --frame_rate 60 Manims/achieve/lyapunov/Laypnuov.py LyapunovGuidance2DVideo`。

> `manim-slides render` 需要 `--CE --` 前缀（5.7 版 CLI 语法），场景名为
> `LyapunovGuidance2DSlide`（幻灯片版）或 `LyapunovGuidance2DVideo`（连续播放版），
> 源码位于 `Manims/achieve/lyapunov/Laypnuov.py`；请在 `Manims/achieve/` 下执行，这样
> 清单与片段会写进归档的 `achieve/slides/`，与现有产物一致。

## 播放交互式演示

生成后，使用以下命令播放：

```bash
manim-slides LyapunovGuidance2DSlide
```

## 控制键说明

* **鼠标点击** 或 **空格键** 或 **→** : 下一步
* **← (左箭头)**: 上一步
* **Esc** 或 **Q**: 退出
* **R**: 重新开始
* **P**: 暂停/继续自动播放

## 导出为独立 HTML 文件（可分享）

```bash
manim-slides convert LyapunovGuidance2DSlide slides.html --open
```

这会生成一个可以在浏览器中打开的 HTML 文件，可以直接分享给别人，无需安装任何软件！

归档目录中的现成产物已按此约定存放：在 `Manims/achieve/` 下执行时，`slides/LyapunovGuidance2D.json`
引用 `slides/files/LyapunovGuidance2D/*.mp4`，生成的 HTML 落在 `achieve/slides.html`，
其引用的视频资源落在 `achieve/slides_assets/`。这几项都属于归档的黑底幻灯片产物，不在仓库根目录。

## 导出为 PowerPoint 或 PDF

```bash
# 导出为 PowerPoint
manim-slides convert LyapunovGuidance2DSlide slides.pptx

# 导出为 PDF（需要安装 playwright）
manim-slides convert LyapunovGuidance2DSlide slides.pdf
```

## 代码中的暂停点

在代码中使用 `self.next_slide()` 标记每个暂停点，演示时点击才会继续。

当前幻灯片包含以下步骤：
01. 显示标题
02. 展示系统方程
03. 选择Lyapunov函数
04. V的性质
05. 计算V的导数
06. 代入系统方程
07. 化简结果
08. 显示结论
09. 进入第二页（相平面）
10. 显示坐标轴
11. 显示向量场
12. 显示Lyapunov等值线
13. 主轨迹动画
14. 多轨迹烟花效果
15. 最终结论

每一步都需要点击或按键才能继续！
