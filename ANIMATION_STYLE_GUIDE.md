# Manim 动画样式指南

> 唯一权威路径：`Manims/ANIMATION_STYLE_GUIDE.md`。面向本项目的 Manim 教学动画，持续记录用户偏好、数学契约与制作经验；不是要求所有场景复制同一套数值的视觉模板。

## 1. 规范层次与事实来源

区分**用户偏好、跨场景原则、实例参数、经验、追加日志**。数学真实性是约束；视觉偏好可由新要求覆盖；实例数值不升格为全局标准。冲突以最新明确用户要求裁决；根指南维护规范，源码记录实现和参数，测试记录契约，README 记录交付证据。实现不等于批准，差异应说明并同步。

`Laypnuov_surface/提示词.md`、`设计稿.md` 为历史材料；其半归一化 V、固定圆、经过状态点的边界和旧时间轴已过时，本指南及当前源码优先。旧 `LYAPUNOV_SCENE_DESIGN_TEMPLATE.md` 的有用内容归入本文后删除副本；README 引用根指南，不另维护通用规范。

证据简称：**S**＝`Laypnuov_surface/lyapunov_2d_manim.py`，**T**＝同目录 `test_lyapunov_2d_manim.py`，**R**＝`README.md`。行号为本次锚点，后续按函数/测试名定位。本文仅只读核对，未重跑测试、渲染或审片；R 的通过记录不等于本次认证。

## 2. 用户明确表达的默认偏好

- **数学真实优先**：轨迹、方向场、读数、边界来自同一实际模型，不用示意 f 或 −∇V 替代真实动力学。
- **二维默认白底、低饱和、少装饰**：轴和背景克制，主体突出；其它场景按新要求调整，3D 仅在明确要求时制作。
- **数学符号用 LaTeX / MathTex**，但不强加模型方程、标题、图例、解释段落、结论字幕或旁白。
- **状态点实心**；显示局部箭头时从状态点沿真实 f 起始，点覆盖箭杆根部，不以偏移掩盖问题。
- **若需背景流动**，优先真实弯曲流线与旅行软亮带，而非箭头网格、装饰粒子或平移背景；不要求每个动画都加流场。
- **先交可审看视频，批准后再嵌入 Slidev**。生成、复制、页面引用、实际播放是不同完成状态。
- **Slidev 嵌入动画只讲一个知识点**：一个视频只解释一个定义、定理或规律，不拼接并列概念；视频内不放标题、页脚、脚注、说明段落或结论字幕，课程标题与讲解由 Slidev 页面承担。

**当前 Lyapunov 2D 专属**：V 严格为 x₁²+x₂²；仅动态边界，无固定参考圆、固定 V 标签及穿越高亮；边界内外共用同一白底，仅曲外加半透明低饱和阴影（`#A29E96`@0.22），内部底色不染色。不得将这些场景选择泛化为其它数学主题的禁令。

## 3. 跨场景数学与动画原则

### 3.1 数学与坐标契约

定义状态空间、平衡点、f、初值、时间、解法、V 与适用域；核对解析解，声明数值求解/插值/采样/事件误差，与独立参考比较。

坐标 u＝Φ(x) 时，方向 DΦ(x)f(x)，等值线 V(Φ⁻¹(u))＝L；时变映射还需 ∂Φ/∂t。不能漏变换流场或无意拉伸圆。单条轨迹不证明邻域/全局稳定，渐近收敛不画成有限时间吸附。

分别记 V(x)、V_state(t)＝V(x(t))、显示边界水平 b(t)。曲线满足 V(x)＝b(t)，留白不修改 V，也不意味着状态在边界上。圆可反算半径；非圆检查实际边界距离。点半径、描边和安全量须纳入内外契约；是否包含光晕、箭头和历史另行说明。区域染色不自动等于安全域、吸引域或不变性证明。

另一个场景获准加固定水平时，曲线不随状态移动；事件注明依据、方向、重复穿越及时间单位。**当前实例不启用。**

### 3.2 同步、时间与轨迹

一个模型时间 ValueTracker 驱动全部动态对象；共享端点的更新集中排序，避免读取上一帧几何，不另建帧计数时钟。声明视频 s 到模型 t 的映射；缓动改变播放速度，不能隐瞒。结尾冻结全部时钟驱动效果，不只冻结状态。

