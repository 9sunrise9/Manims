# 全局指数稳定（GES）· M13 与真实距离衰减

**目标合同**：一个上下垂直堆叠视频；顶部为 1920×1440 的相平面动画，底部为同宽 1920×720、含 τ 与 ‖z‖ 轴标签及公式的真实范数下降图。两部源片各 30 fps、390 帧、13 秒；合成为 1920×2160，保留同一时钟。

## 1. 数学合同与证明

模型：
\[
\dot z = (-0.3 I + \omega(t) J)z,\qquad J=\begin{pmatrix}0&-1\\1&0\end{pmatrix},\quad \omega(t)=1+0.35\sin t.
\]

解析流：
\[
z(\tau)=e^{-0.3\tau}R(\Theta(t_0,\tau))z_0,\qquad \|z(\tau)\|=e^{-0.3\tau}\|z_0\|,
\]
其中 \(\Theta(t_0,\tau)=\tau+0.35(\cos t_0-\cos(t_0+\tau))\)。

对第一部的 GES 论证，公共界仍为 M=1、λ=0.15：
\[
\|X(t_0,\tau,z_0)\|\le M\|z_0\|e^{-\lambda\tau}.
\]

第二部只绘制第一部远端初值 `FAR_INITIAL_STATE`（半径 6、相位 0.25+4π/3）对应轨迹的实际范数：`d(τ)=||analytic_state(τ, FAR_INITIAL_STATE)||=6e^{-0.3τ}`。两部使用相同解析模型与线性 τ 时钟；范数抹去角度，因此第二部不重复显示二维相轨迹。单条轨迹本身不证明全局稳定；全称结论来自解析模型与上述共同界，不通过第二部的视觉比较表达。

## 2. 参数

| 项 | 值 |
|---|---|
| 真实收缩率 a | 0.3 |
| 共同前因子 M | 1.0 |
| 共同指数率 λ | 0.15（故意取 a/2） |
| 角速度调制 ω(t) | 1 + 0.35 sin t |
| 代表初值半径 | 2.0、2.0、6.0 |
| 初值相位 | 0.25+2π/3、0.25+2π/3、0.25+4π/3 |
| 初值 t₀ | 0、π、0 |
| 模型→场景比例 | 等比例 0.55 |
| 画幅 | 顶部 1920×1440 (16×12)、底部 1920×720 (16×6)、合成 1920×2160 |
| 最终输出 | 合成片 1920×2160 @ 30 fps；顶部源片 1920×1440、底部源片 1920×720 |
| 预览 | 环境变量把各片像素尺寸减半并保持比例：顶部 960×720、底部 960×360，15 fps |

## 3. 时间线与时钟

- 单一 ValueTracker 在每部片内驱动 τ：
  - 0.0–1.2 s：完整开场，τ=0 静止
  - 1.2–11.2 s：线性运动，τ=0.65(s−1.2)，0→6.5
  - 11.2–13.0 s：末态 hold，τ=6.5 全部冻结
- 两部共享此 τ 映射；不在跨视频拼接钟值。

总长 13.0 s，390 帧 @ 30 fps。无底部时间轨，无白色或淡出结尾。顶部有静态坐标网格；下部真实范数图不加网格。

## 4. 视觉构造（片一 GlobalExponentialStability，1920×1440，模型 16×12）

- 三条相平面轨迹：A/B 共享半径 2、相位 0.25+2π/3 但 t0=0/π（颜色 #C026A7 / #5F5F9F）；C 为半径 6、相位 0.25+4π/3、t0=0（颜色 #C026A7）。A/B 在 τ=0 完全重合，在 τ=π 时相位差达 1.4 弧度，在 τ=2π 时再次重合（末态非零，约 0.304）。
- 三蓝灰点划公共指数界：r0 e^{-0.15τ}。
- 各点三小数坐标对（预热字形，Text，逐帧），小引线；随点移动。
- 左上系统方程（大括号两行）：
  \[
  \dot z_1=-0.3z_1-(1+0.35\sin t)z_2,\qquad\dot z_2=(1+0.35\sin t)z_1-0.3z_2.
  \]
