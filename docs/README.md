# 统计动画示例（Manim Community）

包含一个演示均值与方差的场景： `MeanVarianceDemo` ，以及二阶非线性系统的李雅普诺夫稳定性场景： `LyapunovGuidance2DSlide` （交互式幻灯片）与 `LyapunovGuidance2DVideo` （连续播放）。

## 运行环境

* macOS
* 需要安装 `ffmpeg` 与 Python 包 `manim`、`numpy`

### 安装依赖

使用 Homebrew 安装 `ffmpeg` ：

```bash
brew install ffmpeg
```

使用 pip 安装 Python 依赖：

```bash
python3 -m pip install -r Manims/requirements.txt
```

如未使用 `requirements.txt` ，也可直接：

```bash
python3 -m pip install manim numpy
```

## 运行示例

预览快速渲染（低分辨率，预览到窗口）：

```bash
manim -pqh Manims/achieve/statistics/statistics_scenes.py MeanVarianceDemo
```

李雅普诺夫渐近稳定演示（`Manims/achieve/lyapunov/Laypnuov.py`，幻灯片版 + 连续播放版；该黑底旧教学片段目录现已归档到 `Manims/achieve/`）：

```bash
manim -pqh Manims/achieve/lyapunov/Laypnuov.py LyapunovGuidance2DVideo
```

交互式幻灯片需在 `Manims/achieve/` 下执行（manim-slides 会写入 `./slides/`）：

```bash
cd Manims/achieve
manim-slides render --CE -- lyapunov/Laypnuov.py LyapunovGuidance2DSlide -qh
```

单初值李雅普诺夫稳定性演示：

```bash
manim render \
  "Manims/stability_definition/lyapunov_stability/lyapunov_stability_animation.py" LyapunovStabilityAnimation
```
全局稳定但非吸引（保守 Duffing，`GlobalStability`）：

```bash
manim render -q h --resolution 1440,1080 --frame_rate 30 \
  --media_dir 'stability_definition/global_stability' \
  'stability_definition/global_stability/global_stability.py' GlobalStability
```

全局渐近稳定（阻尼 Duffing，`GlobalAsymptoticStability`）：

```bash
manim render \
  --media_dir 'stability_definition/global_asymptotic_stability' \
  'stability_definition/global_asymptotic_stability/global_asymptotic_stability.py' GlobalAsymptoticStability
```

视频输出分别为 `stability_definition/global_stability/videos/global_stability/1080p30/GlobalStability.mp4` 和 `stability_definition/global_asymptotic_stability/videos/global_asymptotic_stability/1080p30/GlobalAsymptoticStability.mp4`。

> 注（2026-12-17 结构整理）：上述 `videos/` 输出目录已移除；当前成片位于 `stability_definition/global_stability/global_stability.mp4` 与 `stability_definition/global_asymptotic_stability/global_asymptotic_stability.mp4`。


导出更高清的视频：

```bash
manim -pql Manims/achieve/statistics/statistics_scenes.py MeanVarianceDemo
manim -p Manims/achieve/statistics/statistics_scenes.py MeanVarianceDemo
manim -pql Manims/achieve/lyapunov/Laypnuov.py LyapunovGuidance2DVideo
manim -p Manims/achieve/lyapunov/Laypnuov.py LyapunovGuidance2DVideo
```

## 内容说明

* `MeanVarianceDemo`：通过标准正态样本的批量更新，动态展示样本均值和样本方差的收敛趋势；使用柱状图近似展示样本分布的直方图
* `LyapunovGuidance2DSlide` / `LyapunovGuidance2DVideo`：二阶非线性系统（非线性弹簧-阻尼），展示相平面上的李雅普诺夫等值线、多个初值轨迹（“烟花”），以及 \(V(t)\) 单调下降曲线；说明 \(\dot{V}=-k_2 x_2^2\le0\) 与 LaSalle 推论的渐近稳定性。相平面动画页左上角常驻显示系统模型 \(\dot{x}_1=x_2,\ \dot{x}_2=-x_1-x_2-0.6x_1^3\)（\(k_1=k_2=1,\alpha=0.6\) 代入值）与随主轨迹连续变化的 \(x_1(t),x_2(t)\) 读数；读数由 `MoveAlongPath` 相同的 `point_from_proportion` 映射取得，与画面运动点严格同步
* `Manims/achieve/lyapunov/LyapunovGuidance2DVideo.mp4`：按上述命令渲染的 `LyapunovGuidance2DVideo` 成片（1920×1080@60，48.6 s），供改动后审看；交互式幻灯片子片段（`Manims/achieve/slides_assets/`、`Manims/achieve/slides/`、`Manims/achieve/slides.html`）需在 manim-slides 与 Manim 版本对齐后重新生成，详见 `Manims/docs/README_SLIDES.md`
* `LyapunovStabilityAnimation`：仅展示一个初始状态对应的轨迹如何满足李雅普诺夫稳定性的 \(\epsilon\)-\(\delta\) 条件（初值位于 \(\delta\) 邻域内，轨迹始终留在 \(\epsilon\) 邻域内）；这说明稳定性，不表示轨迹渐近收敛到平衡点。画面左上角常驻显示系统模型 \(\dot{x}_1=x_2,\ \dot{x}_2=-x_1-3x_1^3\) 与沿轨迹连续变化的 \(x_1(t),x_2(t)\) 读数（读数直接取自运动点所处位置，与轨迹绘制严格同步）。与 `LyapunovGuidance2DSlide` / `LyapunovGuidance2DVideo` 展示多个初值轨迹及 \(\dot{V}\le0\)、LaSalle 推论的渐近稳定性不同

## 后续可扩展

* `LLNDemo`：大数定律，演示样本均值随样本量增大收敛到期望
* `CLTDemo`：中心极限定理，演示独立同分布样本的和/均值逐渐接近正态分布
* 噪声与滤波：将统计概念与控制中的噪声建模、估计联系起来
* Lyapunov 扩展：添加向量场箭头、不同非线性项（饱和/死区）、控制律切换对 \(V\) 的影响