历史只含已走过的解。尾迹声明模型/视频时间窗口，固定分段、共享端点、按年龄平滑改变宽度和透明度；空间长度由 ∫‖DΦ(x)f(x)‖dt 决定，不另造长度曲线。

### 3.3 排版、流场与量纲

读数预留安静区，预算极值/进位/符号槽；预生成字形，逐帧不编译 TeX，显示精度不冒充求解精度。

检查**整个可见区间**的文字、曲线、点、拖尾、箭头、轴线和边缘碰撞，以及最大描边/柔光包络；标签避开自身曲线并不够。优先改布局、角度、标注通道，再缩字；白色底板可能挖断运动曲线，不作为默认补救。

自治场可冻结真实流线，用 τ(ℓ)＝∫dℓ/‖DΦf‖传播亮带，以匹配下游方向和局部速度；积分/插值误差需检验。错开相位、端点渐隐、避让主体；时变场不能直接套用。固定长度箭头仅表示方向，非速度大小；零速度须定义策略，不无条件归一化。

`stroke_width`、`font_size`、场景距离与实际字形像素尺寸不同。记录源码原值，像素尺寸须实测。等比例几何距离 d_px＝d_scene×pixel_width/frame_width；这**不是** stroke_width 的通用换算式。

## 4. 当前 Lyapunov 2D 参数快照（仅限本场景）

### 4.1 模型、边界与时间

Manim 类：`Lyapunov2D`；状态坐标与场景坐标为恒等映射，原点为 (0,0)。模型为

$$
\dot x_1=-0.14x_1-0.85x_2,\qquad
\dot x_2=0.85x_1-0.14x_2,
$$

$$
x(t)=2.70e^{-0.14t}
\begin{bmatrix}\cos(0.85t-\pi/4)\\\sin(0.85t-\pi/4)\end{bmatrix},
\quad 0\le t\le21.5.
$$

V＝x₁²+x₂²，V̇＝−0.28V<0（x≠0）；α=.14、ω=.85、R₀=2.70、φ₀=−π/4、T_END=21.5。状态为解析解，流线为真实 f 的 RK4 积分。证据：S:120–141、307–355、436–453；T:`LevelSetTests`、`FlowingFieldTests`。

边界满足

$$
V_{\rm edge}(t)=\bigl(\sqrt{V(x(t))}+0.22\bigr)^2,
\qquad R_b(t)=\|x(t)\|+0.22.
$$

0.22 是径向留白，不修改 V。点在边界内；读数是 V_state，非 V_edge。边界单调缩小，但延续模型时半径趋于 **0.22 而非零**，不能据此证明区域缩到原点；曲外暖色也不表示不稳定。

首帧即完整构图；0≤s≤28.5 时 t＝21.5s/28.5，随后冻结 1.5 视频秒。`TAIL_WINDOW=2.0` 为**模型时间**，运动段完整窗口约为 2.65 视频秒，不是“2 秒视频尾迹”；开场从 t=0 截断。

### 4.2 构图、文字与颜色

画幅 1440×1080、4:3；场景宽 11.8、高 8.85。横轴范围 [−4.90,4.90]，纵轴 [−3.75,3.75]，轴长度分别 9.80、7.50；无刻度、无网格。轴尖宽 0.16、高 0.12；x₁ 置于 (4.90,0) 右侧，x₂ 置于 (0,3.75) 上侧，`buff=0.12`。平衡点半径 0.033。证据：S:292–301、1152–1177。

左上三行依次为 `x_1(t)=`、`x_2(t)=`、`V(x(t))=`，均四位小数。`READOUT_ANCHOR=(-5.55,4.10,0)`、`READOUT_ROW_GAP=0.14`、`DIGIT_BUFF=0.035`。行距按每行最大高度再加 0.14 计算；横向标签左端为 anchor_x＋0.07，数字左端为 anchor_x＋标签宽＋0.14。数字槽取同组最大字形宽＋0.035；状态行保留负号槽，V 行不保留。负号数学轴位置用 `MINUS_AXIS_FRACTION=0.37` 对齐。轴字号 48、读数字号 38，均为源码参数而非已测字形像素高度。证据：S:258–270、862–1040、1266–1300。

