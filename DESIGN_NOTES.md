# DESIGN_NOTES — 全仓设计与数学文档

本文件汇总所有动画目录的设计稿、数学推导与绘制提示词。各节按原相对路径命名，正文逐字摘自原文件；原文件已删除，现行契约与命令见各自 `SCENE.md`。

> 2026-12-16：目录 `stability_definatone/` 已改名为 `stability_definition/`；目录与小节标题使用新路径，归档正文保留原路径。
> 2026-12-16：目录 `Laypnuov_surface/` 已改名为 `Lyapunov_surface/`；目录与小节标题使用新路径，归档正文保留原路径。
> 2026-12-17：各动画目录的 `README.md` 已改名为 `SCENE.md`；目录与小节标题使用新文件名，归档正文保留旧写法。

## 目录

- `Lyapunov_surface/提示词.md`
- `Lyapunov_surface/设计稿.md`
- `Lyapunov_surface/第46页_Lyapunov三维动画_Manim设计稿_Slidev版.md`
- `feedback_linearization_3d/MATH_DERIVATION.md`
- `feedback_linearization_closed_loop/MATH_DERIVATION.md`
- `feedback_linearization_warp/MATH_DERIVATION.md`
- `pendulum/DESIGN.md`
- `stability_definition/asymptotic_local/渐近稳定_双初值局部性_Manim绘制提示词.md`
- `stability_definition/asymptotic_local/渐近稳定_双初值局部性_设计稿.md`
- `stability_definition/global_asymptotic_stability/设计与数学验证.md`
- `stability_definition/global_stability/设计与数学验证.md`

---

## Lyapunov_surface/提示词.md

# Manim 二维 Lyapunov 动画制作提示词（Slidev 嵌入版）

你是一名熟悉 **Manim Community Edition、动力系统、Lyapunov 稳定性理论和 Slidev** 的科研教学动画开发者。

## 任务与参考材料

请阅读同目录下的《设计稿.md》，并以《Lecture2_3.pdf》第46页左侧原图为视觉基准，**直接实现、渲染、检查并交付**一段能嵌入 Slidev 页面的二维教学动画，用以**原位替换左侧静态图片**。如果设计稿中的文字展示要求与本提示词冲突，以本提示词为准；数学模型、参数、配色和关键时间关系以设计稿为准。

**任务不是重制课件页面**：不生成 Slidev 整页，不绘制已有的课件页眉、标题、右侧解释段落及页脚，也不改变原课件布局。仅制作左侧原图占用区域内的视频素材。

## 一、画面硬约束

1. **纯二维相平面**：仅有 $x_1$、$x_2$ 轴，原点，蓝、绿、红三条固定的同心 Lyapunov 等值线，紫红色运动状态点及逐渐生成的螺旋轨迹，以及随状态连续收缩的金色虚线“当前等值线”。
2. **纯白背景**、无边框、无卡片底色、无投影、无渐变、无水印。构图适用于 Slidev 页面左半侧的插图空间，视觉风格贴近第46页原图，不要做成独立海报或完整幻灯片。
3. **不得出现任何视频标题、章节名、题注、图注、说明文字段落、结论字幕、旁白、片头/片尾、品牌 Logo 或音频**。
4. 仅保留**图中不可缺少的数学符号标记**：坐标轴 $x_1,x_2$，参考等值线 $V=V_1$、$V=V_2$、$V=V_3$。可以在状态点旁紧凑标记 $x(t)$，但不能遮挡曲线。**不添加**动态数字面板、角标、字幕形式的 $V(x(t))\to0$、$\dot V<0$ 等文本。教学含义通过几何运动本身传递。
5. 蓝、绿、红参考等值线的位置和尺寸**全程固定**；只有金色虚线表示的当前等值线随时间缩小。不要让固定参考圆发生缩放、平移或变形。
6. 画面应保留清晰留白：所有圆、轨迹、坐标箭头及标签必须处于画布内；当素材缩小到 Slidev 左侧图片宽度时，仍能看清曲线和标记。

## 二、数学模型（必须严格一致）

采用二维自治系统：

$$
\dot x_1=-\alpha x_1-\omega x_2,\qquad
\dot x_2=\omega x_1-\alpha x_2,
$$

取 $\alpha=0.14$，$\omega=0.85$，初始半径 $r_0=2.70$，初始相角 $\varphi_0=-\pi/4$。

状态点必须由解析解驱动：

$$
x(t)=r_0e^{-\alpha t}
\begin{bmatrix}
\cos(\omega t+\varphi_0)\\
\sin(\omega t+\varphi_0)
\end{bmatrix}, \qquad 0\le t\le21.5.
$$

Lyapunov 函数为 $V(x)=\frac12(x_1^2+x_2^2)$，从而 $\dot V=-2\alpha V<0$（$x\ne0$）。

固定参考等值线的半径分别为：蓝色 $r_1=1.95$、绿色 $r_2=1.10$、红色 $r_3=0.55$。金色当前等值线的半径必须始终等于 $r(t)=\|x(t)\|=r_0e^{-\alpha t}$，**始终经过紫红色状态点**。状态轨迹必须按照真实解连续增长，不允许先出现整条曲线，不允许手绘与解析解不一致的螺旋线。

特别注意：**李雅普诺夫函数本身不随时间变形**；动态改变的是当前状态的函数值 $c(t)=V(x(t))$ 对应的等值线。

## 三、时间轴与动画动作（成片约30秒）

- **0—4 秒**：绘制细灰黑色带箭头的 $x_1,x_2$ 坐标轴，标明原点。不要出现片头文字。
- **4—7 秒**：依次绘制固定蓝、绿、红三层圆形等值线及其对应的 $V=V_i$ 标记；圆绘制完成后保持固定。
- **7—10 秒**：在外层参考圆之外的右下象限出现紫红色初始状态点，并绘制经过它的金色虚线当前等值线。此时系统时间 $t=0$。
- **10—27 秒**：驱动同一个系统时间变量 $t$ 从 0 **线性**增加到 21.5，状态点逆时针螺旋向原点移动，同时逐步留下紫红色真实运动轨迹；金色虚线圆同步收缩。状态先后越过蓝、绿、红圆时，可将相应固定圆**短暂高亮0.3—0.5秒**，但不能移动或改变其半径。
- **27—30 秒**：状态停在解析解得到的终点，保留完整轨迹、金色当前圆和固定参考圆。结尾**不淡出、不切黑屏、不增加结论文字**，保持最终画面，供课堂讲解时停留。

时间映射：在视频时间 $s\in[10,27]$ 内，$t=21.5(s-10)/17$。蓝、绿、红圆的理论穿越时刻约为视频时间 **11.84、15.07、18.99 秒**。穿越过程按实际半径计算，不能用人工指定状态位置模拟。

## 四、视觉样式与技术实现

- 画面建议 4:3、**1440×1080、30 FPS**；如原 Slidev 页面左侧图片容器实际比例不同，可以**调整画布比例及安全留白**，但不能拉伸坐标轴和同心圆，不得导致圆变为椭圆。
- 白底；坐标轴 `#333333`；外蓝圆 `#0759D3`；中绿圆 `#00A66C`；内红圆 `#C93131`；紫红轨迹与点 `#C529A5`；金色动态等值线 `#C9911C`。圆实线约 3px，轨迹约 4px，状态点约 15px 直径，按最终分辨率适当换算。
- 坐标轴细于主体曲线。标签采用 `MathTex`，风格简洁。三个标签尽量参考原图位于各圆右上侧，使用固定位置，避免动态遮挡。
- 动画主体使用 **一个 `ValueTracker` 作为统一系统时间变量**，所有动态对象由相同的 $t$ 驱动，可用 `always_redraw` / updater 和 `TracedPath` 或解析轨迹裁剪实现。
- 动力学运行阶段使用 `linear` rate function；开场图形生成可使用适度缓动。禁止人为改变状态点的径向和角向时间规律。
- 不添加三维曲面、透视、阴影粒子、背景向量场、镜头转动、坐标平面网格、动态图表或复杂装饰。
- 兼顾视频压缩效果：金色虚线须连续、清晰，不出现闪烁、锯齿、莫尔纹；图层遮盖关系正确。

## 五、Slidev 嵌入的交付要求

交付以下文件（按实际项目结构选择合理存放目录，如 `public/animations/`）：

1. `lyapunov_2d_manim.py`：**可独立执行**的完整 Manim Community 场景，参数集中在代码顶部，关键逻辑有简短注释。
2. `lyapunov_2d.mp4`：H.264、`yuv420p`、1440×1080、30 FPS、无音轨的成片；尽量控制体积以方便 Slidev 远程播放，清晰度优先。
3. `lyapunov_2d_final.png`：成片末帧截图，用于静态降级与核对。
4. `lyapunov_2d_poster.png`：首帧或开场稳定构图的封面帧，用于视频加载占位（如果直接首帧效果欠佳，可选择坐标轴及参考等值线已出现的帧）。
5. `README.md`：环境依赖、渲染命令、视频编码与校验方法、Slidev 引用方式。

另外，给出**最小化的 Slidev `<video>` 嵌入代码片段**，仅替换原图片位置，不生成新页面。视频应当**进入页面自动播放、静音、行内播放、无控件、不无限循环**，播放结束保持末帧，不出现浏览器默认黑背景或控件。至少考虑 `autoplay muted playsinline preload="auto"`，并给出稳定的 `object-fit: contain` 和宽高配置示例；如果 Slidev 页面复用导致再次进入时不能重新播放，提供**可靠的 Slidev/Vue 重新进入页面重播处理方式**（不依赖手动点击），不要写不存在的 Slidev API。不要自行修改用户现有的整页布局与主题文件。

**不推荐**为了透明背景而以牺牲 Safari 兼容性为代价：白底 MP4 即可。除非现有项目确有透明叠加需要，否则不要额外输出透明 WebM。

## 六、检查与验收（必须实际执行）

1. 检查 $r_1>r_2>r_3>0$，当前 $r(t)$ 单调下降，末态 $r(21.5)>0$；三条参考圆在所有帧均不动。
2. 检查所有帧中紫红色状态点恰好位于金色动态圆上，时间更新同步；不出现断轨、跳跃、反向运动、突然归零。
3. 渲染后至少抽查**0、7、10、12、15、19、27、30秒附近**的帧，核对交叠、标签、留白、清晰度和穿越顺序；必要时修正代码并重新渲染。
4. 实际用 `ffprobe` 验证 MP4 时长、分辨率、帧率、编码和无音频流；检查末帧非黑屏。
5. 如果项目具备 Slidev 预览条件，打开含视频的页面检查缩放显示、自动播放及播放结束停留是否正常；没有条件则给出未能实际验证的范围，不要虚构结果。

**完成时只汇报**：源码与成片文件路径、渲染和验收结果、可直接复制的 Slidev 视频标签（及必要时的再次进入页面重播处理代码）。不要输出一大篇理论讲解，也不要把任何解释性文字绘制进视频。


## Lyapunov_surface/设计稿.md

# 第46页 Lyapunov 直接方法二维教学动画设计稿

> **文件用途**：供 Manim Community Edition 动画制作与评审使用的视觉、数学及技术规范。  
> **课件来源**：《Lecture2_3.pdf》第46页“1.5 定理的解释与说明 1”；结合第45页稳定性定理及第47—48页对等值面、不变子水平集和渐近稳定性的解释。  
> **交付范围**：仅制作第46页**左侧示意图区域**的替换动画，保留原PPT/课件的页眉、标题、右侧文字和页脚；**只做二维相平面，不包含三维曲面**。  
> **设计状态**：制作前确认稿（不包含 Manim 程序实现）。

## 1. 目标与表达重点

### 1.1 教学目标

原图使用蓝、绿、红三组嵌套的 Lyapunov 等值线和一条紫红色轨迹示意系统状态向平衡点运动。动画需要将静态空间关系转化为可连续观察的时间过程，让学生直观看到：

1. **等值线表示不同的函数值**：离原点更远的等值线具有更大的 $V$ 值，且 $V_1>V_2>V_3>0$。
2. **状态沿动力系统的轨迹运动**：状态点 $x(t)$ 沿螺旋轨迹逐渐靠近原点。
3. **沿轨迹 $V$ 值降低**：当 $\dot V(x)<0$ 时，状态不断穿过更低的固定等值线。
4. **当前状态的等值线向内收缩**：定义 $c(t)=V(x(t))$，经过状态点的等值线 $V(x)=c(t)$ 的半径随时间减小。
5. **趋近与到达不同**：状态渐近趋向平衡点，而不是在有限时间内突然“吸附”到原点。

### 1.2 本动画与原课件的关系

- **第45页**给出直接方法的判定条件：$V$ 正定，$\dot V$ 半负定可得到稳定性；在适当区域内 $\dot V$ 负定可得到渐近稳定性。
- **第46页**的右侧文字解释“状态轨迹穿过越来越小的函数等值曲线”。**本动画承担这一句的可视化演示**。
- **第47页**强调 $\dot V\le 0$ 对应子水平集 $\{x:V(x)\le c\}$ 的正向不变性。
- **第48页**进一步讨论 $\dot V<0$ 时状态跨越内层等值线并趋近原点。

**适用范围说明**：本片展示的是一个 $\dot V<0$ 的**渐近稳定特例**；不能用单个收敛动画代替第45页关于 $\dot V\le 0$ 时仅保证稳定性的普遍结论。也不应单凭一幅趋近原点的图形声称所有非线性系统均渐近稳定。

## 2. 核心数学定义（必须严格遵守）

### 2.1 “静态函数”与“动态等值线”的区分

这一点属于数学正确性的硬约束。

- **固定不动**：Lyapunov 函数 $V(x_1,x_2)$ 及其预先选取的参考等值线 $V(x)=V_i$（$i=1,2,3$）。
- **随时间变化**：状态 $x(t)$ 以及沿轨迹计算的标量 $c(t)=V(x(t))$。
- **动态生成**：当前状态所在的等值线 $V(x)=c(t)$；这是一族由不同 $c(t)$ 决定的曲线，并不意味着函数 $V$ 本身发生形变。

因此，制作时**禁止让蓝、绿、红三条参考等值线整体缩放**以模拟时间流逝。只允许新增的“当前等值线”连续缩小。

### 2.2 用于动画的可解析二维系统

采用稳定焦点作为几何示例，状态方程为