- 背景为静态坐标网格，间距 **0.4 模型单位**（用户要求的放宽值；房屋默认值 0.2 见 §8.1 的偏差声明），颜色 `#E4E9EC`，描边 0.9。**文字避让按局部切段实现**：网格线位置固定不动，keep-out 只切掉该线真正压在文字下的那一小段；斜引线按线段本身求交点，不再用外接矩形。网格不是流场，不再使用行进带。
- 轴近边、原生箭尖、相平面等比。实际模型映射比例为 0.55 场景单位/模型单位，画幅为 120 px/场景单位，因此实际为 66 px/模型单位，而非 120。

## 5. 视觉构造（片二 ExponentialDistanceComparison，保留类名兼容）

- 单一全屏下降图（1920×720，模型 16×6），含 τ 横轴、**‖z‖ 纵轴标签（36 pt）**、真实距离曲线、移动状态点，以及右上角公式标签 `\|z(\tau)\| = 6e^{-0.3\tau}`（**34 pt**）；不绘制标题、说明、数值读数、基线或比较元素。
- 曲线展示第一部远端初值 `FAR_INITIAL_STATE`（半径 6、相位 0.25+4π/3）沿同一解析轨迹的实际范数 `||analytic_state(τ, FAR_INITIAL_STATE)||=6e^{-0.3τ}`，初值 6，终值 `6e^{-0.3·6.5}≈0.854`，非零并在末态保持；取范数后相位/角度不可见。
- 曲线仅随共享 τ 揭示；使用既有线性模型时钟 `τ=0.65(s−1.2)`，无缓动。
- 强调参数（与第一部一致）：线宽 ×1.5、字号 ×1.3、状态点半径 ×1.3。`‖z‖` 标签另用 `NORM_LABEL_FONT_SIZE = 36`，公式用 `FORMULA_FONT_SIZE = 34`；`τ` 仍为 27 pt。

共享 `stability_flow_field` 仅在第一部的读数包围盒判断中被调用（`flow.box`）；顶部不再使用流场或亮带。导入本模块或构造 `ExponentialDistanceComparison` 不会访问 sibling helper 目录；第一部仍使用同一个共享 helper，受限时会显式抛出原始导入错误。没有复制 helper 或替代实现。

## 6. 文件

- `global_exponential_stability.py`：两 Scene、共享模型 helper、读数字形、同步逻辑、媒体路由。
- `test_global_exponential_stability.py`：模型、共同上界、远初值、历史端点、无未来、真实距离、第二部纯下降构成及共享线性时钟、零/非零、末态 hold、坐标等比、场切向/相位方向、相平面读数。已删除第二部基线比较专属断言。
- `manim.cfg`：本场景局部 media_dir=./media；像素尺寸由各 Scene 用自己的 pane 常量设置（cfg 的值仅作兜底）。
- `README.md`：本文件。

## 7. 运行命令

```bash
cd /Users/firstblood/Documents/Code.nosync/Manims/global_exponential_stability
```

各 Scene 在自身 `__init__` 里设置本片像素与模型画幅（`TOP_PANE_PIXELS=1920,1440`、`BOTTOM_PANE_PIXELS=1920,720`），相机与编码器都在此之后创建，因此不需要、也不会被 `-r` 改变输出尺寸；`-r` 传成同样数值只是显式重复。两部必须分别用一条命令渲染（同一进程内两片尺寸不同）。

最终成片（30 fps）：

```bash
manim --media_dir ./media/resize-release --fps 30 --disable_caching --progress_bar none \
  global_exponential_stability.py GlobalExponentialStability
manim --media_dir ./media/resize-release --fps 30 --disable_caching --progress_bar none \
  global_exponential_stability.py ExponentialDistanceComparison
```

显式重复规格（与上面等价）：

```bash
manim --media_dir ./media/resize-release -r 1920,1440 --fps 30 \
  global_exponential_stability.py GlobalExponentialStability
manim --media_dir ./media/resize-release -r 1920,720 --fps 30 \
  global_exponential_stability.py ExponentialDistanceComparison
```

预览（环境变量把各片像素减半并保持比例，帧率改 15）：

```bash
GLOBAL_EXPONENTIAL_STABILITY_PREVIEW=1 \
manim --media_dir ./media/preview-20261101 --fps 30 \
  global_exponential_stability.py GlobalExponentialStability
GLOBAL_EXPONENTIAL_STABILITY_PREVIEW=1 \
manim --media_dir ./media/preview-20261101 --fps 30 \
  global_exponential_stability.py ExponentialDistanceComparison
```

测试：

```bash
python -m pytest -q -o cache_dir=./media/pytest-test test_global_exponential_stability.py
```

