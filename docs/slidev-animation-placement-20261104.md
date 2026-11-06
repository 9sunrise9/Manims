# 新增动画清单与 Slidev 落页规划

日期：2026-11-04。状态：**规划稿，尚未实施课件接入，不代表用户验收成片**。

## 1. 范围与核对口径

- Manims：`/Users/firstblood/Documents/Code.nosync/Manims`。
- 课件：`/Users/firstblood/Documents/Code.nosync/Nonlinear_course/slidev`。
- 当前 `git worktree list --porcelain` 仅登记 Manims 当前工作目录；保留 `feat/math-targets-m01-m03`、`feat/math-targets-m04-m07`、`feat/math-targets-m09-m14` 三条同提交分支。**不能据此核实用户所称两个旧 worktree 的独立路径或逐片归属**。本文按这些 M 编号实际落盘的目录全量盘点，不以分支名重复计数，不把 `Nonlinear_course-lyapunov-level-effects` 擅认成本轮动画 worktree。
- 扫描非归档生产源码得到 28 个 Scene 类；其中本轮 M01–M07、M09、M11、M13、M14 为 **11 个主题、13 个 Scene、14 个根部正式 MP4**。其余 15 个 Scene 属较早资产，边界见 §7。
- 14 个正式 MP4 均在本轮重新核对 SHA-256、`ffprobe`，并以 `ffmpeg -v error -xerror -i FILE -f null -` 完整解码：**14/14 exit 0，stderr 为空**。未重新渲染、未跑测试、未新增视觉或数学签核；README 历史检查只按其原有范围引用。
- 用当前安装的 `@slidev/parser` 解析全部 11 套课件。**页码为当前 Markdown 对应的 Slidev 页号，含现有封面/空页，不是旧设计稿页号、PDF 印刷页码或插页后页码**。新增页用“当前 pX 后”定位。
- 当前 15 处 MP4 引用、14 个不同相对资源路径，**没有一处引用或哈希匹配这批新片**。不能把旧课件中的稳定性动画当作本轮已接入。

## 2. 完整资产清单

以下路径均相对 Manims 根目录。预览、渲染缓存、抽帧、同内容重复输出不计正式独立资产；所有正式片均为 30 fps。

| 编号 | 正式文件 | 尺寸 | 时长 | 教学内容 / 使用决策 |
|---|---|---|---|---|
| M01 | `hysteresis/m01_hysteresis.mp4` | 1440×1080 | 14.0 s | 滞环记忆：同一输入不唯一决定输出；主片 |
| M02 | `phase_plane/m02_phase_plane.mp4` | 1440×1080 | 14.5 s | 保守 Duffing 的状态、真实方向场、相轨迹；主片 |
| M03 | `continuous_dependence/m03_continuous_dependence.mp4` | 1440×1080 | 14.6 s | 三遍固定有限窗，只缩小初值误差；主片 |
| M04 | `origin_reduction/origin_reduction.mp4` | 1440×1080 | 14.3 s | 非零平衡点固定平移到原点；主片 |
| M05 | `ltv_counterexample/ltv_counterexample.mp4` | 1440×1080 | 7.4 s | 逐时特征值均为 −1，LTV 系统仍不稳定；主片 |
| M06 | `equilibrium_constant/equilibrium_constant.mp4` | 1440×1080 | 8.8 s | 时变向量场中的同一个常值平衡点；无运动轨迹；主片 |
| M07 | `moving_reference/moving_reference.mp4` | 1440×1080 | 20.5 s | 移动参考真解经误差坐标变为零平衡；主片 |
| M09 | `instability/instability.mp4` | 1440×1080 | 20.1 s | 三个越来越小的初值最终离开同一 ε 邻域；主片 |
| M11-a | `local_exponential_stability/local_exponential_stability.mp4` | 1920×1080 | 8.9 s | 局部指数估计、真实流像、比较包络及 r=1 周期反例；主片 |
| M11-b | `local_exponential_stability/local_exponential_distance.mp4` | 1920×1080 | 8.9 s | 同一第三初值的真实半径与固定指数上界；与 M11-a 同页同步 |
| M13-a | `global_exponential_stability/global_exponential_stability.mp4` | 1920×1440 | 13.0 s | 多半径初值相平面；合成片上半部源片，默认不另插重复页 |
| M13-b | `global_exponential_stability/exponential_distance_comparison.mp4` | 1920×720 | 13.0 s | 同一远端初值的真实范数下降；合成片下半部源片，默认不另插重复页 |
| M13-c | `global_exponential_stability/global_exponential_stability_composite.mp4` | 1920×2160 | 13.0 s | 保留已制作的上下结构；本轮 M13 首选课堂播放资产 |
| M14 | `uniform_stability/uniform_stability.mp4` | 1920×1080 | 19.1 s | 时变保守 Duffing、共同 δ、两个真实启动时刻；主片 |