$$
\begin{cases}
\dot x_1=-\alpha x_1-\omega x_2,\\
\dot x_2=\omega x_1-\alpha x_2,
\end{cases}
\qquad \alpha>0,\quad\omega>0.
$$

选取

$$
V(x)=\frac12(x_1^2+x_2^2)=\frac12\|x\|^2.
$$

沿状态轨迹求导：

$$
\dot V(x)=x_1\dot x_1+x_2\dot x_2
=-\alpha(x_1^2+x_2^2)=-2\alpha V(x)<0,\quad x\ne0.
$$

由此得到解析轨迹（确保状态点不是沿任意手绘曲线移动）：

$$
\begin{aligned}
x_1(t)&=r_0e^{-\alpha t}\cos(\omega t+\varphi_0),\\
x_2(t)&=r_0e^{-\alpha t}\sin(\omega t+\varphi_0),\\
r(t)&=r_0e^{-\alpha t},\\
c(t)&=V(x(t))=\frac12r_0^2e^{-2\alpha t}.
\end{aligned}
$$

固定参考等值线的半径为 $r_i=\sqrt{2V_i}$；当前等值线的半径为 $r(t)=\sqrt{2c(t)}=\|x(t)\|$。当前等值线**始终经过状态点**。

> **说明**：采用线性系统只是为了获得解析、可复核的演示轨迹，所说明的 Lyapunov 几何概念同样适用于满足相应条件的非线性自治系统。此示例不要求在画面中展示系统方程；公式仅用于实现与数学验收。

### 2.3 确定的演示参数

| 参数 | 固定值 | 作用 |
|---|---:|---|
| $\alpha$ | 0.14 | 控制向原点收敛的快慢 |
| $\omega$ | 0.85 | 控制逆时针旋转角速度 |
| $r_0$ | 2.70 | 状态点的初始半径，位于最外层参考等值线之外 |
| $\varphi_0$ | $-\pi/4$ | 初始状态位于右下象限，呼应原图紫红色轨迹的方位 |
| $T$ | 21.5（系统演示时间） | 对应视频中状态运动的全过程 |
| $r_1$（蓝） | 1.95 | 外层参考等值线，$V_1=1.90125$ |
| $r_2$（绿） | 1.10 | 中层参考等值线，$V_2=0.605$ |
| $r_3$（红） | 0.55 | 内层参考等值线，$V_3=0.15125$ |

状态点从 $r_0=2.70$ 连续收敛至 $r(T)\approx0.133$，同时完成约 **2.91 圈**逆时针旋转。结束时 $V(x(T))\approx0.00886$，不强行设置为零。

## 3. 画面构成与空间布局

### 3.1 区域与构图

- **单独输出左侧动画素材**，不制作课件完整画面，不重复第46页标题与右侧说明文字。
- 视频画布建议 **4:3**，目标编码分辨率 **1440 × 1080**；便于完整嵌入第46页左侧示意区域。
- 背景**纯白**、不加卡片、阴影、渐变背景、边框、水印、页码、图例框或额外装饰。
- 中心为二维相平面，原点略偏画面中心左下，让右上等值线标记不与坐标轴或轨迹拥挤。
- 水平轴 $x_1$、竖直轴 $x_2$，只标坐标名称与箭头，默认不显示刻度数字和网格。
- 全部动态与静态元素限制在安全边距内；坐标轴、曲线、标签不能被裁切。

### 3.2 图层（由底至顶）

| 图层 | 对象 | 状态 | 说明 |
|---|---|---|---|
| L1 | $x_1,x_2$ 坐标轴与原点 | 固定 | 灰黑色细线、箭头；原点小实心点 |
| L2 | $V=V_1,V_2,V_3$ 三条参考等值线 | 固定 | 依次蓝、绿、红；不能随时间收缩 |
| L3 | 当前等值线 $V(x)=c(t)$ | 动态 | 金色虚线圆；始终经过当前状态点 |
| L4 | 已走过的状态轨迹 | 动态累积 | 紫红色细实线，沿状态运动逐步绘制并保留 |
| L5 | 状态点 $x(t)$ | 动态 | 紫红实心圆点，外加窄白描边，始终置顶 |
| L6 | 等值线标签与当前 $V$ 值 | 部分动态 | 固定的 $V_1,V_2,V_3$ 标签，加简洁的 $c(t)$ 读数 |

**图形关系**：金色虚线圆随 $x(t)$ 缩小；状态点在金色圆上移动；紫红轨迹连续画出；固定的蓝、绿、红圆维持原位。某一时刻状态经过参考圆时，金色动态圆恰好与该参考圆重合。

### 3.3 配色与线型

| 对象 | 建议色值 | 线型与权重 |
|---|---|---|
| 坐标轴与坐标名 | `#333333` | 细实线，轻于等值线 |
| 外层参考等值线 $V_1$ | `#0759D3` | 实线，约 3 px（以最终输出分辨率为参照） |
| 中层参考等值线 $V_2$ | `#00A66C` | 实线，约 3 px |
| 内层参考等值线 $V_3$ | `#C93131` | 实线，约 3 px |
| 已走过的状态轨迹 | `#C529A5` | 实线，约 4 px |
| 当前状态点 | `#C529A5` | 实心圆，直径约 15 px，附细白边 |
| 当前动态等值线 | `#C9911C` | 虚线，约 3 px，适度透明，始终压在参考线上方 |
| 动态数值与辅助文本 | `#76581A` | 简洁公式，字号小于参考线标签 |

上述线宽为设计尺度，最终以缩入课件左图区域后仍可辨识为准。颜色保留原图的蓝—绿—红关系，金色只表示“当前 $c(t)$”，禁止混用。

### 3.4 标签规范

- 固定标签：$V=V_1$、$V=V_2$、$V=V_3$，标签颜色与对应圆一致，放置在右上方的安全位置；必要时使用短引线，避免压住轨迹。
- 运动状态：初始出现 $x(0)$；正式运动开始后，可改为 $x(t)$ 或保留短引线随点移动。**不要让标签反复遮挡等值线**。
- 动态等值线：不需要每一帧更新一长串文字，在右下留出紧凑的数值显示区：$c(t)=V(x(t))=\text{数值}$，保留 2—3 位有效数字。
- 终点：可渐显 $V(x(t))\to0$、$x(t)\to0$；不应显示“有限时间到达原点”。
- 公式字体统一使用 Manim 的数学排版；**动画中不增加额外汉字旁白或说明段落**，避免与原页右侧文字重复。

## 4. 逐镜头分镜（总长 30 s）

时间 $s$ 为**视频播放时间**，与系统动力学演示时间 $t$ 不同；在状态运动阶段采用匀速参数推进。

| 视频时间 $s$ | 镜头及关键动作 | 必须呈现的教学信息 |
|---|---|---|
| **0—4 s** | 坐标轴渐显，原点出现；画面短暂停顿 | 二维状态空间与平衡点 |
| **4—7 s** | 外蓝、中绿、内红参考等值线依次绘制；相应标签依次显现 | $V_1>V_2>V_3>0$；等值线属于同一个固定的 $V(x)$ |
| **7—10 s** | 右下象限外侧出现初始状态点 $x(0)$，随后出现经过该点的金色虚线当前等值线；动态数值 $c(0)$ 淡入 | 初始状态决定一个确定的 $c(0)=V(x(0))$ |
| **10—27 s** | 状态点按解析方程逆时针螺旋向内移动，紫红轨迹持续生成，金色当前等值线连续收缩，$c(t)$ 实时下降；依次经过蓝、绿、红参考等值线时短暂高亮对应轮廓及标签 | $\dot V<0$；穿越越来越小的参考等值线；当前等值线收缩 |
| **27—29 s** | 状态点已很接近原点；保留完整轨迹，淡显 $V(x(t))\to0$ 与 $x(t)\to0$ | 渐近稳定的几何含义 |
| **29—30 s** | 所有物体停留在最终画面，无淡出到白屏 | 便于课堂中暂停、讲解及作为静态封面 |

### 4.1 连续运动的时间映射

在 **10—27 s** 的 17 秒区间内，系统时间从 $t=0$ 线性推进到 $t=T=21.5$：

$$
t(s)=\frac{21.5}{17}(s-10),\qquad 10\le s\le 27.
$$

由此得到参考圆穿越时刻（允许视频渲染误差约 $\pm0.1$ s）：

| 事件 | 系统时间 $t$ | 视频时间 $s$（约） |
|---|---:|---:|
| 穿过蓝色 $V=V_1$ | 2.324 | 11.84 s |
| 穿过绿色 $V=V_2$ | 6.414 | 15.07 s |
| 穿过红色 $V=V_3$ | 11.365 | 18.99 s |
| 接近原点、结束主运动 | 21.5 | 27.00 s |

穿越高亮只做**短促的颜色加深或描边增强**（建议持续 0.3—0.5 s），不能让参考等值线膨胀、移动或消失。高亮不要延长到影响对轨迹连续性的观察。

## 5. Manim 技术设计（不写具体代码）

### 5.1 动画对象

1. `Axes`：构建二维坐标轴，显示 $x_1,x_2$；关闭数字刻度和背景网格。
2. `Circle`：建立三个固定半径参考圆，绑定固定颜色和标签。
3. `ValueTracker`：作为**唯一主时钟**维护系统时间 $t$，从 0 更新至 21.5。
4. `always_redraw` 或 `add_updater`：每帧依据同一个 $t$ 更新状态点、金色当前等值线、当前读数。
5. `TracedPath` 或由解析解生成的逐步截取曲线：绘制已走过的紫红轨迹，运动停止后保留完整线条。
6. `MathTex` / 数值读数对象：显示固定 $V_i$ 标签和动态 $c(t)$ 数值；使用稳定的布局，避免字符串长度变化造成位置跳动。

### 5.2 同步更新规则

所有动态对象必须由同一 $t$ 更新，不得分别用独立补间或不同进度参数驱动。

$$
\begin{aligned}
\text{状态点位置}&=\big(x_1(t),x_2(t)\big),\\
\text{当前圆半径}&=\sqrt{2V(x(t))}=r(t),\\
\text{当前函数值}&=\frac12r(t)^2,\\
\text{历史轨迹}&=\{x(\tau):0\le\tau\le t\}.
\end{aligned}
$$

当金色圆与蓝、绿、红参考圆相交重合时，应由数学条件 $|r(t)-r_i|<\varepsilon_r$ 或由预计算穿越时间触发视觉高亮。不能凭人工猜测画面位置触发。

### 5.3 运动与可读性控制

- 主状态运动阶段采用**线性时间推进**，避免 Manim 默认缓入缓出导致运动速度与原系统时间的对应关系不清晰；开场绘制等非物理过渡可使用缓动。
- 轨迹不得“先画出来再让状态点沿线跑”，必须随状态移动增长。
- 不添加向量场箭头雨、粒子特效、镜头摇移、放大缩小或旋转坐标系；焦点保持在 $V$ 值与状态轨迹的对应关系上。
- 虚线当前圆的短划段应均匀而清晰，半径变小后仍需保持可读；必要时调整虚线段数或改为短实线弧标记，但须保证当前等值线整体含义明确。
- 不显示实际 $t$ 的动态数值也可以，但 $c(t)$ 要可读，且缩小时数字变化方向必须正确。

## 6. 数学与视觉验收标准

### 6.1 数学正确性（否决项）

- [ ] 三条固定参考等值线**在整个动画中位置及半径不变**。
- [ ] 轨迹对应给定状态方程解析解，且同一个状态时间 $t$ 驱动各动画对象。
- [ ] 动态金色等值线**每帧经过当前状态点**：$\big|\|x(t)\|-r(t)\big|$ 在数值容差内为零。
- [ ] $c(t)=V(x(t))$ 单调严格递减，且 $\dot V=-2\alpha V<0$（$x\ne0$）。
- [ ] 状态依次穿过蓝、绿、红参考等值线，无跳跃、无穿越顺序错误。
- [ ] 完成演示时 $\|x(T)\|>0$，但比初始值显著减小；不得有限时间瞬间归零。
- [ ] 最终字幕不把“$\dot V\le0$”误表述成必然渐近稳定。

### 6.2 视觉与课件适配

- [ ] 原课件左图的蓝、绿、红层级关系清楚；原点、坐标名、等值线标签和状态轨迹可辨。
- [ ] 动态金色圆与紫红色状态轨迹区分明确；运动时不存在挡住原点或遮盖右侧说明的问题。
- [ ] 缩小到第46页左侧区域后，关键数学符号仍清晰。
- [ ] 背景为白色，无页眉页脚、边框和独立标题，能直接替换左侧静态图片。
- [ ] 无字幕段落、旁白、音效、音轨与转场动画。
- [ ] 结束后保留最终画面至少 1 s，不出现黑帧、白屏或额外片尾。

## 7. 最终制作交付要求

本文件仅为**设计稿**；开发阶段按照以下清单交付：

| 文件 | 内容 | 要求 |
|---|---|---|
| `lyapunov_2d_manim.py` | 完整 Manim 场景 | 参数集中配置；保留物理时间与视频时间分离的实现结构 |
| `lyapunov_2d.mp4` | 30秒成片 | 1440×1080、30 FPS、H.264、`yuv420p`、无音轨 |
| `lyapunov_2d_final.png` | 末帧静态图 | 与视频结束构图完全一致，作为封面或备份 |
| `README.md` | 运行方法与参数说明 | 标明 Manim 版本、依赖、渲染命令、输出位置 |

**嵌入要求**：将 MP4 放入课件第46页左侧图的位置；视频按比例缩放、不拉伸。若使用支持视频播放的 PPT/Slidev，可配置为页面进入后播放一次、结束后停留末帧；具体播放行为由课件容器控制，而不是依赖视频文件自行暂停。

## 8. 制作边界与推荐实施顺序

1. **先验证数学**：绘制固定三层圆、用解析解运动的状态点、动态圆、同步读数，确认各轨迹点与等值线一致。
2. **再做视觉设计**：参考原图实现配色、标签布局、线宽和高亮，不改变数学部分。
3. **最后适配课件**：渲染高清成片、缩放至第46页左侧位置实测清晰度、检查最后一帧可否代替静态示意图。

**本期不做**：三维抛物面、轨迹投影到三维曲面、多个系统并排比较、交互调参面板、$\dot V=0$ 的中心轨道对照动画、完整课件页面重制。这些内容可在二维基础版验收后独立规划。

---

### 设计结论