本轮实际 **194 passed in 5.61s**（完整套件，含相平面测试；共享 `stability_flow_field` 本轮可读）。`-m standalone_distance` 选择器仍可用于只跑不依赖该共享 helper 的距离片契约。

## 8. 合成合同与命令（垂直堆叠 composite）

目标：把重渲染的顶部相平面片 `global_exponential_stability.mp4`（1920×1440）与重渲染的底部真实范数下降片 `exponential_distance_comparison.mp4`（1920×720，含 τ/‖z‖ 轴标签与右上角范数公式）垂直拼接为 `global_exponential_stability_composite.mp4`，规格 1920×2160 @ 30 fps、13 秒、390 帧。两片都在本轮重渲染（顶部改 1440 高、底部改 720 高，并应用强调参数），不再是“顶部字节不变”。

```bash
# 1) 重渲染两片，输出到本轮渲染目录（两条命令：尺寸不同）
manim --media_dir ./media/gridfont-release --fps 30 --disable_caching --progress_bar none \
  global_exponential_stability.py GlobalExponentialStability
manim --media_dir ./media/gridfont-release --fps 30 --disable_caching --progress_bar none \
  global_exponential_stability.py ExponentialDistanceComparison

# 2) 编码为标准 MP4（两片同编码参数）
ffmpeg -y -v error -i media/gridfont-release/videos/global_exponential_stability/1440p30/GlobalExponentialStability.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart global_exponential_stability.mp4
ffmpeg -y -v error -i media/gridfont-release/videos/global_exponential_stability/720p30/ExponentialDistanceComparison.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart exponential_distance_comparison.mp4

# 3) 全解码校验两片
ffmpeg -v error -xerror -i global_exponential_stability.mp4 -f null -
ffmpeg -v error -xerror -i exponential_distance_comparison.mp4 -f null -

# 4) 垂直堆叠：顶部新片 + 底部新片
ffmpeg -y -v error \
  -i global_exponential_stability.mp4 \
  -i exponential_distance_comparison.mp4 \
  -filter_complex "[0:v]setpts=PTS-STARTPTS[top];[1:v]setpts=PTS-STARTPTS[bottom];[top][bottom]vstack=inputs=2[v]" \
  -map "[v]" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart \
  global_exponential_stability_composite.mp4

# 5) 全解码校验合成片
ffmpeg -v error -xerror -i global_exponential_stability_composite.mp4 -f null -

# 6) 探针验证：尺寸、帧率、帧数、时长
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of csv=p=0 global_exponential_stability_composite.mp4
# 预期：1920,2160,30/1,390,13.0
# 单片预期：顶部 1920,1440,30/1,390,13.0；底部 1920,720,30/1,390,13.0
```

### 8.1 当前字节收尾证据（2026-11-06，网格局部切段后）

本节记录用户要求的四项视觉修订后的当前字节：网格等间距并放宽密度、放大 `‖z‖` 轴标签、放大范数公式、**网格在文字处只切段而非整线消失**。

**用户指示的偏差声明**：网格间距由房屋值 0.2 模型单位改为 **0.4 模型单位**。这是用户明确要求的放宽值，**与 `design-contract.md:26`、`:124` 及 `M13-design-feedback.md:36` 规定的 0.2 房屋间距不一致**。这三行属于协调者所有的设计文档，本轮未改动，需协调者与用户复核后统一。影响：网格线距由 13.2 px 变为 26.4 px（120 px/场景单位，0.4×0.55 场景单位），顶部窗格竖线 145→73 条、横线 109→55 条，总数 254→128。

**网格文字避让改为局部切段（本轮核心改动）**：此前 keep-out 按整弦裁剪——弦与文本框相交即整条隐藏。由于竖线贯通全高、横线贯通全宽，一次裁剪会抹掉整行或整列：实测旧构建隐藏 51.6% 的格线，顶部窗格左半几乎空白、只剩孤立横线，视觉上不像一张统一网格；且斜引线用 `flow.box(leader)` 即斜线**外接矩形**做 keep-out，缺口被进一步放大。现改为参照项目内既有做法（`ltv_counterexample` 的 `grid_visible_runs` + 预分配可见段、`uniform_stability` 的 `free_spans`）：