| 语义 | 当前颜色 |
|---|---|
| 画布 / 内部未染色底 | 白色 `#FFFFFF` |
| 轴与平衡点 / 文字 | `#333333` / `#2B2B2B` |
| 状态、历史、尾迹、状态柔光 | 紫红 `#C026A7` |
| 动态边界 | 低饱和金色 `#D39A24` |
| 曲外阴影（内外共用白底的唯一差别） | 暖中性灰 `#A29E96` |
| 背景流线、局部方向箭头 | 灰蓝 `#8C99A6` |

本配色未在本文中作正式对比度认证。

### 4.3 线宽、柔光与图层

下列线宽均是**源码 stroke_width 原值**，不转换为像素。

| 对象 | 线宽 / 半径 | 透明度及补充 |
|---|---|---|
| 坐标轴 | 2.5 | 深灰 |
| 动态边界 / 单层底晕 | 4.2 / 18.0 | 实线 / 底晕 0.16，均无面内填充 |
| 完整历史 | 2.4 | 0.22；`HISTORY_SAMPLES=257` |
| 尾迹：远端→状态端 | 1.7→5.6 | 0.12→1.0；固定 56 段，年龄指数 0.85 |
| 实心状态点 / 同色描边 | 半径 0.107 / 宽 1.6 | 填充 1.0 |
| 局部箭头 | 长 0.34 / 宽 2.8 | 0.72；箭尖长度比例上限 0.28 |

三层无描边状态柔光：半径倍率 (1.00,1.95,3.15)，基础透明度 (.30,.15,.075)。g＝clip(speed/speed₀,0,1)，半径再乘 1+.30g，透明度乘 .75+.50g；`GLOW_RADIUS_GAIN=.30`、`GLOW_OPACITY_GAIN=.25`、`GLOW_OPACITY_FLOOR=.75`。中心与状态同步。

由后向前：曲外 Annulus **−2** → 流线 **−1** → 轴/平衡点 **1** → 历史 **2** → 尾迹 **3** → 边界底晕 **4** → 边界实线 **5** → 状态柔光 **7** → 局部箭头 **7.5** → 实心点 **8**。读数 builder 未显式设置最高 z 值，靠空间安全区保护，不能误称其永久覆盖其它对象。

曲外阴影为 Annulus，内半径严格取 `boundary_radius_at(t)`（等于边界半径，故内部底色完全不被染色），外半径为视口半对角线+.1；`C_SHADE=#A29E96`（暖中性灰，通道差 12/255）、`SHADE_OPACITY=.22`，无描边、低于流线、覆盖所有角落。白底合成色约 `(234,233,232)`，即比白底下沉 21–23/255（≈8–9%）：阴影只靠饱和度与不透明度调节，内外共用同一白底，不使用不透明区域填充。轴/轨迹/柔光等墨迹仍保留。证据：S:155、S:188–194、S:1095–1110；T:`ExteriorShadeTests`、`RenderedExteriorShadeTests`。

### 4.4 背景流场 token

| 类别 | 当前源码值 |
|---|---|
| 基础/亮带透明度 | `OP_FIELD_BASE=.13`、`OP_FIELD_BAND=.26`；内部峰值上限 .39 |
| 基础/增量线宽 | `W_FIELD_BASE=1.4`、`W_FIELD_BAND=1.3`；内部峰值 2.7 |
| 旅行周期/轮廓/端点渐隐 | `FIELD_BAND_TRAVEL_TIME=1.0` 模型时间、`FIELD_BAND_GAMMA=1.0`、`FIELD_FADE=.60` 场景弧长 |
| 种子范围/单元 | `FIELD_SEED_HALF_X/Y=4.55/3.60`；`FIELD_SEED_CELL_X/Y=2.60/1.55` |
| 确定性扰动/相位步长 | `FIELD_JITTER=.26`；`FIELD_GOLDEN=.6180339887498949` |
| 面板/原点/轨迹/种子互距 | `FIELD_CLEAR_PANEL/ORIGIN/ORBIT/NEIGHBOUR=.25/1.35/.42/.60` |
| 裁剪半宽/半高 | `FIELD_CLIP_HALF_X/Y=5.25/3.80` |
| 折线弦差/目标弧长 | `FIELD_SAGITTA=.004`；`FIELD_ARC_MIN/MAX=.10/.18` |
| RK4 时间步/步数保护 | `FIELD_TAU_MIN/MAX=1e-4/.5`；`FIELD_MAX_STEPS=4000` |