**计数解释**：M11 两片是同一模型的两种视图；M13 两支源片已在合成片中出现。14 个 MP4 不等于 14 个主题；本方案只安排 **11 处首选落页**。

## 3. 首选落页总表

三种方式严格区分：**A 替换原有图片**；**B 原有文字配图**（保留命题，增加动画区，可适度重排）；**C 新增页面**。每个主题只选一种首选，不默认到处重复播放。

| 动画 | 课件文件 / 课题 | 当前页或插入锚点 | 方式 | 具体落页动作 |
|---|---|---|---|---|
| M01 滞环 | `Lecture1` / 第〇章·绪论 | **p35「0.4 其他特性」** | **A 替换原图** | 替换 `./figures/hysteresis.png` 所在图片区；保留 Hard nonlinearity 三条原文；图注点出“同一 u=0，两种历史对应两种输出” |
| M02 相平面 | `SMC` / 第四章·相平面与滑模变结构控制 | **p24「4.1 相平面」** | **B 原文字配图** | 保留“相平面/相轨迹”定义，旁置 Duffing 动画；注明这是独立教学示例，不是后续线性质量弹簧例的同一模型 |
| M03 连续依赖 | `Lecture2_3` / 第一章·自治系统稳定性 | **p14「1.1 例：解对初值的连续依赖性」后** | **C 新增页面** | 新页“有限窗连续依赖：三遍同窗对照”；保留原定义页，视频页只讲固定 T、共同 ε、越来越小的初值偏移 |
| M04 原点归约 | `Lecture2_3` / 第一章 | **p25「1.3 有关平衡点的讨论」后** | **C 新增页面** | 新页“原点归约：平移不是线性化”；大画幅播放坐标纸、方程和读数同步平移，不挤进原 remark |
| M05 LTV 反例 | `Lecture4` / 第二章·非自治系统的稳定性 | **p11「2.1 非自治系统的例子」** | **B 原文字配图** | 原矩阵和解与动画逐项一致，重排为公式/结论与视频两栏；修正“所有 x₁ 都趋 +∞”的笼统句子 |
| M06 常值平衡点 | `Lecture4` / 第二章 | **p13「2.1 平衡点」** | **B 原文字配图** | 保留 f(t,x*)=0 对所有 t 的定义，配“场在变、同一个 x* 不动”的视频；不要讲成点在趋近平衡点 |
| M07 移动参考 | `Lecture4` / 第二章 | **p14「2.1 关于平衡点的讨论」后** | **C 新增页面** | 新页“移动参考解与误差系统的零平衡”；用大画幅展示 y、ȳ、x=y−ȳ(t)，对应原推导的 −ȳ̇ 项；原 p15 归纳页保留 |
| M09 不稳定 | `Lecture2_3` / 第一章 | **p91「1.7 不稳定性的判定」** | **B 原文字配图** | 不稳定量词定义与三次越界重播并列；保留“只要求存在逃离初值”的说明；不得称为该页下一页判据定理的证明 |
| M11 局部指数 | `Lecture2_3` / 第一章 | **p30「1.4 指数稳定性」后** | **C 新增页面** | 新页“局部指数稳定：相轨迹与指数上界”；M11-a、M11-b 并排同步；用页内短句说明局部盘 c=0.5、r=1 周期反例 |
| M13 全局指数 | `Lecture4` / 第二章 | **p21「2.1 稳定性定义」后** | **C 新增页面** | 新页“全局指数稳定：共同常数覆盖全部初值”；使用 M13-c 原合成片，不裁切、不拉伸；须有原生全屏查看入口，并修正前页量词 |
| M14 一致稳定 | `Lecture4` / 第二章 | **p22「2.1 稳定性概念中的一致性」后** | **C 新增页面** | 新页“同一个 δ(ε) 适用于所有 t₀”；播放当前 Duffing 版，课件外部标明共同 ε/δ、A/B 启动时刻及样本非证明 |