**固定的三条 Lyapunov 参考等值线 + 连续生长的状态轨迹 + 始终经过状态点且不断收缩的当前等值线 + 同步下降的 $V(x(t))$ 读数**，构成第46页二维动画的最小而充分表达。它既延续现有课件的视觉语言，又准确区分了“函数不随时间变化”和“沿状态轨迹的函数值随时间变化”。


## Lyapunov_surface/第46页_Lyapunov三维动画_Manim设计稿_Slidev版.md

# 第46页 Lyapunov 稳定性三维教学动画设计稿（Manim / Slidev）

> **文档类型**：可供 Manim Community Edition 开发直接实施的三维动画设计规范（非代码、非渲染成片）。  
> **参考材料**：《Lecture2_3.pdf》第46页左侧等值线示意图；第45页 Lyapunov 直接方法定理及第47—48页相关几何解释；延续《第46页_Lyapunov二维动画_Manim设计稿.md》的数学系统、色彩及时间安排。  
> **用途**：在 Slidev 第46页**原位替换左侧静态示意图**，不重制整页。  
> **硬约束**：**不出现标题、章节名、题注、图注、解释段落、公式字幕、数据面板、片头、片尾、音频、logo 或其他附加文字**；只允许坐标轴和固定参考等值线必要的数学标记。  
> **设计选择**：固定摄像机的单镜头三维动画；约30秒；纯白背景、4:3 视频画布。

## 1. 教学目标与画面主线

本动画将二维示意中的“状态轨迹向内跨越一系列 Lyapunov 等值线”转换为三维几何过程：

1. 一个**固定不变**的浅色碗状曲面呈现函数图像 $z=V(x_1,x_2)$。
2. 曲面上有蓝、绿、红三条**固定在各自高度**的参考水平等值交线，满足 $V_1>V_2>V_3>0$。
3. 一颗紫红色状态点按动力系统的真实解沿曲面**螺旋下降**，身后连续生成一条紫红色空间轨迹。
4. 金色半透明水平截面 $z=c(t)$ 跟随状态点**持续下降**；它与固定曲面的金色交线随 $c(t)$ 下降而**持续缩小**。
5. 状态点总是在金色交线上；经过三条参考等值线的先后顺序为蓝、绿、红，最终渐近靠近原点。

### 1.1 需要学生直接看懂的因果关系

**状态在 $(x_1,x_2)$ 平面运动** $\Longrightarrow$ **其在函数图像上的高度 $V(x(t))$ 下降** $\Longrightarrow$ **水平截面下降、当前等值线缩小** $\Longrightarrow$ **轨迹逐步接近稳定平衡点**。

视频只用几何运动表达这一关系，**不通过新增文字来讲解**，因为第46页右半侧已有解释。

### 1.2 概念精度（制作时不可混淆）

- 三维碗状曲面 $\mathcal G_V=\{(x_1,x_2,z):z=V(x_1,x_2)\}$ 是 **Lyapunov 函数图像**（graph of $V$）。
- 给定常数 $c$，在**二维状态空间**中，$V(x_1,x_2)=c$ 是一条**等值曲线**；它在三维函数图像上对应与水平面 $z=c$ 的交线。若推广至一般 $n$ 维状态空间，$V(x)=c$ 才通常称为 Lyapunov 等值面（Lyapunov surface）。
- **本设计中的函数曲面从不变形**；下降的是截面高度 $c(t)$，缩小的是当前交线，变化的是状态点位置与沿轨迹的函数值。
- 曲面上的紫红色螺旋轨迹只是状态轨迹的**提升曲线** $(x_1(t),x_2(t),V(x(t)))$。它不意味着真实物体在三维空间中运动，也不意味着系统是梯度下降法。

## 2. 严格一致的数学模型

### 2.1 二维自治动力系统

沿用二维版参数和解析解，不为迎合三维外观而修改轨迹：

$$
\begin{cases}
\dot x_1=-\alpha x_1-\omega x_2,\\
\dot x_2=\omega x_1-\alpha x_2,
\end{cases}
\qquad
\alpha=0.14,\quad\omega=0.85.
$$

初值设置为 $r_0=2.70$，$\varphi_0=-\pi/4$，从而

$$
\begin{aligned}
r(t)&=r_0e^{-\alpha t},\\
x_1(t)&=r(t)\cos(\omega t+\varphi_0),\\
x_2(t)&=r(t)\sin(\omega t+\varphi_0),\\
0&\le t\le T=21.5.
\end{aligned}
$$

该运动在**状态空间平面**内逆时针螺旋向内收敛。画面中的三维曲线不可用人工绘制的三维螺旋代替，必须使用下面的提升坐标计算。

### 2.2 固定的 Lyapunov 函数曲面

$$
V(x_1,x_2)=\frac12(x_1^2+x_2^2),\qquad
\mathcal G_V:\ z=\frac12(x_1^2+x_2^2).
$$

为保证画面干净，将曲面限制在 $x_1^2+x_2^2\le R^2$，取 $R\approx3.0\text{—}3.1$，其最外缘高度 $z=R^2/2$。可对 $z$ 轴做**统一的视觉长度缩放**，但数学高度必须仍按 $V(x)$ 计算，且所有点、面、线使用同一套坐标变换。

沿轨迹有

$$
\dot V=x_1\dot x_1+x_2\dot x_2
=-\alpha(x_1^2+x_2^2)=-2\alpha V<0\qquad(x\ne0).
$$

因此

$$
c(t)=V(x(t))=\frac12r_0^2e^{-2\alpha t}.
$$

### 2.3 三维动态对象的精确几何定义

**紫红色状态点（曲面上的提升位置）：**

$$
P(t)=\big(x_1(t),\ x_2(t),\ c(t)\big).
$$

**紫红色历史空间轨迹：**

$$
\Gamma_t=\{P(\tau):0\le\tau\le t\}.
$$

**金色水平截面：**

$$
\Pi_t:\ z=c(t).
$$

**金色当前等值交线：**

$$
C_t=\mathcal G_V\cap\Pi_t
=\{(r(t)\cos\theta,\ r(t)\sin\theta,\ c(t)):\theta\in[0,2\pi)\}.
$$

故 $P(t)\in C_t$ **必须在每一帧成立**；随着 $t$ 增大，水平截面下降，金色交线半径 $r(t)$ 缩小。曲面本身、三条参考交线以及坐标轴保持不变。

### 2.4 三条固定参考交线

| 参考交线 | 颜色 | 状态半径 $r_i$ | 函数高度 $V_i=r_i^2/2$ | 图形对象 |
|---|---|---:|---:|---|
| 外层 $V=V_1$ | 蓝色 `#0759D3` | 1.95 | 1.90125 | 固定在 $z=V_1$ 处的圆周交线 |
| 中层 $V=V_2$ | 绿色 `#00A66C` | 1.10 | 0.60500 | 固定在 $z=V_2$ 处的圆周交线 |
| 内层 $V=V_3$ | 红色 `#C93131` | 0.55 | 0.15125 | 固定在 $z=V_3$ 处的圆周交线 |

三条交线均**实际附着在曲面上**，不是漂浮的三条水平圈，也不是投影到地面的假等值线。可以给渲染几何添加极小的深度偏移以避免与曲面发生 z-fighting，但数学位置应以上表为准。

**状态穿越参考圈的准确系统时间**：

$$
t_i=\frac{\ln(r_0/r_i)}{\alpha}.
$$

对应 $t_1\approx2.324$、$t_2\approx6.414$、$t_3\approx11.365$。渲染画面中的紫红点必须在这些时刻位于对应交线上。

## 3. 画面设计：只占第46页左侧

### 3.1 画布与构图

- **画面比例**：优先 4:3；目标分辨率 **1440×1080**，30 FPS。
- **背景**：纯白 `#FFFFFF`，与原 Slidev 页面白底无缝衔接；无需透明背景。
- **景别**：完整显示碗状函数曲面，包括碗底、外缘、三条参考圈、动态截面，以及三个坐标轴末端。
- **主体占比**：曲面投影建议占成片画布宽度约 76%—84%、高度约 70%—80%；四周留足安全区。不要为了填满画布裁掉曲面最高边缘。
- **视角**：固定俯视斜角（参考 Manim 约 $\phi=60^\circ\text{—}65^\circ$，$\theta=-50^\circ\text{—}-60^\circ$），使 $x_1$、$x_2$ 的方向、碗口与下降高度均有辨识度。正式制作时根据模型朝向微调，**整段动画不旋转相机、不切镜头、不变焦**。
- **视觉竖向比例**：适当压低 $z$ 轴的屏幕尺度，避免碗状曲面太陡导致底部原点、红色内层等值线被遮挡。**不得通过改变 $V$ 的表达式来实现视觉压缩**。
- **原始页面**：仅替换左图，不绘制课件已有页眉、标题、右侧段落、底栏和页码。

### 3.2 场景图层和相对视觉权重

| 层次 | 元素 | 外观 | 是否运动 | 设计作用 |
|---|---|---|---|---|
| 底层 | 三维 $x_1,x_2,V$ 坐标轴 | 深灰细线、仅末端箭头与数学符号 | 否 | 建立三维函数图像空间 |
| 主体 | 碗状函数曲面 $z=V(x)$ | 浅蓝灰、**半透明**、极轻柔明暗层次 | 否 | 提供固定的“高度—函数值”几何关系 |
| 固定层 | 蓝、绿、红参考等值交线 | 实线、色彩清晰、略粗于坐标轴 | 否 | 与原图一一对应 |
| 动态层 A | 金色水平切片 $\Pi_t$ | 薄的半透明平面、低不透明度 | **仅沿 $V$ 轴下降** | 标识当前函数高度 |
| 动态层 B | 金色当前交线 $C_t$ | 金色明亮实线或稀疏虚线 | **随高度降低缩小** | 表示 $V(x)=c(t)$ |
| 动态层 C | 历史空间轨迹 $\Gamma_t$ | 紫红色实线、逐渐生长 | 逐帧累积 | 显示系统状态演化 |
| 顶层 | 状态点 $P(t)$ | 紫红色实心圆点、小白轮廓 | 运动 | 明确当前状态 |
| 可选辅助 | 向 $(x_1,x_2)$ 底面的投影点和细虚线 | 淡灰/淡紫，弱对比 | 同步运动 | 帮助把三维过程与二维相平面联系起来 |

**核心视觉层级**：状态点及紫红轨迹最醒目；三条固定参考圈次之；当前金色交线可识别但不抢夺视觉焦点；水平截面及曲面保持较高透明度，不要遮挡状态点。

### 3.3 配色与材质

| 对象 | 建议色值 | 建议表现 |
|---|---|---|
| 坐标轴、$x_1,x_2,V$ | `#454545` | 细线，无网格、无数字刻度 |
| 固定函数曲面 | `#B9D6EB` / `#DCEAF5` | 浅蓝灰渐层，透明度建议约 20%—35%（按渲染器实际表现调整） |
| 蓝色参考圈 $V_1$ | `#0759D3` | 实线、宽约 4—5 px |
| 绿色参考圈 $V_2$ | `#00A66C` | 实线、宽约 4—5 px |
| 红色参考圈 $V_3$ | `#C93131` | 实线、宽约 4—5 px |
| 金色切片 | `#E7C877` | 透明度建议约 8%—15%，薄平面，无厚实边框 |
| 金色当前交线 | `#C9911C` | 实线优先、宽约 4 px，或低密度清晰虚线 |
| 运动轨迹 | `#C529A5` | 实线、宽约 5 px、不得发光过度 |
| 状态点 | `#C529A5` | 屏幕直径约 14—18 px，细白边 |
| 可选底面投影 | `#A48D9E` | 细虚线，透明度低，不与主轨迹竞争 |

- 曲面**不是不透明的实心物体**，不能遮住背侧参考交线和轨迹；根据实际渲染效果可在局部调低表面透明度。
- 不叠加大量网格、法线、箭头、光斑、粒子、科技纹理或环境光特效。
- 不允许模仿真实玻璃杯等物理对象；保持简洁的学术几何图形语言。

### 3.4 文本极简规定

**画面内允许**：三个轴端 $x_1,x_2,V$；参考线标签 $V_1,V_2,V_3$（空间允许时可采用 $V=V_i$）；状态点旁可选极短标记 $x(t)$。

**画面内禁止**：教学标题、解释性句子、图例框、动态数值读数、时间计数器、公式推导、$\dot V<0$ 字幕、结论标语、提示框、章节名、二维码、Logo、课件页眉页脚。**末帧不显示结论文字**。

标签应以 Manim 数学字体呈现，并设置为**始终朝向相机**，贴近对象而非浮于画面独立区域。必要时宁可仅保留 $V_i$，也不要因标签过多遮挡重要交线。

## 4. 镜头与30秒时间脚本

> 所有镜头都在**同一固定三维机位**下完成；这里的“镜头”是时间阶段，而非相机切换。

| 视频时间 $s$ | 阶段 | 动作与最终可见效果 |
|---|---|---|
| **0—4 s** | 三维空间建立 | 坐标轴逐渐出现，浅色固定函数曲面由底部逐步显现或柔和淡入，碗状几何清晰；**不移动曲面**。 |
| **4—7 s** | 固定参考圈 | 蓝色 $V_1$、绿色 $V_2$、红色 $V_3$ 交线依次出现，依附在曲面各自真实高度；标签在安全位置渐显。三圈此后**永不缩放或升降**。 |
| **7—10 s** | 初始状态与截面 | 紫红状态点出现在 $P(0)$，位于外蓝圈之外的高处。金色半透明水平截面在 $z=c(0)$ 出现；金色交线与状态点准确重合。 |
| **10—27 s** | 核心联动动画 | 状态点按照解析解绕 $V$ 轴**螺旋下降**；紫红轨迹从起点连续生成；金色水平截面单调下降，其与固定曲面的交线连续缩小，始终经过紫红点；状态顺次经过蓝、绿、红参考圈。 |
| **27—29 s** | 靠近稳定平衡点 | 轨迹逐渐汇聚到碗底附近，但不在有限时间瞬间到达原点；当前水平截面靠近 $z=0$，金色交线半径很小。 |
| **29—30 s** | 定格保留 | 保留完整三维轨迹、三条固定圈、当前交线、最终状态点与曲面，不淡出、不切黑屏，结束停留在末帧。 |

**物理时间与视频时间映射**：运动阶段 $10\le s\le27$，令

$$
t(s)=\frac{21.5}{17}(s-10),
$$

