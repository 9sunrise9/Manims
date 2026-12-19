# Manim 动画样式指南

> 唯一权威路径：`Manims/ANIMATION_STYLE_GUIDE.md`。面向本项目的 Manim 教学动画，持续记录用户偏好、数学契约与制作经验；不是要求所有场景复制同一套数值的视觉模板。

## 1. 规范层次与事实来源

区分**用户偏好、跨场景原则、实例参数、经验、追加日志**。数学真实性是约束；视觉偏好可由新要求覆盖；实例数值不升格为全局标准。冲突以最新明确用户要求裁决；根指南维护规范，源码记录实现和参数，测试记录契约，README 记录交付证据。实现不等于批准，差异应说明并同步。
**优先级顺序**：用户明确要求 > 项目 agent 基线（`.omp/agents/*.md`）> 本指南中不冲突的细化条款。本指南只做细化，不能放宽 agent 基线；用户给出的例外默认只对该场景生效，除非用户明确推广。运行时更高优先级的指令仍然有效。

`DESIGN_NOTES.md` 中 `Lyapunov_surface/提示词.md`、`Lyapunov_surface/设计稿.md` 两节为历史材料；其半归一化 V、固定圆、经过状态点的边界和旧时间轴已过时，本指南及当前源码优先。旧 `LYAPUNOV_SCENE_DESIGN_TEMPLATE.md` 的有用内容归入本文后删除副本；README 引用根指南，不另维护通用规范。

证据简称：**S**＝`Lyapunov_surface/lyapunov_2d_manim.py`，**T**＝同目录 `test_lyapunov_2d_manim.py`，**R**＝`SCENE.md`。行号为本次锚点，后续按函数/测试名定位。本文仅只读核对，未重跑测试、渲染或审片；R 的通过记录不等于本次认证。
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
- **本场景专属（hysteresis / M01）**：用户明确批准对矩形继电器场景做一次造型强化——继电器轮廓与两条分支延长段由虚线改为**实线**，轴与继电器加粗，状态实心点、`u = 0` 空心记录圈与 `u`/`y` 轴名放大；在保持 4:3 画幅与**统一 `u`/`y` 比例**（各向同性、不拉伸）的前提下把主体放大到约占画幅宽 79%，并缩短轴的富余段以减少空白；模型坐标几何、14 s 总长、两帧跳变残影与同步记录淡入保持不变，不新增文字、不画底部时间轨与进度点。用户随后另批准**取消结尾纯白帧**：12.5–14.0 s 全部为 hold，末帧保留末态画面（r1.2 的白帧 13.5–14.0 s 在本场景作废），运动段 1.5–12.5 s 与总时长 14 s 不变。用户再批准两项有界改动（2026-10-29）：（1）`u` 轴右端与 `y` 轴上端各加一个**正向端点箭头**，用原生 `Line.add_tip`，箭头顶点落在原轴端点、箭杆向内缩短，轴的长度/线宽/布局与其余画面不变；（2）**底部留白略减**——整幅构图统一下移 0.25 场景单位（≈25 px），尺寸、等比比例与全部相对几何不变，只在 `to_scene` 映射里加一个偏移常量，不单独移动静态轴。**该实线/放大/整体下移例外仅限本场景**，其它场景的虚实线、线宽与字号仍按各自要求；**轴箭头（延伸至画幅边缘）、无底部时间轨与无白帧结尾自 2026-11-01 起已是全局默认**（见本节统一规范），不再算本场景独有例外；本场景历史交付保留的只是箭头顶点落在原轴端点、箭杆向内缩短的做法与具体尖端尺寸，2026-11-01 起新拍或重制须按统一规范把轴延伸到画幅边缘，历史成片不回写；详见 §7 日志 M01-20261029-STYLE、M01-20261029-HOLDEND 与 M01-20261029-ARROWSHIFT。
- **本场景专属（origin_reduction / M04）**：用户要求深色主坐标架全程居中，纸面与旧轴浅虚影共同平移；左上常驻 `\bar{x}=x-x^*`，两个系统分量各占一个完整的左对齐数学行，以逐项匹配展示代入与化简，并与坐标平移同步。轴名为数学字形；平衡点 `x^*` 标识和两个点的当前显示坐标放在点旁、随点移动，不使用引线或固定读数栏。结尾保留真实末态、不追加白屏（此项自 2026-11-01 起为全局默认）。公式、推导与读数属于本片明确授权的文字例外；中间参数下的目标方程是代数预览，不是中间坐标系动力学；同伦期间物理时钟仍冻结。实例参数与证据见 §7 `ORIGIN-20261030-CENTER-DERIVATION`，不推广为其它场景默认。
- **本场景专属（ltv_counterexample / LTV）**：用户要求四条真实初值轨迹，取消旧圆/椭圆与错误自治对照；LaTeX 轴名、左上符号系统直接接实时数值矩阵、各点旁同色真粗体坐标，不另列 `A` 定义、解析解面板或中央读数栏。背景为加密的瞬时冻结场与下游软白亮带，不是非自治物质轨迹；历史加粗、点与坐标放大，无底部进度轨、末帧保留而无白尾。用户明确要求轴屏幕长度不变而纵向模型范围收紧，因此允许本片独立 x/y 显示比例并声明形状失真。文字和各向异性均为本片例外（无底部进度轨与无白尾自 2026-11-01 起为全局默认）；实例数值与证据见 §7 `LTV-20261031-FIELD-BOLD` 及本片 README，不推广为全局默认，也不表示用户已验收成片。
- **本场景专属（continuous_dependence / M03）**：用户要求固定居中、等比例坐标架，半模型单位网格铺到画幅边缘并避开左上公式区；左上显示系统方程及 y/z 实时坐标，两活动点旁有同色数学标签与引线。全片数学文字使用统一真粗体，轴与当前轨迹加强、旧轨迹低对比；三组只缩小初值误差，各自仍走同一 T=4 窗，不移动坐标纸、不延长实际轨道。组间无插入白帧，末帧保留终态，无底部进度轨。文字和具体字号/线宽为本片要求；全画幅网格、无白场、无底部进度轨自 2026-11-01 起为全局默认；用户要求已登记不等于成片已获最终验收。详见 §7 `M03-20261031-THREEPASS-BOLD` 与 `PROGRESS.md`（§ continuous_dependence/DEV_NOTES.md）。
- **2026-11-01 用户统一画面规范（全局默认；新拍与重制画面一律执行）**：四项——（1）**无底部时间进度条**：不画底部时间轴、起点/终点刻、进度点或终点帽；删的是可见进度条，不删内部时钟、\(t_0\)、\(\tau\)、进入时间等数学量。（2）**坐标网格背景**：低对比等距网格铺满整幅画幅；坐标变换场景网格与轴共用同一 \(\Phi_s\)，网源格点须覆盖视口在整个同伦区间的像；文字/公式/读数面板按自身包围盒外扩净空裁网格，不用不透明底板代替裁切。（3）**轴带可见箭头并尽量填满画幅**：轴箭头延伸到画幅边缘附近，箭尖完整可见、不被边缘裁切，轴与主体在不牺牲等比与真实轨迹的前提下尽量占据画幅；双视图各自按自身 viewport 延伸，不合并画幅。（4）**无结尾空白/白帧**：原白帧尾段并入末态 hold，总时长与运动段不变；不延长物理时间、不吸附原点、不淡出归零。**作用域与例外**：用户只明确取消**片尾**空白；组间/轮次之间的编辑式硬切或白帧属组间切换，可保留但须与片尾分开标注，不随本条自动删除。网格铺满不等于允许各向异性拉伸：等比例场景仍须等比；已批准的各向异性例外（如 LTV）保留，但网格须与其轴共用同一映射，不得为凑方格改比例。样张 SVG/PNG 不改资产，只作历史构图参考。**M14** 原以底部多 \(t_0\) 时间轨表达「同一 \(\delta(\varepsilon)\) 适用所有 \(t_0\)」，删条后其可见一致性表达须重新设计并复核，禁止只删条就宣称已实现，也不得用文字、替代进度条或伪造错相代替。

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

- **网格与轴箭头的几何口径（2026-11-01 统一规范的实现细则）**：网格线低对比、按场景模型单位等距，铺到画幅四边；文字区按实际包围盒外扩净空裁网格，不用白底板盖住网格或运动曲线。轴箭头优先用原生 `add_tip`/`tips`：顶点落在轴端点或画幅内缩安全线，箭杆向内；须实查最大线宽与箭尖包络不被画幅裁切，轴名仍完整留在画幅内。坐标变换场景的网格、轴、轨迹共用同一 \(\Phi_s\) 与同一时钟。双视图各自按自身 viewport 执行，不把两视图拉伸到同一屏幕矩形。等比场景不得为填满画幅改比例；已批准的各向异性例外保留其映射。满幅判据逐族核对：竖线覆盖全高、横线覆盖全宽；`VGroup` 包围盒会被另一族格线撑满使 `get_top`/`get_bottom` 式断言假通过；`floor` 量化给最外端留出小于一个格距的无横线端带（M11 顶/底 60 px）——要求字面铺满时应外扩一条被画幅裁切的边界格线，并以编码后像素逐族核对。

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

画幅 1440×1080、4:3；场景宽 11.8、高 8.85。横轴范围 [−4.90,4.90]，纵轴 [−3.75,3.75]，轴长度分别 9.80、7.50；无刻度、无网格。轴尖宽 0.16、高 0.12；x₁ 置于 (4.90,0) 右侧，x₂ 置于 (0,3.75) 上侧，`buff=0.12`。平衡点半径 0.033。证据：S:292–301、1152–1177。本段是已交付场景的现行源码快照；2026-11-01 统一规范只约束新拍与重制画面，不回写历史成片，也不把本实例的无网格当作新默认。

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
| 冻结场积分参数不冒充物理时间 | `ltv_counterexample/SCENE.md` §1，以及 `PROGRESS.md`（§ ltv_counterexample/SCENE.md § 6. 开发记录（2026-10-31））：冻结曲线 `exp(q A(t))x_s` 与真实非自治解不同；亮带相位随物理时钟推进只表示当前冻结场的下游方向，不宣称为物质粒子。区分两类时间是数学口径，32 种子等数值仅为该片参数。 |
| 真粗体、缓存隔离与预热分别处理 | 同片 README §2，以及 `PROGRESS.md`（§ ltv_counterexample/SCENE.md § 6. 开发记录（2026-10-31））：`\boldsymbol` 字形与普通字形使用独立缓存，首次等待前预热数字、符号、小数点和逗号；放大普通字体不是加粗。控制多边形周长不是墨迹面积或粗细，已删除无效周长阈值，不以调阈值代替正确度量；nominal 字号不冒称像素实测。 |
| 动态背景避让须检查点与绘制弦 | 同片 README §1、§5，以及 `PROGRESS.md`（§ ltv_counterexample/SCENE.md § 6. 开发记录（2026-10-31））：先更新当前标签盒，再做 Liang–Barsky 点/弦判交；截断后不跨遮去区重连，亮带的实际弦也需判交。只避让背景，不靠切断真实轨迹或修改模型解消除遮挡；本片仅保留最长连续段，具体余量与采样数不推广。 |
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
    (parent / "stability_definition" / "_shared" for parent in Path(__file__).resolve().parents
     if (parent / "stability_definition" / "_shared" / "stability_flow_field.py").is_file()),
    None,
)
if shared is None:
    raise RuntimeError("Could not find stability_definition/_shared/stability_flow_field.py")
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

