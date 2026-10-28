# Manim 动画样式指南

> 唯一权威路径：`Manims/ANIMATION_STYLE_GUIDE.md`。面向本项目的 Manim 教学动画，持续记录用户偏好、数学契约与制作经验；不是要求所有场景复制同一套数值的视觉模板。

## 1. 规范层次与事实来源

区分**用户偏好、跨场景原则、实例参数、经验、追加日志**。数学真实性是约束；视觉偏好可由新要求覆盖；实例数值不升格为全局标准。冲突以最新明确用户要求裁决；根指南维护规范，源码记录实现和参数，测试记录契约，README 记录交付证据。实现不等于批准，差异应说明并同步。
**优先级顺序**：用户明确要求 > 项目 agent 基线（`.omp/agents/*.md`）> 本指南中不冲突的细化条款。本指南只做细化，不能放宽 agent 基线；用户给出的例外默认只对该场景生效，除非用户明确推广。运行时更高优先级的指令仍然有效。

`Laypnuov_surface/提示词.md`、`设计稿.md` 为历史材料；其半归一化 V、固定圆、经过状态点的边界和旧时间轴已过时，本指南及当前源码优先。旧 `LYAPUNOV_SCENE_DESIGN_TEMPLATE.md` 的有用内容归入本文后删除副本；README 引用根指南，不另维护通用规范。

证据简称：**S**＝`Laypnuov_surface/lyapunov_2d_manim.py`，**T**＝同目录 `test_lyapunov_2d_manim.py`，**R**＝`README.md`。行号为本次锚点，后续按函数/测试名定位。本文仅只读核对，未重跑测试、渲染或审片；R 的通过记录不等于本次认证。
本指南中的文字/公式/读数配方（例如 4.2 的读数行、`Copy-ready visual recipes` 中带标签或方程的写法、日志里获准显示公式的实例）都是**历史记录或按需配方**：只有在用户明确要求该场景显示时才使用，不能作为加标签、加公式或加说明文字的一般许可。默认仍然是不显示标题、解释文字与方程。

## 2. 用户明确表达的默认偏好

- **数学真实优先**：轨迹、方向场、读数、边界来自同一实际模型，不用示意 f 或 −∇V 替代真实动力学。
- **二维默认白底、低饱和、少装饰**：轴和背景克制，主体突出；其它场景按新要求调整，3D 仅在明确要求时制作。
- **构图紧凑、主体更有分量**：在不牺牲留白与清晰层级的前提下，让坐标系和主体填充画幅；按场景适度加大、加粗字体与线条，并检查描边/字形最终像素效果，不把源码参数当作像素测量。
- **开场完整呈现**：首帧即显示教学所需的坐标系、网格、轨迹/状态点，以及用户明确要求显示的向量场、公式/标签；初始化 updater 后直接加入场景，开场保持静止，不以渐入逐项建立画面。
- **闭环方程按需联立展示**：用户要求显示闭环系统时，在对应坐标阶段用大括号联立列出两个分量方程；坐标切换时同步换成等价坐标表达，保持与坐标关系同等可读，不将此要求泛化为每个动画都必须加公式。
- **默认无字**：不强加模型方程、标题、图例、解释段落、结论字幕或旁白；轴名、数学符号等任何字面标记同样需要用户明确要求（见 §1 的配方限定）。
- **状态点实心**；显示局部箭头时从状态点沿真实 f 起始，点覆盖箭杆根部，不以偏移掩盖问题。
- **若需背景流动**，优先真实弯曲流线与旅行软亮带，而非箭头网格、装饰粒子或平移背景；不要求每个动画都加流场。
- **先交可审看视频，批准后再嵌入 Slidev**。生成、复制、页面引用、实际播放是不同完成状态。
- **Slidev 嵌入动画只讲一个知识点**：一个视频只解释一个定义、定理或规律，不拼接并列概念；视频内不放标题、页脚、脚注、说明段落或结论字幕，课程标题与讲解由 Slidev 页面承担。
- **坐标变换动画要展示变换之后的真实运动**：变换完成后应有可见、足够长的真实状态推进，而不是把画面停在变换后的静帧上充数；宁可延长实际模型时间（并同步延长对应视频时长），也不用静帧 hold 代替运动。模型时间与视频时间的换算要写明（每视频秒推进多少模型时间），变换前后端点都须留在画面内。此条为用户明确表达的偏好，适用于坐标变换类动画；具体时长数值（如 z 段 9 s、推进 1.8 个模型时间单位）属场景参数，不升格为全局默认。
- **本场景专属（autonomous_coordinate_linearization_3d）**：用户明确要求把两个端点方程面板（物理系 x、设计系 z）字号放大到可一眼读出的程度，并允许其不透明白色底板遮住从其下方经过的曲线与坐标轴；面板须整体落在画幅内、完整不被右边缘裁切，两个面板用同一右上角锚点（按底板自身包围盒量取，不靠猜中心点），变换前显示物理系、变换后显示设计系、中间同伦段不显示任何端点方程。**此为该场景的已批准例外，不是"默认无字"原则的普遍放宽**：其它场景仍须用户逐场景明确要求才可显示公式或允许遮挡。

**当前 Lyapunov 2D 专属**：V 严格为 x₁²+x₂²；仅动态边界，无固定参考圆、固定 V 标签及穿越高亮；边界内外共用同一白底，仅曲外加半透明低饱和阴影（`#A29E96`@0.22），内部底色不染色。不得将这些场景选择泛化为其它数学主题的禁令。

### 2.1 精简实现与验证（默认流程）

常规修改按“事件驱动”而非仪式化流程执行：只派当前任务真正需要的角色；给 coder 一次连贯的修改；随后只跑受影响场景的核心检查、渲染一个可看的预览、做视觉审核、针对发现的问题定点返工，交付前完整播放一次。

- **关键帧抽查**：通常取 5–8 个有实际不确定性的时间点（如变换前后、折返点、尾迹交接、末端冻结）。这是采样习惯，不是配额，也不构成全程证明。
- **不做默认动作**：为构图而做的相机参数扫描、栅格像素标定、密集像素采样、投影反解/布局框架都不是默认步骤；优先少量手动有界修改并直接看真实预览。
- **密集数值采样**按具体误差或风险决定，不一概禁止；判定依据要写下实际风险，而不是“更保险”。
- **必须保留**：模型/映射/不变量/时钟/误差契约检查，以及针对实际 bug 的定点回归。不设强制测试数量。
- **测试精简**：改动某场景时，可删除只锁实现细节、默认值、常量或形状的冗余测试；未改动的场景不预先改测试。
- **视觉审核边界**：基于预览 MP4 的关键帧/短片段只能说明可见问题与需求符合度，不能证明数学正确或全片连续运动；数学终审仍由 mathematician（Sol）完成。

## 3. 跨场景数学与动画原则

### 3.1 数学与坐标契约