### 3.1 为什么有些不放在旧设计稿的页上

- M02 原设计还指向 `Lecture1 p69「0.7 相平面方法」`。该页是方法概览；**本方案优先放在 SMC p24 的正式定义页**，与动画的“状态—场—轨迹”内容更贴近。绪论 p69 可文字提示后续演示，不默认重复嵌入。
- M09 不直接塞进已有稳定视频的 `Lecture2_3 p26`，也不与 `Lecture4 p18` 稳定/不稳定一句话并挤。`Lecture2_3 p91` 已完整陈述不稳定量词和“存在而非所有”，适合首次正式配图；其它页仅作交叉引用。
- M11 放在自治系统的指数稳定定义后。当前模型确实自治，不能因为参数里有播放时间就称为“真正的时变系统”。`Lecture4 p20` 需要复用时只作回顾引用，不默认再播放一遍。
- M13 在非自治章作为“自治系统是特殊情形”的 GES 例子，不能宣称其运动画面本身展示了 t₀ 依赖；当前模型不显含 t。

### 3.2 页面增量与插页顺序

**1 处 A + 4 处 B + 6 处 C = 11 处首选落页**。只有 C 增加页数。

| 课件 | 修改现有页 | 新页插入锚点（均为修改前页码） | 页数变化 |
|---|---|---|---|
| Lecture1 | p35：M01 | 无 | 74 → 74 |
| SMC | p24：M02 | 无 | 131 → 131 |
| Lecture2_3 | p91：M09；p14 最小措辞修正 | p14 后 M03；p25 后 M04；p30 后 M11 | 144 → 147 |
| Lecture4 | p11：M05；p13：M06；p21 最小量词修正 | p14 后 M07；p21 后 M13；p22 后 M14 | 108 → 111 |

实施时使用标题与源行锚点定位，按每套课件从后向前插入，最后重新解析页码；不要把本表的当前页码当成修改后的固定页号。以上页数是假定仅采用本规划六张新增页的预期值，并非已构建结果。

## 4. 教学语义与最小正文适配

### M01–M07