- 每条格线位置与整体端点固定不变，只在每帧把 keep-out 覆盖的那一小段切掉；每条线预分配 `GRID_MAX_RUNS = 10` 段，可见段写回预分配 piece，多余段置 0 透明度；若某条线所需段数超过上限则显式报错，不静默丢弃。
- 斜引线按**线段本身**与格线求交点，只在交点附近切断一小段（`LEADER_KEEPOUT_CLEARANCE = 0.035`），不再使用外接矩形；透明度为 0 的引线不切断任何格线。
- 仍**不加白色底板**，符合 `design-contract.md:26`「按文本框测量边界加净空裁剪、不加白底板」。

实测效果（抽帧 0/90/181/300/336/389，父会话像素统计）：通高可见竖线由旧构建的 20–41 条变为 **72/73**，左右各 36 条，存留间距恒为 26.0 px（旧构建左半仅 2–5 条）。独立视觉复核另测竖向间距 26.40 px（最小二乘残差 ≤ 0.53 px）、横向 26.39 px，55 条横线每条覆盖 ≥1203/1920 px，最外侧 x = 9 / 1910 与 y = 6 / 1432 的格线整条贯通。视觉复核指出一处仍偏宽的切口：方程面板按整块包围盒（x ≈ 45–790、y ≈ 41–193）裁剪，两行公式之间的空白与无字形处也被切掉约 150 px；该做法与房屋做法 `uniform_stability` 一致（同样按方程块包围盒裁剪），视觉上读作"面板压在网上"，故本轮保留。

**字号修订**（沿用上一轮）：`NORM_LABEL_FONT_SIZE = 36` 专用于 `‖z‖` 轴标签（原 27 pt），`FORMULA_FONT_SIZE` 由 23 改为 34 pt，`τ` 仍为 27 pt。`‖z‖` 标签锚定箭头**基座**而非顶点：右边缘 x = −7.0900，位于箭头左侧翼（x = −6.9900）左方 0.1000 场景单位，顶边与基座 y = 2.4842 齐平，距框顶 0.5158；此前按顶点锚定时字形下缘会触及箭头左翼，已修复并加回归断言 `norm_label.get_right()[0] < -(PLOT_HALF_WIDTH + PLOT_TIP_WIDTH/2)`。

**测试**：`195 passed in 6.39s`。网格相关测试按新的局部切段合同重写（位置等距与覆盖、更新后位置逐字节不变、切口只影响线段而非整线、真实面板/读数/引线 keep-out 下无格线被整条抹除），并新增一条直接对应用户诉求的回归断言：画面中央的 keep-out 盒只会切段，任何格线都不会因为它整条消失，远处的格线完全不受影响。

**溯源闭合**：交付三片由**当前源码** `badd7aa0…` 渲染得出（渲染目录 `media/gridfont-release/`）。源码在渲染后曾修正一处 `_visible_runs` 区间裁剪缺陷（keep-out 完全落在格线自身跨度之外时，裁剪后的区间反转，产生最远超出画幅 468 px 的几何）；该修正对本场景是行为等价的——**由修正后源码重渲染得到逐字节一致的 Manim 中间产物与逐字节一致的编码成片**，故媒体哈希不变、源码哈希仍可复现交付文件。

**配对校验（全 390 帧）**：`media/gridfont-release/pairing.json`（SHA-256 `2991b1826fd845856bd315c8a4fc5615764ca5756289db6f52c9321c659f68de`）记录把两个根源片按 `vstack` 重建为参考帧、与交付 composite 逐帧比较的结果：390 帧全部比较，exit 0，逐帧 PSNR 均值 58.683821 dB、最低 54.24 dB，逐帧日志 `media/gridfont-release/pairing-psnr.log`。该检查证明合成片的两片确实来自这两个根源片；非零像素差来自有损编码。旧 `media/closure_20261104/pairing-rebuild.mp4` 是更早版本 composite 的重建，不得当作本轮基线。

**实测规格与解码**：顶部、底部、合成片及三个预览片均完整 `ffmpeg -xerror` 解码退出码 0。探针实测 H.264 High、yuv420p，顶部 1920×1440、底部 1920×720、composite 1920×2160，均 30 fps、390 帧、13.000 s。逐文件实测记录见 `media/gridfont-release/verification.json`（SHA-256 `7a74177550599071cb71d3978c37c1eff22ac69153cdb73ad8d618d4ed9c01c6`），含每个文件的 sha256、字节数、codec/profile/pix_fmt、尺寸、帧率、帧数、时长与解码退出码。