定义状态空间、平衡点、f、初值、时间、解法、V 与适用域；核对解析解，声明数值求解/插值/采样/事件误差，与独立参考比较。

坐标 u＝Φ(x) 时，方向 DΦ(x)f(x)，等值线 V(Φ⁻¹(u))＝L；时变映射还需 ∂Φ/∂t。不能漏变换流场或无意拉伸圆。单条轨迹不证明邻域/全局稳定，渐近收敛不画成有限时间吸附。

坐标变换场景中，**背景坐标网、坐标框、轨迹与状态点必须由同一映射 Φ_s（同伦参数）产生并共用同一时钟**：只弯轨迹/坐标框而让背景网静止，会把非线性变换误读成“只是轨迹在动”或误读成刚体旋转/缩放；网格须随同一次同伦一起变形，并在 Φ_s＝id 时回到标准直立格。网源格点集合要保证 Φ_s(源) 在整个 s∈[0,1] 覆盖视口。
- 若场景同时显示随坐标映射而变形的真实流线，流线几何与网格、框、轨迹共用同一 \(\Phi_s\) 和时钟；冻结于每个 \(s\) 的方向场使用瞬时推前 \(D\Phi_s f\)，亮带沿其速度传播。除非明确建模移动坐标的实际点速度，不把 \((\partial\Phi_s/\partial s)\dot s\) 混入该瞬时场。

分别记 V(x)、V_state(t)＝V(x(t))、显示边界水平 b(t)。曲线满足 V(x)＝b(t)，留白不修改 V，也不意味着状态在边界上。圆可反算半径；非圆检查实际边界距离。点半径、描边和安全量须纳入内外契约；是否包含光晕、箭头和历史另行说明。区域染色不自动等于安全域、吸引域或不变性证明。

另一个场景获准加固定水平时，曲线不随状态移动；事件注明依据、方向、重复穿越及时间单位。**当前实例不启用。**

### 3.2 同步、时间与轨迹

一个模型时间 ValueTracker 驱动全部动态对象；共享端点的更新集中排序，避免读取上一帧几何，不另建帧计数时钟。声明视频 s 到模型 t 的映射；缓动改变播放速度，不能隐瞒。结尾冻结全部时钟驱动效果，不只冻结状态。

历史只含已走过的解。尾迹声明模型/视频时间窗口，固定分段、共享端点、按年龄平滑改变宽度和透明度；空间长度由 ∫‖DΦ(x)f(x)‖dt 决定，不另造长度曲线。

### 3.3 排版、流场与量纲

读数预留安静区，预算极值/进位/符号槽；预生成字形，逐帧不编译 TeX，显示精度不冒充求解精度。

检查**整个可见区间**的文字、曲线、点、拖尾、箭头、轴线和边缘碰撞，以及最大描边/柔光包络；标签避开自身曲线并不够。优先改布局、角度、标注通道，再缩字；白色底板可能挖断运动曲线，不作为默认补救。
这是评审标准与排查方法，不是每次改动都必须做全范围穷举测量：按 §2.1 先在少数有实际风险的时间点判断，发现问题再加密采样并定点返工。

自治场可冻结真实流线，用 τ(ℓ)＝∫dℓ/‖DΦf‖传播亮带，以匹配下游方向和局部速度；积分/插值误差需检验。错开相位、端点渐隐、避让主体；时变场不能直接套用。固定长度箭头仅表示方向，非速度大小；零速度须定义策略，不无条件归一化。
- 向量场背景优先采用稀疏、低对比的全局流线，并在相轨迹邻域增加真实流线加密层；避免以过宽的整段历史轨迹排除带筛空近轨区域。加密后仍须检查映射空间间距与遮挡，确保相轨迹和状态点清晰、不被流线覆盖。
- 字体粗细、线宽与空间密度应按画面目的协同调整：倾向紧凑、清晰且主体更醒目，但不得用加粗遮掩重叠、碰撞或几何错误；至少核对首帧和完整运动区间的分层、遮挡与边界包络。
- **减密按实际流线计数，不按网格间距比例认定**：保留四象限、内外区域及原点附近的代表性；初值、轨道或标签移动会改变避让掩码，须重新核对数量。比较前后覆盖率时固定覆盖距离，并说明采样域；不得通过随网格增大覆盖半径来宣称覆盖不降。具体减半目标和网格间距属于场景参数。
- **初值外移须联动检查轨道与标签**：重新核对初值仍在 δ 内、整条轨道不越 ε、周期/时钟与标签间距；圆点中心在邻域内不代表整个标记圆盘在内。边界与标记的可见重叠须说明并逐场景获准，不据此改动数学邻域或推广遮挡许可。

`stroke_width`、`font_size`、场景距离与实际字形像素尺寸不同。记录源码原值，像素尺寸须实测。等比例几何距离 d_px＝d_scene×pixel_width/frame_width；这**不是** stroke_width 的通用换算式。

同一画面并列展示的多个方程组（例如变换前的设计坐标系与变换后的物理坐标系）必须具有**同一实际渲染字号与同一字式**：同一 nominal `font_size`、同一 `TexTemplate`，且排版后**不得**再对任一方做 `scale()` 或"缩放以适配"。断言应落在**渲染出的字形几何**上（各块共有的字符 cell 的高/宽必须逐一相同），而不是只比对 nominal 常量；也不得把某个偶然返回的 `font_size` 浮点值或某个字形的绝对像素高度钉死为测试期望。

当用户明确要求把坐标变换关系（如 $z=\Phi(x)$ 与 $x=\Phi^{-1}(z)$）从方程组中分离并独立放置时，它应成为**独立的固定画幅卡片**（本场景为左下），拥有自己的不明白底板与预留矩形；它属于坐标关系本身，**不属于任一方程组**，因此不得随任一方程组的显隐一起淡出——若变换段仍需要该关系可读，它在整段时间线上都须保持可见。每张固定卡片的遮挡/可读性都要在**相关时间段**（开场、变换中、端点）单独核对，而不是只查开场一张卡。

背景层需要同时避让多张预留卡片时，遮蔽必须**嵌套**执行（对第一张卡片分割后，再把每个结果对第二张卡片分割），不能顺序地对同一 run 依次分割——后者会把前一张卡片已剔除的部分重新 admitting 回来。