- **M01**：跳变不是连续斜坡，也不是无记忆继电器；两次 u=0 的不同输出体现输入历史。
- **M02**：动画为 `u'=v, v'=-u-u³` 的保守 Duffing；不是 SMC p26 的 `x₂'=−(k/m)x₁`。只说明相轨迹与真实场相切，不声称有限几条轨线穷尽系统全部行为。
- **M03**：当前为不稳定扩张旋转在固定 T=4 内的连续依赖示例；有限窗连续依赖不等于稳定，更不是混沌示例。原 p14 末句“t₁ 趋无穷时连续依赖不复成立”应改为“随窗长增加，维持同一误差要求的 δ 可能趋零；有限窗连续依赖不因此失效，不能据此推出无限时间窗上的统一误差控制”。
- **M04**：固定平移 `x̄=x−x*`，不是 Jacobian 线性近似。平移展示期物理时钟冻结，完成后继续真实运动；页内无需重抄视频全部推导。
- **M05**：课件与视频矩阵同为 `[[-1,e^(2t)],[0,-1]]`。原 p11 末句改为“存在任意小初值产生无界解，因此原点不稳定；并非每条解都发散”。稳定子空间 `x₂(0)=0` 的解趋零；其它解的 x₁ 依 x₂(0) 符号趋 ±∞。背景冻结场不是非自治物质轨迹；本片有已声明的非等比显示，不从屏幕角度推断模型距离。
- **M06**：点在时间中保持同一位置；四个十字是场采样位置，不是初值/运动状态。与 M07 的移动参考严格分开。
- **M07**：必须保留 `ẋ=g(t,x+ȳ(t))−ȳ̇(t)`；ȳ 为原系统真解时 x≡0 才是新平衡。播放**完整 20.5 s**，不截在 9 s 坐标变换终点，须让学生看到变换后的真实运动。

### M09 / M11 / M13 / M14

- **M09**：ε*=0.8 固定，三次初值半径 0.20/0.10/0.05；越小越晚离开，但仍离开。有限样本不是“对所有 δ”的证明；解析范数增长律承担推论。两次组间白场为剪辑切换，不是片尾故障；按需点击播放而非无限循环。
- **M11**：同一模型的两片共用时钟，实际距离来自第三初值 r₀=0.46；固定参考为 `0.46e^(−0.6τ)`。相图的 `0.5e^(−0.6τ)` 是整个初值盘的比较包络，不要与单条距离基线混淆。c=0.5 是选定估计盘，**不是吸引域边界**；r=1 周期轨道证明该例不全局吸引。两支 `<video>` 不能仅靠各自 autoplay 就声称同步：统一开始/重播/暂停，并验证实际时差；不要求重做视频文件。
- **M13**：顶片共同估计率 λ=0.15；下片画的是半径 6 初值的**实际**范数 `6e^(−0.3τ)`，不是比较基线。末态约 0.854，非零。原 p21 应把“∀x₀∃k,λ”改成“∃与 x₀、t₀ 无关的共同 k,λ，对∀x₀、∀t₀、∀t≥t₀成立”。有限多半径样本不证明全局量词，解析流给出证明。
- **M14**：当前是 `x'=−a(t)y, y'=a(t)(x+2x³), a(t)=1+0.35sin t`，守恒能量导出与 t₀ 无关的 δ(ε)。画面 ε=1、δ=0.75，A 为 .50@t₀=0，B 为 .65@t₀=π/2；它们同时改变振幅，不能把轨迹差异全部归因 t₀。B 可离开 δ 圆而仍在 ε 圆内，δ 是初态邻域、不是声明的不变盘；此片稳定但不吸引，不可拿来配 UAS/GUAS 定义。共同 δ 的全称结论来自能量界，不是两个样本。

## 5. 接入前必须保留的版本与可读性边界

这里是实施验收条件，不表示本轮已做视觉验收或授权返工。