**播放**：`media/gridfont-release/playback.json`（SHA-256 `50c4e29c6fc65db94d76324605430b285d982be763b4ed9db8f7a398acaad348`）记录 composite 自然 1× 浏览器播放到 13 s，`ended=true`、`error=null`，墙钟 12988 ms，`totalVideoFrames=390`、`droppedVideoFrames=0`，实测 1920×2160。该计数是播放器计数，不是编码帧数，也不代表全片逐帧目视认证。

**抽帧**：本轮关键帧在 `media/gridfont-release/review/comp_01.png`–`comp_06.png`，取自交付 composite 的帧 0/90/181/300/336/389（0/3/6.03/10/11.2/12.967 s）。

**独立视觉复核（绑定当前字节）**：`LocalCutGridVisual`（vision），报告落盘 `media/gridfont-release/vision_review_localcut.md`（SHA-256 `b59a5cbd1ef36d84c0c573a6b6b60fb0012bacc9cadfa4905551c2aaaea9f4d2`）。四项判定：①顶部窗格现在读作**一张连续均匀的格阵**，不再是两半不匹配的拼贴（73 个名义竖位中 72 条可见，左右各 36 条）PASS；②横纵间距均匀且最外侧格线整条贯通 PASS；③读数与引线处为贴合文字的**局部小缺口**（读数处余量约 10 px，引线切断 8–27 px），方程面板处为整块矩形切口（见上文说明）PASS；④底部 `‖z‖` 标签与箭头相距 13 px、公式距右框边 163 px 且与曲线相距 364 px，均无碰撞 PASS。复核附带指出：与黑色纵轴重合的那一条格线被轴完全覆盖，是格阵唯一"缺失"的位置。该结论限于所列六帧采样，不等于全程视觉证明或用户最终接受。

| 当前文件 | 规格 | SHA-256 |
|---|---|---|
| `global_exponential_stability_composite.mp4` | 1920×2160，1.8M | `120f8351c8d19e1742cba42d59cdb68bb37cd5dc975dcd6b752b5bc74c65685b` |
| `global_exponential_stability.mp4`（顶部） | 1920×1440，1.8M | `458576cc75a43cc3fc49a162302279805e97701fa018b3ffeffdaffe547ef452` |
| `exponential_distance_comparison.mp4`（底部） | 1920×720，80.1K | `7d30aecc35314d02f1774f7ab4c61f8ada3b382a7ab6ade621d5e5b37a24dab2` |
| `global_exponential_stability.py` | — | `badd7aa0e258cfb9a48c9596e56a02bec9b59b0a4adaaa36303e31e71a75264f` |
| `test_global_exponential_stability.py` | — | `10d14ecb7a7648713d25a0b1a58da509b921052d1422d00f5ace677b3d3d75f5` |
| `global_exponential_stability_preview.mp4` | 960×720，15 fps | `bb32d65474064ae930e889e760523662f959ac69785031812a295e3110504258` |
| `exponential_distance_comparison_preview.mp4` | 960×360，15 fps | `a3e3d9cb045fb052db581f2723a82a7dc57a15d747a5a118d98204b330e9be6a` |
| `global_exponential_stability_composite_preview.mp4` | 960×1080，15 fps | `9837a4326a1a4ae3f902f96c48763b522135311b1df8f2741ec6224e6d66ad89` |

三个预览片已按本轮重建。抽帧只代表采样时刻，不证明全片连续无碰撞；2160 高画面缩到 1080 高播放时，36 pt 的 `‖z‖` 标签会缩到约 18 pt、34 pt 的公式约 17 pt、27 pt 的 `τ` 轴名约 13.5 pt，建议原尺寸查看。

## 9. 历史交付与验证证据

以下记录属于添加 ‖z‖ 标签及垂直合成之前的版本，旧源码/测试哈希及通过结果不能代表本轮变更；当前证据见 §8.1。

### 9.1 先前两独立源片合同

- 两独立 MP4：第一部 `GlobalExponentialStability` 相平面动画；第二部 `ExponentialDistanceComparison` 类输出真实距离下降动画。
- 第一部保留原相平面内容；第二部只有必要坐标轴（τ 标签）、真实范数曲线和移动点，不含相平面、场、公式面板、读数、基线或任何比较内容。
- 两片沿用 τ=0.65(s−1.2) 的线性模型时钟、1.2秒静态开场、10秒运动、1.8秒非零末态保持；总长13秒。