以上均为**范围受限的排版与构图规则**，只在用户为该场景明确要求并列方程/独立变换块时适用；**不得**据此给纯图形（无文字）场景添加公式、轴名或读数，也不得把本场景的字号、卡片位置或卡片尺寸升格为全局默认。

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
批准的视频应保存到对应 Manims 主题的标准成片路径，不以 `/tmp` 作为交付位置。Slidev 使用课件本地媒体副本，复制后比对 SHA-256，并同步图注中的初值/参数；记录“获批、复制、源码引用、浏览器实际播放、静态导出”各自状态，不将其中一步等同于其余步骤。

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
| 大场景编辑使用新鲜快照 | 同一文件仅一个写入者；按函数/常量定位并在编辑前读取完整目标块。将同一逻辑的非重叠修改合并；下一次独立编辑前重新读取目标块，行号/hash 仅对当前快照有效。锚点失败时先读错误、检查当前源码及是否部分应用，再从新快照重建剩余补丁；不猜行号或扩大旧范围。 |
| 按职责组织文件 | 优先复用现有区段与 helper；仅当职责稳定、接口清晰且确有独立复用或测试需求时才抽取模块，不因文件较长或锚点失败而拆分。 |
| 编辑完成后集中验证 | 全部修改落定后，对受影响场景运行一次既有核心/回归测试；视觉修改按 §2.1 取若干有实际风险的时间点并完整播放一次，交付规格仍按第 6 节核对。全范围穷举测量只在确有遮挡/越界风险或用户要求时进行；关键帧抽查不证明全程无碰撞，需如实标注证据边界。 |
| 像素阈值先查量纲 | 场景距离转像素应乘比例；旧线宽估计不是实测，测试名不代替量纲核查。 |
| 帧哈希差异不证明仍在运动 | 有损编码可能引入解码差异；结合时钟与时间点明确的像素差、PSNR/SSIM 判断，本文未执行此项。 |

### Copy-ready visual recipes (2D unless stated)

These are starting patterns grounded in current code, not a universal component or a mandate to share instance values. Choose scene-specific geometry, colors, widths, periods, and exclusions; retain the actual model and coordinate contract.
These recipes preserve technical patterns and historical scenes; any recipe that draws labels or equations does so under an explicit user request for that scene. Their presence is not standing permission to put text in-frame.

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
- [ ] 全可见区间无遮挡/越界，包含最大描边和柔光；例外有具体批准。默认按 §2.1 用少数有实际风险的时间点抽查并在有风险时加密，证据写明覆盖到的时间点。
- [ ] 尾迹拓扑/端点稳定；流场方向、速度、相位、渐隐、避让符合契约。
- [ ] 数字变号/进位不跳位，TeX 不进逐帧路径，测量单位正确；仅在场景确有读数/标签时检查。
- [ ] 实查最终 MP4 的编码、像素格式、尺寸/比例、帧率、时长、帧数、音轨及全片解码，并以探针/关键帧配合判断；探针本身不替代文件实测。
- [ ] 记录源码/视频对应关系与真实结果；视觉审核失败或不可用如实报告，并注明它不构成数学或全片正确性证明；嵌入/播放仅报告已执行部分。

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

```text
FLCL-20261022-NET / 2026-10-22：
场景与版本：Manims/feedback_linearization_closed_loop，源码含 make_warped_net（网与坐标框共用 F_s）的版本；预览成片 media/videos/FeedbackLinearizationClosedLoop.mp4（854×480、15 fps、481 帧、32.07 s、H.264 yuv420p、无音轨）。
用户要求 / 批准状态：用户明确要求——坐标变换动画里背景网格必须与坐标框按同一变换映射，不能只旋转/缩放轨迹；并按本指南美化。
具体观察：旧版该场景用 CARTESIAN_GRID_SOURCES 静止直立格全程不动，只有 F_s 拧歪的坐标轴与轨迹在动，画面把 z₂=x₂+x₁² 读成“只有轨迹弯”；同族 feedback_linearization_warp 早已让网格与轴、轨共用 F_s，两场景口径不一致。修订后网、轴、轨、状态点共用同一 warp tracker 与 F_s：s=1 时直立格映成抛物线族（竖线族仍竖直），s→0 同步回正。
证据：T:CoordinateNetTests.test_net_is_mapped_by_f_s_and_bends_with_the_frame、test_net_moves_with_the_warp_instead_of_staying_static、test_bent_frame_and_bent_net_agree_on_the_same_map、test_source_lattice_spans_the_viewport_for_every_warp、test_bent_x_axis_stays_inside_the_visible_frame、test_vertical_frame_line_is_fixed_by_the_warp；T:SceneLifecycleTests 内嵌快照（拧歪时网弦偏差 >0.5，还原后 <1e-6）；全片帧检 t=0.5/5/12/20/22/25/30/32 s。
可迁移规则：坐标变换类场景的背景网、坐标框、轨迹、状态点共用同一 Φ_s 与同一时钟；网源格点集合按 Φ_s(源) 覆盖视口来选取；网、框、路径分层配色时轴用更深墨色以压住灰蓝网。
适用范围：跨场景原则（坐标变换类动画）；步长、配色、线宽、尾迹参数仍为实例参数。
置信度 / 状态：已确认（源码核对、单元测试 21 项全过、预览渲染与帧检均已执行）；预览分辨率 854×480，未渲正式 1080、未做独立视觉代理审核。
替代旧规则 ID：新增第 3.1 节“背景网与坐标框同映射”条款，不替代旧条款；失效条件：若用户显式要求背景网保持静止作参照系（需另行批准并改回独立格源）。
```

```text
FLWARP-20261023-ZMOTION / 2026-10-23：
场景与版本：Manims/feedback_linearization_warp，源码含 T_Z=9.0、T_MODEL_END=4.45 的版本（此前为 T_Z=8.0、T_MODEL_END=4.25）；正式片 1920×1080、30 fps、936 帧、31.2 s，预览 854×480、15 fps、470 帧、31.333333 s；两个规格的副本、29.0 s 海报和末帧均按实际成片更新，哈希见该动画目录 README。
用户要求 / 批准状态：用户明确批准并拍板——变换后的真实仿真由模型时间 2.65 推进到 4.45，z 运动段视频时长 8 s 改为 9 s，仿真速度保持不变，保留既有坐标范围与终点安全边距；并要求把该偏好登记进本指南。
具体观察：此前 z 段在模型时间 4.25 停止，变换后的真实运动偏短。本轮把模型终点延到 4.45（推进 1.8 个模型时间单位），视频时长 9 s，模型/视频速率维持 0.2 模型时间单位/视频秒，因此是真实模型推进而非静帧 hold 顶替。对应时间线：z 水平运动 21.65–30.65 s，末帧静置 30.65–31.15 s，全片约 31.15 s（渲染后按帧量化）。物理 x 空间的抛物相轨在大 |x1| 处会离开 x 图幅，但画面在 morph 后显示的是 z 图（z1=x1, z2=c），端点仍在视口安全界内。
证据：源码 feedback_linearization_warp/feedback_linearization_warp.py:179（T_Z=9.0）、:183–187（T_MODEL_MORPH=2.65、T_MODEL_END=4.45 及速率说明）；测试 feedback_linearization_warp/test_feedback_linearization_warp.py 的 test_post_morph_model_interval_is_extended_at_the_same_rate、test_z_motion_is_horizontal_and_keeps_physical_invariant、test_trajectory_geometry_remains_bounded、test_z_phase_runtime_is_bound_to_t_z_and_the_model_endpoint（场景级时钟/实际 play 时长测试在完整套件中通过）；19项测试全部通过。正式 MP4 全片 FFmpeg 解码通过。预览视频视觉检查通过：z 段末期仍在运动，所有状态点留在画面内；\(z_1\) 下标与斜轴间距很紧、同伦末抛物线触顶，这两项在旧时间线中已存在，不由本次延长导致。
可迁移规则：坐标变换类动画在变换完成后要给可见且足量的真实状态运动；用延长实际模型时间来获得这段运动，不用静帧 hold 代替；模型时间↔视频时间换算与端点在框内需写明并核对；测试按“模型区间 + 不变量 + 视口安全界”表达行为，不复述偶然呈现参数。
适用范围：坐标变换类动画的跨场景原则；本轮具体时长（z 段 9 s、推进 1.8 模型时间单位、全片约 31.15 s、位移阈值 1.25）为场景参数，不推广为全局默认。
置信度 / 状态：用户偏好及具体时间方案已明确批准；源码、19项单测、高清视频、预览、poster 和 final_frame 均已更新。HD 输出规格/哈希、全片解码及关键帧已核验；预览视觉审查通过。
替代旧规则 ID：不替代旧条目；新增第 2 节“坐标变换动画要展示变换之后的真实运动”偏好与本条日志；失效条件：若用户显式要求变换后以静态定格展示。
```