流线固定几何/分段，每帧只改描边。ds/‖f‖ 经梯形积分与插值预计算 τ；相位 (τ(ℓ)−t−phase_line)/周期，错相、smoothstep 端点渐隐，无背景箭头/粒子。速度匹配为数值近似，T 采用 3% 容差，非逐像素绝对精确。证据：S:198–243、540–827；T:`FlowingFieldTests`、`RenderedFieldTests`。

### 4.5 输出与交付边界

默认 1440×1080、30 fps，`crf=18`、`preset=slow`；`LYAPUNOV_PREVIEW=1` 为 720×540、15 fps。R 记录 MP4 为 H.264 High、yuv420p、900 帧、30 秒、无音轨；质量 flag 不替代文件实测，哈希只在交付 README 维护。

成片 `lyapunov_2d.mp4`、15 视频秒海报 `lyapunov_2d_poster.png`、冻结段末帧 `lyapunov_2d_final.png` 均与源码同目录；范围为 2D 素材，不更新 Slidev 或恢复 3D。

## 5. 可复用经验与失效边界

依据为源码/测试或历史问题；成片通过须追溯报告，不能凭测试名称认定。

| 经验 | 证据与适用边界 |
|---|---|
| f 不默认等于 −∇V | S:`field_at`；T 核对非径向方向与独立解析解。通用数学规则，不推广本焦点模型。 |
| 显示留白与实际 V 分开 | S:`boundary_v_at`；T:`LevelSetTests`。+.22 为本圆形实例参数，非圆需重算距离。 |
| 固定几何、变化描边降低闪烁风险 | T 核对几何/连续性；`RenderedFieldTests` 仅 240×180、40 帧探针，不证明全片。 |
| 几何与像素验证互补 | `ExteriorShadeTests` 查 Annulus；`RenderedExteriorShadeTests` 是 480×360 压缩时间探针的首/中/末检查；成片另查角落/压缩/层级。 |
| 固定字槽避免跳位 | S:`MathValue`；T:`ReadoutTests` 检查变号和位数变化；新场景重新预算极值与进位。 |
| 标签检查覆盖全显示区间 | 旧参考标签与其它圆交叉的布局/例外已淘汰；迁移碰撞检查方法，不迁移遮挡许可。 |
| 像素阈值先查量纲 | 场景距离转像素应乘比例；旧线宽估计不是实测，测试名不代替量纲核查。 |
| 帧哈希差异不证明仍在运动 | 有损编码可能引入解码差异；结合时钟与时间点明确的像素差、PSNR/SSIM 判断，本文未执行此项。 |

### Copy-ready visual recipes (2D unless stated)

These are starting patterns grounded in current code, not a universal component or a mandate to share instance values. Choose scene-specific geometry, colors, widths, periods, and exclusions; retain the actual model and coordinate contract.

#### Planar streamlines with a shared model-time clock

Use the shared helper for planar frozen streamlines with traveling bands when its geometry and band behavior fit. It integrates the supplied actual RHS once, then the updater advances only strokes. Import/setup is scene-specific; do not copy or reimplement the helper's integration internals.

```python
import sys
from pathlib import Path

shared = next(
    (parent / "stability_defin atone" / "_shared" for parent in Path(__file__).resolve().parents
     if (parent / "stability_defin atone" / "_shared" / "stability_flow_field.py").is_file()),
    None,
)
if shared is None:
    raise RuntimeError("Could not find stability_defin atone/_shared/stability_flow_field.py")
sys.path.insert(0, str(shared))
import stability_flow_field as flow

# Assumes this scene source is inside the repository; use a direct path if already available.

frame_rhs, drawable = flow.frame_rhs, flow.drawable
field_group, field_updater = flow.field_group, flow.field_updater

field_rhs = frame_rhs(axes, rhs)  # rhs(state) returns the actual 2-vector in model coordinates
may_draw = drawable(
    clip_half=(clip_x, clip_y),  # frame-space half-width/half-height
    boxes=label_keepouts, discs=point_keepouts, polylines=trajectory_keepouts,
)
field = field_group(
    field_rhs, clip_half=(clip_x, clip_y), cell=(seed_dx, seed_dy),
    may_draw=may_draw, period=band_period, band_widths=(min_band, max_band),
)
model_time = ValueTracker(0.0)
field.add_updater(field_updater(model_time))
```