1. **M13 竖版是主要版面风险。** 合成片 8:9，不是 16:9。等比按幻灯片内容区高度容纳时，会变窄且两侧留白，视频内数字/标签显著缩小；独立页也不能自动保证可读。先按当前原片独立页 + 原生全屏入口验实际投影/浏览器字号。若仍不可读，再请用户决定是否允许用两支源片重排为横版教学页；不得先裁切、拉伸或改动已批准的上下结构。
2. **M11 两片并排有标签缩小风险。** 同页只留短标题/一句局部条件，其余解说放讲稿；保留每片全屏入口，核对圆/标签及距离上界可辨。如果并排无法读清，再讨论拆成相邻两页，当前六张新页的统计不含这一备选。
3. **M07 当前最终记录已补齐。** `moving_reference/README.md:940–1005` 记录当前 e72edd4d… 的代码、数学、视觉 PASS 及播放；不能继续引用早期“最终复核缺失”的历史状态。仍披露旧幽灵轴在约 4.2 s 的一帧箭尖隐藏和小线段残留；固定新轴不受影响。
4. **M14 不采用旧审查子会话作为现状。** 当前正式片 SHA 为 452f7b12…，不是旧纯旋转，也不是更早 Duffing 哈希。README:88–90 仍明确最终小改后独立 reviewer 重审受额度阻断；不宣称当前哈希独立 reviewer 最终 PASS。
5. **风格差异如实保留。** M14、M13 当前 README 明示无坐标网格；M11 距离片也未加网格，而 M11 相图片已加。不能统称全部片已符合统一网格规范；本次规划不擅自补网格或改视频。实施发布前记录保留现版的决定，需返工则另行授权。
6. **播放与导出**：沿用现有 SlidevVideo，`object-fit: contain`，不拉伸；控制条、进入页重置、离页暂停、`preload="metadata"`；按需完整播放而非默认无限循环。PDF 使用当前正式片的代表性静帧，不把浏览器偶然暂停帧当固定海报；不删除旧图片，静态输出仍可复用。
7. 不给视频额外增加标题/字幕/模型公式；必要的解释放 Slidev 正文或讲稿。课件原文需要修正的仅 §4 明确列出的三处语义冲突，非全课重写。

## 6. 编号缺口不是漏盘点

| 编号 | 当前状态 | 本轮规划处置 |
|---|---|---|
| M08 稳定 | 设计要求仅复用旧稳定片；现有 Lecture2_3 p26 已引用 `lyapunov_stability_epsilon_delta.mp4` | 保留，非本轮新片 |
| M10 局部 AS | 现有 p28 有旧片；新数学合同的模型 E 尚未补齐，followups §2 明确不能把旧模型当合格新覆盖 | 保留旧教学位；本轮不冒称模型 E 已交付 |
| M12 GAS | 现有 p37 为阻尼 Duffing 自治核；非自治 `x'=−x/(1+t)` 尚列下一波 | 保留旧片，不冒充真正时变 GAS/非一致反例 |
| M15 UAS | 仅设计；非归档生产源码扫描未见对应 Scene，也未找到对应正式片 | 不占本轮新页；未来目标 Lecture4 当前 p23 |
| M16 GUAS | 仅设计；未见对应 Scene/正式片 | 不占本轮新页；未来目标 Lecture4 当前 p24 |

依据：`docs/math-targets-20261029/r1.2/m08_16_definition_cluster/设计稿.md:14–49`、`docs/math-targets-20261029/next-wave-followups-20261031.md:6–30`；均与当前源码盘点对照，不把设计清单当成片清单。

## 7. 较早资产边界：不混算成这轮新增

非归档生产源码除上述13个 Scene，另外15个 Scene 的主题如下。这里只核对课程引用位置，不重新认证这些旧视频与当前源文件一致。

| 较早主题 | 当前课件引用 / 边界 |
|---|---|
| 极限环吸引 | Lecture1 p58 |
| Lorenz 混沌 | Lecture1 p62、p63；Lecture2_3 p4 |
| Lyapunov ε–δ 稳定 | Lecture2_3 p26 |
| 局部渐近稳定旧片 | Lecture2_3 p28 |
| 全局渐近稳定 Duffing | Lecture2_3 p37 |
| Lyapunov 二维几何 | Lecture2_3 p47 |
| Lyapunov 三维水平面 | Lecture2_3 p49 |
| 全局稳定而非吸引 | Lecture2_3 p59 |
| 自治系统三维坐标变换 | Lecture7 p79 |
| Lie 括号四步运动 | Lecture7 p95 |
| 二维坐标扭曲 / 二维闭环线性化 / 三维闭环线性化 | Lecture9 p9 / p10 / p80（3个 Scene） |
| tangent_bundle | 有较早源码/MP4，但本次解析无现有视频引用；不计本轮，若另纳入可对接 Lecture7 p54「6.4 向量场」 |
| involutivity | 有较早源码/MP4，但本次解析无现有视频引用；不计本轮，若另纳入可对接 Lecture7 p108「6.9 对合分布」 |