```text
LYAP3D-20261024-SHELL / 2026-10-24：
场景与版本：Manims/lyapunov_level_surface_3d，源码含 make_level_shell（填充金色网格曲面 + 轮廓阴影 + 轮廓线 + 只画可见一半的线框）与 make_streamlines（6 条全局轨道 + 5 条邻域精确解）的版本（源码 SHA-256 053cd8f3eea6f800877c9bcde258b55a4a7f7525ee0e52fe228017b2739535af，测试 SHA-256 f4968f0974db5fb1d9a3a7bd28bd54b53c0b1f86ec54734ea49f624aa739c81d）；交付成片 lyapunov_level_surface_3d/lyapunov_level_surface_3d.mp4（H.264 High / yuv420p / 1440×1080 / 30 fps / 900 帧 / 30.000 s / 无音轨，全片 FFmpeg 解码无错）。三份资产 SHA-256 见该目录 README：成片 62f76c85895ab5018513f14168c924507b3bcb9f3a63cc454bf650a2c261e5b7、海报（第 450 帧）bc4ff9ae3e016177256f3401fe377cafcc1058a9cffa3befb769681447102c2a、末帧 d8d84342a729e93db4531ef89f99ff7b0d009aeba2ff5adc6014a9a72744f90c。
用户要求 / 批准状态：用户明确要求并批准——按根目录 ANIMATION_STYLE_GUIDE.md 的矢量场与排版风格重做该 3D 场景；**画面不显示 Vdot**；V 用向量/矩阵形式 V(x)=x^T P x；壳体要有实体感与可分辨的内外；减少留白、让主体更充盈；并对照 2D Lyapunov 动画补足可借鉴元素。
具体观察：方程面板恰五行且去掉导数行——三行分量方程 + V(x)=x^{\mathsf T}Px + P=\mathrm{diag}(4,2,1)，导数 Vdot 仍在源码内部计算并被测试断言，但画面上没有任何一行写 \dot V 或 0.80。壳体改为填充半透明金色网格（56×29 采样，1626 顶点 / 1680 面），漫反射色阶两端为深琥珀 #85550F 与淡金 #F2D88F（房屋金 #D39A24 落在两者之间的色相区间），并配 Blinn-Phong 高光与弱补光；前半壳不透明度 0.32、后半壳 0.08，单一不透明度会合成成一片平糊，分开才读作有受光前壳的实体。绘制顺序按凸体性质先背面后正面，且朝向在透视下逐时刻重算——面片朝向不是尺度无关的，固定分类会在壳体收缩后错判整个后半段。流场改为两族：6 条全局背景轨道 + 5 条选中轨迹旁的精确横向解（种子为站点处 η·f(p)=0 的邻态，横向方向逐站旋转），每条按整段可见区间绘制，读作流线而非短划线；截断水平固定为 c(30)/4，亮带仍按流时间 u=t+kP 推进。终点与平衡点在画面上可分辨：投影间距 0.060236692 场景单位 = 8.131953 px，标记半径 0.075→0.021，平衡点盘 0.012。末帧冻结真实非零终点，V(x(t))=0.0099，不做吸附或归零。
证据：源码 lyapunov_level_surface_3d/lyapunov_level_surface_3d.py:1481–1487（EQUATION_TEX 五行，无 \dot V）、:1583–1584（前后半壳不透明度）、:1520（LIGHT_CAMERA_OFFSET）、:239–246（FIELD_GLOBAL_SEEDS 六条）、:274（FIELD_NEIGHBOUR_COUNT=5）、:351（STREAMLINE_INNER_LEVEL = c(30)/4）、:366/:370/:391/:397（FIELD_MAX_ARC / FIELD_BAND_PERIOD / FIELD_MAX_OBJECTS / FIELD_BAND_TOLERANCE）、:1314–1315（SHELL_U_SAMPLES / SHELL_V_SAMPLES）、:1469（SCENE_SHIFT）、:1678–1680（T_ESTABLISH/T_RUN/T_HOLD）。测试 lyapunov_level_surface_3d/test_lyapunov_level_surface_3d.py：test_the_equations_are_the_equations_of_the_drawn_model（断言无 \dot V 与 0.80）、test_the_shell_is_a_material_and_not_a_flat_disc（色阶跨度 > 50 灰阶、前后半壳不透明度比 > 2）、test_every_view_ray_meets_the_far_facet_before_the_near_one 与 test_reversing_the_two_layers_is_detected（绘制顺序审计含负控制）、test_the_visibility_predicate_survives_an_anisotropic_basis（模型空间法向判据对各向异性基底成立）、test_a_seam_split_visible_run_is_kept_whole 与 test_a_seam_split_run_is_joined_but_a_real_gap_is_not（闭合曲线接缝处的可见段不被丢弃、真实隐藏间隙不被跨越）、test_the_field_is_sparse_and_its_pieces_are_long、test_the_neighbouring_orbits_are_drawn_over_their_whole_visible_part、test_the_final_envelope_bounds_every_drawn_piece。本轮聚焦回归运行结果为 5 项通过、1.834 s、OK。成片 FFprobe 规格与全片解码实测通过；海报与末帧由当前成片重新抽取并与上表哈希逐一核对一致。独立视觉审核（六帧逐帧检查）结论 PASS；独立数学复核结论 PASS。未做 Slidev 嵌入。
可迁移规则：三维"有界实体"类场景要让壳体读作实体而非平糊——单一不透明度的半透明双层壳会合成成一片平色，需给前/后半壳不同不透明度；面的明暗应由单一主光加解析外法向给出；透视相机下壳体面片的朝向必须逐时刻重算，且绘制顺序按凸体的远/近边界性质分层并用真实视线求交审计、附"对调两层必须被大量报出"的负控制；三维表面上的稀疏线框只画朝向观者的一半，背面线框透过半透明壳会读成横贯条纹；闭合曲线的可见段若被采样接缝切开，须按"接缝可见才连接、真实隐藏间隙永不跨越"处理；流场在三维中宜为少数长流线（全局语境 + 主轨迹旁的精确横向解），不以大量短窗拼成虚线；净空不足的流线段应不带墨，而模型轨迹本身不被弯折。
适用范围：上述方法可迁移；本条的具体参数（两族流场各 6/5 条、截断 c(30)/4、亮带周期 4.0、前后半壳 0.32/0.08、色阶 #F2D88F/#85550F/#D39A24、净空 2 px / 3 px / 16 px、SCENE_SHIFT=(−0.02,−0.42,0)）均为本场景实例值，不推广为全局默认；不因此改动第 4 节"当前 Lyapunov 2D 参数快照"，二维与三维实例各自独立。
置信度 / 状态：已确认——源码已核对、聚焦回归已实际运行（5 项通过）、成片规格与全片解码已实测、三份资产哈希已逐一核对、独立视觉审核与数学复核均 PASS。未做 Slidev 嵌入，也未把本场景写入第 2 节默认偏好。
替代旧规则 ID：不替代旧条目；本场景此前的箭头版流场、24 候选筛选保 23 条的方案、"本轮尚未重新渲染成片"的状态与旧资产哈希均已作废，改为本条所述两族长流线与当前三份资产；失效条件：若用户改回箭头流场、要求面板显示 Vdot，或改用不同材质/光照方案。
```