`rhs` must be the field actually shown, including any coordinate-transform Jacobian where applicable. `frame_rhs` maps it through `axes` and rejects anisotropic screen scaling; ensure x/y units per frame unit match. `clip_half`, seed cell, keep-outs, field bands and period are scene parameters in frame/model units as their APIs specify—derive them from this scene and test coverage/collisions rather than borrowing Lyapunov snapshot values. One tracker must be advanced by the scene's animation timeline; keep all dynamic objects synchronized to it and freeze it for a full-scene hold. The helper's `drawable(clip_half, boxes=(), discs=(), polylines=())`, `field_group(f, clip_half, cell, may_draw, period=..., ..., band_widths=...)`, and `field_updater(tracker)` contracts live in `stability_defin atone/_shared/stability_flow_field.py` (`frame_rhs`, `drawable`, `field_group`, `field_updater`). `stability_defin atone/lyapunov_stability/lyapunov_stability_animation.py` shows actual scene wiring. Do not use this recipe for 3D fields, time-varying fields without a justified adaptation, or when a scene requires different line behavior.

#### Planar axes and labels

```python
axes = Axes(
    x_range=[xmin, xmax, xstep], y_range=[ymin, ymax, ystep],
    x_length=width, y_length=height, tips=True,
    axis_config={"color": axis_color, "stroke_width": axis_width,
                 "include_numbers": False, "include_ticks": False},
)
x_label = MathTex(r"x_1", color=axis_color).next_to(axes.x_axis.get_end(), RIGHT, buff=label_gap)
y_label = MathTex(r"x_2", color=axis_color).next_to(axes.y_axis.get_end(), UP, buff=label_gap)
```

This is a compact planar pattern, not a required palette or dimension. Select ranges, lengths, labels, tick/number policy, tip options and label offsets for the model and composition; check labels against the full moving envelope. See `limit_cycle_attraction/limit_cycle_attraction.py` (`LimitCycleAttraction.construct`) and `Laypnuov_surface/lyapunov_2d_manim.py` (`Lyapunov2D._plane`). The 3D oblique `ThreeDAxes`, camera and fixed-orientation labels in `chaos_lorenz/lorenz_chaos.py` (`LorenzChaos.construct`) are a separate case, not an extension of this 2D recipe.

#### Solid state marker

```python
state_dot = Dot(axes.c2p(*state), radius=dot_radius, color=state_color, fill_opacity=1.0)
state_dot.move_to(axes.c2p(*state))  # repeat whenever state changes
# Optional: add a separately synchronized same-color rim, glow, or trajectory trail.
```

Keep state in model coordinates and map through `axes.c2p` both at creation and update; do not move by raw state coordinates unless the mapping is explicitly identity. A rim can be the dot's stroke; glow and historical trail are separate objects with their own synchronization/layering. Choose radius and effects per scene—e.g. `LimitCycleAttraction.construct` uses radius `.075`, while `Lyapunov2D._dot_mobject` uses `.107`; neither is a cross-scene default. 3D markers/trails such as `Dot3D` in `chaos_lorenz/lorenz_chaos.py` are a distinct variant.

#### Variants are not defaults

`limit_cycle_attraction/limit_cycle_attraction.py` has a local streamline/profile implementation with density switching and is a documented behavior variant, not the recommended shared-helper recipe above. Preserve it where its behavior is required; do not silently normalize its settings or behavior. Likewise, keep 3D Lorenz axes, markers, camera and trails separate from planar recipes.

## 6. 新场景填写模板与验收

模板用于场景说明，不复制另一份通用指南。

```text
场景名 / 类 / 源码：
受众 / 单一学习目标 / 数学命题与适用域：
范围与明确不做 / 用户批准依据：
状态空间 / 平衡点 / f / 初值 / 参数 / 模型时间：
解法与插值 / 独立参考与误差：
V / Vdot / 状态值与显示边界 / 区域语义：
坐标映射及方向场 / 画幅与场景框：
轴 / 安全区 / 全程包络与标签碰撞：
语义色 / 字号 / stroke_width / z 顺序 / 数字槽：
视频-模型时间映射 / 尾迹窗口单位 / 冻结：
箭头与零速度 / 流场 / 可选事件（不用则写无）：
样式配方：复用的指南 recipe / 本场景偏离项及理由：
成片规格 / 视频-海报-末帧 / 证据：
嵌入批准状态 / 播放验证状态：
```