### 9.2 历史交付命令（上一轮：顶部 1080p、底部 1080p）

以下为上一轮命令，仅作历史记录；本轮请使用第 7/8 节重新渲染两片并合成的命令：

```bash
manim --media_dir ./media/current-release -r 1920,1080 --fps 30 --disable_caching --progress_bar none \
  global_exponential_stability.py GlobalExponentialStability ExponentialDistanceComparison
ffmpeg -y -v error -i media/current-release/videos/global_exponential_stability/1080p30/GlobalExponentialStability.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart global_exponential_stability.mp4
ffmpeg -y -v error -i media/current-release/videos/global_exponential_stability/1080p30/ExponentialDistanceComparison.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart exponential_distance_comparison.mp4
ffmpeg -v error -xerror -i global_exponential_stability.mp4 -f null -
ffmpeg -v error -xerror -i exponential_distance_comparison.mp4 -f null -
python -m pytest -q -o cache_dir=./media/pytest-cache test_global_exponential_stability.py
```

### 9.3 添加范数标签前的历史渲染与验证（2026-11-01）

- 第二部单独渲染后输出至兼容文件名 `exponential_distance_comparison.mp4`；视频内容为一条洋红真实距离曲线、活动点、τ 轴与移动点，无左侧相平面、对照线或说明文字。
- 定向检查：`python -m pytest -q -o cache_dir=./media/pytest-decay -m standalone_distance test_global_exponential_stability.py` → **33 passed in 1.04s**。完整测试集未通过：**43 passed, 6 failed**；失败均触发被 macOS 拒绝访问的共享 `_shared/stability_flow_field.py`（见本目录 lazy-load 变更），因此不能据此签核第一片。
- Manim v0.22.0 实际渲染第二部；H.264 High、yuv420p、1920×1080、30 fps、390 帧、13 秒、无音轨。`ffmpeg -v error -xerror ... -f null -` 全解码成功。
- Headless Chromium 正常速度完整播放：`ended=true`、`error=null`、13/13 秒、墙钟 13004.4 ms，报告丢帧 2/395。此单次播放不证明一般零丢帧。
- 当前六帧抽样 `media/decay-release/distance_01.png`–`distance_06.png`，帧号 0、36、120、240、335、389。Vision 对抽样帧 PASS（无左相平面/基线、下降可辨、非零端点可见）；不等于全程视觉审核。
- 历史 `GESDecayReview` 源码审查与 `GESDecayMath`（Sol）数学审查记录为 PASS；原记录中“相位 0.25”有误，源码 `INITIAL_PHASES=0.25+2πi/3` 且远初值取最后一个，故实际相位为 0.25+4π/3。范数仍为 `6e^{-0.3τ}`，这一文档纠正不改变模型或范数链接。
- 当前产物 SHA-256：`exponential_distance_comparison.mp4` 76210 bytes，`4fa3f8dfedf16cfd5c34df3a2344aaa9311aef2acec94b24262ee1eff902a`；当前 `global_exponential_stability.py` `7bab1f9ca9879c3c43ed4aeeeedfc2597d38a9bde495d25123c584868abc1800`；测试 `test_global_exponential_stability.py` `e2b7f8d4c72e48d1998661c192adaeedd27077e059ac25247363a14727ec39ed`。此轮第一片未重渲染，旧片哈希沿用 `87d8fd1e1c055f95c0fdd14fd0dddcab841c37d1a1feb7bd608b2b23b1ad4bdc`。
渲染与交付命令：
```bash
manim --media_dir ./media/decay-release -r 1920,720 --fps 30 --disable_caching --progress_bar none \
  global_exponential_stability.py ExponentialDistanceComparison
ffmpeg -y -v error -i media/decay-release/videos/global_exponential_stability/720p30/ExponentialDistanceComparison.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart exponential_distance_comparison.mp4
```

## 10. 已知限制与关注点

- 第一部以多个初值与解析共同界呈现 GES；第二部展示 r₀=6 的实际范数，并不单独证明全局稳定。
- 第一部相平面实现与模型保持原样；第二片沿用相同解析模型、初始半径 6 及 τ 时钟合同。
- `ExponentialDistanceComparison` / `exponential_distance_comparison.mp4` 为保留的操作兼容名称，不表示画面仍含对照。
- 本轮范围仅此目录；无共享/其它场景文件写入。