```text
LYAP3D-20261024-HD / 2026-10-24：
场景与版本：Manims/lyapunov_level_surface_3d，**高清交付版**：源码 SHA-256 0b09ab05db18f0810a4fba6e49600b98b0d84282eb3f70c2e97aa8abfa52c4d4，测试 SHA-256 b001dd0814c8ebac848c799bceb3c6b38188681d230a5014aa3b6334441c4443；成片 lyapunov_level_surface_3d/lyapunov_level_surface_3d.mp4（H.264 High / yuv420p / **1920×1440** / 30 fps / 900 帧 / 30.000 s / 无音轨 / 2,771,722 字节 / 739,125 bps，全片 FFmpeg 解码无错）。三份资产 SHA-256：成片 ac0d05236becb14bf22ae33a9c7e00f5fc8f30e8e1eb8b5fcee6e9e3d3d369e6、海报（第 450 帧 / 15.0 s）be805d407fb30028b78b2ebc47ae944db4b783f8e246cddb5d1c04e9e85cee06、末帧 80ec3d22a4f81e1ff8a62b9512718e03bea85054305282f07bd11ff0b7b29d0a。本条**不替代**上一条 LYAP3D-20261024-SHELL——那一条的详细设计与技术观察（方程面板五行无 Vdot、填充金色网格壳体、前/后半壳 0.32/0.08、绘制顺序按凸体远/近边界分层、6 全局 + 5 邻域精确流线、接缝可见段处理、净空不带墨等）全部保留在正文，作为本场景的历史开发记录；本条只记录该设计**升到 1920×1440** 交付时新出现的问题与解法。开发会话 ID：**01a16426-4969-754c-805a-b415d6aea330**。
用户要求 / 批准状态：用户明确批准——把该 3D 场景出成**高分辨率（1920×1440，仍是 4:3）**的正式交付件，并保留既有的开发经验与设计记录（矩阵形式 V、屏上不显示 Vdot、实体感壳体、减少留白、主体充盈、6+5 精确流线），不重做成片风格。
具体观察：（1）**渲染 CLI 的质量档位被模块级配置覆盖**：场景在导入时就把 `config.pixel_width / pixel_height / frame_rate` 钉死为 1920/1440/30，并把 `config.video_encoder_options` 钉死为 `{"crf": "18", "preset": "slow"}`。第一次用 `manim -qh --format mp4 …` 渲染，得到的成片与旧的 1440×1080 交付件**逐字节相同**——这是**实测到的输出事实**（两份文件逐字节一致，不只是分辨率相同）；**原因**是场景模块在导入时的赋值覆盖了命令行指定的尺寸（模块级 `config.pixel_width / pixel_height` 与源码中的 `PIXEL_WIDTH / PIXEL_HEIGHT` 为权威），所以这次 `-qh` 渲染并没有产出 1920×1440 的新画面。真正拿到 1920×1440 必须先改源码里硬编码的 `PIXEL_WIDTH / PIXEL_HEIGHT`。结论：**交付规格与哈希只能实测，不能从命令行标志推断**。（2）**投影裁剪的发现**：`streamline_span` 原先只按**状态空间盒**裁剪外端，而状态空间的轴对齐盒与屏幕上的矩形画幅是两件事——落在盒内的一个点完全可能投影到画幅之外。实测（复现 1440×1080 布局）：最后一条邻域轨道的上游端模型点 `(0.261, 2.097, 3.06)` 正好落在内缩盒面上，却投影到 `y = 4.153`，而画幅半高只有 4.0；若完全不做投影裁剪，该轨道画出的锚点最高到 `y = 6.158`（越出画幅 54%）。修法：外端取**盒面交点与画幅交点中较早的那个**，画幅交点在**投影几何**上用二分求出（`clip_to_frame`，内含 `FRAME_CLIP_GUARD = 1e-3` 的保护带）。裁剪只缩短**绘制区间**，轨道本身不被弯折：留在画面上的部分仍是精确轨道 `exp(A u) q`，锚点逐点满足该式，内端仍停在固定正截断 `V = c(30)/4`。（3）**像素尺度保持契约**：提栅格只应改变"每场景单位多少像素"，不应改变构图几何。场景框仍为 `FRAME_HEIGHT = 8.0` 场景单位、4:3 不变，故 `PIXELS_PER_SCENE_UNIT` 由 135 变为 180，缩放因子 `PIXEL_SCALE = 180/135 = 4/3`。所有**以像素计**的设计目标（邻轨间距 26、窗口端点渐隐 10、面板沟槽 16、密度半径 18、密度格 4、标记净空 2、标记淡出 8、轨迹净空 3、轨迹淡出 6）都写成参考栅格上的值再乘 `PIXEL_SCALE` 搬到交付栅格；把它们除以 `PIXELS_PER_SCENE_UNIT` 必须**精确还原**参考栅格下的场景单位距离。于是**像素间距随栅格变大、场景单位间距一点没动**——两版交付件是同一张图、只是采样更密。若只改栅格而让像素计目标保持原值，净空会被压成原来的 3/4；若把目标按栅格线性放大却不换算回场景单位，画面会被撑开。
证据：源码 lyapunov_level_surface_3d/lyapunov_level_surface_3d.py:156（PIXEL_WIDTH/HEIGHT = 1920/1440/30）、:3311（config.pixel_width/height/frame_rate 被模块钉死）、:3315（config.video_encoder_options = crf 18 / preset slow）、:295（PIXELS_PER_SCENE_UNIT = PIXEL_WIDTH / FRAME_WIDTH）、:305（REFERENCE_PIXELS_PER_SCENE_UNIT = 135.0）、:309（PIXEL_SCALE）、:163（FRAME_MARGIN = 0.10）、:171（FRAME_CLIP_GUARD = 1e-3）、:461（frame_viewport）、:481（clip_to_frame：在投影几何上二分求画幅交点）、:555（streamline_span：外端取盒面交点与画幅交点中较早者）。测试 lyapunov_level_surface_3d/test_lyapunov_level_surface_3d.py：test_delivery_format_is_1920_by_1440_at_30_fps_for_30_seconds（:3178，断言 1920×1440、4:3、FRAME_HEIGHT 8.0、900 帧、PIXELS_PER_SCENE_UNIT = 180）、test_pixel_denominated_design_targets_keep_their_reference_scene_sizes（:3206，逐项断言九个数计目标除以 180 后还原 135 栅格下的场景单位距离，places=12）、test_the_canvas_is_white_and_the_palette_is_the_house_palette（:3192）、test_every_drawn_pixel_stays_inside_the_camera_frame（:717，全景无裁剪）、test_every_drawn_anchor_stays_inside_the_projected_viewport（:1755）、test_the_outer_clip_is_a_projected_clip_and_not_only_a_model_box（:1785，负控制：证明投影裁剪真的生效而非 no-op）、test_the_clipped_orbit_keeps_its_exact_semantics（:1815，裁剪后轨道语义不变）。本轮聚焦回归**实际执行 7 项、3.613 s、OK**；测试模块另有完整契约组（数学、几何、场景、面板、读数、流场、绘制顺序、渲染像素），此处不代报未运行的总数。成片 FFprobe 规格与全片解码实测通过；三份资产哈希逐一核对一致。独立视觉审核对**当前 1920×1440 成片**抽取的六帧逐帧检查，结论 PASS——壳体、方程面板、流场、视口与终点各自独立可读（审核报告中末帧读数的 OCR 转写有误，以成片实际像素为准：末帧显示 `x(t)=(0.050, 0.002, 0.000)`、`V(x(t))=0.0099`）。**留作复查的余量**：顶部 `x_3` 标签距画幅上边缘仅约 26 px，虽仍在画幅内，但相机或版式一旦改动必须重新核这条余量。
可迁移规则：（a）**渲染 CLI 的质量档位可能被模块级 `config` 覆盖**——模块钉死 `pixel_width/pixel_height/frame_rate` 与 `video_encoder_options` 时，`-ql/-qh` 不改变输出；因此**成片规格、尺寸与哈希必须实测**（`ffprobe` + `shasum`），把"命令行写了什么"当成交付依据会得出与文件无关的结论。（b）**状态空间盒不等于屏幕画幅**：三维场景里"点落在模型的绘制盒内"不能推出"点落在画幅内"，因为两者一个是状态空间的轴对齐盒、一个是屏幕空间的矩形，且透视投影不是保距的。流的裁剪应在**投影几何**上做（对投影余量二分求交点），取模型交点与投影交点中较早者；裁剪只缩短绘制区间，**不弯折轨道**。（c）**提高栅格只应改变采样密度**：把像素计的设计目标声明在一个明确的**参考栅格**上，再乘 `delivery_px_per_scene_unit / reference_px_per_scene_unit` 搬到交付栅格，并断言换算回场景单位后与参考值一致——这样"画面更清晰"与"构图不变"两件事同时成立；若缺少这层换算，提栅格会静默压缩净空。（d）**可读性阈值也要随栅格等比缩放**：以像素表述的字号下限（如最小字高）应写成"参考栅格的像素数 × 缩放因子"，而不是钉死一个绝对像素数。
适用范围：上述 (a)–(d) 均为**可迁移的交付与几何规则**；本条的具体数值（1920×1440、PIXELS_PER_SCENE_UNIT 180、参考栅格 135、缩放因子 4/3、九个像素计目标的参考值、FRAME_MARGIN 0.10、FRAME_CLIP_GUARD 1e-3、净空 2/3/16 px）均为**本场景实例值**，不升格为全局默认；本条**不改动**第 2 节默认偏好、第 3 节跨场景原则，也不改动第 4 节"当前 Lyapunov 2D 参数快照"——二维与三维实例各自独立。
置信度 / 状态：已确认——源码已核对；聚焦回归 7 项已实际运行并通过；成片规格、全片解码与三份资产哈希已实测并逐一核对；独立视觉审核对当前成片 PASS；投影裁剪的越界量与修法已用真实几何复算（复现 1440×1080 布局下盒面点投影 y = 4.153 > 半高 4.0，不裁剪时锚点最高 y = 6.158；裁剪后落在视口内并保持精确轨道语义）。未做 Slidev 嵌入。
替代旧规则 ID：不替代 LYAP3D-20261024-SHELL——该条的设计与技术观察继续有效并保留在正文；本条**作废**该条所述"1440×1080 成片与三份资产哈希"作为现行交付规格的表述（现行规格与哈希见本条及该目录 README），作废"模块钉死 1440/1080/30"这一事实描述（现为 1920/1440/30）。失效条件：若用户改回 1440×1080 交付、或要求改变 4:3 画幅、或改变流场族的条数与邻域轨道的间距声明方式。
```
```

```text
FL3D-20261025-EQTYPO / 2026-10-25：
场景与版本：Manims/feedback_linearization_3d，源码含 make_equation_panel（系统卡 + 独立左下变换卡）、_card_around、RESERVED_CARD_PX 与嵌套遮蔽的版本；成片 FeedbackLinearization3DClosedLoop/1080p30/FeedbackLinearization3DClosedLoop.mp4（H.264 / yuv420p / 1920×1080 / 30 fps / 960 帧 / 32.000 s / 无音轨，SHA-256 c4f4dc9712d7bab611e10275a8fd99bc98a9c585f58a9c9a1f22f8bfa8e85973，全片 FFmpeg 解码无错）。**注意本条经过二次渲染**：首次渲染 SHA-256 e4e35446… 时 PANEL_RESERVED_PX 仍残留旧布局的 273.8 下边界，会多遮住系统卡下方 68.5 px 格线；修正为实际卡片高度 205.3 后重渲，当前成片与源码一致（该修正使 0.5 s 帧上原被遮条带重现 22 条竖向格线、3,933 非白像素，卡片区域仍只有方程）。父会话 ID：01a16365-38aa-7169-9452-4e379570324c（目录 /Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-22T11-35-40-458Z_01a16365-38aa-7169-9452-4e379570324c，已核实存在）。
用户要求 / 批准状态：用户明确要求——(1) 两个方程组的实际字号与字式必须相同；(2) 把 z=Phi(x) 与 x=Phi^{-1}(z) 两个方向的变换公式从方程组中分离，独立放到左下；(3) 变换过程中该关系保持可见，不得作为设计方程组的一部分被淡出；(4) 完成后记录开发进展与会话 ID，更新 ANIMATION_STYLE_GUIDE.md，并输出 HD 正式版。
具体观察：此前变换公式用 EQUATION_AUX_FONT_SIZE=17 排版，比方程组的 24 小一档，画面上读成"次要说明"；且它被放进 design_group，随设计方程组在 morph 段一起淡出，坐标关系在变形途中消失。修订后所有显示方程统一 EQUATION_FONT_SIZE=24 与同一 BOLD_TEX_TEMPLATE，排版后不再 scale；变换公式改为两个独立左对齐 array（每向三行：z=Phi(x)=(x_1, / x_2+x_1^2, / x_3+2x_1(x_2+x_1^2))，以及 x=Phi^{-1}(z) 的对应三行），放进独立 fixed-in-frame 卡片并锚定左下；design_group 只剩 design 一个子对象，morph 段只淡出 equations.design，变换卡全程不淡出。左下卡片位置由实测净空确定：x1 轴左支在 s∈[0,1] 上会伸到 x≈403–477、y≈797–984，故卡片右界须 ≤ x≈390，取卡片 (26,787)–(364,1064)、方程 (40,801)–(350,1050)，该矩形在 41 个 s 采样上与轴/标签/轨迹/状态点零碰撞。遮蔽实现上发现一个真 bug：原来对每个预留盒**顺序**分割同一 run，第二张卡会把第一张卡已剔除的部分重新 admitting 回来（source 23 在 s=1 时有 21 个点漏进系统卡）；改为**嵌套**分割后两张卡都干净。
证据：源码 feedback_linearization_3d/feedback_linearization_3d.py:1995–2029（EQUATION_FONT_SIZE、PANEL_RESERVED_PX、RESERVED_CARD_PX、CONVERSION_PANEL_*）、:2032–2134（_card_around 与 make_equation_panel 双卡）、:1330–1345（嵌套遮蔽）、:2236–2240 与 :2263（变换卡不淡出、只淡 design）；测试 test_two_axis_homotopy.py:110–156（test_every_displayed_equation_has_the_same_actual_rendered_size——用四块共有字符 cell 断言，不钉 font_size 浮点值或绝对像素高）、:158–176（test_the_conversion_block_is_independent_of_the_system_blocks）、:202–214（test_the_conversion_card_sits_at_the_bottom_left）、:304–330（test_background_net_is_masked_out_of_both_cards）、:332–357（test_no_axis_or_label_collides_with_either_card，用逐段判定而非 AABB）、:359–374（轨迹不进卡）。聚焦回归 test_feedback_linearization_3d.py + test_two_axis_homotopy.py + test_front_oblique_layout.py：**109 passed**。渲染后实测：1920×1080 / 30/1 fps / 960 帧 / 32.000 s / yuv420p，全片解码无错；0.5 s 帧上设计系统首行与变换卡首行的等号高度均为 **10 px**（阈值 128/200/245 三种下一致）。帧检 t=0.5/13.5/17.0/31.9 s 均通过：开场与端点构图、morph 中变换卡仍在位可读、无格线进入任一张卡。
可迁移规则：(a) 并列方程组的"同字号"必须落在**渲染字形几何**上并禁止排版后 scale，不能只比对 nominal 常量，也不得把偶然返回的 font_size 或某字形绝对像素高钉成期望值。(b) 用户要求独立放置的坐标变换关系应成为**自己的固定画幅卡片**，它不属于任一方程组，因此不得随任一方程组显隐一起淡出。(c) 多张固定卡片各自的遮挡/可读性要在**相关时间段**分别核对（开场、变换中、端点），不能只查开场那一张。(d) 背景层同时避让多张预留卡时遮蔽必须**嵌套**分割，顺序分割会让后一张卡把前一张已剔除的部分重新 admitting 回来。
适用范围：上述 (a)–(d) 为**可迁移的排版/构图/实现规则**；本场景的具体数值（font_size 24、卡片 (26,787)–(364,1064)、方程 (40,801)–(350,1050)、变换公式三行断行方式、PADDING 14 px）均为实例值，不升格为全局默认。本条**不**给纯图形场景添加公式/轴名/读数的许可，也不改动第 4 节 Lyapunov 2D 参数快照。
置信度 / 状态：已确认——源码已核对、109 项聚焦回归实际运行并通过、成片规格与全片解码及资产哈希已实测、四个关键时间点帧检已执行并逐张核对。未做独立视觉代理审核，未做 Slidev 嵌入，未提交 Git。
替代旧规则 ID：新增第 3.3 节四条范围受限规则与本条日志；**作废** feedback_linearization_3d README 中"单一顶部方程面板 (26,16)–(1088,230)""变换公式以 EQUATION_AUX_FONT_SIZE=17 排在 z 系统下方""101 tests passed / 60fps 渲染后转码 1080p30 / 旧视频与资产哈希"等表述（现行规格见本条与该目录 README）。失效条件：若用户改回单一面板、要求变换公式随设计系统淡出、或改变交付分辨率/帧率。