`achieve/` 归档动画、缓存、预览倒放等未混入本轮。对两个旧 worktree 的精确逐片归属未做无证据断言。

## 8. 可复核锚点与实施边界

| 课件页 | 当前源行（slides.md） |
|---|---|
| Lecture1 p35 | 673–699；待替图片引用 L684 |
| SMC p24 | 473–499 |
| Lecture2_3 p14 / p25 / p30 / p91 | 370–388 / 652–679 / 931–951 / 2368–2386 |
| Lecture4 p11 / p13 / p14 / p21 / p22 | 234–253 / 269–286 / 287–307 / 426–451 / 452–471 |

当前资产合同：各主题 README；重点版本为 `local_exponential_stability/README.md:286–333`、`global_exponential_stability/README.md:144–162`、`moving_reference/README.md:940–1005`、`uniform_stability/README.md:1–102`。

本轮原始核对工件：`local://current-slide-pages-20261104.json`、`local://current-embedded-videos-20261104.json`、`local://animation-inventory-20261104.json`、`local://animation-decode-20261104.json`。这是会话工件指针，非需发布的课件资源路径。

本轮仅生成本规划；未复制视频、未修改 Slidev、未构建 HTML/PDF、未提交/推送，也未对成片作新的视觉/数学/用户验收。

### 正式资产 SHA-256（本轮实测）

```text
c9a8c4c178335b929f9a76c1f8210c5b9653d10273199b407ac3eac517cef2a5  hysteresis/m01_hysteresis.mp4
74a0330984e4e15d8aa7722340de5098982093c602cdb27b70cda907e0510a14  phase_plane/m02_phase_plane.mp4
dbedc2b8cd24b5b9bf46e75f06b352ad41d8bba17532db121ff818b7d2d0b002  continuous_dependence/m03_continuous_dependence.mp4
d69bdfea9de3773d00f1f0dd3ef94130d64b6dfd7d0b64a9697f1c629f348e3c  origin_reduction/origin_reduction.mp4
12d99a818d6730d72b94ff2ac7d86066be1b0af22c611677af7a7b5be8c95e48  ltv_counterexample/ltv_counterexample.mp4
66edd76e672b7119bb721a3ebcf3f45202d424e7443e6f38a492b284bdb6b31c  equilibrium_constant/equilibrium_constant.mp4
e72edd4d790bdce6defb2ab58735136d4fe511e63fcabe7b4e912d7c8c4a5a1d  moving_reference/moving_reference.mp4
7c24751e9601fd2768547643203f95817312dad01730ec1ed7bfe5eb26a6b243  instability/instability.mp4
ec82a8a0c67557c1ce8a54e0884c2871b3b64e38f3cf0693a20b509b8c713165  local_exponential_stability/local_exponential_stability.mp4
afde8ea42929557a6e16a42b6a50f9416a3826a47aa94e107d3fecb25fbdcf1f  local_exponential_stability/local_exponential_distance.mp4
e781f850d6b943b30263b053df9bf99dbb3cc5125a33c0cb2ae6e725e3a2ef4b  global_exponential_stability/global_exponential_stability.mp4
88b2d7ff7ddcc037c6c443c8aa836420bd302f910a7c88df39123188e9f44758  global_exponential_stability/exponential_distance_comparison.mp4
c109558d3c72ecc5e8db40d3f8aa49b455b9b51f2ec137f3f56e2751eabd2e55  global_exponential_stability/global_exponential_stability_composite.mp4
452f7b12a4434dea1b880da3526664dde32dd86ecb3076be3c847702183a92b6  uniform_stability/uniform_stability.mp4
```