并统一用这个 $t$ 计算 $x_1(t)$、$x_2(t)$、$c(t)$、$P(t)$、$C_t$、切片位置与历史轨迹终点。**不得分别为状态点、切片与交线写独立缓动动画。**

参考线穿越所对应的视频时刻约为 **11.84 s（蓝）、15.07 s（绿）、18.99 s（红）**；交线和参考线自然重合即可。可选择在这些时刻对参考圈做0.3—0.5秒的微弱亮度强调；**不允许放大、升降或移动参考圈**。

## 5. 金色截面的特殊可视化规定

三维动画最容易出现的误导，是看上去像**曲面塌陷、碗口变小**而不是水平截面下降。为避免该问题：

1. 将**浅蓝色函数曲面**固定渲染为同一张图形网格（只在开场显现，之后不更新几何形状）。
2. 金色水平截面是始终与 $x_1x_2$ 平面平行的**薄平面**，在动画中只改变高度 $z=c(t)$，不倾斜、不旋转、不变形。
3. 建议截面采用**固定水平尺寸的裁剪方片**（如覆盖 $[-2.9,2.9]^2$ 的薄面）；它**不缩小**。缩小的是**截面与抛物面相交产生的金色圆周**。这样最有利于突出“下降的水平截面”与“收缩的等值线”之间的区别。
4. 由于整个切片较大，应尽量透明；若视频压缩或 Manim 渲染器出现遮挡，允许只显示**局部有限切片片段**或部分描边，但必须保持“水平、仅下降”的视觉事实，并优先保证金色交线和状态点清楚。
5. 金色当前交线必须通过三维解析方程构造，不能使用一个在屏幕平面中均匀缩小的二维圆冒充三维交线；它应受到同一个相机透视的投影。
6. 切片与参考线重合时，避免金色实体平面覆盖固定圈；必要时调整深度渲染顺序、线的显示优先级或薄层绘制偏移。

## 6. 与二维版本的可选关联（默认不开启）

为了强化与第46页原二维图的连续性，可设计一个**低对比度、可一键关闭**的底面投影辅助层：

- 在 $z=0$ 底面上显示淡紫色投影点 $Q(t)=(x_1(t),x_2(t),0)$。
- 用一条细灰色竖向虚线连接 $Q(t)$ 与曲面状态点 $P(t)$，虚线长度就是 $V(x(t))$ 对应的绘图高度。
- 可淡淡画出投影点已走过的二维螺旋曲线，帮助理解“二维状态轨迹”与“三维函数图像上的提升轨迹”是一一对应的。

**默认建议**：先不启用投影辅助层，完成三维主体效果后，再根据小尺寸视频预览的可读性选择是否开启。**不允许同时增加大量地面参考圈、网格线和投影轨迹，使画面变得拥挤。**

## 7. Manim 实现建议（不写具体实现代码）

### 7.1 场景组件

- 使用 `ThreeDScene` 建立固定机位，`ThreeDAxes` 建立 $x_1,x_2,V$ 轴，不显示数字刻度、背景立体网格。
- 使用 `Surface` 绘制**静态**抛物面 $z=(x_1^2+x_2^2)/2$，用圆盘参数化方式裁剪为有限半径，或使用有限坐标区域并处理边界造型。推荐圆盘边界以免出现方形“碗口”。
- 用 `ParametricFunction` / 空间 `VMobject` 绘制三个固定参数圆 $\theta\mapsto(r_i\cos\theta,r_i\sin\theta,r_i^2/2)$。
- 用**一个** `ValueTracker` 保存系统时间 $t$；运动阶段采用 `rate_func=linear` 从0推进至21.5。
- 动态状态点、当前交线、水平切片、历史空间轨迹的终点，**全部由同一时间变量驱动**。避免通过多个独立的 `MoveAlongPath`、`Scale`、`shift` 去模拟不同元素。
- 历史轨迹应通过解析曲线 $\Gamma_t$ 的**部分描绘**或逐帧追加方式生成，不可先展示整条完整轨迹；优先使用能够稳定保留三维深度排序的实现。
- 对水平切片推荐**只创建一次几何网格**，用 updater 进行垂向平移，避免每帧重建高分辨率曲面；当前金色交线应随 $r(t),c(t)$ 同步更新。
- 标签使用 `MathTex`，通过 Manim 支持的固定朝向功能，使相机斜视时标签仍易读。

### 7.2 性能、遮挡及镜头稳定性

- 三维曲面网格密度采用足够平滑但不过度细分的配置；建议从经纬/极坐标各约 **48—64 × 24—40** 的分辨率试制，以实际硬件渲染结果为准。
- 对半透明曲面、切片和曲线，须特别检查深度遮挡和渲染顺序；根据所用 Manim CE 版本选择稳定的 Cairo/OpenGL 渲染方式。**不要假设某种渲染器必然支持预期的半透明混合顺序。**
- 曲面背侧的参考圈和状态轨迹不能被透明面遮得完全不可见。必要时通过降低表面不透明度、对主轨迹略微前置或采用分段绘制处理，但不得改动对应的数学坐标。
- 画面不需要相机旋转或动态跟随：固定相机可以使学生清楚观察到底是状态在运动、截面在下降，还是曲面在变化。
- **不添加**旋转地球、漂浮粒子、霓虹发光、镜头推拉、坐标图网格雨等效果。

## 8. Slidev 嵌入规范

### 8.1 输出文件

| 文件 | 说明 |
|---|---|
| `lyapunov_3d_manim.py` | 完整 Manim CE 可独立执行源码；模型参数与视觉参数集中管理 |
| `lyapunov_3d.mp4` | 视频主体，H.264 / `yuv420p` / 1440×1080 / 30 FPS / **无音轨** |
| `lyapunov_3d_final.png` | 与 MP4 最后一帧构图一致的备用静态图 |
| `lyapunov_3d_poster.png` | 函数曲面与三色参考圈已出现的清晰封面帧 |
| `README.md` | 环境、渲染命令、编码检查与 Slidev 嵌入说明 |

### 8.2 Slidev 播放行为

- 视频**仅替代左图**：在原 Slidev 图片容器内按比例缩放，推荐 `width:100%; height:100%; object-fit:contain`，不可截取曲面外缘与坐标轴。
- 页面进入时**自动播放一次**、静音、行内播放、不显示控件、不循环。
- 播放结束时**停留最后一帧**；末帧本身必须是一张完整、独立可理解的静态示意图。
- 页面离开再返回时，建议重新从头播放；具体实现由现有 Slidev/Vue 生命周期决定，需在实际课件项目内验证。不要依赖未经验证的 Slidev 事件 API。
- 视频采用白底，与第46页原有页面背景匹配。不要求透明 Alpha 视频，不使用兼容性不确定的透明编码方案。
- 如原图片容器实际不是4:3，允许调整输出画布比例与留白，但**不得非等比拉伸、改变曲线几何关系或挤压三维投影**。

**最小嵌入示例**（仅表达视频的播放属性和缩放方式，具体 `src` 与 Slidev 容器尺寸按项目调整）：

```html
<video
  src="/animations/lyapunov_3d.mp4"
  autoplay
  muted
  playsinline
  preload="auto"
  style="width: 100%; height: 100%; object-fit: contain; display: block;"
></video>
```

> 开发时若页面被复用导致再次进入无法自动重播，需通过实际项目可用的 Vue/Slidev 生命周期在重新进入页面时执行 `currentTime=0`、`play()`，但不要自行杜撰新的 Slidev 事件或在设计稿中把此功能写为已实现。

## 9. 数学验收、视觉验收与交付检查

### 9.1 数学验收（任何一项失败均需返工）

- [ ] 函数曲面 $z=V(x_1,x_2)$ 在开场绘制后**静止不变**；形状、尺度、位置均不能随时间变化。
- [ ] 三条蓝、绿、红参考圈的三维半径和高度固定，且分别满足 $V_i=r_i^2/2$。
- [ ] 状态点严格满足 $P(t)=(x_1(t),x_2(t),V(x(t)))$；轨迹确实是提升后的解析解。
- [ ] 金色水平切片始终**水平**、只改变 $z=c(t)$；其平面尺寸不可跟随 $r(t)$ 一起缩放。
- [ ] 金色交线始终为 $\mathcal G_V\cap\Pi_t$，满足半径 $r(t)$、高度 $c(t)$，并且经过状态点 $P(t)$。
- [ ] $c(t)>0$ 单调下降、$\dot V=-2\alpha V<0$；无状态跳跃、无轨迹倒退、无瞬间归零。
- [ ] 穿越顺序蓝→绿→红；对应物理时间与二维版本一致。
- [ ] 结束时 $r(21.5)\approx0.133>0$、$c(21.5)\approx0.00886>0$，不得伪造有限时间到达原点。

### 9.2 视觉验收（针对第46页左半幅）

- [ ] 4:3 左侧插图面积中能完整看到浅色碗状曲面、三色参考交线及动态下降轨迹。
- [ ] 曲面和水平切片的半透明程度合理；状态点不会突然被面片遮住，三条参考圈可辨。
- [ ] 学生不看文字也能识别：固定曲面、下降的截面、收缩的交线和螺旋下降的轨迹。
- [ ] $x_1,x_2,V$ 等最低限度标签清晰，但画面没有任何独立标题、图注、解释句子和字幕。
- [ ] 视频与 Slidev 的白色页面无明显拼接边界；无黑边、黑屏、音频和控件。
- [ ] 最后1秒保留最终构图，不淡出；返回页面时可按项目配置重新播放。

### 9.3 建议抽样核查时间

逐帧/抽帧检查视频 **0、4、7、10、12、15、19、24、27、30秒附近**的几何位置、遮挡、标签和构图，并用 `ffprobe` 核查视频流编码、画面宽高、帧率、时长和无音轨。每一个关键穿越时刻截图都应显示**状态点、当前金色圈和固定参考圈在同一物理高度**。

## 10. 制作边界与优先级

本次**不做**：完整 Slidev 页面重排、右侧文字、交互滑块、播放器控件、三维空间内的文字教学讲解、多个系统并列比较、旋转机位、动态摄像机镜头语言、真实物理仿真环境、额外音轨及视觉特效。

优先级必须遵循：

1. **第一优先：数学与同步正确**——固定曲面、解析解、当前切片、三维交线全程一致。
2. **第二优先：小尺寸可读**——学生从教室屏幕看得到三色圈和下降过程。
3. **第三优先：Slidev 替换便利**——素材无标题、白底、轻量、结束留末帧。
4. **第四优先：视觉精致**——在前三项都成立时再调材质、透明度和线型。

---

## 最终画面判定

完成后的动画应当像一幅**会运动的、可直接插入课件的科研几何示意图**：三维函数曲面固定、三色参考交线固定、紫红色状态点沿曲面螺旋下行、金色水平截面与当前交线同步下降和缩小，最终在碗底附近留下完整的螺旋轨迹。**除必要数学标记外，不包含任何文字设计。**


## feedback_linearization_3d/MATH_DERIVATION.md

# 3D closed-loop feedback linearization and approved chart homotopy

This is the mathematical contract for `feedback_linearization_3d.py`. The course-source locations were not readable locally; the scene is an internally consistent relative-degree-three extension, not a verified course transcription.

## Plant and feedback-linearizing coordinates

For $x\in\mathbb R^3$, $y=x_1$:

$$\dot x_1=x_1^2+x_2,\qquad \dot x_2=x_3,\qquad \dot x_3=u.$$

Set

$$z=\Phi(x)=\begin{bmatrix}x_1\\x_2+x_1^2\\x_3+2x_1(x_2+x_1^2)\end{bmatrix},\qquad
D\Phi(x)=\begin{bmatrix}1&0&0\\2x_1&1&0\\2x_2+6x_1^2&2x_1&1\end{bmatrix}.$$

With

$$u=-2z_2^2-2z_1z_3-2z_1-4z_2-3z_3,$$

the design closed loop is $\dot z=(z_2,z_3,-2z_1-4z_2-3z_3)=Az$, where

$$A=\begin{bmatrix}0&1&0\\0&0&1\\-2&-4&-3\end{bmatrix}.$$

## Two-axis homotopy

For $s\in[0,1]$, the chart is the plain linear blend of identity and the chart map,

$$H_s(x)=(1-s)x+s\Phi(x)
=\begin{bmatrix}x_1\\x_2+s x_1^2\\x_3+2s x_1(x_2+x_1^2)\end{bmatrix}.$$

Thus $H_0=\mathrm{id}$ and $H_1=\Phi$ exactly, and there is **no extra, purely visual term**: every drawn object is the $H_s$ image of one fixed source line. Its triangular inverse is

$$a=q_1,\quad b=q_2-sa^2,\quad p=q_2+(1-s)a^2,\quad
x=H_s^{-1}(q)=\begin{bmatrix}a\\b\\q_3-2sap\end{bmatrix}.$$

The Jacobian and determinant are

$$DH_s(x)=\begin{bmatrix}1&0&0\\2sx_1&1&0\\2sx_2+6sx_1^2&2sx_1&1\end{bmatrix},\qquad \det DH_s=1.$$

The explicit global inverse proves each $H_s$ is a global diffeomorphism. The transported physical axes are

$$x_1\text{-axis}: (a,sa^2,2sa^3),\qquad
x_2\text{-axis}: (0,b,0),\qquad
x_3\text{-axis}: (0,0,c).$$

Only the $x_1$ axis bends, and it stays the cubic for the whole morph; the $x_2$ axis is straight at *every* chart parameter. In the opening design-chart phase, the three $z$ axes are drawn **dashed** (13 dashes, dash/void ratio 0.62) with a **hollow** arrowhead, while the physical axes are drawn **solid black** with a **solid filled** arrowhead; the distinction is carried by the stroke style alone, with no geometric offset, because at $s=1$ the $z_2$ and $z_3$ axes are exactly coincident with the $x_2$ and $x_3$ axes. The design axes are drawn above the physical axes so the coloured dashes stay visible where the two frames overlap. The six labels are pushed to opposite sides of their common axis direction ($0.72$ inside the tip, $0.66$ further along, $0.20$ across) and are drawn fixed-orientation: they are **never rotated**, so each keeps one fixed, screen-upright orientation for the whole timeline and only its position follows the axis tip. Neither the axis stroke, nor the arrowhead, nor the other label overprints them, and no label is ever drawn on the equation card. The black physical axes are drawn from the longer span `PHYSICAL_AXIS_SPANS = ((-8.00,8.00),(-42.00,42.00),(-4.00,4.00))`, the coloured dashed axes keeping the design span `AXIS_SPANS = ((-6.00,6.00),(-32.00,32.00),(-3.20,3.20))`; the two frames stay collinear at $s=1$ and differ only in stroke style and extent. During the transition the dashed $z$ axes disappear and only the black physical axes deform through $H_s$ to $s=0$.