```text
LYAPSTAB-20261026-SPARSE-INITIAL / 2026-10-26：
场景与版本：stability_defin atone/lyapunov_stability，LyapunovStabilityAnimation；当前参数与成片哈希见 stability_defin atone/绘制进展记录.md。
开发会话：01a17635-2104-77fa-949c-2c30d3b67181；原始开发会话：01a12b23-404b-7688-b73e-2ac3bd557b81（Nonlinear_course 项目）。
用户要求 / 批准状态：背景流线数量减半且不降低代表性；初值离原点更远；2026-10-26 明确“可以”，批准当前视频并要求嵌入 Lecture2_3 p26。原有方程及标签沿用该场景，不作为其它场景加字的许可。
具体观察：旧初值(0.60,0.02)时520→260条；外移至(0.64,0.02)后避让走廊改变，同一间距只剩242条，最终等距0.68网格生成262条，为当前原密网格524条的一半。ε标签移至(0.49,0.49)避免新轨道穿过字形；点中心在δ内，但标记与δ虚线局部重叠，该取舍已说明并获本场景批准。
证据：当前网格在固定0.69帧单位覆盖距离下23659个有效采样点全部覆盖，最大间隙0.332；不证明连续纸面无孔。1440×1080@30、27秒视频全片解码通过，8/9/15.3/16/22.3/26.9秒六个实际帧视觉审核PASS；未运行测试。
可迁移规则：减密后核对实绘数量和固定距离的有限采样覆盖；改初值联查轨道、时钟及字形；交付到项目标准位置并核验课件副本哈希与图注。
适用范围：方法可迁移；0.68间距、262条、初值、δ/ε、标签坐标及标记重叠均仅限本实例，不修改第4节另一 Lyapunov2D 场景快照。
置信度 / 状态：用户已批准、源码及成片证据已核对；Slidev嵌入与播放状态以开发记录中的实测结果为准。
替代旧规则 ID：不替代其它场景规则；本实例旧20秒版、旧初值和旧媒体哈希仅作历史。失效条件：初值/邻域/取景/标签/流场避让或课件播放尺寸再改时重新核对。
```