`rhs` must be the field actually shown, including any coordinate-transform Jacobian where applicable. `frame_rhs` maps it through `axes` and rejects anisotropic screen scaling; ensure x/y units per frame unit match. `clip_half`, seed cell, keep-outs, field bands and period are scene parameters in frame/model units as their APIs specify—derive them from this scene and test coverage/collisions rather than borrowing Lyapunov snapshot values. One tracker must be advanced by the scene's animation timeline; keep all dynamic objects synchronized to it and freeze it for a full-scene hold. The helper's `drawable(clip_half, boxes=(), discs=(), polylines=())`, `field_group(f, clip_half, cell, may_draw, period=..., ..., band_widths=...)`, and `field_updater(tracker)` contracts live in `stability_definition/_shared/stability_flow_field.py` (`frame_rhs`, `drawable`, `field_group`, `field_updater`). `stability_definition/lyapunov_stability/lyapunov_stability_animation.py` shows actual scene wiring. Do not use this recipe for 3D fields, time-varying fields without a justified adaptation, or when a scene requires different line behavior.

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

This is a compact planar pattern, not a required palette or dimension. Select ranges, lengths, labels, tick/number policy, tip options and label offsets for the model and composition; check labels against the full moving envelope. See `limit_cycle_attraction/limit_cycle_attraction.py` (`LimitCycleAttraction.construct`) and `Lyapunov_surface/lyapunov_2d_manim.py` (`Lyapunov2D._plane`). The 3D oblique `ThreeDAxes`, camera and fixed-orientation labels in `chaos_lorenz/lorenz_chaos.py` (`LorenzChaos.construct`) are a separate case, not an extension of this 2D recipe. Under the 2026-11-01 default, axis tips should reach near the frame edge and stay unclipped, with a low-contrast grid filling the frame; keep the scene's own scale, labels and anisotropy exceptions.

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
- [ ] 底部无时间进度条；坐标网格铺满画幅并按文字区裁切；轴箭头完整可见并尽量填满画幅；片尾为末态 hold、无空白/白帧；组间切换与片尾已分别标注。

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
场景与版本：Manims/Lyapunov_surface 2D 场景，源码含 C_SHADE/#A29E96 与 SHADE_OPACITY=0.22 的版本（哈希见该目录 README）。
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
场景与版本：Manims/feedback_linearization_3d，源码含 make_equation_panel（系统卡 + 独立左下变换卡）、_card_around、RESERVED_CARD_PX 与嵌套遮蔽的版本；成片 FeedbackLinearization3DClosedLoop/1080p30/FeedbackLinearization3DClosedLoop.mp4（H.264 / yuv420p / 1920×1080 / 30 fps / 960 帧 / 32.000 s / 无音轨，SHA-256 c4f4dc9712d7bab611e10275a8fd99bc98a9c585f58a9c9a1f22f8bfa8e85973，全片 FFmpeg 解码无错）。**注意本条经过二次渲染**：首次渲染 SHA-256 e4e35446… 时 PANEL_RESERVED_PX 仍残留旧布局的 273.8 下边界，会多遮住系统卡下方 68.5 px 格线；修正为实际卡片高度 205.3 后重渲，当前成片与源码一致（该修正使 0.5 s 帧上原被遮条带重现 22 条竖向格线、3,933 非白像素，卡片区域仍只有方程）。父会话 ID：01a16365-38aa-7169-9452-4e379570324c（目录 ~/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-22T11-35-40-458Z_01a16365-38aa-7169-9452-4e379570324c，已核实存在）。
用户要求 / 批准状态：用户明确要求——(1) 两个方程组的实际字号与字式必须相同；(2) 把 z=Phi(x) 与 x=Phi^{-1}(z) 两个方向的变换公式从方程组中分离，独立放到左下；(3) 变换过程中该关系保持可见，不得作为设计方程组的一部分被淡出；(4) 完成后记录开发进展与会话 ID，更新 ANIMATION_STYLE_GUIDE.md，并输出 HD 正式版。
具体观察：此前变换公式用 EQUATION_AUX_FONT_SIZE=17 排版，比方程组的 24 小一档，画面上读成"次要说明"；且它被放进 design_group，随设计方程组在 morph 段一起淡出，坐标关系在变形途中消失。修订后所有显示方程统一 EQUATION_FONT_SIZE=24 与同一 BOLD_TEX_TEMPLATE，排版后不再 scale；变换公式改为两个独立左对齐 array（每向三行：z=Phi(x)=(x_1, / x_2+x_1^2, / x_3+2x_1(x_2+x_1^2))，以及 x=Phi^{-1}(z) 的对应三行），放进独立 fixed-in-frame 卡片并锚定左下；design_group 只剩 design 一个子对象，morph 段只淡出 equations.design，变换卡全程不淡出。左下卡片位置由实测净空确定：x1 轴左支在 s∈[0,1] 上会伸到 x≈403–477、y≈797–984，故卡片右界须 ≤ x≈390，取卡片 (26,787)–(364,1064)、方程 (40,801)–(350,1050)，该矩形在 41 个 s 采样上与轴/标签/轨迹/状态点零碰撞。遮蔽实现上发现一个真 bug：原来对每个预留盒**顺序**分割同一 run，第二张卡会把第一张卡已剔除的部分重新 admitting 回来（source 23 在 s=1 时有 21 个点漏进系统卡）；改为**嵌套**分割后两张卡都干净。
证据：源码 feedback_linearization_3d/feedback_linearization_3d.py:1995–2029（EQUATION_FONT_SIZE、PANEL_RESERVED_PX、RESERVED_CARD_PX、CONVERSION_PANEL_*）、:2032–2134（_card_around 与 make_equation_panel 双卡）、:1330–1345（嵌套遮蔽）、:2236–2240 与 :2263（变换卡不淡出、只淡 design）；测试 test_two_axis_homotopy.py:110–156（test_every_displayed_equation_has_the_same_actual_rendered_size——用四块共有字符 cell 断言，不钉 font_size 浮点值或绝对像素高）、:158–176（test_the_conversion_block_is_independent_of_the_system_blocks）、:202–214（test_the_conversion_card_sits_at_the_bottom_left）、:304–330（test_background_net_is_masked_out_of_both_cards）、:332–357（test_no_axis_or_label_collides_with_either_card，用逐段判定而非 AABB）、:359–374（轨迹不进卡）。聚焦回归 test_feedback_linearization_3d.py + test_two_axis_homotopy.py + test_front_oblique_layout.py：**109 passed**。渲染后实测：1920×1080 / 30/1 fps / 960 帧 / 32.000 s / yuv420p，全片解码无错；0.5 s 帧上设计系统首行与变换卡首行的等号高度均为 **10 px**（阈值 128/200/245 三种下一致）。帧检 t=0.5/13.5/17.0/31.9 s 均通过：开场与端点构图、morph 中变换卡仍在位可读、无格线进入任一张卡。
可迁移规则：(a) 并列方程组的"同字号"必须落在**渲染字形几何**上并禁止排版后 scale，不能只比对 nominal 常量，也不得把偶然返回的 font_size 或某字形绝对像素高钉成期望值。(b) 用户要求独立放置的坐标变换关系应成为**自己的固定画幅卡片**，它不属于任一方程组，因此不得随任一方程组显隐一起淡出。(c) 多张固定卡片各自的遮挡/可读性要在**相关时间段**分别核对（开场、变换中、端点），不能只查开场那一张。(d) 背景层同时避让多张预留卡时遮蔽必须**嵌套**分割，顺序分割会让后一张卡把前一张已剔除的部分重新 admitting 回来。
适用范围：上述 (a)–(d) 为**可迁移的排版/构图/实现规则**；本场景的具体数值（font_size 24、卡片 (26,787)–(364,1064)、方程 (40,801)–(350,1050)、变换公式三行断行方式、PADDING 14 px）均为实例值，不升格为全局默认。本条**不**给纯图形场景添加公式/轴名/读数的许可，也不改动第 4 节 Lyapunov 2D 参数快照。
置信度 / 状态：已确认——源码已核对、109 项聚焦回归实际运行并通过、成片规格与全片解码及资产哈希已实测、四个关键时间点帧检已执行并逐张核对。未做独立视觉代理审核，未做 Slidev 嵌入，未提交 Git。
替代旧规则 ID：新增第 3.3 节四条范围受限规则与本条日志；**作废** feedback_linearization_3d README 中"单一顶部方程面板 (26,16)–(1088,230)""变换公式以 EQUATION_AUX_FONT_SIZE=17 排在 z 系统下方""101 tests passed / 60fps 渲染后转码 1080p30 / 旧视频与资产哈希"等表述（现行规格见本条与该目录 README）。失效条件：若用户改回单一面板、要求变换公式随设计系统淡出、或改变交付分辨率/帧率。