### Axis visibility, direction and continuity

An axis is the $H_s$ image of a straight source segment, so its *visible* part is the set of source parameters whose image lies inside the clip box. That set is bounded by **roots** of the box constraints, and the roots are computed by bisection on a fine bracket, so the visible end is a continuous function of $s$. Concretely, for the $x_2$ axis the transported curve is $(0,b,0)$ and the constraint that bounds it is $\lvert b\rvert\leq$ the $x_2$ bound of the axis box -- a constant, so the $x_2$ tip no longer moves with the chart parameter at all.

Sampling the clipped points and keeping the last surviving sample instead makes the visible end jump a whole sample whenever the boundary crosses one. On the $x_2$ axis the source sampling step is $0.7$ chart units, about $94$ raster pixels, and the measured discontinuity was **$161.9$ px in a single frame** near $s\approx0.71$ (and again near $s\approx0.29$, where the surviving-sample count changed from eleven to nine). The root-based interval removes this: the largest second difference of the tip trajectory over the whole morph is now $37.7$ px, against $155.0$ px for the sampled clip.

The **direction** of an axis at its positive end is the transported direction $DH_s e_i$, and the drawn arrowhead points along the projection of exactly that vector. For the $x_2$ axis, $DH_s e_2=(0,1,0)$, so the head points along the transported $x_2$ direction at every chart parameter -- verified to agree with the analytic $DH_s e_2$ projection to within $10^{-9}$. The head is a **screen-facing triangle**: the apex is the visible positive end, the base is a fixed distance behind it along the projected tangent, and the whole triangle is lifted back into the scene at the tip's own depth. A three-dimensional cone, by contrast, put its base ring in the plane perpendicular to the transported tangent; under the old homotopy the $x_2$ tangent carried a $2\lambda(s)b$ third component, so the ring projected almost onto the apex, the arrow degenerated to a blob, and the helper vector used to orient the ring switched branch in mid-morph. With $DH_s e_2=(0,1,0)$ that failure mode is gone.

Finally, the axis, its arrowhead and its label all read the **same** geometry helper. The axis was previously clipped to the axis box while the label anchor was clipped to the narrower subject box, so at $s=0$ the $x_2$ head and the $x_2$ label were $217$ raster pixels apart; sharing one helper removes that class of disagreement by construction.

## Framing and the background net

The background coordinate net is a **single plane**, not a stack of three-dimensional layers: it lies in the physical $x_1$-$x_3$ plane $x_2=0$ and holds two families of equally spaced straight lines, constant $x_3$ running along $x_1$ and constant $x_1$ running along $x_3$, with one and the same world coordinate step $1.0$ in both families. One plane rather than many depth layers is what keeps the endpoint frame free of overlapping ghost lattices. The net is clipped in screen space rather than in chart space, so it runs past the raster border and bleeds to all four frame edges at the $x$-space endpoint $s=0$. The clip is a genuine segment clip whose fraction is mapped onto the 3D chord perspective-correctly, with $w=1/(f-z)$: the forward relation is $t=s w_A/((1-s)w_B+s w_A)$ and the code inverts it as $s=t w_B/((1-t)w_A+t w_B)$, so a boundary point reprojects exactly onto the border. Sampled anchors remain exact $H_s$ images of source samples; a clipped boundary lies on the rendered chordal approximation and deviates from the exact mapped curve by at most $0.33$ px (measured against the nearest segment of that curve). Equal world spacing projects to equal screen spacing because the display scale is uniform, $(1.15,1.15,1.15)$, and the camera is effectively orthographic: with focal distance $10^6$ the projection factor $f/(f-z)$ differs from one by less than $2\times10^{-7}$ across the whole scene. Measured on the projected endpoint geometry, the six horizontal gaps are all $139.38$ px and the twelve vertical gaps all $138.96$ px -- zero spread in each direction -- so the endpoint cells are square to $0.31\%$.

The square grid is the **$x$-space endpoint**; the opening $z$ chart and every intermediate frame show the same lattice warped. The lattice sources are fixed and are never replaced: the drawn net is always the $H_s$ image of those identical straight lines, so $H_s^{-1}$ maps each drawn stroke back onto its own source line in the $x_2=0$ plane, and the bent opening grid and the square endpoint grid correspond one-to-one. At an interior $s$ the transport moves the second coordinate through $q_2=x_2+s x_1^2$ -- the $s x_1^2$ term vanishes at $s=0$ and reaches its full $x_1^2$ at $s=1$ -- which bends the lines, changes their spacing, and squeezes the mapped lattice into a narrower screen band; there the lattice is still fully drawn and still the exact $H_s$ image of its sources, it just does not span the whole raster. The subject -- the three axes, the four highlighted trajectories and the state markers -- is clipped to its own wider box ($q_1\in[-6.10,6.10]$, $q_2\in[-13.40,13.40]$, $q_3\in[-3.30,3.30]$), which keeps every subject pixel inside the raster at every $s\in[0,1]$ and every model time while leaving room for the lengthened physical axes. The net stroke remains subordinate to the axes and the trajectories: width 1.4 at opacity .38 against axis width 2.6 and path width 3.0.

The three physical $x$ labels keep fixed upright glyphs throughout: each is drawn as a fixed-orientation $\mathrm{MathTex}$ at full size and only translated. Near $s=1$ the transported axes converge, so a placement derived purely from the local axis direction would let the glyphs collide with each other and with the coloured $z$ annotation. Each label is therefore nudged along a fixed screen direction that depends only on its axis index, by a constant screen distance; the push is a pure screen-space translation, so no label is ever rotated or rescaled, and it is a function of $s$ alone, so the layout is deterministic. Regression tests compare the *drawn* label rectangles -- not just their centres -- against each other, against each label's own tip geometry, and against the $z$ labels and hollow $z$ arrowheads at $s=0,0.25,0.5,0.75,1$.

The fixed top-left system card is drawn on opaque white paper, because the composition is filled edge to edge and empty background can no longer guarantee legibility. The card is `PANEL_PADDING_PX` (14 px) of paper larger on every side than its printed equations $(40,30)$–$(720,191)$, giving the card $(26,16)$–$(734,205)$. The net is masked out of exactly that rectangle — the reserved rectangle and the card are the same box, not a wider safety margin — so a net run is rejected outright when any of its drawn segments would enter it and no net line can touch the paper. The independent bottom-left conversion card is treated the same way, against its own measured rectangle $(26,787)$–$(364,1064)$.
The camera is a near-front view that is orthographic to within $2\times10^{-7}$: $\phi=88°$, $\theta=-88°$, zoom 0.90, focal distance $10^6$, and frame centre at the chart origin, so the equilibrium is drawn at the exact centre of the 1920×1080 raster. The third physical axis points straight up the screen, the first is the near-horizontal front axis, and the second recedes into the screen at about $45°$.

The camera pair is fixed by the *opening* coverage, and the reason is a hard geometric limit rather than a preference. Under this orthographic view the rotation row that produces screen $x$ is $(R_{00}, R_{01}, R_{02}) = (\sin|\theta|, \cos|\theta|, 0)$: the third entry is **identically zero** over the whole admissible range of $\phi$ and $\theta$, so a lattice point's screen $x$ is $R_{00}a + R_{01}a^2$ — it depends on the chart pair only through $a$. The constant-$x_3$ offset $c$ therefore cannot move a line horizontally at all; it only sets its row. That parabola has a vertex at $a^* = -R_{00}/(2R_{01})$, and its image is the leftmost column the plane can ever reach, whatever offsets are drawn. At $\phi=86°, \theta=-84°$ the vertex sat at pixel $x=629$, so a third of the frame was unreachable and widening the offset range only stacked strokes into a dark band at the fold. Near-square endpoint cells require $\phi = \theta + 180°$, and moving that pair to $88°/-88°$ puts the vertex at $x=-40$ — outside the raster — while keeping the projected $x_1$ and $x_3$ pitches equal ($139.64$ px each, ratio $1.0000$) and leaving $x_2$ separable at about $45°$ from the horizontal.

The cost of that choice is that $x_2$ now points nearly along the view direction, so one chart unit of $x_2$ projects to only $6.89$ px. Both the physical $x_2$ axis and the design $z_2$ axis therefore take long source spans ($\pm42$ and $\pm32$ chart units) and are capped by the axis clip box rather than by the span: the physical axis reads $579$ px long on the raster, the design axis $358$ px. Their shaft, arrowhead and label all stay inside the frame.

Both displayed systems are typeset left-aligned as a block, as a single left column inside a brace, so the rows line up on their left edge rather than on a common equals sign. The physical $\dot x_3$ equation continues on a second line of the *same* row (an `aligned` block), so it reads as one equation and never as a fourth equation. The coordinate conversion relation stays a separate line below the $z$ system.

## Displayed closed-loop systems

The design-chart equations are

$$\dot z_1=z_2,\qquad \dot z_2=z_3,\qquad
\dot z_3=-2z_1-4z_2-3z_3.$$

The conversion displayed with them is

$$z=\Phi(x)=(x_1,x_2+x_1^2,x_3+2x_1(x_2+x_1^2)),\qquad
x=\Phi^{-1}(z)=(z_1,z_2-z_1^2,z_3-2z_1z_2).$$

At the endpoint $s=0$, $q=x$ and the exact coupled physical system is

$$\begin{cases}
\dot x_1=x_1^2+x_2,\\
\dot x_2=x_3,\\
\dot x_3=-2x_1-(2x_1+3)x_3-2(x_2+x_1^2)(x_2+3x_1^2+3x_1+2).
\end{cases}$$

The equations live on two independent fixed cards. The top-left card shows the design system at the opening, then switches to the physical system at the endpoint, with no intermediate equation panel. The bottom-left card shows both directions of the coordinate conversion for the whole timeline, including the chart morph, because it states the coordinate relation itself and is not part of either system. No vector-field or streamline layer is rendered; the coordinate net, physical axes, complete static trajectories, and moving state markers use the approved shared $H_s$ map.

## Solution and stability

The exact design-coordinate solution for $z(0)=(p,q,r)^T$, $a=2p+2q+r$, $b=-p-2q-r$, $c=p+q$ is

$$\begin{aligned}z_1(t)&=e^{-t}(a+b\cos t+c\sin t),\\z_2(t)&=e^{-t}(-a+(c-b)\cos t-(b+c)\sin t),\\z_3(t)&=e^{-t}(a-2c\cos t+2b\sin t).\end{aligned}$$

The physical solution is $x(t)=\Phi^{-1}(z(t))$. With

$$S=\begin{bmatrix}2&2&1\\-1&-2&-1\\1&1&0\end{bmatrix},\qquad
M=\begin{bmatrix}-1&0&0\\0&-1&1\\0&-1&-1\end{bmatrix},$$

$SA=MS$, hence $W(x)=\frac12\lVert S\Phi(x)\rVert^2$ is proper, positive definite, and $\dot W=-2W$: the equilibrium is globally asymptotically stable. This does not establish global exponential stability in physical Euclidean norm. For $x(0)=(R,0,0)$, $x_1(\pi)=e^{-\pi}(3R+4R^2+4R^3)$, so $\lVert x(\pi)\rVert/\lVert x(0)\rVert$ is unbounded as $R\to\infty$.

## Presentation and verification contract

The 16:9, 1920×1080, 30 fps scene shows the **dashed** coloured $z$ axes and the **solid black** $x$ axes at $s=1$, fades away the former while the latter and the single-plane physical coordinate net deform through $H_s$, and ends at the $x$-chart endpoint. The static magenta solution curves remain complete throughout and stay inside the raster, with only their solid state markers moving. No vector-field or streamline layer is included. The background net is clipped in screen space; it covers the raster edge to edge horizontally at the $x$-space endpoint $s=0$ and at the opening parameter, and at intermediate chart parameters the same fixed lines are transported by $H_s$ into a narrower band. The subject is clipped to its own wider chart box so the trajectories never leave the frame. The offset set is a hybrid: the endpoint-visible band $|c|\le 6$ keeps a uniform $c$ step (squareness), while the far offsets are uniform in the opening crossing $a_0$ (screen-column evenness). Both are the same fixed straight lines $x_3=c$ in the same plane.


## feedback_linearization_closed_loop/MATH_DERIVATION.md

# 闭环反馈线性化与逆坐标形变：数学推导

## 1. 植物、坐标及控制律

考虑全局状态空间上的控制仿射系统
\[
\dot x_1=x_1^2+x_2,\qquad \dot x_2=u.
\]
定义
\[
z=\Phi(x)=\begin{bmatrix}x_1\\x_2+x_1^2\end{bmatrix},\qquad
\Phi^{-1}(z)=\begin{bmatrix}z_1\\z_2-z_1^2\end{bmatrix},\qquad
D\Phi=\begin{bmatrix}1&0\\2x_1&1\end{bmatrix}.
\]
其行列式恒为 1，故变换全局可逆。令 \(z_2=x_2+x_1^2\)。由链式法则
\[
\dot z_1=z_2,\qquad \dot z_2=u+2x_1z_2.
\]
选取补偿项 \(\alpha(x)=-2x_1(x_2+x_1^2)\)，并令
\[
u=\alpha(x)+v(z),\qquad v(z)=-k_1z_1-k_2z_2,\qquad
k_1=1.0,\quad k_2=0.8,
\]
得到
\[
\dot z=Az,\qquad A=\begin{bmatrix}0&1\\-1&-0.8\end{bmatrix}.
\]
注意 \(\alpha\) 是抵消非线性项的输入分量，外环 \(v\) 是非零的线性反馈。这里
\(k_1=1.0,\ k_2=0.8\)，对应自然频率 \(\omega_n=1\)、阻尼比 \(\zeta=0.4\)；
阻尼振荡频率为 \(\omega_d=\omega_n\sqrt{1-\zeta^2}=\sqrt{0.84}\)。
该矩阵的特征值为
\[
\lambda_{1,2}=\frac{-0.8\pm\sqrt{0.8^2-4}}2=-0.4\pm i\sqrt{0.84},
\]
所以原点渐近稳定，且解为衰减振荡的螺旋，不是直线轨迹。