```text
DUFFGLOB-20261027-ONECOLOR / 2026-10-27：
场景与版本：stability_defin atone/global_stability，GlobalStability（保守 Duffing，全局稳定非渐近）；源码 global_stability/global_stability.py 为四初值单色版，成片 global_stability/videos/global_stability/1080p30/GlobalStability.mp4（H.264 / 1440×1080 / 30 fps / 1200 帧 / 40.000 s / 2,180,444 B，SHA-256 3d3e02f02c66a51233d464378cecc44a0bdd5116b1adfa1bb40c6537e97a3124）。开发会话 01a17635-0b69-7557-8553-46f80f53479f（归档 /Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims-stability_defin atone/2026-10-26T03-15-50-249Z_01a17635-0b69-7557-8553-46f80f53479f，已核实存在）。Manims 提交 719401f（719401fb213e7d54b276dfa6aa7e47e735b8a437）已推送 origin/main，HEAD 与 origin/main 同为该提交。上一版居中四初值四色成片 SHA-256 34f1deca…ff5d8 已被本条取代，仅作历史。
用户要求 / 批准状态：用户明确要求——四条轨迹及其点、初值环、初值标签与引线全部用同一颜色 C_ORBIT #C026A7，只保留一个轨道色；平衡点保持中性轴色，背景不变；不改布局、模型与时间。HD 渲染、开发记录、风格指南登记、推送与 Slidev 嵌入由主会话执行。本场景偏好已获用户明确指示，范围仅限该场景。
具体观察：修订前用四色 COLORS=(C_ORBIT,C_ORBIT_2,C_ORBIT_3,C_ORBIT_4) 按初值索引取色，环/尾迹/点/标签/引线各自从同一个 color 变量取色，故只需把调色板收成一个色并删去三个次级常量即可全画面统一，无需改任何绘制语句。修订后删去 C_ORBIT_2/#D58A38、C_ORBIT_3/#2F6BD8、C_ORBIT_4/#1B7F5B，令 COLORS=(C_ORBIT,)*len(INITIALS)，四条轨迹同色。C_AXIS #333333 仍用于原点、轴与刻度，C_FLOW #8C99A6 仍用于背景场，C_TEXT #2B2B2B 仍用于面板/轴名/刻度数字，背景仍为 WHITE。取景与比例未变：轴心在画面中心，x_1∈[-12,12]、x_2∈[-36,36]，轴长 11.7×8.4，两轴标度比 sx/sy=117/28≈4.17857。该比值按四条实际轨道屏幕包围盒宽高比 0.9763/1.4899/0.8357/0.6734 对 1 的最大绝对对数偏差最小化选取（连续 minimax 解 4.171538），结果是**轨道外观比例适中**，两轴仍为明确的**非等比例**显示：屏幕上的椭圆不是状态空间的欧氏圆，两个方向的距离不能按像素直接比较。面板仍只显示系统两行（\dot x_1=x_2、\dot x_2=-x_1-3x_1^3），字号 36，不显示 V 或 Vdot。时间仍为每组 19 s、两组共四初值、末段静置 2 s，全片 40 s。
证据：源码 global_stability/global_stability.py:29–32（C_AXIS/C_ORBIT/C_FLOW/C_TEXT，三个次级轨道色已不存在）、:76（COLORS=(C_ORBIT,)*len(INITIALS)）、:174（标签取色）、:285/:287/:289（环/尾迹/点取色）、:277（原点 C_AXIS）、:258（背景 WHITE）、:21–23/:54/:74/:78（取景、轴长、字号、初值、分组）。成片实测（ffprobe + shasum）：h264 / 1440×1080 / 30 fps / 1200 帧 / 40.000 s / 2,180,444 B / SHA-256 3d3e02f0…a3124；全片 `ffmpeg -v error -xerror -i <path> -f null -` 解码 exit 0；`_shared/test_global_duffing.py` 6 passed（0.93 s）。静帧视觉审核 PASS（agent://SingleColorVisual，1440×1080 PNG 静帧）：四条闭合轨道、四个运动点、四个初始环、四个标签与其引线同一品红色相，画面无第二轨道色；原点为中性深灰，流场仍为灰蓝，左上仅两条系统方程，轴名只有 x_1/x_2，刻度与限值无裁切。该结论**仅针对这一张静帧**，不含连续帧检查，也不构成全片视觉或数学签核。
推送后课件交接实测：复制到 Nonlinear_course/slidev/Lecture2_3/animations/global_stability_duffing_gamma0.mp4，其 SHA-256 与源成片同为 3d3e02f0…a3124，规格同为 1440×1080 / 30 fps / 1200 帧 / 40.000 s。课件构建 `node node_modules/@slidev/cli/bin/slidev.mjs build Lecture2_3/slides.md --out /tmp/duffing-slidev-release-20261027` exit 0；该临时产物内 media 亦为同哈希。浏览器实测 http://127.0.0.1:3074/59：确为第 59 页（共 144 页），目标视频可见且为唯一可见视频，filter 读数 1440×1080、duration 40、paused=false，currentTime 25.001699→25.527072（在推进），无错误，KaTeX 报错 0，截图版式已核对；用户侧有头标签页已打开。
可迁移规则：多轨道场景若用户要求统一配色，先把颜色收成单一调色板常量并让环/尾迹/点/标签/引线共用同一取色源，再删次级常量；不要逐条硬编码颜色。统一轨道色后仍要保证平衡点/轴/背景各自的中性色不被吞掉。
适用范围：仅该场景的实例配色；"四初值共用一色"不作为其它场景的默认偏好，也不改动第 2 节默认偏好与第 4 节 Lyapunov 2D 快照。
置信度 / 状态：源码已核对；成片规格、哈希、全片解码、测试与单张静帧视觉 PASS（不含连续帧审核）均已实测。**推送后交接已完成**：Manims 提交 719401f 已推送 origin/main 一次；课件媒体复制哈希一致；临时目录构建 exit 0；浏览器在真实第 59 页实测播放推进。课件侧改动（p59 记号改为 x_1/x_2 与 V(x)、新增 animations/ 媒体副本）尚未提交，其记录属**本地后续记录，不构成第二次推送**。规范 v3-html/v3-pdf 静态导出未重建，仅本次受影响的课件源码与 /tmp 预览产物发生变化。
替代旧规则 ID：本场景此前"四初值四色"的实例配色作废；不替代其它条目。失效条件：若用户要求恢复按初值区分配色，或改取景/轴长比/时长。
```