```text
LYAPSTAB-20261026-SPARSE-INITIAL / 2026-10-26：
场景与版本：stability_definition/lyapunov_stability，LyapunovStabilityAnimation；当前参数与成片哈希见 PROGRESS.md（§ stability_definition/绘制进展记录.md）。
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
场景与版本：stability_definition/global_stability，GlobalStability（保守 Duffing，全局稳定非渐近）；源码 global_stability/global_stability.py 为四初值单色版，成片 global_stability/videos/global_stability/1080p30/GlobalStability.mp4（H.264 / 1440×1080 / 30 fps / 1200 帧 / 40.000 s / 2,180,444 B，SHA-256 3d3e02f02c66a51233d464378cecc44a0bdd5116b1adfa1bb40c6537e97a3124）。开发会话 01a17635-0b69-7557-8553-46f80f53479f（归档 ~/.omp/agent/sessions/-Documents-Code.nosync-Manims-stability_defin atone/2026-10-26T03-15-50-249Z_01a17635-0b69-7557-8553-46f80f53479f，已核实存在）。Manims 提交 719401f（719401fb213e7d54b276dfa6aa7e47e735b8a437）已推送 origin/main，HEAD 与 origin/main 同为该提交。上一版居中四初值四色成片 SHA-256 34f1deca…ff5d8 已被本条取代，仅作历史。
用户要求 / 批准状态：用户明确要求——四条轨迹及其点、初值环、初值标签与引线全部用同一颜色 C_ORBIT #C026A7，只保留一个轨道色；平衡点保持中性轴色，背景不变；不改布局、模型与时间。HD 渲染、开发记录、风格指南登记、推送与 Slidev 嵌入由主会话执行。本场景偏好已获用户明确指示，范围仅限该场景。
具体观察：修订前用四色 COLORS=(C_ORBIT,C_ORBIT_2,C_ORBIT_3,C_ORBIT_4) 按初值索引取色，环/尾迹/点/标签/引线各自从同一个 color 变量取色，故只需把调色板收成一个色并删去三个次级常量即可全画面统一，无需改任何绘制语句。修订后删去 C_ORBIT_2/#D58A38、C_ORBIT_3/#2F6BD8、C_ORBIT_4/#1B7F5B，令 COLORS=(C_ORBIT,)*len(INITIALS)，四条轨迹同色。C_AXIS #333333 仍用于原点、轴与刻度，C_FLOW #8C99A6 仍用于背景场，C_TEXT #2B2B2B 仍用于面板/轴名/刻度数字，背景仍为 WHITE。取景与比例未变：轴心在画面中心，x_1∈[-12,12]、x_2∈[-36,36]，轴长 11.7×8.4，两轴标度比 sx/sy=117/28≈4.17857。该比值按四条实际轨道屏幕包围盒宽高比 0.9763/1.4899/0.8357/0.6734 对 1 的最大绝对对数偏差最小化选取（连续 minimax 解 4.171538），结果是**轨道外观比例适中**，两轴仍为明确的**非等比例**显示：屏幕上的椭圆不是状态空间的欧氏圆，两个方向的距离不能按像素直接比较。面板仍只显示系统两行（\dot x_1=x_2、\dot x_2=-x_1-3x_1^3），字号 36，不显示 V 或 Vdot。时间仍为每组 19 s、两组共四初值、末段静置 2 s，全片 40 s。
证据：源码 global_stability/global_stability.py:29–32（C_AXIS/C_ORBIT/C_FLOW/C_TEXT，三个次级轨道色已不存在）、:76（COLORS=(C_ORBIT,)*len(INITIALS)）、:174（标签取色）、:285/:287/:289（环/尾迹/点取色）、:277（原点 C_AXIS）、:258（背景 WHITE）、:21–23/:54/:74/:78（取景、轴长、字号、初值、分组）。成片实测（ffprobe + shasum）：h264 / 1440×1080 / 30 fps / 1200 帧 / 40.000 s / 2,180,444 B / SHA-256 3d3e02f0…a3124；全片 `ffmpeg -v error -xerror -i <path> -f null -` 解码 exit 0；`_shared/test_global_duffing.py` 6 passed（0.93 s）。静帧视觉审核 PASS（agent://SingleColorVisual，1440×1080 PNG 静帧）：四条闭合轨道、四个运动点、四个初始环、四个标签与其引线同一品红色相，画面无第二轨道色；原点为中性深灰，流场仍为灰蓝，左上仅两条系统方程，轴名只有 x_1/x_2，刻度与限值无裁切。该结论**仅针对这一张静帧**，不含连续帧检查，也不构成全片视觉或数学签核。
推送后课件交接实测：复制到 Nonlinear_course/slidev/Lecture2_3/animations/global_stability_duffing_gamma0.mp4，其 SHA-256 与源成片同为 3d3e02f0…a3124，规格同为 1440×1080 / 30 fps / 1200 帧 / 40.000 s。课件构建 `node node_modules/@slidev/cli/bin/slidev.mjs build Lecture2_3/slides.md --out /tmp/duffing-slidev-release-20261027` exit 0；该临时产物内 media 亦为同哈希。浏览器实测 http://127.0.0.1:3074/59：确为第 59 页（共 144 页），目标视频可见且为唯一可见视频，filter 读数 1440×1080、duration 40、paused=false，currentTime 25.001699→25.527072（在推进），无错误，KaTeX 报错 0，截图版式已核对；用户侧有头标签页已打开。
可迁移规则：多轨道场景若用户要求统一配色，先把颜色收成单一调色板常量并让环/尾迹/点/标签/引线共用同一取色源，再删次级常量；不要逐条硬编码颜色。统一轨道色后仍要保证平衡点/轴/背景各自的中性色不被吞掉。
适用范围：仅该场景的实例配色；"四初值共用一色"不作为其它场景的默认偏好，也不改动第 2 节默认偏好与第 4 节 Lyapunov 2D 快照。
置信度 / 状态：源码已核对；成片规格、哈希、全片解码、测试与单张静帧视觉 PASS（不含连续帧审核）均已实测。**推送后交接已完成**：Manims 提交 719401f 已推送 origin/main 一次；课件媒体复制哈希一致；临时目录构建 exit 0；浏览器在真实第 59 页实测播放推进。课件侧改动（p59 记号改为 x_1/x_2 与 V(x)、新增 animations/ 媒体副本）尚未提交，其记录属**本地后续记录，不构成第二次推送**。规范 v3-html/v3-pdf 静态导出未重建，仅本次受影响的课件源码与 /tmp 预览产物发生变化。
替代旧规则 ID：本场景此前"四初值四色"的实例配色作废；不替代其它条目。失效条件：若用户要求恢复按初值区分配色，或改取景/轴长比/时长。
```