## 2. 精确解析状态

记 \(\omega=\sqrt{0.84}\)、初始坐标 \(z(0)=(p,q)^\top\)。矩阵指数为
\[
e^{At}=e^{-0.4t}\begin{bmatrix}
\cos(\omega t)+\frac{0.4}{\omega}\sin(\omega t)&\frac1\omega\sin(\omega t)\\
-\frac1\omega\sin(\omega t)&\cos(\omega t)-\frac{0.4}{\omega}\sin(\omega t)
\end{bmatrix}.
\]
因此 \(z(t)=e^{At}z(0)\)，并可逐分量写作
\[
z_1(t)=e^{-0.4t}\left[p\cos(\omega t)+\frac{q+0.4p}{\omega}\sin(\omega t)\right],
\]
\[
z_2(t)=e^{-0.4t}\left[q\cos(\omega t)-\frac{p+0.4q}{\omega}\sin(\omega t)\right].
\]
动画中的物理状态由逆映射精确得到 \(x_1(t)=z_1(t),\ x_2(t)=z_2(t)-z_1(t)^2\)。轨迹点不是数值积分或外推近似。

## 3. 闭环物理向量场

在 \(x\) 坐标中，
\[
\dot x_1=x_2+x_1^2=z_2,\qquad
\dot x_2=\alpha(x)+v(\Phi(x))=-2x_1z_2-z_1-0.8z_2.
\]
用雅可比推前可核验
\[
D\Phi(x)\,\dot x=
\begin{bmatrix}z_2\\2x_1z_2-2x_1z_2-z_1-0.8z_2\end{bmatrix}
=Az.
\]
所以线性平面中的闭环解为旋入原点的螺旋；其逆映射在物理平面中形成相应的弯曲、衰减轨迹。

## 4. 统一几何同伦与网格语义

令 \(q\) 表示初始平面中的平直参考点（即 \(z\) 网格点），而非 \(x\) 网格点。对所有几何采用
\[
G_s(q)=F_s(\Phi^{-1}(q))=(q_1,\ q_2-(1-s)q_1^2),\quad 0\le s\le1.
\]
于是 \(s=1\) 时网格、参考轴、轨迹和实心状态点都在平直 \(z\) 几何中；反向形变到 \(s=0\) 后，参考网格弯成物理 \(x\) 坐标网格。代码也提供 \(F_s(x)=(x_1,x_2+sx_1^2)\) 及 \(DF_s\) 作为从物理坐标出发的同伦/微分映射。

参考网格的纵向源范围必须覆盖可见物理区域的逆像：上界至少为 \(Y_{\max}+X_{\max}^2\)。常量 `GRID_Y_MIN=Y_MIN-X_MAX²` 保留为下界参考；网格线在目标平面经 \(G_s\) 映射，而不把该下界误当成目标矩形的覆盖保证。为免语义误导，初始随网格传输的 \(z_1\) 参考轴在终态 \(s=0\) 会切换为真正的欧氏 \(x_1,x_2\) 轴；曲网格本身保持为坐标网格。坐标变换期间物理时钟固定在 \(t=4.5\)，所以该段只是同一批物理状态的坐标呈现变化。

## 5. 画面时间与叙事（重跑版）

视频时间约 32 秒：
1. **建立** 0.75 秒（平直 \(z\) 网格与公式）；
2. **\(z\) 空间螺旋** 模型 \(t:0\to 10\)，墙钟约 10 秒，衰减至近原点；
3. **反向形变** \(\Phi^{-1}\)（\(s:1\to 0\)）约 11 秒，物理钟冻结在 \(t=10\)；第一段轨迹经 \(F_s\) 原位变换为欧氏像并**保留**；
4. **轴语义切换** 0.35 秒（\(z\to x\)）：前半段轴标签 \(z_1,z_2\to x_1,x_2\) 并淡出左上角的 \(z\) 坐标系统，后半段淡入同一闭环的 \(x\) 坐标系统，两套坐标系不同时在屏；
5. **欧氏重跑**：运动点重置到各种子的初始 \(x_0=\Phi^{-1}(z_0)\)，按同一闭环解析解再跑 \(t:0\to 10\)（墙钟约 9 秒）。**只展示运动点**；旧轨不清掉、不在同一条轨上“接着跑”；
6. 末尾冻结 0.9 秒。

第一段历史只绘制已走历程；重跑段不清除已烘焙轨迹。


## feedback_linearization_warp/MATH_DERIVATION.md

# 反馈线性化拧曲动画 — 数学推导

本文与 `feedback_linearization_warp.py` / `feedback_linearization_warp.mp4` 同目录，锁定本片所用模型。  
**本片不做增益镇定**：外环输入取 \(v=0\)，叙事是「坐标变换如何把欧式弯曲相轨拧成线性坐标中的水平轨」，不是 \(k\) 反馈闭环镇定演示。

## 1. 仿射控制系统

状态 \(x=(x_1,x_2)^\top\in\mathbb{R}^2\)，标量输入 \(u\)：

\[
\dot x = f(x)+g(x)u,\qquad
f(x)=\begin{pmatrix}x_2+x_1^2\\0\end{pmatrix},\quad
g(x)=\begin{pmatrix}0\\1\end{pmatrix}.
\]

即开环（\(u=0\)）向量场为 \(\dot x_1=x_2+x_1^2,\ \dot x_2=0\)。源码中 `open_rhs` 仅作数学对照，画面不画开环轨、不切换开闭环场箭。

## 2. 输出与相对阶

取输出 \(y=h(x)=x_1\)。李导数：

\[
L_g h = 0,\qquad
L_f h = x_2+x_1^2,\qquad
L_g L_f h = 1\neq 0.
\]

故相对阶 \(r=2=\dim x\)，系统可全局反馈线性化（本例定义域 \(\mathbb{R}^2\)）。

## 3. 坐标变换 \(\Phi\)

取 Brunovsky 坐标（输出及其李导数）：

\[
z=\Phi(x)=\begin{pmatrix}h(x)\\ L_f h(x)\end{pmatrix}
=\begin{pmatrix}x_1\\ x_2+x_1^2\end{pmatrix}.
\]

逆映射 \(\Phi^{-1}(z)=(z_1,\ z_2-z_1^2)\)（源码 `phi` / `phi_inv`）。雅可比

\[
D\Phi(x)=\begin{pmatrix}1&0\\ 2x_1&1\end{pmatrix}
\]

处处可逆，\(\det D\Phi=1\)。

## 4. 精确线性化反馈 \(\alpha\)

在 \(z\) 坐标下，未补偿动力学为

\[
\dot z_1=z_2,\qquad
\dot z_2 = L_f^2 h + (L_g L_f h)\,u = 2x_1(x_2+x_1^2)+u.
\]

取

\[
u=\alpha(x)+v,\qquad
\alpha(x)=-L_f^2 h=-2x_1(x_2+x_1^2)=-2x_1 z_2
\]

（源码 `alpha`），则得到 Brunovsky 标准形

\[
\dot z_1=z_2,\qquad \dot z_2=v.
\]

## 5. 本片外环：\(v=0\)（无 \(k\) 镇定）

本片令 \(v\equiv 0\)，故

\[
\dot z_1=z_2,\qquad \dot z_2=0.
\]

不变量 \(c:=z_2=x_2+x_1^2\) 守恒。由初值 \(x(0)=(a,\,c-a^2)\) 得精确解

\[
x_1(t)=a+ct,\qquad x_2(t)=c-x_1(t)^2.
\]

- **欧式 \(x\) 空间**：相轨是抛物线族 \(x_2=c-x_1^2\)（弯曲）。
- **线性 \(z\) 空间**：\(z_1(t)=a+ct,\ z_2(t)=c\)，即水平直线。

闭环 \(x\) 向量场（`closed_rhs`）为

\[
\dot x_1=c,\qquad \dot x_2=-2x_1 c,\qquad c=x_2+x_1^2.
\]

**明确排除**：课件 Lecture11 中带增益的镇定律 \(u=-2z_1z_2-k_1z_1-k_2z_2\) 不在本片；无 \(k_1,k_2\)、无原点吸引环、无反步多余项 \(+x_1\)。

## 6. 同伦 \(F_s\)（画面主导段）

为可视化 \(\Phi\)，引入直线同伦

\[
F_s(x)=\begin{pmatrix}x_1\\ x_2+s x_1^2\end{pmatrix},\qquad s:0\to 1.
\]

\(F_0=\mathrm{id}\)，\(F_1=\Phi\)。微分

\[
DF_s(x)=\begin{pmatrix}1&0\\ 2s x_1&1\end{pmatrix}.
\]

画面中网格、轴、相史与标记均用同一 \(F_s\) 推送；向量场箭头为 **微分推前** \(DF_s(x)\,f_{\mathrm{closed}}(x)\)（`pushforward_field`），不是把有限长箭头两端点各自映射。Morph 段 **冻结物理钟**（模型时间停在 Morph 起点），只改坐标几何。

## 7. 与课件对照（摘要）

| 项 | 本片 | Nonlinear_course |
|---|---|---|
| 系统 / \(\Phi\) | \(\dot x_1=x_1^2+x_2,\dot x_2=u\)；\(\Phi=(x_1,x_2+x_1^2)\) | Lecture11 §10.1 FL 例一致 |
| 外环 | \(v=0\) 水平轨示意 | 同页常写 \(k\) 镇定；方法同构、叙事不同 |
| 反步坐标 | 不用 \(z_2=x_2+x_1^2+x_1\) | Lecture11 反步例有多余 \(+x_1\)，勿混 |

## 8. 种子与模型时间（实现常量）

种子 \((a,c)\in\{(-1.6,0.70),(-0.85,0.78),(1.10,-0.72)\}\)，\(x_2(0)=c-a^2\)。  
模型时间：开场 \(0\to 2.65\)，Morph 冻结于 \(2.65\)，\(z\) 段推进至 \(4.45\)（新增 \(1.8\) 个模型时间单位，对应 \(T_Z=9\,\mathrm{s}\) 视频时间，仿真速率 \(0.2\) 模型时间单位/视频秒）。详见 `DEV_NOTES.md`。


## pendulum/DESIGN.md

# Pendulum scene — corrected model, visual contract and verification

## Model

The lecture page this scene replaces (`slides.md`, section `0.2 例:线性化`) states

```text
m l theta_ddot = -m g sin(theta) - k theta_dot
```

with `m` the bob mass, `l` the (massless, rigid) rod length, `theta` the angle
from the downward vertical, `k` the viscous damping coefficient and `g` gravity.
Dividing by `m l` gives the normalised damping `k/(m l) = 0.8`; an earlier brief
wrote `k/(m l^2)`, which is void.

The scene integrates

```text
m l theta_ddot = -m g sin(theta) - k theta_dot + u + d
```

with `m=1`, `l=1.5`, `g=9.81`, `k=1.2`. `u` and `d` are tangential forces;
their physical torques are `l*u` and `l*d`. With `u = d = 0` the equation
reduces exactly to the page equation, so the "two equilibria" narrative stays self-consistent.

The upright equilibrium `theta = pi` is an **unstable saddle** of the passive
system. It is held in the animation only by the control force; the scene never
presents it as a passive attractor. The bottom `theta = 0` is the passive
attractor and the final resting state.

## Phases (model time)

| # | Phase | Model time | Law |
|---|---|---|---|
| 1 | Passive launch | `0` → `1.0110171436007687` (event-computed) | `u=0`, `d=0`; `theta0 = 40°`, `omega0 = -7.2 rad/s` (downward); captured at `theta = -pi + 0.2` |
| 2 | Controlled balance | capture → capture + `2.0 s` | `u = m g sin(theta) + k omega - m l (16 e + 8 omega)`, `e = wrap(theta - pi)`, `d = 0` |
| 3 | Disturbance pulse | release → release + `0.2 s` | `u = 0`, `d = 0.5 sin^2(pi*elapsed/0.2)` |
| 4 | Passive tail | pulse end → pulse end + `26 s` | `u = 0`, `d = 0` |

Substituting the control law into the page equation cancels gravity and the
viscous term exactly and leaves the closed loop

```text
theta_ddot = -16 e - 8 omega
```

whose characteristic polynomial `s^2 + 8 s + 16` has the double root `s = -4`;
the balance is critically damped. At the 2 s release, the actual state is
approximately `theta = -pi + 5.1e-5 rad`, `omega = -2.1e-4 rad/s`; it is not
snapped to the equilibrium.

The terminal state is approximately `theta = 1.4101e-4 rad` and
`omega = 7.32e-6 rad/s`: the pendulum comes to rest at the bottom equilibrium
`theta = 0`, with the small non-zero residual that the damped solution actually
has. It is not snapped or faded.

`pendulum_design_calc.py` reproduces the design independently and writes
`revised_design_result.json`.

## Offline trajectory

Four dense segments are integrated with `scipy.integrate.solve_ivp`
(`DOP853`, `rtol = 2e-11`, `atol = 2e-13`, `max_step = 0.01`) and stored with
`dense_output=True`. The animation samples those solutions; the frame updater
never integrates (the contract test patches `solve_ivp` to raise and drives the
updater through eight phase-boundary times).

## Playback

A single `ValueTracker` holds model time. Video plays model time at 1:1 except
the 0.2 s disturbance window, which is stretched fourfold
(`SLOWMO_FACTOR = 0.25`) so the pulse is visible.

`video_time(model)` maps nominal model seconds to nominal video seconds, and
`model_time_at_video_time(video)` is its inverse. Encoded frame timestamps lie
on the output frame grid, so sampled visual times are quantized to frame
intervals. `model_time_rate_func(progress)` returns model time divided by
`END_TIME`; the tracker value is
`model_time_rate_func(progress) * END_TIME`. With the current 2 s balance,
`MOTION_VIDEO_S` and `TOTAL_S` are derived from the event-computed phase times,
the 3 s opening hold, and the 2 s closing hold.

## Visual contract

Display geometry is deliberately separate from physics: pivot `(0,0)`, locus
circle radius `DISPLAY_LENGTH = 2.3`, rod stroke width `5.0`, bob radius
`0.105`, pivot cue radius `0.095`, vertical reference length `2.1`. The view
height is `6.4` scene units to contain the enlarged vectors and labels.