- [ ] 初值、解、f、坐标、V/Vdot 一致，结论不超出声明域。
- [ ] 同一时钟驱动全部对象，轨迹端点同步、停留全部冻结。
- [ ] 边界方程与内外关系正确；留白、染色、固定箭头长度含义不误述。
- [ ] 全可见区间无遮挡/越界，包含最大描边和柔光；例外有具体批准。
- [ ] 尾迹拓扑/端点稳定；流场方向、速度、相位、渐隐、避让符合契约。
- [ ] 数字变号/进位不跳位，TeX 不进逐帧路径，测量单位正确。
- [ ] 实查最终 MP4 的编码、像素格式、尺寸/比例、帧率、时长、帧数、音轨及全片解码；全规格检查文字、线宽、压缩和重点帧，不以探针替代。
- [ ] 记录源码/视频对应关系与真实结果；视觉审核失败或不可用如实报告；嵌入/播放仅报告已执行部分。

## 7. 经验日志、更新与淘汰协议

保持既有结构：偏好入第 2 节，原则入第 3 节，实例入第 4 节，经验入第 5 节；新记录追加本节，不另建模板。每条观察记录：

```text
记录 ID / 日期：
场景与版本（源码/视频，必要时哈希）：
用户要求 / 批准状态（明确批准、待批准、未要求）：
具体观察：
证据（文件:行、测试名称与真实结果、帧时间/报告）：
可迁移规则：
适用范围（全局原则、默认偏好、仅该场景）：
置信度 / 状态（已确认、实验、待核验、已淘汰）：
替代旧规则 ID / 理由 / 失效条件：
```

按**登记 → 核证 → 判定范围 → 必要批准 → 最小更新 → 淘汰并链接替代项**执行。用户明确表达的新偏好应立即登记偏好内容、适用范围及批准/待确认状态，不等待实现或渲染。调参只改实例；全局规则需用户明确指示或独立场景证据，且不得把单场景数值升格为默认。

实现改动新增或改变视觉元素后，由 Master 对照已实现代码更新对应配方或实例记录，并记下源码依据与用户批准状态；配方不适用时记录偏离及原因。测试、渲染、帧检或播放证据仅在实际执行后填写，区分要求、源码核对、测试及成片审核。模型、映射、渲染器、画幅/播放尺寸改变时重查；同步实例与 README。旧项移出有效正文，日志仅保留来源、淘汰理由、替代指针，不另存权威副本。
### 日志条目

```text
LYAP2D-20261014-SHADE / 2026-10-14：
场景与版本：Manims/Laypnuov_surface 2D 场景，源码含 C_SHADE/#A29E96 与 SHADE_OPACITY=0.22 的版本（哈希见该目录 README）。
用户要求 / 批准状态：用户明确批准——边界内外底色都保持白底，只有边界外加半透明低饱和阴影，阴影仅靠饱和度与不透明度调节，不引入不透明区域填充。
具体观察：把曲外着色从“金色 C_CURVE@0.155”换成专用暖中性灰 C_SHADE#A29E96@0.22 后，曲外合成色由 (248,239,221)（通道差 27/255，明显偏暖）变为 (234,233,232)（通道差 2/255，比白底暗 21–23/255）；曲内中位色仍为纯白 (255,255,255)。流线在曲内也产生近中性灰墨迹，因此“曲内无压暗像素”不是正确判据。
证据：S:155、S:188–194、S:1095–1110；T:`ExteriorShadeTests`（对象层：专用色 token、半透明、Annulus 带孔、相机底色）、`RenderedExteriorShadeTests`（像素层：曲外中位下沉 6–45/255 且通道差 ≤6%、四角着色、曲内中位 ≥254、内外压暗比例 0.99 vs 0.09）；480×360 压缩时间探针首/中/末帧；全规格 MP4 见同目录 README 与交付报告。
可迁移规则：内外共用底色时，区域差别应由“叠加半透明层”产生并可用中位色+内外比例判据验证；不要用“不透明区域填充”，也不要用“零压暗像素”否定曲内合法墨迹。
适用范围：仅该场景的实例参数与判据；方法可迁移，具体颜色/不透明度不推广为全局禁令。
置信度 / 状态：已确认（源码已核对、测试已运行）；成片帧检为本地实测，未做独立视觉代理审核。
替代旧规则 ID：第 4.2/4.3 节“曲外低饱和金色 #D39A24 / SHADE_OPACITY=.155”与第 5 节“旧曲外不填色描述”已被本次白底+中性阴影取代；失效条件：若用户改回暖色曲外着色或要求内外不同底色。
```