```text
PHASEPLANE-20261029-EQTYPO / 2026-10-29：
场景与版本：Manims/phase_plane，M02PhasePlane；源码 phase_plane/m02_phase_plane.py（SHA-256 526855d013e282b77f466d9ad1938f04fa276e924acb33921cda0e8f601743f0，为注释更正后的当前文件；成片仍由该场景逻辑渲染，注释不影响成片），测试 test_m02_phase_plane.py（1ecff1b7c3a81a2a431de524ff5c8846b9d0178626608a7467884104516e3ce0），成片 phase_plane/m02_phase_plane.mp4（H.264 High / yuv420p / 1440×1080 / 30 fps / 450 帧 / 15.000 s / 766,194 B / SHA-256 b347abc776bed43b7df8567b915161c04b5623eeede36a864a5063025924bc37，全片 FFmpeg 解码 exit 0）。
用户要求 / 批准状态：用户**逐场景明确授权**——本场景可显示系统方程，并同时要求：右上两行大括号联立的 $\dot u=v$、$\dot v=-u-u^3$（清晰深灰、无标题/无能量方程/无解释文字、不得用不透明底板切轨道）；加强坐标轴与轴尖、适度放大 u/v 轴名；加强全部闭轨并提高外圈可见度（保持同一品红分层身份）；加大相点并让深灰轴不再透过相点（**优先完全不透明**，取代上一轮"相点随能量降透明度"）；加强尾迹与真实切向箭头且点仍为主体；场箭头长度 0.30→0.45、保持 `#AAB7BD` 与稀疏箭头（非流线），仅在必要时删除与方程冲突的场箭头。锚点、f 方向、数学、轨道、τ 映射、等比例坐标、相机、15 s/4:3 与"底部无进度条"均须保留。本授权只对本场景有效。
具体观察：（1）**方程必须落在闭轨之外的空白区**：三条闭轨最大 $|x|=2.245$、$|y|=3.031$（场景单位），右上角 `to_corner(UR, buff=0.30)` 的方程实测包围盒 $x\in[3.101,5.600]$、$y\in[2.880,4.125]$，画幅半宽/半高 5.9/4.425，右/上边距均 0.30；24 支场箭头与之**零相交**（按盒外扩 0.06 判定：右侧 $u=2.2$ 一列的箭头最高只到 $y=2.45$，低于盒底；全局最高的箭头在 $u=-2.2$ 一侧 $y=2.897$，其 $x\approx-3.85$ 与盒的 $x$ 区间不重叠），因此**不需要删任何场箭头**。（2）**相点半透明会被深灰轴透出**：旧梯度里较高能量的相点取 `fill_opacity` 0.78/0.56，深灰轴线会透出来；提到 1.0 后，落在 u 轴上的相点不再显示轴线。（3）**切向箭杆与弯曲闭轨局部相切、近乎重合，但并非整段共线**：箭杆沿真实 $f$，在起点附近与闭轨走向一致、贴得极近，加上 `Z_TANGENT=4` 高于 `Z_ORBIT=2`，所以它**不是**被轨道遮挡，而是与轨道几乎重合、宽度又相近（实测杆宽 2.55 与闭轨 4.6 同级）而难以分辨。**有界观察**：Manim `Arrow` 的杆宽为 `min(initial_stroke_width, max_stroke_width_to_length_ratio × get_length())`；在**当前长度 0.58 且 `max_stroke_width_to_length_ratio=10`** 下，把 `TANGENT_STROKE_WIDTH` 由 4.0 提到 7.0 的两次试验成片与 4.0 版**逐字节相同**（同为 SHA-256 2b68c1b5…），即被钳到同一值；这**不代表**杆宽无法加粗——提高该比例上限就会改变钳制值，本轮未修改该上限，也未据此宣称"杆宽不可加粗"。本轮以加长箭尖增强方向感：长度 0.50→0.58、箭尖比例 0.25→0.32（实测箭尖长 0.1856，较旧版 0.125 约 +48%），不采用偏移箭杆（偏移会违反"从状态点沿真实 f 起始"）。（4）尾迹就是闭轨上的历史段（真实解采样），因此与闭轨重合，可见性来自宽度与不透明度：实测 4.5 s 帧外圈（opacity 0.72）尾迹自相点向后由 (178,46,159) 渐变到 (172,120,163)，同帧闭轨其余处为 (172,120,163)。
证据：源码 phase_plane/m02_phase_plane.py:64–66（SYSTEM_EQUATIONS_TEX / EQUATION_FONT_SIZE=40 / EQUATION_CORNER_BUFF=0.30）、:58–60（AXIS_STROKE_WIDTH=3.6、AXIS_TIP_SIZE=(0.26,0.21)、AXIS_LABEL_FONT_SIZE=56）、:70–71（FIELD_ARROW_LENGTH=0.45、FIELD_STROKE_WIDTH=1.8）、:75–77（ORBIT_OPACITIES=(1.0,0.86,0.72)、ORBIT_STROKE_WIDTH=4.6）、:81–83（DOT_RADIUS=0.125、TANGENT_ARROW_LENGTH=0.58、TANGENT_STROKE_WIDTH=4.0）、:88–89（TAIL_WIDTH=(2.8,6.6)、TAIL_OPACITY=(0.18,1.0)）、:298–307（_build_system_equations）、:368–380（切向箭头，max_tip_length_to_length_ratio=0.32）、:382–388（相点 fill/stroke opacity 1.0）。运行时实测（生产 builder）：相点 radius 0.125、fill_opacity 1.0、stroke_opacity 1.0、stroke_width 1.0、色 #C026A7、z=5；轴 stroke 3.6、尖端宽/长 0.21/0.21；切向箭尖 0.1856。`/opt/miniconda3/bin/python3 -m pytest phase_plane -q` → 11 passed（1.03 s）；渲染 exit 0；`ffmpeg -v error -xerror -i phase_plane/m02_phase_plane.mp4 -f null -` exit 0。白帧实测：14.55/14.75/14.95 s 与最终帧 RGB 全为 255、white_frac=1.0，signalstats YMIN=YMAX=YAVG=235、UMIN=UMAX=128、VMIN=VMAX=128。关键帧抽查 0.5/4.5/8.5/13.6 s：方程为深灰两行大括号、无底板、无轨道穿过；三点全不透明、无轴线透过；尾迹与切向箭尖方向与顺时针运动一致；无进度条。
可迁移规则：用户为某场景明确授权显示方程时，先用**实际几何包围盒**（闭轨极值、场箭头极值、画幅半宽/半高）选定空白区并核对零相交，再决定是否需要删场元素；相点要压住坐标轴时用**完全不透明**而不是提高半透明度；切向箭头与自身轨道局部相切、近乎重合时，先分清问题不是遮挡（z 序更高也不代表看得见）而是重合；Manim `Arrow` 的杆宽受 `min(initial stroke, max_stroke_width_to_length_ratio × 长度)` 钳制，要加粗杆宽应提高该比例上限，而本轮在 ratio=10、长度 0.58 下把 initial stroke 4→7 的试验未改变成片，故本轮改用加长箭尖增强方向感，未改动该上限；不偏移箭杆。
适用范围：仅该场景的实例参数与本次授权；"右上系统方程"是本场景的已批准例外，**不构成**其它场景加字/加公式的许可，也不改动第 2 节默认偏好与第 4 节 Lyapunov 2D 快照。可迁移部分只限上述排版与验证方法。
置信度 / 状态：已确认——源码已核对、11 项既有测试实际运行通过、成片规格/哈希/全片解码/白帧像素均实测、五个关键时间点帧检已执行。未做独立视觉代理审核，未做 Slidev 嵌入，未提交 Git。
替代旧规则 ID：本场景 README 中"零公式""相点与闭轨共用透明度 1.0/0.78/0.56""闭轨线宽 3.2""轴 stroke 2.5、轴名 48、尖端 (0.20,0.16)""场箭头 0.30""切向 0.50""尾迹 2.4→5.5 / 0.15→0.95"等表述作废，现行值以本条与该目录 README 为准。失效条件：用户要求撤下系统方程、改回半透明相点、改画幅/相机或改切向箭头表达方式。
```

```text
PHASEPLANE-20261029-ULHOLD / 2026-10-29：
场景与版本：Manims/phase_plane，M02PhasePlane；源码 phase_plane/m02_phase_plane.py（SHA-256 6a0dbc6b019f39dc9abf81bde68646639982077b6b0d6170d13c5974cd9a32c9），测试 phase_plane/test_m02_phase_plane.py（SHA-256 b33718de66ca2ccdc1c014b4fcd9fa10d6feb974ec61da2f2b9ae894eb38bb47），成片 phase_plane/m02_phase_plane.mp4（H.264 High / yuv420p / 1440×1080 / 30 fps / 435 帧 / 14.500 s / 761,124 B / SHA-256 605dfbbdf84100ab0634760d43b163628e70df8b48ead7207c27ff313684fdf2，全片 FFmpeg 解码 exit 0）。本条的方程位置（右上→左上）与末段白帧契约**取代**上一条 PHASEPLANE-20261029-EQTYPO 的对应表述；该条其余实例参数（轴 3.6、闭轨 4.6 / 1.0-0.86-0.72、相点 0.125 完全不透明、切向 0.58/4.0、尾迹 2.8→6.6 / 0.18→1.0、场箭头 0.45/1.8）继续有效。上一条成片 b347abc7… 仅作历史。
用户要求 / 批准状态：用户明确批准的**有界改动**——系统方程由右上移到左上（同一 0.30 边距、字号 40、同色 `#333333`）；只允许省略几何上真正压到方程的场箭头（不铺不透明底板、保留真实 $f$ 与其余稀疏网格）；删掉末段 0.5 s 纯白段、保留 1 s 端点冻结，总时长 15→14.5 s；其余数学、轨道、时钟、运动段 1.5–13.5 s、等比例坐标、布局、既有样式与"无进度条"一律保留。未授权其它改动，未提交/推送/嵌入。
具体观察：（1）左上方程实测包围盒 $x\in[-5.600,-3.101]$、$y\in[2.880,4.125]$，画幅半宽/半高 5.9/4.425，左/上边距均 0.30，与三条闭轨（$|x|\le2.245$、$|y|\le3.031$）零重叠。（2）按"方程盒外扩 0.06"与箭头包围盒求交，24 支非零箭头中**只有**格点 $(-2.2,1.4)$ 一支相交：起点 $(-3.850,2.450)$、终点 $(-3.801,2.897)$，箭尖实际进入盒内 0.017，故省略；其余 23 支零相交，网格/真实 $f$/长度 0.45/线宽 1.8/色 `#AAB7BD` 全不改。实现上新增常量 `FIELD_EQUATION_CLEARANCE=0.06`，判交逻辑**内联**在唯一调用点 `_build_direction_field`（该函数改签名 `(axes, equations)`）：先按方程盒外扩算出 left/right/bottom/top，再对每支已建箭头的包围盒做相交判断并跳过；单次使用，故不抽 helper（评审要求）。
证据：源码 phase_plane/m02_phase_plane.py:64–67（SYSTEM_EQUATIONS_TEX / EQUATION_FONT_SIZE=40 / EQUATION_CORNER_BUFF=0.30）、:73（FIELD_EQUATION_CLEARANCE=0.06）、:104–109（STATIC/MOTION/HOLD/TOTAL=14.5，无 WHITE_HOLD_DURATION）、:296–305（_build_system_equations，`to_corner(UL, buff=0.30)`）、:307–343（_build_direction_field：内联按盒求交跳过，无额外 helper/Mobject 导入）、:258–260（hold 后直接结束，无 remove/白 wait）。测试 test_m02_phase_plane.py:252–257（M02-HOLD-END 契约说明）、:376–402（两段 wait = 1.5+1.0 = 2.5 s、总 14.5 s、无 remove、场景物件保留、hold 时 $\tau=10$）、:407–470（新增测试：按网格+真实 $f$ 独立构造与生产同参数的候选 `Arrow`（含箭尖），用候选自身的 left/right/bottom/top 与**自算**的方程盒外扩区判交，断言 blocked 非空、生产恰好保留 safe 锚点并省略 blocked 锚点，另保留左上边距与长度/真实 $f$ 平行断言；包围盒不含描边栅格外扩，该余量由 `FIELD_EQUATION_CLEARANCE` 承担）。实测：`/opt/miniconda3/bin/python3 -m pytest phase_plane -q` → **12 passed**（内联后复跑 1.39 s，候选箭头改用真实 Arrow 包围盒后复跑 1.36 s）；`/opt/miniconda3/bin/manim --encoder-option crf=18 --encoder-option preset=slow --media_dir /tmp/m02_media_final2 --output_file m02_phase_plane.mp4 phase_plane/m02_phase_plane.py M02PhasePlane` → exit 0；ffprobe → 1440×1080 / 30 fps / 435 帧 / 14.500000 s / 761,124 B / 单视频流无音轨；`ffmpeg -v error -xerror -i phase_plane/m02_phase_plane.mp4 -f null -` → exit 0；逐帧空白扫描与末帧点位置/方程像素测量见上。成片已复制到 phase_plane/m02_phase_plane.mp4，临时 media 目录在仓库外（/tmp）。helper 内联属纯代码搬移：只读脚本按“内联前 helper 形式”独立重建 23 支箭头，与生产输出逐点 `np.allclose(..., atol=0, rtol=0)` 全等；方程盒仍为 $x\in[-5.600,-3.101]$、$y\in[2.880,4.125]$，省略锚点仍只有 $(-2.2,1.4)$，故未重新渲染，成片 SHA-256 保持 605dfbbd…；测试改动不改变任何可执行画面路径。
可迁移规则：把文字块移进原本有背景元素的空白角时，先算实际包围盒，再只删**真正相交**的背景元素（按盒外扩一个显式净空常量判定），不要用不透明底板或整列/整片遮罩，也不要为了避让而改网格或向量长度；这类一次性判交内联在唯一调用点，不为单次使用抽 helper；若成片末段被要求"停在真实状态上"，直接删掉 remove+wait 的白帧段（不是淡出），并把契约测试从"白段时长"改为"末帧仍是完整构图、$\tau$ 不重置、无 remove、总时长正确"。
适用范围：仅 M02 本场景的实例参数与本次授权；"左上系统方程 + 单支场箭头避让"不推广为其它场景默认；无末段白帧自 2026-11-01 起为全局默认；不改动第 2 节默认偏好与第 4 节 Lyapunov 2D 快照。
置信度 / 状态：已确认——源码与测试已改并实际运行 12 passed（内联后复跑）；成片由内联前的等价源码渲染，已实测规格、哈希、全片解码、逐帧空白扫描、末帧点位置与方程像素，且内联后场箭头几何与渲染时逐点全等。未做独立视觉代理审核，未做 Slidev 嵌入，未提交 Git。
替代旧规则 ID：本场景上一条中"方程置于右上（`to_corner(UR)`）""15.0 s / 450 帧""末段 0.5 s 纯白硬切 + `remove(*mobjects)`""24 支场箭头"等表述作废，现行值以本条与 phase_plane/SCENE.md 为准。失效条件：用户要求把方程移回右上、恢复末段白帧，或改画幅/时长/场网格。
```

```text
M01-20261029-STYLE / 2026-10-29：
场景与版本：Manims/hysteresis（原 m01_hysteresis 目录），M01Hysteresis；源码为实线继电器 + SCALE 2.8 的版本。成片 hysteresis/m01_hysteresis.mp4（H.264 / yuv420p / 1440×1080 / 30 fps / 420 帧 / 14.000 s / 单视频流无音轨，SHA-256 b9c8aca580a6f86682f2a2b4c6dc51778000267f8c1225b4aa53c7e275859a02），中间渲染 media/videos/m01_hysteresis/1080p30/M01Hysteresis.mp4（SHA-256 9528110b0ccb58b8a02e44520353737239170ed7c98605abb98777fc08e89081）。
用户要求 / 批准状态：用户明确批准——继电器轮廓与两条分支延长段由虚线改**实线**；继电器与轴加粗；状态实心点、`u = 0` 空心记录圈、`u`/`y` 轴名放大；主体在 4:3 画幅内明显放大并缩短轴富余段以减少空白；不加新文字、不画底部时间轨与进度点；模型、坐标几何、时序与画幅均不改。范围仅限本场景（r1.2 设计稿写"阈值竖淡灰虚线"，实线属本场景已批准的偏离）。
具体观察：旧版 SCALE=2.2 时继电器宽 8.8 场景单位＝891 px（画幅宽 62 %），u 轴伸到 ±2.8、y 轴 ±1.9，轴外富余明显。改为 SCALE=2.8、U_AXIS_RANGE=(-2.35, 2.35)、Y_AXIS_RANGE=(-1.45, 1.45) 后：继电器宽 1134 px（78.8 %）、高 567 px；u 轴 1332 px（左右各 54 px 净空）、y 轴 822 px（上下各 129 px）；状态点直径按场景换算 32 px（视觉实测 32–33 px）、记录圈直径按场景换算 49 px。u/y 共用同一 SCALE，无各向异性拉伸，模型坐标（u=±2b、y=±M_h、阈值 u=±b）未变。轴名改为 `u` 置轴右端上方、`y` 置轴上端右侧，把水平边缘预算让给轴线本身；轴名是 `font_size` 52 的 `Text`，其**字形像素尺寸未做栅格实测**，不把 nominal 字号当像素测量。几何包围盒只读实测：`u` 标签 x∈[+6.424, +6.736]、`y` 标签 y∈[+3.825, +4.295]，均在画幅半宽 7.111／半高 5.333 内；记录圈外沿到 y=±3.04，不与轴端或点冲突；点外沿到 u=±2.16，与 u 轴端 2.35 留 19 px。成片实际内容包围盒为 x 53…1403、y 105…951（画幅 1440×1080 内，无裁切）。
证据：源码 hysteresis/m01_hysteresis.py（C_RELAY 注释改 solid；SCALE/U_AXIS_RANGE/Y_AXIS_RANGE；AXIS_STROKE 3.0、RELAY_STROKE 4.0、FLASH_STROKE 7.0、MARKER_STROKE 3.0、DOT_RADIUS 0.16、MARKER_RADIUS 0.24、LABEL_SIZE 52；build_relay 改用 `Line`、删除 `RELAY_DASH`/`RELAY_DASH_RATIO`；build_axes 标签锚点）。几何包围盒由只读脚本实测（未渲染）。实测结果：`python -m unittest test_m01_hysteresis -v` → 19 项通过（0.008 s）；manim 渲染 exit 0；ffmpeg 重编码（libx264 / crf 18 / preset slow / yuv420p / 无音轨 / faststart）exit 0；ffprobe 为 h264 / yuv420p / 1440×1080 / 30 fps / 420 帧 / duration=14.000000 / 仅一路视频流且无音轨；`ffmpeg -xerror -i m01_hysteresis.mp4 -f null -` 全片解码 exit 0。独立审核两路均 PASS：源码/样式/模型审核确认模型、时钟与时间轴未被改动；帧级视觉审核在实际成片 b9c8aca5… 上取帧 0、154–157、291–295、319–322、375、404、405、419，观察到实线放大的继电器、内容无裁切（包围盒 x 53…1403、y 105…951）、继电器约占画幅宽 79 %（旧 62 %）、状态点 32–33 px、残影只亮 155–156 与 320–321 而相邻 154/157、319/322 全灭、两个空心记录首现 292、编码平台 295、hold 375–404、405 与 419 为白帧、无底部时间轨。该视觉审核只覆盖上述采样帧，**不构成全片连续播放结论**。时钟、14 s 时序、两帧残影与记录淡入窗口均未改动。
可迁移规则：把"主体放大、减少留白"落到画幅像素预算上——先算主体在画幅中的占比与轴外净空，再定 SCALE 与轴范围；等比放大时两轴共用同一比例，只缩短轴的富余段；轴名放在轴端上方/外侧，把水平边缘预算让给轴线；放大点与记录圈后要复核它们与分支、轴端、画幅边缘的相对关系（记录圈内径必须仍大于状态点半径）。
适用范围：本场景实例参数（2.8、±2.35、±1.45、3.0/4.0/7.0/3.0、0.16/0.24、52）；"实线继电器"是本场景已批准例外，不推广为全局默认，也不改动第 4 节 Lyapunov 2D 快照。
置信度 / 状态：已确认——源码、单元测试、渲染、重编码、成片规格与全片解码均已实测；独立源码/样式/模型审核与帧级视觉审核均 PASS（视觉审核为采样帧，不含全片连续播放声明，也不证明数学正确性）。旧虚线成片（ce609342…）仅作历史，已被本条成片取代。
替代旧规则 ID：不替代其它条目；本场景 README 中原"虚线 stroke 2.6 / dash 0.24 / 点半径 0.10 / 圈 0.16 / 字号 32 / SCALE 2.2 / 轴 ±2.8、±1.9"的表述已作废，现行值见本条。失效条件：用户要求改回虚线，或再改画幅比例、轴范围、字号。
```

```text
M01-20261029-HOLDEND / 2026-10-29：
场景与版本：Manims/hysteresis，M01Hysteresis；源码为"实线继电器 + SCALE 2.8 + 保留末态"的版本。成片 hysteresis/m01_hysteresis.mp4（H.264 / yuv420p / 1440×1080 / 30 fps / 420 帧 / 14.000 s / 单视频流无音轨，SHA-256 c5ce7a4a9916f4448cee0ede860286a82dd30b883db1ca512ae24452d00b1cc0），中间渲染 media/videos/m01_hysteresis/1080p30/M01Hysteresis.mp4（SHA-256 c7e9582335c8d56eadc0624c2720a5f36949b69ecf4dfaa2b307b0f7b7055e19）。
用户要求 / 批准状态：用户明确批准——**取消结尾纯白帧**，14 s 成片最后一段保留画面本身（hold 到最后一帧），不再 13.5–14.0 s 纯白硬复位。用户实际打开成片看到该纯白结尾后提出，属用户直接指示；范围仅限本场景结尾，不改模型、坐标、几何、样式参数与其它时序。
具体观察：r1.2 设计稿与《身份色与时间语法-r1.2》规定 hold 12.5–13.5 s + 白帧 13.5–14.0 s；用户否定的正是这 0.5 s 白尾。改为 HOLD_S 1.0→1.5、删除 WHITE_S 与 TOTAL_S 的 `+ WHITE_S` 项、construct 中 `self.remove(*self.mobjects)` + `self.wait(WHITE_S)` 换成单个 `self.wait(HOLD_S)`；时间轴变为 0–1.5 静 / 1.5–12.5 线性运动（run_time 11，rate_func linear）/ 12.5–14.0 hold，总长仍 14.000 s、420 帧、1440×1080@30。末帧 419 为末态：点回到下支 `(u,y)=(-2b,-M_h)`、两个 `u=0` 空心记录圈仍在、无白帧、无底部时间轨（末帧截图已确认记录圈与状态点在画面内，非白帧；未逐像素核对点坐标）。
证据：源码 hysteresis/m01_hysteresis.py（HOLD_S、TOTAL_S、construct 结尾、类与模块 docstring）；测试 hysteresis/test_m01_hysteresis.py（删除 WHITE_S 导入；时长测试改断言 STATIC_S+MOVE_S+HOLD_S=14.0、MOVE_END_S=12.5、MOVE_END_S+HOLD_S=14.0，仍 19 项）；README §3 关键帧表、§6、§7.10、§8。实测：`python -m unittest test_m01_hysteresis -v` → 19 项通过（0.007 s）；manim 渲染、ffmpeg 重编码（libx264 / crf 18 / preset slow / yuv420p / 无音轨 / faststart）与 `ffmpeg -xerror … -f null -` 全片解码均 exit 0；ffprobe 为 h264 / yuv420p / 1440×1080 / 30 fps / 420 帧 / duration=14.000000 / 仅一路视频流且无音轨。播放观察：headless Chromium 以 `file://` 从 0、playbackRate=1 播放，currentTime 到 14、ended=true、error=null、墙钟 14040.8 ms，timeupdate 采样含 0、0.345…12.686、12.974、13.259、13.568、13.830、14；首末截图均有图形，末帧可见两个空心记录圈与状态点、**不是白帧**。该播放验证为 headless 浏览器播放，**不是**原生 QuickTime 视觉播放（截屏被拒），也**未**统计丢帧数，故不声称零丢帧。独立审核两路均 PASS：`M01EndingReview` 核对源码/测试/结尾契约，确认结尾契约成立且无回归；`M01EndingFrames` 在实际成片（哈希与 c5ce7a4a… 一致）上取 hold 三个时间点 s=12.5（帧 375）、s=13.5（帧 405）、s=13.9667（帧 419），每帧均为完整图形（继电器、状态点、两个空心记录圈），非空白面积约 25,560 非白像素，内容包围盒 x 53…1401、y 105…951（画幅内无裁切），三帧之间除编码噪声外无位移，即结尾确为 hold 而非白帧。该帧检只覆盖这三个时间点，**不构成 hold 段逐帧审核**（帧 376–418 未逐帧检查）。
可迁移规则：结尾"保留画面"与"纯白硬复位"是两种收束方式，前者把最后一段并进 hold（延长 hold 而不是删时长），后者是独立白段；取消白帧时只延长 hold、不动运动段与总时长，可保证关键帧秒点、帧数与模型时钟全部不变；同时要清理常量、求和式、场景 reset 调用、测试导入与文档关键帧表，避免文档仍宣称白帧而源码已无白段。
适用范围：本场景结尾约定；"无白帧结尾"当时仅本场景获批；2026-11-01 起已升为全局默认，r1.2 各稿的白帧尾段同步改为末态 hold（见 §2 统一规范与日志 STYLE-20261101-UNIFIED-FRAME）。
置信度 / 状态：已确认（有界）——源码、单元测试、渲染、重编码、成片规格、全片解码、末帧非白、14 s 自然播完、独立源码/测试/结尾契约审核与三个 hold 时间点的帧级视觉审核均已实测；边界为：帧检仅 375 / 405 / 419 三点、无丢帧统计、无原生播放器目视、不证明数学正确性。旧白帧成片（b9c8aca5…）仅作历史。
替代旧规则 ID：不替代 M01-20261029-STYLE 的几何/样式参数（SCALE、轴范围、线宽、点/圈尺寸、字号仍以该条为准）；该条的成片哈希 b9c8aca5… 与"白帧 13.5–14.0 / hold 1 s / 末帧为白帧 / 记录圈随白帧消失"等结尾表述由本条成片 c5ce7a4a… 取代。失效条件：用户要求恢复白帧结尾，或改动总时长/运动段。
```

```text
M01-20261029-ARROWSHIFT / 2026-10-29：
场景与版本：Manims/hysteresis，M01Hysteresis；源码为"实线继电器 + SCALE 2.8 + 保留末态 + 正向端点箭头 + 整幅下移 0.25"的版本。成片 hysteresis/m01_hysteresis.mp4（H.264 / yuv420p / 1440×1080 / 30 fps / 420 帧 / 14.000 s / 单视频流无音轨，SHA-256 cde57bedd98f71111d7d7e907ac29dab8062686d1a0f0810f5abb77a013e994e），中间渲染 media/videos/m01_hysteresis/1080p30/M01Hysteresis.mp4（SHA-256 8c23782dc108fc3f73e9effacf0dffe8646099cee5c8e7ac6972884f81244bd9）。上一版成片 c5ce7a4a…（无箭头、未下移）仅作历史。
用户要求 / 批准状态：用户明确批准两项有界改动——（1）`u` 轴右端与 `y` 轴上端各加一个箭头，（2）"底部留白缩小一点"。约束：保留现有轴线宽与布局、实线放大的继电器、14 s 无白帧结尾、模型/数学/时钟、两帧跳变残影、同步记录圈、无底部时间轨，不新增任何文字；箭头须在 3.0 轴 / 4.0 继电器 / 52 pt 轴名这套比例下清楚可辨。范围仅限本场景。
具体观察：（1）箭头用原生 `Line.add_tip(tip_length=AXIS_TIP_LENGTH, tip_width=AXIS_TIP_WIDTH)`，默认 `ArrowTriangleFilledTip`（实心、无描边、取轴线颜色 `#333333`）。`add_tip` 会把顶点精确放到原线段端点并把箭杆缩到箭尖底边，所以箭头是**向内生长**：轴的外端仍为 `u = +2.35`（场景 x=+6.58）与 `y = +1.45`（下移后场景 y=+3.81），轴长仍 1332 px / 822 px、线宽仍 3.0，只有正方向那一段箭杆被缩短 0.35 场景单位；负端不加箭头。`AXIS_TIP_LENGTH = AXIS_TIP_WIDTH = 0.35`（≈35.4 px），与 Manim 默认 `Arrow`（0.35 尖长配 4.0 线宽）同尺寸，在 3.0 轴线上不显得装饰化。（2）底部留白：原构图下方约 1.27 场景单位（≈129 px）空白、上方约 1.04（顶部被 `y` 箭头与其轴名占用）。不逐个挪物件，而是在 `to_scene` 里加 `SCENE_Y_OFFSET = -0.25`——轴与箭头、两个轴名、继电器、状态点、跳变残影、记录圈**全部**经过该映射，于是整幅统一下移 0.25 单位（≈25 px，约画幅高的 2.4%），相对关系一个不变；三个 updater 也因此与静态物件自动保持一致。移动后最低墨迹 y=-4.310、最高 y=+4.045（半高 5.333），即下方≈1.02、上方≈1.29，两端均未被裁切，两个轴名仍完整在画幅内。
证据：源码 hysteresis/m01_hysteresis.py:123（SCENE_Y_OFFSET）、:139-140（AXIS_TIP_LENGTH/AXIS_TIP_WIDTH）、:206-212（to_scene 内加偏移）、:327-354（build_axes 两处 `.add_tip(...)`）。实测：`python -m unittest test_m01_hysteresis -v` → 19 项通过（0.008 s，未为箭尖接线或偏移常量新增测试，既有测试未改）；manim 渲染、ffmpeg 重编码（libx264 / crf 18 / preset slow / yuv420p / 无音轨 / faststart）与 `ffmpeg -xerror … -f null -` 全片解码均 exit 0；ffprobe 为 h264 / yuv420p / 1440×1080 / 30 fps / 420 帧 / duration=14.000000 / 仅一路视频流无音轨；成片哈希 cde57bed…（中间渲染 8c23782d…）。播放观察：headless Chromium 以 `file://` 从 0、playbackRate=1 播放，自然到 14 s 结束（ended=true、error=null、墙钟 14039 ms），末帧截图可见两个正向箭头、继电器与两个记录圈、**不是白帧**；该播放为 headless 浏览器播放，未统计丢帧，也不是原生播放器目视。只读几何探针（只构造 mobject、未渲染）实测：两条轴线 `has_tip=True`、`has_start_tip=False`；`u` 尖顶点 (6.58,-0.25)、底边 x=6.23，`y` 尖顶点 (0,+3.81)、底边 y=3.46；箭尖 35.4×35.4 px、`fill_opacity=1.0`、`stroke_width=0.0`、颜色 `#333333`；轴名锚点仍为 0.34 偏移，`u`/`y` 标签墨迹与箭尖包围盒不相交。独立源码审核 `M01ArrowReview` PASS：下移是唯一共享的 `to_scene` 偏移、覆盖包括两个箭头在内的全部元素，模型与时间契约未变。帧级视觉审核 `M01ArrowVision` PASS（成片 cde57bed…，取三个采样时刻：开场、`u = 0` 第二次穿越附近、末尾 hold 附近）：`u` 右向与 `y` 上向箭头清楚且未被裁切，两个轴名与两枚箭头零重叠（最紧处为 `y` 字形对箭尖≈5 px，`u` 处≈9 px），三帧内容包围盒 x 53…1403 / y 128…976 一致，底部净空 103 px（相对下移前缩短 25.3 px）、顶部 128 px，两端无裁切，末尾帧为完整构图（非白帧），三帧均无进度条。该审核仅测这三帧，不是逐帧或全片连续视觉审核。README §4/§6/§7.11/§7.12/§8 已按实际证据改写。
可迁移规则：给已有轴线加箭头时优先用 `add_tip` 而不是换成 `Arrow`——前者把顶点放在原端点、向内缩箭杆，从而保持原端点、原长度与原线宽，画面布局不因换类型而漂移；尺寸取库默认尖端比例（0.35 配 4.0 线宽）即可与既有线宽协调。"减少底部留白"这类整体观感调整，先用包围盒量出上下边距的实际差值，再只改比例映射里的一个统一偏移常量（不要逐个挪静态物件），这样 updaters 与静态物件天然一致、相对几何与尺寸全部不变，且可立即用包围盒复核是否裁切。
适用范围：仅 M01 本场景的这两项实例参数（0.35/0.35 尖端尺寸、-0.25 整体偏移）；轴带箭头本身自 2026-11-01 起为全局默认，不推广的是本场景的具体尖端尺寸与偏移量；不改动第 2 节默认偏好与第 4 节 Lyapunov 2D 快照。
置信度 / 状态：已确认（有界）——源码、19 项测试、渲染、重编码、ffprobe 规格、全片解码、成片哈希、起止播放观察、只读包围盒探针、独立源码审核与三帧帧级视觉审核均已实测；边界为：视觉审核只覆盖三个采样时刻（非逐帧/非全片连续），无丢帧统计，无原生播放器目视，不证明数学正确性。
替代旧规则 ID：不替代 M01-20261029-STYLE 的几何/样式参数，也不替代 M01-20261029-HOLDEND 的结尾契约；本条只新增箭头与整体下移两项。README 已同步：§7.11 的轴端点场景坐标按整幅下移后读作 `x = +6.58` / `y = +3.81`（模型坐标仍为 `u = +2.35`、`y = +1.45`），新增 §7.12 记录整幅下移。失效条件：用户要求撤掉箭头、改箭尖尺寸，或恢复原点居中/另调下移量。
```

```text
PHASEPLANE-20261029-DOWNSHIFT / 2026-10-29：
场景与版本：Manims/phase_plane，M02PhasePlane；最终源码 SHA-256 36cc4f639dc0cc72635ba3b2ec0dcf557bdfea83531823c66d2d4822ae9aef7c，测试 SHA-256 6978db31c61e09402c6797a07b3840600af31af90ef82af0952f7b180dd01ee8；成片 phase_plane/m02_phase_plane.mp4，SHA-256 e66fe8f92d953de3ac1d28bdf2d48ce785ab43da09ebc56f4a159f2da54fed90（757829 B / H.264 / yuv420p / 1440×1080 / 30 fps / 435 帧 / 14.500 s / 无音轨）。详细开发与交付记录见 phase_plane/SCENE.md。
用户要求 / 批准状态：用户明确确认只缩小底部留白，图形整体下移 0.30 场景单位，左上公式固定，不再做其它视觉修改；随后要求补开发记录。保留此前已批准的加强样式、14.5 s 无白尾结局、1 s 真实末态定格及无底部进度条。**本场景授权的是 0.30 下移量、左上公式固定与 23 支场箭头保留**；无白尾与无底部进度条自 2026-11-01 起为全局默认。
具体观察：DIAGRAM_DOWN_SHIFT=0.30 仅在 _build_axes 中调用 axes.shift(DOWN * DIAGRAM_DOWN_SHIFT) 一次；轴名经轴端定位，其余图形与动态更新经 axes.c2p 统一映射。系统方程独立 to_corner(UL, buff=0.30)，不随图形移动。按实现阶段像素检查，最低墨迹由 y=967 到 y=1003，底边留白约 113→77 px，方程墨迹包围盒保持 (36,36)–(341,188)，无裁切。为保持“除整体下移外无其它修改”，场箭头判交盒的 bottom/top 同减 0.30，保留原先的 23 支箭头集合；这是一块随图形平移的保留避让区，不应表述为该被省略箭头在下移后仍与固定公式实际重叠。
证据：当前源码 phase_plane/m02_phase_plane.py:60（下移量）、:106–111（14.5 s 时序）、:252–262（线性运动后保留 1 s hold）、:286（统一平移）、:299–307（固定左上公式）、:310–347（保留箭头集合）。最后一次实现阶段运行 /opt/miniconda3/bin/python3 -m pytest phase_plane -q → 12 passed（1.60 s，6 条既有 tip.set_points 弃用警告）；Manim 渲染、ffmpeg 全片解码 exit 0。独立视觉审核 PASS，抽查首段、运动段及末态，确认公式固定、底部有安全留白、无裁切/进度条、末态非白。本次记录阶段只读复核源码、三文件 SHA-256 与 ffprobe 规格；未重跑测试或渲染。
可迁移规则：只要求压缩某侧留白而保留比例和相对布局时，在拥有坐标映射的单一边界施加平移，避免分别挪动轴、静态轨道与 updater；明确哪些固定画幅元素不跟随移动。若要求视觉元素集合不变，保留避让区与实际文字碰撞区的含义须在记录中区分。
适用范围：仅 M02 的 0.30 下移量、左上公式固定及 23 支箭头保留决策；不修改全局默认或其它场景。
置信度 / 状态：实现、测试、渲染和解码证据已记录，独立视觉采样审核通过；不是全片连续目视播放或数学终审。用户要求本轮收束，未提交/推送/Slidev 集成；用户目录改名与其它本地变更保持原样。
替代旧规则 ID：本条替代 PHASEPLANE-20261029-ULHOLD 的成片/源码/测试哈希、原点居中构图与相交避让的当前语义；其 14.5 s、左上公式与无白尾契约继续有效。PHASEPLANE-20261029-EQTYPO 的右上公式、15 s 与白尾仅作历史；此前“未做独立视觉代理审核”不代表本轮状态。当前交付以本条和 phase_plane/SCENE.md 为准。
```

```text
ORIGIN-20261030-CENTER-DERIVATION / 2026-10-30：
场景与版本：origin_reduction/origin_reduction.py，OriginReduction；成片 origin_reduction/origin_reduction.mp4。最新版本只放大点旁 x* 标识：nominal font_size 22→32，坐标对仍 22，方程及关系式 30，右下偏移 (0.24,-0.24) 不变。成片 SHA-256 95c05ea11ff7f7e4861935bbf729d507ea1a1279977e6e7051f8a30fa01a9653；源码 SHA-256 1d063a2470358634da9bd940a1e89e3ef29efb2cb880815caaaced7cc284d635。完整资产指纹与复现入口见 origin_reduction/SCENE.md。
开发会话：OMP session 01a18846-e0f1-77bb-be10-190e93a69938；归档 ~/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-29T15-28-28-913Z_01a18846-e0f1-77bb-be10-190e93a69938.jsonl。已用归档内本次用户请求核对，不以 Rex session 或子代理任务名替代。
用户要求 / 批准状态：明确要求全程居中深色主轴、仅旧轴虚影随坐标纸平移、紧凑等比例构图、LaTeX 轴名、左上两分量各一行且左对齐、持续显示 bar{x}=x-x*、平移过程中保持匹配推导、点旁动态坐标且无引线、x* 标识放大、末帧保留。仅为本片例外；方程底板的遮挡实现属于制作决策，不表述为用户单独批准。
数学与时钟：x*=(2,1)，A=-0.3I+J，初始偏差 (0.6,0.2)，精确解 z(tau)=exp(-0.3tau)R(tau)z0。固定目标 bar{x}=x-x* 与中间显示 w_eta=x-eta*x* 必须区分。屏幕映射唯一为 1.8(x-eta*x*)；固定深色十字表示显示坐标架，旧物理轴虚影、网格及点使用共同映射。0–1.3 s 静；1.3–7.3 s eta 线性 0→1，推导前 4 s 并行、后 2 s 保持，tau=0；7.3–13.3 s tau 线性 0→2.4，速率 0.4；13.3–14.3 s 冻结。保留 72 段完整已走过尾迹，末态非零，不吸附原点。
具体实现与观察：MathTex 基础字形按行内语义匹配，用原生 Transform/FadeIn/FadeOut 的场景局部适配器；bar 为独立横线叠加，不冒称原生 TransformMatchingTex。借鉴 3b1b videos/_2023/moser_reboot/main.py 与 manimlib/animation/transform_matching_parts.py 的匹配思路。读数使用预编译候选字形和固定符号槽；两次局部偏移切换是读数布局移动，不是状态轨迹跳变。递归设置公式 token 的 z-index 高于不透明底板；底板右界让开居中纵轴箭头、左界延至画幅边，避免背景网格留下不对称短线头。
可迁移规则：先区分固定显示坐标架与旧物理轴的像，避免双重平移；同伦参数不得当成物理时钟。公式变换需核对实际中间帧、引入字形的场景归属和阶段清理，不能只验端点；已移出场景的源行会重置几何，叠加 accent 必须跟随当前在场行。带底板的方程必须实查所有 token 层级和轴箭头遮挡。放大标签后重新核对归属及相邻读数，中心偏移和 nominal 字号均不等于墨迹净空；未经核实的净空数字不入指南。
证据：本片源码 construct / _sync_frame / _sync_readouts / _math_row / _MatchingChain 与 README；最新放大版 37 tests OK（1.703 s），真实渲染、ffmpeg crf18/slow 转码与全片 -xerror 解码 exit 0。当前文件实查 H.264 High / yuv420p / 1440×1080 / 30 fps / 429 帧 / 14.300 s / 976664 B / 无音轨。此前并行推导版有独立代码/数学签核、7 个关键帧与 8 个读数切换帧视觉签核；最新字号版 XStarVision 只复核 0、10.3、14.266667 s 三帧，PASS，开场括号与 x* 偏紧但可区分。最新构建未重跑正常速度浏览器播放；QuickTime 打开不等于完整人工播放或视觉验收。本次登记仅核对源码锚点、session 归档、指纹与 ffprobe，未重跑测试、渲染或播放。
适用范围与状态：当前本片实现及有界验证已记录；不是全片逐帧无碰撞证明。主轴居中、显示推导/坐标、字号和偏移仅限本片；无白尾自 2026-11-01 起为全局默认；不放宽其它场景默认无字要求。数学为固定平移，保留全部非线性；本例恰为线性载体，不宣称线性化或稳定性证明。
替代旧约定：本片 r1.2 白尾、深色轴随纸面移走、只在端点显示方程、z 命名、四行折行推导、固定左下读数及两条引线、平移后单独推导/18.3 s 版本均已被用户后续要求取代；当前以本条和本片 README 为准。未来若改变初值、映射、取景、字号或读数槽位，相关布局与采样证据需重新核验。未提交/推送/接入 Slidev，其它窗口工作保留。
```

```text
LTV-20261031-FIELD-BOLD / 2026-10-31：
场景与版本：ltv_counterexample/ltv_counterexample.py，LTVCounterexample；四真实初值 + 32 种子冻结场 + 真粗体点旁坐标 + 逐段背景避让版。源码 SHA-256 04b6a7ef45d147996a145f91d601ea335c79604e72e0fa1f0fa22860d61fa2dc；成片 ltv_counterexample/ltv_counterexample.mp4，SHA-256 1ba685bc49d6fe3b7c9b6a636198b42068ef952556eef3276ee338fe93871818。测试、poster、末帧指纹及命令分别见本片 README §5、§4，演进见 §6。
开发会话：实际父 OMP session 01a18846-e123-774d-a4c9-87630d7b4045；归档 ~/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-29T15-28-28-963Z_01a18846-e123-774d-a4c9-87630d7b4045.jsonl。父会话已核对 header 与本次用户请求（105da9ba，2026-10-31T00:51:58.843Z），不以 Rex 或子代理 ID 代替。
用户要求 / 批准状态：依次要求无进度轨/无白尾、取消表达不清的圆/椭圆并用四个真实初值、LaTeX 轴名和更充实画幅、左上符号系统直接接实时数值矩阵与各点旁坐标（不另列 A/解面板/中央读数）、流动瞬时场再加密、公式放大及轴长不变而纵向范围收紧、最后加强历史/点/真粗体坐标。均为本片明确要求，不表示用户已接受最新成片。本次“做开发记录，记录session id，更新样式指南”明确授权在场景目录之外增量编辑根指南；实现阶段仅改本场景，记录阶段仅改本片 README 与本指南。
数学与时钟：A(t)=[[-1,exp(2t)],[0,-1]]，t=t0+tau、t0=0；x1=exp(-tau)a+exp(2t0)sinh(tau)b，x2=exp(-tau)b，初值 (0,±0.1)、(±0.1,0)。特征值恒为 -1 不保证 LTV 稳定，一般 b≠0 时有增长项；有限片段只展示反例行为，不代替完整证明。静 1.2 s + tau 线性 0→2 的运动 4.5 s + 末态 hold 1.7 s = 7.4 s；状态、历史、矩阵和坐标共用时钟，无吸附。
实例参数与边界：1440×1080 / 30 fps / 4:3；轴半长 6.55/4.91 场景单位，轴名 nominal 42，x 比例 15、y 比例 4.91/0.14，纵向模型范围 ±0.14。公式 nominal 32、数值槽至 54.60；点旁真粗体坐标 25、点半径 0.08、历史线宽 4.8。32 种子按收紧后的纵向范围重采样，亮带周期 0.30、48 分段。各向异性会扭曲屏幕角度与形状；上述名义字号/线宽不是像素测量，数值不升格为其它场景默认。
具体观察与可迁移规则：冻结场为 exp(q A(t))x_s，q 不是物理 tau；亮带相位 q−tau−phase 仅提示冻结场方向。BoldMathTex/BoldDecimalNumber 使用独立 BOLD_GLYPH_MAP，普通/粗体数字及正负号、点、逗号均在首次 wait 前预热；控制多边形周长不度量墨迹面积或粗细，删除无效阈值而不调低放行。当前标签/公式盒外扩 0.06 后，背景采样点、连接弦和亮带实弦共用 Liang–Barsky 判交；保留最长连续段，不跨空隙重连，不加不透明底板，不更改真实轨迹、历史或物理模型。
证据：本片 README §5 记录当前源码的 20 tests passed（91.13 s）、media/bold_clean 冷全渲染、crf18/slow/yuv420p/faststart 转码、全片 -xerror 解码 exit 0；ffprobe 为 1440×1080@30 / 222 帧 / 7.4 s / 1092919 B / H.264 / yuv420p / 无音轨。正常速度 headless 浏览器 0→7.4 s，ended=true、error=null、墙钟 7408.9 ms。源码审核 PASS（含连接弦避让），七帧 000/036/070/103/150/171/221 视觉 PASS；数学审核结合源码与 103/221 确认修改仅影响背景。父会话本次重核五项指纹与 README §5 一致；本条是既有证据登记，未重跑测试、渲染或播放。
适用范围 / 置信度 / 状态：当前实现及上述有界验证已记录；无全片人工目视、零丢帧或逐帧无碰撞结论，QuickTime 已打开不等于人工验收，三路 PASS 不等于用户接受。只沉淀时间语义、字形缓存与逐段避让方法；本片文字、各向异性和具体参数不放宽其它场景约定；无白尾自 2026-11-01 起为全局默认。未改源码/测试/媒体/设计稿/其它场景/全局配置，未操作 git branch/index/stash/commit/push，未接入 Slidev。
替代旧约定 / 失效条件：仅本片 r1.2 的六起点、初始圆/椭圆、错误自治对照、稳定子空间叠层、无公式读数及白尾等旧选择被用户后续要求取代，旧 r1.2 文件不改写，其哈希/审核不作为当前证据。当前以本条和本片 README 为准；若模型、时钟、映射、标签/公式布局或背景绘制改变，相关证据需重新核验，不据此修改其它场景。
```

```text
M03-20261031-THREEPASS-BOLD / 2026-10-31：
场景与版本：continuous_dependence/m03_continuous_dependence.py，M03ContinuousDependence；最终三遍、无组间白场、满画幅网格、真粗体版。源码 SHA-256 b9e1c72056d937b500c06eeace3729fe38dea606cb883b9632d122ea0798461d；成片 m03_continuous_dependence.mp4，SHA-256 54a25e46b461c794b77888a8f8dea86d673f26ae6432d68c4588a34a2a3cbcb9。完整指纹、复现命令与演进见 `PROGRESS.md`（§ continuous_dependence/DEV_NOTES.md）、SCENE.md。
开发会话：父 OMP session 01a187b4-e925-7646-9af3-4cde313315e9；归档 ~/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-29T12-49-02-757Z_01a187b4-e925-7646-9af3-4cde313315e9.jsonl。已由 PI_SESSION_FILE、session header 及用户记录请求 5b0a6620（2026-10-31T00:54:42.223Z）核对，不以子代理 ID 代替。
用户要求 / 批准状态：先只读审查，后明确授权执行并重新组织数学叙事；新增第三组、左上方程/实时值、数学轴名、点旁 y(τ)/z(τ)、更密且铺满画面的网格、粗线与大号真粗体；取消底部时间轨、白尾及组间白场。用户明确不走更长实际轨道、不移动坐标纸。仅为本片授权，非最终成片主观验收。
数学与时钟：dot x=(0.2I+J)x，y0=(1,0)，T=4，epsilon=0.4，delta=0.2exp(-0.8)，u=(1,1)/sqrt(2)；三个初值差分别 delta*u、2delta*u/3、delta*u/3。同一 τ 的连接线比较当前状态；窗末误差 0.2、0.4/3、0.2/3。样例不是全初值证明，连续依赖不是稳定性。每遍运动 3.5 s，速率 8/7；A/B/C 从影片 0/5.2/9.9 s 开始，各自重置 τ，无倒放或补间物理运动；13.9–14.6 s 保留 C 终态，全片 438 帧无白场。
实例参数：白底 1440×1080、4:3、30 fps，固定原点居中、各向同性 MODEL_SCALE=2.2，网格步长 0.5 模型单位；左上面板净空裁网格，不铺白板掩盖曲线。真粗体模板统一覆盖方程/读数/随动标签/轴名，名义字号 39/36/39/44；轴 2.9、参考轨 4.0、扰动轨 4.2、误差线 3.6、容差圆 2.8、引线 1.8（均源码 stroke_width，不冒充像素线宽）。两实心点半径 0.026 场景单位，保留 C 开场真实中心距约 6.59 px；不为可读性挪动点。
具体观察与可迁移规则：文字放大后须重新检查有限轴、容差圆、已走轨迹、互标签、面板及画幅，不只检查两个标签互不相交；同色短引线维持点归属，跨轴换侧属于排版移动而非状态跳变。实际圆–矩形净距与外接正方形判交含义不同；修正判据需说明而不以调低阈值放行。判交回归应包括平行线穿框的独立几何反例，不能只让同一 helper 自证。取消白场须同步时长、对象复位、边界帧与文档；无白帧硬切不等于物理轨迹连续。
证据：最后实现阶段 38 tests OK（15.665 s）、禁用缓存渲染（9 个动画）及全片 ffmpeg -xerror 解码成功；独立代码评审 M03BoldReview PASS。本次记录重新核对源码/测试/配置/视频指纹与 ffprobe：885006 字节、H.264、1440×1080、30 fps、438 帧、14.600 s、仅视频无音轨。此前当前哈希 headless 浏览器自然播放 ended=true、error=null、dropped=3；不是零丢帧或原生播放器全片人工目视。实现者抽查帧 1/80/120/297/315/390/437，主控另看 3.33 s；当前独立视觉代理两次因限流未执行，不能继承旧哈希视觉 PASS。本次文档记录未重跑测试、渲染或播放。
适用范围 / 置信度 / 状态：当前 M03 实现与有界证据；采样净空、全帧非白、自然播放、代码 PASS 不等于全片无碰撞、当前数学终审或用户教学效果验收。未提交/推送/Slidev 集成；本次只写开发记录、README 入口与根指南，不改源码、测试、媒体或其它场景。
替代旧约定 / 失效条件：本片早期三同色点、delta/流像圆、单遍 11 s、右上读数、有限范围整数网格、无字及白场收束均被用户后续要求取代；旧版本哈希和审核保留历史范围。当前 T=4、固定容差和数学真实性继续有效。改动模型、时间、映射、字号/线宽或标签排版后重新核验，不据此修改其它场景默认。
```

```text
STYLE-20261101-UNIFIED-FRAME / 2026-11-01：
场景与版本：跨场景规范与 docs/math-targets-20261029/r1.2 全部设计稿（8 份逐片/簇稿、共享语法、样张说明、README、首轮索引、diff）；本轮只改文档，不改源码、媒体、样张资产，不渲染、不测试、不提交推送。
用户要求 / 批准状态：用户 2026-11-01 明确要求——所有新的画面统一：无底部时间进度条；有坐标网格背景（参考本指南）；轴有箭头延伸到画面边缘并尽量填满画面；无结尾空白画面。并要求写入全部 r1.2 设计与本指南，r1.2 各稿注明实现前先读本指南；本轮只改文档。
具体观察：r1.2 原以「无字时间轨 + 白帧硬复位」为共享语法，与本要求直接冲突，故在共享文件与各片稿就地改写，而非追加覆盖声明：底部时间轨条款整体取消（内部时钟 / t0 / τ 保留）；各片白帧尾段并入末态 hold，总时长与运动段不变（M01 14 s、M02 15 s、M04 12 s、M05 7.4 s、M06 9.3 s、M07 17 s，均按原稿秒点）；M03 原本已无白尾，仅补轴端箭头与网格口径；M09 的轮间白帧标为组间切换、片尾白帧删除；M14 原依赖底部多 t0 进度轨，其可见一致性表达标为待重新设计/复核，禁止只删条即宣称实现。样张 SVG/PNG 未修改，样张说明与索引降级为历史构图参考（其底部时间轨、无网格、轴不到边与现行规范冲突）。
证据：本轮仅文档改动；未运行 build/lint/test/formatter，未渲染、未审片。r1.2 各稿顶部的 2026-11-01 标注与共享文件 §2/§3 为本轮规范落点；各场景历史渲染记录（哈希、帧数、审核结论）保持原文事实，未回写。
可迁移规则：统一画面要求变更时，先改共享语法与根指南的规范条款，再在各稿就地清理旧条款，并在 README/索引/diff 同步来源状态；取消片尾白帧用「并入末态 hold」保持总时长与运动段，不延长物理时间；取消可见时间轨不等于取消时钟；依赖被删元素表达数学一致性的片子（如 M14）必须重新设计可见表达并复核。
适用范围：全局默认（新拍与重制画面）；各场景已有的文字例外、缩放、配色、各向异性与组间编辑切换保留，不因本条扩大。
置信度 / 状态：用户要求已明确登记；仅文档落实，未实现、未渲染、未验证。失效条件：用户另行要求恢复底部时间轨或白帧收束，或改变网格/轴箭头统一规范。
```
```text
M11-20261102-GRID / 2026-11-02：
场景与版本：Manims/local_exponential_stability，LocalExponentialStability 相平面网格版；源码 SHA-256 809b07124b3d45784153aa0e5bc8f15881ec79ce58981c29dc5695dd05a3d8ac，测试 SHA-256 f35d720c9cd87d2d9d2ec02279e5874bb4d464f6e6e8070c9ae6917beda86a73；成片 local_exponential_stability.mp4 SHA-256 ec82a8a0c67557c1ce8a54e0884c2871b3b64e38f3cf0693a20b509b8c713165（1920×1080 / 30 fps / 267 帧 / 8.9 s，H.264 High / yuv420p / 无音轨）；预览 SHA-256 d45513b4c3a1543ea8634ac2ea491f2d28ae62e6e6f9054cedbc43715b78c77b；距离片未改（afde8ea42929557a6e16a42b6a50f9416a3826a47aa94e107d3fecb25fbdcf1f）；完整指纹、复现命令与验证范围见 local_exponential_stability/SCENE.md §11/§12。
开发会话：同 SCENE.md §12 第一条（ID/归档路径/条目 368d168a）。
用户要求 / 批准状态：用户要求给稳定性相平面片加满幅低对比网格，并随后要求“记录进展、session id，更新样式指南”——本条授权记录阶段在场景目录之外增量编辑根指南（与 LTV 条目先例口径一致）；实现阶段仅改本场景。仅为本片授权；用户教学效果验收未做。
具体观察与可迁移规则（四条，对应 evidence 的四个新事实）：(1) 网格端点的等距量化：`floor` 取整会留出小于一格距的端带，竖线满高可令四边仍有墨迹但横线族不到顶/底；验收按族逐像素计数。(2) `VGroup` 包围盒假通过：一族格线可撑满整族 bbox，使边界断言对另一族失效；逐族断言 + 像素墨迹计数。(3) 编码色彩平化：#E4E9EC 2 px 细线在 yuv420p 4:2:0 下呈中性 (240,240,240)、对比 ~6%；色彩规格以源码/无损渲染为准，视觉验收以编码后像素为准，不在编码后追色相。(4) 静态背景网格只构造一次、不入 updater，z 置于全部运动对象与标签之下；无固定面板时不得发明面板裁切；多渲染对比以确定性图层为基准（场线层跨渲染有轻微差异，属本次观察）。
证据：19 passed / 20.01 s；×3 全解码 exit 0；单片正常速率播放自然结束 8.9 s；审查代理链 M11GridReview/M11Readme/M11FinalReadmeRecheck/M11FinalVision/M11GridVision 及各自范围声明；本次记录阶段只写两份文档，未重跑测试/渲染/解码。
适用范围 / 置信度 / 状态：仅本片实例与 2026-11-01 统一网格条款在本簇的实测落地；M03 等其它满幅网格实例不受影响；§9/§10 历史（无网格版）不予回写；无用户验收结论。未提交/推送/Slidev 集成。
替代旧约定 / 失效条件：M11 此前无网格相平面成片（§10 哈希）与审查不作本轮证据；若改变格距、颜色、层级、映射或轴/标签布局，网格几何与验收证据需重新核验。
```

## 令牌 vs 范围

| 类别 | 归属 | 内容 |
| --- | --- | --- |
| 全局令牌 | `utils.py`（跨场景唯一来源） | `ExportParams`/`SceneExport`、`apply_export`/`apply_scene_export`/`load_export`/`scene_export`、`render_command`/`encode_command`/`export_video`/`stack_videos`、`PAPER`/`AXIS_INK`/`MAGENTA`/`SLATE`/`PHASE_FIELD`/`PHASE_GRID`/`STABILITY_GRID`、`H264_SLOW`、`bold_tex_template`、像素与画幅预设（`P1440_1080_30`、`FRAME_WIDE_4_3`、`FRAME_CLASSIC` 等） |
| 场景自有范围 | 各场景源码常量（按片校准） | 轴线宽 2.2–4.0、状态点半径 .035–.16、字号 24–56、箭头尺寸 .17–.35（指示范围，存在具名例外；均为源码 `stroke_width`/场景单位，不冒充编码后像素测量） |

规则：**点必须实心/不透明；轴比网格粗、比强调元素细**。全局令牌只沉淀跨片契约，场景范围数值不升格为全局标准；新增/调整渲染契约写进场景目录的 `export.py`（`EXPORTS = {"<Class>": SceneExport(...)}`，交付与预览各一份 `ExportParams`，含像素、fps、画幅、背景、编码方式 `copy`/`streamcopy`/`reencode` 与 `H264_SLOW` 等编码选项），场景模块调用 `film_utils.apply_scene_export(Path(__file__), "<Class>")`，再在 `render_takes.py` 的 `TAKES` 里加 `Take("<name>", "<dir>", "<Class>")`；场景模块不再直接赋值 `config.pixel_*`/`frame_rate`/`video_encoder_options`。

## 交付检查清单

1. 预览渲染（`<take>` 取自 `python3 -B tools/render_takes.py --list`；参数来自 `<dir>/export.py` 的 `SceneExport.preview`）：
   ```bash
   python3 -B tools/render_takes.py --only <take> --preview
   ```
2. 预览交付校验（含全片解码）：
   ```bash
   python3 -B tools/check_delivery.py <preview-mp4> --export <dir>/export.py --scene <Class> --preview --decode
   ```
3. 人工审看分镜与数学签字（storyboard/数学契约核对，不以自动化校验代替）。
4. 正式渲染（输出到 `<out-dir>/<take>/<entry.output>`，默认 `/tmp/render-takes`）；要覆盖场景目录里的正式交付文件时加 `--deliver`：
   ```bash
   python3 -B tools/render_takes.py --only <take>
   python3 -B tools/render_takes.py --only <take> --deliver
   ```
5. 正式交付校验（`--export`/`--scene` 指向该片 `export.py` 的 `SceneExport` 交付参数；`--decode` 做全片 `ffmpeg -xerror`）：
   ```bash
   python3 -B tools/check_delivery.py <final-mp4> --export <dir>/export.py --scene <Class> --decode
   ```
6. 需要粘贴 SCENE.md 表格行时追加 `--readme-block`：
   ```bash
   python3 -B tools/check_delivery.py <final-mp4> --export <dir>/export.py --scene <Class> --readme-block
   ```
7. 注册一致性检查（`Take` ↔ `export.py`、场景类覆盖、输出路径唯一、无场景模块直接赋值 `config` 导出字段）：
   ```bash
   python3 -B tools/check_registry.py
   ```

注意：`ExportParams.frame` 是场景单位下的画幅契约，编码文件不携带该信息、无法从视频反查；`check_delivery.py` 只验证像素与帧率，画幅靠 `--export`/`--scene` 选中的 `SceneExport` 声明。