| Element | Encoding |
|---|---|
| Angular velocity arrow (blue) | `bob + 0.16 * omega * tangent(theta)`; length is `0.16 * abs(omega)` scene units, signed direction follows `omega`; no text label |
| Tangential resultant arrow (green) | `bob + 0.104 * F_t * tangent(theta)` with `F_t = -m g sin(theta) - k omega + u + d`, the summed tangential forces in the lecture equation; radial constraint force is excluded; annotated `F_t` |
| Gravity arrow (red) | straight down from the bob, length `0.052 * m * g`; annotated `mg` |
| Friction arrow (orange) | `bob + 0.104 * (-k omega) * tangent(theta)`; annotated `-k theta` and anchored next to the moving mass |
| Disturbance arrow (chocolate) | `bob + 0.624 * d * tangent(theta)` |
| Arrowheads | bounded by `min(0.07, 0.25 * abs(length))`; shaft lengths remain linear in each signed value with fixed per-kind scales; different arrow colors are separate force components and are not scaled for graphical vector addition |
| Disturbance marker | expanding warm ring on the bob, only while `d != 0` |
| Pivot cue | blue while the controller holds the top, grey afterwards |
| Theta indicator | thin open arc of radius `0.30` from the downward vertical to the rod, with a small `theta` label on it; it fades out for `abs(theta) < 0.15 rad` where the angle is degenerate |

On-screen variable labels are `l`, `theta`, and `mg`; the arrow annotations are
`-k theta` on the damping arrow and `F_t` on the tangential resultant. Standalone
`m`, `k` and `g` labels are omitted, and there is no velocity-derivative label
and no control-force arrow. Arrow annotations hide while their arrows are
shorter than `ARROW_LABEL_MIN_LENGTH = 0.18`; arrow lengths themselves remain
proportional to their values.

## Provenance

`media/final/` and `media/preview/` are historical outputs of the superseded
pumped/force-arrow design. They are **not** evidence for this source revision.
The current evidence is `media/vector-revision-final/` (final MP4, keyframes,
`verification.json`). `media/vector-revision-preview/` is a historical render
from the previous force scales and frame height, not current evidence.


## stability_definition/asymptotic_local/渐近稳定_双初值局部性_Manim绘制提示词.md

# 给 OMP / Codex 的完整执行提示词：局部渐近稳定双初值动画

你是一名精通 **Manim Community Edition、非线性动力系统、SciPy 数值积分及 Slidev 前端集成** 的数学动画工程师。

## 任务

读取同目录下的《渐近稳定_双初值局部性_设计稿.md》，严格按照其中数学模型和分镜设计，完成一个**可直接嵌入 Slidev 页面、替代静态图片**的自治系统局部渐近稳定动画。

**最终目标是可播放的视频，不是讲解 PPT，不是概念海报，不是三维展示，不是多状态点并行动画。**

## 强制要求

1. 不要绘制标题、副标题、题注、解释段落、页眉页脚、公式卡片、图例、边框、背景装饰。
2. 坐标轴和原点在首帧直接出现，不做入场动画。只保留 \(x_1,x_2,\varepsilon,\delta,x_A(0),x_B(0)\) 等必要数学标记。
3. 先固定蓝色 \(\varepsilon\) 邻域，再固定绿色 \(\delta\) 邻域；它们是真正的欧几里得范数圆形邻域。
4. **全片只有两个初值，必须顺序演示，不能同时运动。** A 完成后运动点退出，历史轨迹淡化，再开始 B。
5. A 从 \(\delta\) 内出发，允许并应当短暂越过 \(\delta\) 边界，但整个运动不越过 \(\varepsilon\) 边界；最终渐近趋于原点。
6. B 从 \(\delta\) 外、\(\varepsilon\) 内出发，越过 \(\varepsilon\)，最终趋向外部稳定周期轨道，不得强行画成发散无穷。
7. 必须使用设计稿中给出的二维自治非线性系统（包括可逆非线性屏幕坐标变换）。**不能把圆、椭圆或手绘样条当作状态解轨迹。**
8. 用 `scipy.integrate.solve_ivp` 预计算数值轨迹，校核数值积分精度、\(\varepsilon\) 边界包含性、两初值位置和轨迹渐近行为。不要逐帧直接积分 ODE。
9. \(\dot r=-r^3(r-1)(r-2)\)、\(\dot\theta=3r^2/(1+r^2)\)。A 为 \((r_0,\theta_0)=(0.80,\pi/2)\)，B 为 \((1.35,1.85)\)，\(\varepsilon=1.30\)、\(\delta=0.60\)。屏幕状态为 \(x_1=1.25u+0.10v^2/(1+v^2),\ x_2=0.74v\)，\(u=r\cos\theta,\ v=r\sin\theta\)。
10. 采用二维 `Scene` 而非 `ThreeDScene`。白色背景，画幅 4:3。状态点、\(\varepsilon\)、\(\delta\) 等坐标应从模型参数构造，禁止硬编码造假。
11. 动画总时长约 47 秒，优先按设计稿 0—47 秒时间线实现。两段运动时保持可读的运动节奏，末尾至少 2 秒静止。
12. H.264 MP4，正式成片 1440×1080、30fps、无音频；同时提供源 Python、末帧 PNG。

## 交付文件与目录

把结果保存在项目可访问的 Slidev 公共静态资源目录（如 `public/animations/`，不存在则创建）：

- `lyapunov_asymptotic_local.mp4`
- `lyapunov_asymptotic_local_final.png`
- `lyapunov_asymptotic_local.py`（Manim 可独立运行源码）
- `lyapunov_asymptotic_local_validation.md`（列出模型、初值、\(\varepsilon,\delta\)、数值检查、渲染结果）

如目录不存在且不是 Slidev 项目，则在当前项目输出目录建立等效文件布局并说明如何复制。

## Slidev 嵌入参考

```html
<video
  src="/animations/lyapunov_asymptotic_local.mp4"
  autoplay
  muted
  playsinline
  preload="auto"
  style="width:100%;height:100%;object-fit:contain;display:block;"
></video>
```

保持视频不循环、不显示 `controls`，自然结束保留末帧。重新进入幻灯片需要重新播放时，优先使用 Slidev 页面的 Vue 生命周期/视频 `.currentTime=0` 和 `.play()` 实现，避免默认 autoplay 被复用 DOM 行为影响。不要在 MP4 画面内添加播放控件。

## 自检与纠错

- 抽帧检查 5s、12s、22s、28s、36s、46s 的状态；
- 核查恰好两个初值且两段运动不重叠；
- 验证 \(\|x_A(0)\|<\delta\)、\(\max\|x_A(t)\|<\varepsilon\)、\(\|x_A(t_{end})\|\) 已足够小；
- 验证 \(\delta<\|x_B(0)\|<\varepsilon\)，B 后续越出 \(\varepsilon\) 且趋近外部周期轨道；
- 说明 B 在 \(\delta\) 之外，所以不能把它当作**局部渐近稳定定义的反例**；
- 确认任意 \(\|x(0)\|<\delta\) 的数学保证基于设计稿中的不等式论证，不是仅凭 A 样例声称成立；
- 确认没有标题、题注等额外视觉元素；
- 确认最终 MP4 可被浏览器、Slidev 直接播放。

请**完成实际编码、渲染、验证和交付**，不要只给计划，也不要停留在伪代码或静态图片。若缺少 Manim 运行环境，先检查并按当前系统可行的方式安装/配置，再执行渲染；不要把 Python 预览误报为 Manim 正式渲染成片。


## stability_definition/asymptotic_local/渐近稳定_双初值局部性_设计稿.md

# 自治系统渐近稳定：双初值顺序演示——Manim/Slidev 动画设计稿

版本：V3（数学严格校核版）  
用途：嵌入 Slidev，直接替换静态插图；**视频画面无标题、题注、解释段落、字幕、播放控件或装饰卡片**。

## 1. 教学目标与边界

依据《Lecture2_3.pdf》第 28—29 页：平衡点原点是**渐近稳定**的，当且仅当它具有 Lyapunov 稳定性，并且原点附近存在一个吸引邻域，使该邻域内的状态渐近收敛到原点。

- 稳定性：对任意 \(\varepsilon>0\)，存在 \(\delta=\delta(\varepsilon)>0\)，使 \(\|x(0)\|<\delta\Rightarrow \|x(t)\|<\varepsilon,\ \forall t\ge0\)。
- 局部吸引性：存在 \(c>0\)，使 \(\|x(0)\|<c\Rightarrow \lim_{t\to\infty}x(t)=0\)。

**本片展示两个初值，但严格依次播放：**

- 初值 A 位于绿色 \(\delta\) 邻域内；轨迹一度越出 \(\delta\)，但从未越出蓝色 \(\varepsilon\) 邻域，并渐近收敛到原点。
- 初值 B 位于 \(\delta\) 邻域之外、蓝色 \(\varepsilon\) 邻域以内；由于 B 不在原点吸引域中，轨迹越出 \(\varepsilon\)，最终趋近外部稳定周期轨道，不收敛到原点。

**数学解释须保持严格：**“B 不满足定义的初值前提”，不等于“B 违反原点局部渐近稳定性”；它展示的是**局部保证不能推广到所有初值**。有限两个初值不能证明定义中的“对所有初值”；本稿另给出了全邻域的数学验证。

## 2. 二维非线性自治模型

为避免过于理想的圆形轨迹，使用**可逆非线性坐标变换下的多吸引域系统**。在辅助坐标 \((u,v)\) 中定义

\[
 r=\sqrt{u^2+v^2},\qquad
 a(r)=-r^2(r-1)(r-2),\qquad
 \omega(r)=\frac{3r^2}{1+r^2},
\]

\[
\dot u=a(r)u-\omega(r)v,\qquad
\dot v=\omega(r)u+a(r)v.
\]

因此

\[
\dot r=-r^3(r-1)(r-2),\qquad \dot\theta=\omega(r).
\]

为产生**非圆形、非椭圆形完全对称**的可视化相轨迹，设实际屏幕状态 \(x=(x_1,x_2)\) 为

\[
\boxed{
 x_1=1.25u+0.10\frac{v^2}{1+v^2},\qquad x_2=0.74v.
}
\]

该变换是全局可逆且光滑的。可从 \(v=x_2/0.74\)、\(u=(x_1-0.10v^2/(1+v^2))/1.25\) 恢复辅助坐标；实际状态对应一个确定的自治二维动力系统。

若要求直接在 Manim 源码中得到 \(\dot x=f(x)\)，取

\[
\dot x_1=1.25\dot u+0.20\frac{v}{(1+v^2)^2}\dot v,\qquad
\dot x_2=0.74\dot v.
\]

**重要：**动画轨迹必须由这些微分方程积分得到；不可绘制手工的螺旋线并冒充解。

### 2.1 动力学分类

- \(0<r<1\)：\(\dot r<0\)，原点局部渐近稳定。
- \(r=1\)：不稳定周期轨道，是原点吸引域的边界。
- \(1<r<2\)：\(\dot r>0\)，半径增大。
- \(r>2\)：\(\dot r<0\)，半径减小。
- \(r=2\)：稳定周期轨道（非圆形的屏幕轨迹）。
- \(r\to0\) 时 \(\dot r\sim-2r^3\)，故此平衡点**不是局部指数稳定的**，有助于与下一节指数稳定作对比。

### 2.2 显式选取 \(\varepsilon,\delta\) 并验证

采用欧几里得范数。取

\[
\boxed{\varepsilon=1.30,\quad \delta=0.60.}
\]

由于 \(r=1\) 边界上

\[
\|x\|\ge0.74r-0.10r^2=0.64>0.60,
\]

故整个 \(\|x(0)\|<0.60\) 初始邻域都位于吸引域 \(r<1\) 中。

对于 \(r<1\)，由 \(\|x\|\ge0.74r-0.10r^2\)，结合初始距离 \(\|x(0)\|<0.60\)，可得 \(r(0)<0.927\)。由于 \(r(t)\) 非增，再利用

\[
\|x(t)\|\le1.25r(t)+0.10r(t)^2
<1.25(0.927)+0.10(0.927)^2<1.30,
\]

因此此处所选的 \(\delta\) **确实对所有初值**都保证整个后续轨迹处于 \(\varepsilon\) 邻域内，而非只验证所显示的一条轨迹。

具体演示初值：

- A：辅助坐标 \(r_A(0)=0.80,\ \theta_A(0)=\pi/2\)。换算实际状态约 \(x_A(0)=(0.039,0.592)\)，满足 \(\|x_A(0)\|\approx0.593<0.60\)。该轨迹最大欧几里得距离数值约 \(0.770<1.30\)，且短暂越出 \(\delta\) 边界，最终趋近原点。
- B：\(r_B(0)=1.35,\ \theta_B(0)=1.85\)。换算实际状态约 \(x_B(0)=(-0.402,0.960)\)，满足 \(0.60<\|x_B(0)\|\approx1.041<1.30\)。该轨迹最终趋近 \(r=2\) 的稳定周期轨道（而非原点），并越出 \(\varepsilon\) 邻域。

注意：以上选值用于给出**一个**定义验证画面。定义中的任意 \(\varepsilon\) 仍依赖完整的局部稳定性论证，而不是声称一个固定 \(\varepsilon\) 就能直接证明所有 \(\varepsilon\)。

## 3. 视觉设计

- 画幅：4:3，嵌入 Slidev 左侧图位。
- 白色或与 Slidev 背景一致的浅背景，**无任何独立画布标题/题注**。
- 坐标轴 \(x_1,x_2\) 在首帧直接出现，不做画轴动效。
- 原点红色小实心圆点。
- 蓝色实线圆 \(B_\varepsilon\)，半径 \(1.30\)，透明度很低的蓝色填充，标签 \(\varepsilon\)。
- 绿色虚线圆 \(B_\delta\)，半径 \(0.60\)，标签 \(\delta\)。
- A：紫色状态点与渐次绘出的紫色状态轨迹，初值位置以小空心圆保持；A 结束后轨迹淡化，不再出现运动的 A 点。
- B：橙色状态点与渐次绘出的橙色状态轨迹，初值处保留小空心标记；B 结束后显示完整轨迹。
- 必需文字仅 \(x_1,x_2,\varepsilon,\delta,x_A(0),x_B(0)\)（允许使用数学下标形式）。
- **同一时间只允许一个运动中的实心状态点。**
- 显示的 \(\varepsilon,\delta\) 是以欧几里得范数定义的圆邻域；不是能量曲线，也不是吸引域边界。

## 4. 分镜（47秒，允许 ±3 秒）

| 时间 | 画面 | 讲解目标 |
| --- | --- | --- |
| 0–1 s | 坐标轴、原点首帧静止显示 | 统一参考坐标系 |
| 1–2.2 s | 蓝色 \(\varepsilon\) 圆出现并固定 | 任意指定误差范围 |
| 2.2–4.1 s | 绿色 \(\delta\) 虚线圆出现并固定 | 在该 \(\varepsilon\) 下找到安全的初值邻域 |
| 4.1–6 s | 在绿色邻域内出现唯一紫色初值 A | \(\|x_A(0)\|<\delta\) |
| 6–23 s | 仅 A 运动；非圆形轨迹渐次绘制；曾离开绿色邻域但不越蓝色邻域；逐渐逼近原点 | 稳定 + 收敛 |
| 23–27 s | A 停止，紫色轨迹淡化，保留轨迹作历史 | 过渡但不同时运动 |
| 27–29 s | 在绿色外、蓝色内出现唯一橙色初值 B | 局部保证的前提不满足 |
| 29–44 s | 仅 B 运动；先越蓝色边界，随后靠近外部非圆形周期轨道 | 不能把局部渐近稳定推广为全局渐近稳定 |
| 44–47 s | 保留两组历史轨迹及两初值标记，静止 | 便于授课停留 |

画面无“满足 / 不满足”等叙述性字幕，区分通过轨迹与配色呈现。

## 5. Manim 开发建议

- 用 SciPy `solve_ivp` **预先数值积分**（不依赖每帧 ODE 求解）。
- 将辅助坐标数值解精确变换为 \((x_1,x_2)\)，统一参数驱动运动状态点和 `VMobject` 轨迹。
- 用 `ValueTracker` 驱动两段各自的仿真时间。**两个时间轴不重叠**。
- 局部收敛的数值积分时间需远长于画面播放时间，以显示多项式渐近衰减，但视觉时间映射必须平滑、单调，不能突然将状态点跳至原点。
- 末帧留至少 2 秒静止。
- 不使用 `TracedPath` 的默认无限累积性能路径生成整个复杂曲线；可预先采样并动态裁切曲线，避免渲染负担。
- 生成 1440×1080/30FPS H.264 MP4（预览允许更低规格）、无音轨。
- 提供源码、视频、末帧 PNG、Slidev 示例；重进 Slidev 页面时要能够重新开始播放。

## 6. 验收清单

1. 首帧坐标轴直接显示，无标题与题注。
2. 恰好两个初始条件、分时播放；每段仅一个状态点运动。
3. A 的初值在 \(\delta\) 内，A 的轨迹一度离开 \(\delta\) 但始终在 \(\varepsilon\) 内，并渐近趋于原点。
4. B 的初值在 \(\delta\) 外、\(\varepsilon\) 内；B 轨迹越过 \(\varepsilon\)，最终趋近另一稳定周期轨道，不会错误绘制为发散到无穷。
5. 轨迹非标准圆，必须与所给 ODE 数值积分一致。
6. 不将“轨迹样例”表述为对全 \(\delta\) 邻域的数学证明；源码校验并在设计稿中保留数学证明。
7. 末帧稳定、无动画控件、适配 Slidev。

## 7. 试样说明

提供 `渐近稳定_两个初值顺序演示_试样.mp4`（数值积分 + 自定义视频渲染的视觉原型，不冒称为 Manim 成片）及关键帧 PNG。用 Manim 正式开发时以本文件和绘制提示词为准。


## stability_definition/global_asymptotic_stability/设计与数学验证.md

# 全局渐近稳定：阻尼 Duffing 振子

## 定义、模型与证明

系统为 $\dot q=p,\;\dot p=-q-3q^3-p$，能量 $H=\frac12p^2+\frac12q^2+\frac34q^4$ 满足 $\dot H=-p^2\le0$。能量次水平集紧致且向量场光滑，故解正向完备。严格 Lyapunov 函数 $W=H+\frac12qp+\frac14q^2$ 满足 $\dot W=-\frac12p^2-\frac12q^2-\frac32q^4\le-\frac12W$，从而原点全局渐近稳定；不声称全局指数稳定。

## 图形叙事

白底、深灰轴、灰蓝 #8C99A6 场、紫红 #C026A7 与橙色 #D58A38 真实轨迹，保持现有层级。坐标 q∈[-13,13]、p∈[-10,10]，轴长 11.7×9，状态单位映射等比例。只使用 gamma=1 实际流场，并以共享 `energy_contour` 辅助函数生成静态 H=10,20,30 等能线；它们必须与远处阻尼轨迹相交。场种子密度采用与 Lyapunov 源匹配的 `FIELD_CELL=(2.60, 1.55)` 与 `jitter=0.26`。

六条初态为 (0,8),(0,-9),(2,8),(-2,8),(2,-8),(-2,-8)，实际 gamma=1 DOP853 积分 $t\in[0,20]$，每条 1201 样本。所有轨迹和点标共享同一 alpha 线性模型时间插值；同一时钟同时推进场与六条运动。使用 60 秒视频同步运动，另有 2 秒末尾停留，总时长预计 62 秒。T=20 的数值终点范数 <0.0003 且严格位于原点标记半径 (≈0.122) 内，通过标记重叠传达收敛。轨迹耗散能量但终点非零；不得 snap、fade 或暗示有限时间捕获。有限轨迹仅作行为示例，GAS 由上面的数学证明支持。颜色按索引循环复用 #C026A7 与 #D58A38 确保六条不被截断。

## 视觉限制与证据状态

测试与构建验证已完成，详见 validation.md。


## stability_definition/global_stability/设计与数学验证.md

# 全局稳定但非吸引：保守 Duffing 振子

## 数学定义与证据（仅文档记录，不上屏）

系统为 $\dot x_1=x_2,\;\dot x_2=-x_1-3x_1^3$，能量 $H=\frac12x_2^2+\frac12x_1^2+\frac34x_1^4$ 守恒。$H\ge\|z\|^2/2$，且 $H\le h(\|z\|)$，其中 $h(r)=\frac12r^2+\frac34r^4$；因此 $\|z(t)\|\le\alpha(\|z_0\|)$，$\alpha(r)=\sqrt{r^2+1.5r^4}\in K_\infty$。取 $\delta=10$、$\varepsilon=130$：$h(10)=7550$，$\alpha(10)=\sqrt{15100}=122.882057274445<130$，故
\[
B_{10}\subset K=\{H\le7550\}\subset B_{130}.
\]
这里 $B_{130}$ 是该 $B_{10}$ 初值区域的有效前向界，并非不变球；真正的不变集是能量次水平集 $K$。$H=7550$ 的边界是四次能量曲线，不是椭圆或圆；上式是状态空间中的范数估计，画面上的矩形边框与刻度只是绘图窗口，不对应 $\varepsilon$/$\delta$ 的欧氏圆或球。能量守恒、紧能量次水平集及延拓定理给出正向完备性。非零初值沿正能级周期轨道运动，不趋于原点，故系统全局一致稳定而不渐近稳定。

本轮画面上不再出现 $V$、$\dot V=0$ 与 ε–δ 陈述：面板只保留系统方程本身，上述论证仅作为文档证据存在，不由画面元素暗示。

## 场景设计（居中版）

### 绘图窗口与各向异性标度

坐标区为 11.7×8.4 scene units，中心与画面中心重合（`PLOT_CENTRE = ORIGIN`），因此状态原点 $x_1=x_2=0$ 精确落在屏幕中心。状态窗口 $x_1\in[-12,12]$、$x_2\in[-36,36]$：

- $x_1$ 轴：$11.7/24=0.4875$ scene units 每单位 $x_1$；
- $x_2$ 轴：$8.4/72\approx0.116667$ scene units 每单位 $x_2$；
- 两轴标度比 $s_x/s_y=(11.7/24)/(8.4/72)=117/28\approx4.17857$。

该比值不是随手取定：四条实际轨道在屏幕上包围盒的宽高比为 $0.9763$、$1.4899$、$0.8357$、$0.6734$，取 $s_x/s_y=4.17857$ 使这四个比值对 $1$ 的最大绝对对数偏差接近最小（连续意义下的 minimax 解为 $4.171538$），因此画面既不为最扁的轨道留过多空白，也不裁切最宽的轨道。两轴等比例、各向同性不是本场景的绘图契约：屏幕上看起来的椭圆并非状态空间的欧氏圆，两个方向的距离不可按像素直接比较。

### 精确的基向量前推

坐标区既各向异性、又已居中，前推仍由两条轴的基向量承载，不做归一化：

1. 取 `axes.c2p(0,0)` 为原点，两轴基向量为 $b_1=\texttt{c2p}(1,0)-\texttt{c2p}(0,0)$、$b_2=\texttt{c2p}(0,1)-\texttt{c2p}(0,0)$；
2. 对帧坐标点先用 `axes.p2c` 反解出状态 $(x_1,x_2)$，再由真实右端得到 $(\dot x_1,\dot x_2)$；
3. 帧空间向量取 $\dot x_1\,b_1+\dot x_2\,b_2$。

这正是位置映射 $c2p$ 的雅可比作用，即真实向量场在该仿射映射下的精确像；它既不是单一等比例缩放，也不是只保留方向的归一化场。行为测试在非平凡状态处用有限差分验证该值等于位置映射沿流的导数，并验证 `p2c` 为逆映射。共享 `flow.frame_rhs` 要求等比例，本场景因此保留自己的局部 `frame_rhs`，不改动共享辅助函数。

### 流场层

共享的种子网格、裁剪矩形与禁绘判定都以帧原点为中心书写，而坐标区现在也居中，所以流场层直接在真实坐标轴上构建，不再需要“居中的同一坐标轴副本 + 整体平移”这套变换。禁绘区（面板、每个刻度数字与笔画、轴名、初始标签、四条轨迹折线）在帧坐标中本来就是最终位置，无需再换算。

禁绘区按“叶节点”逐个包围盒使用（每个数字、每段笔画），而不是整组包围盒：整组范围会横跨整个绘图区，把流场整片抹掉。

流场参数保持不变：`FIELD_CELL=(0.46,0.46)`、`jitter=0.24`、`FIELD_PERIOD=1.5`、band 宽度预算 `(0.05,22.5)`。远处低速区仍由 band gate 只保留浅淡底线，不做整片填色。共享模型 `_shared/duffing_global.py` 与共享流场 `_shared/stability_flow_field.py` 均未改动。

### 布局

- 左上角预留文本区为 frame 坐标 $x\in[-6.70,-2.60]$、$y\in[3.85,5.00]$（`PANEL_BOX`），面板在该区内左上内缩 0.12。面板只有两行 `MathTex`、`font_size=36`、逐行左对齐：$\dot x_1=x_2$、$\dot x_2=-x_1-3x_1^3$。不含 $V$、$\dot V$、ε–δ 文字。实测面板包围盒 $[-6.58,-4.05,3.99,4.88]$，既在预留区内，也不触及 $x_2$ 轴名。
- 轴名只写 $x_1$（x 轴右端外侧）与 $x_2$（y 轴顶端上方）。画面上不出现 $q$、$p$：内部代码沿用数学记号，可见文本只有 $x_1,x_2$。
- 数值刻度稀疏且紧邻对应刻度：$x_1$ 轴取 $\pm8,\pm12$，$x_2$ 轴取 $\pm12,\pm24,\pm36$。不含 $0$；$x_1=\pm4$ 一并不取，因为 $+4$ 正好落在 $(4,0)$ 初始环上，成对舍去以保持标度对称。每个数字严格保持刻度的真实位置——x 轴数字正对刻度下方（轴下 0.28），y 轴数字与刻度同高——只做垂直/水平对齐，不做任何横向错位。
- 四个初始状态标注真实坐标，全部使用同一轨道色 `C_ORBIT #C026A7`：尾迹、运动点、初始环、标签与其细引线同色，调色板为 `COLORS=(C_ORBIT,)*len(INITIALS)`；三个次级轨道色已删除。每个标签带一条细引线从初始环外缘指向标签边，引线不穿越任何轨迹，标签之间、引线与标签之间、引线之间均不接触，标签包围盒与轨迹的最小间隙不小于 0.12。$(4,0)$ 自身轨道内没有空位（更小的两条轨道占满该区域），其标签放在外侧两条轨道留出的上方走廊。空心初始环保留，未加 δ/ε 圆。由于颜色不再区分四条运动，画面上的身份识别由标签中的坐标本身承担。平衡点保持中性轴色 `C_AXIS #333333`，背景仍为白。

### 时间与轨迹

四条真实 DOP853 保守轨迹，各自积分 $t\in[0,4.4]$，2401 个均匀时间样本。前一组为原有两个初值 $(3,9)$、$(0,-6)$，后一组为新增 $(4,0)$、$(-5,0)$；每组内两条轨迹同步播放 19 秒，两组顺序播放，末尾停留 2 秒，总时长 40 秒。轨迹点标与显露轨迹按同一模型时间插值，背景流场时钟同步推进。$(3,9)$ 轨迹离开 $B_{10}$ 但仍留在 $K$，用来说明初值集与前向界/不变集的区别；结尾保持非零、不回退的周期轨道，不 snap/fade，不暗示吸引。

需要强调：这四条轨迹是**被选中的示例**，用于展示初值集与前向界的差别；它们不构成全局性的证明，全局结论仍由上面的能量估计给出。

## 验收与媒体状态

行为测试通过（保留能量守恒、能量/半径上界、闭轨回归与视窗包含等行为检查；不重新固定具体的显示窗口尺寸、`FIELD_CELL` 等偶然设定）：`_shared/test_global_duffing.py` 6 passed（0.93 s）。当前成片为 2026-10-27 单色版，H.264、1440×1080、30 fps、1200 帧、40.000 s、2,180,444 B，SHA-256 `3d3e02f0…a3124`；全片 `ffmpeg -xerror` 解码 exit 0。静帧视觉审核 PASS（单张 1440×1080 PNG，不含连续帧检查）；全片视觉与数学签核仍未做。推送后课件交接已完成：Manims 提交 `719401f` 已推送 `origin/main` 一次，Lecture2_3 p59 使用 $x_1/x_2$ 与 $V(x)$ 记号，课件媒体副本 SHA-256 与源成片同为 `3d3e02f0…a3124`，课件构建 exit 0，浏览器在真实第 59 页实测播放推进；课程侧改动未提交，规范静态导出未重建，详见 validation.md。
