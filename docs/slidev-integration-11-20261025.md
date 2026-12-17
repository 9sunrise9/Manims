# Slidev 动画集成记录（白底场景，选择已修正）— 2026-10-25

课件仓库：`~/Documents/Code.nosync/Nonlinear_course/slidev`
动画源仓库：`~/Documents/Code.nosync/Manims`

本记录只描述**课件侧**的集成结果。Manims 源仓库的动画模型与源码未被本工作线修改。

状态（2026-10-25）：白底方案已完成。四份课件构建通过，17 个页面浏览器实测完成，
13 段视频均验证实际播放；10 个本轮修改页面的独立视觉复核全部 PASS。
黑底动画已整体归档至 `achieve/`；1,180 个文件的大小与 SHA-256 独立复核全部一致。

## 0. 选择修正（覆盖首轮"11 场景 / 13 页、含 3 页黑底"的方案）

首轮集成曾新增 3 页黑底旧教学片段（原 `Manims/lyapunov/LyapunovDefinition`、
`…/AsymptoticStability`、`…/LyapunovLevelSets`）。这些成片的画布为黑底，与
"所有嵌入动画必须是白底"的要求冲突，因此**这 3 页连同其课件内 MP4 副本已删除**，
对应内容并入课件原有的白底定义/说明页。

- **课件侧没有任何黑底引用**：四份 decks 的 13 处视频嵌入（本轮已统一为 `<SlidevVideo>` + `<source>`）全部指向白底成片；
  课件源、构建配置与导出脚本中都不出现黑底场景名，也不出现 `achieve/` 路径。
- 下文的 `achieve/lyapunov/…` 只是**历史来源说明**。归档工作线已把 **9 个黑底主题目录**整体
  移入 `Manims/achieve/`（一层，原名不改，目录内相对路径不变），并另行归档 manim-slides
  slide set：`achieve/backstepping`、`feedback_linearization`、`io_stability`、`lasalle_invariance`、
  `lie_geometry`、`lyapunov`、`phase_plane`、`smc_reaching`、`statistics`，加上
  `achieve/slides` 与 `achieve/slides_assets`（以及 `slides.html`）。归档附
  `achieve/move-manifest.csv`、`achieve/background-audit.json` 与联系表；
  主代理独立复核了 1180 条归档记录的 SHA-256 与字节数，失配 0；归档 reviewer 与 vision 均 PASS。
  这些路径都不是课件素材：`achieve/lyapunov/LyapunovDefinition/LyapunovDefinition.mp4`、
  `…/AsymptoticStability/AsymptoticStability.mp4`、`…/LyapunovLevelSets/LyapunovLevelSets.mp4`
  与 `achieve/lyapunov/lyapunov_stability.py` 均不应再被引用。
- `docs/legacy-lyapunov-corrections.md` 作为当时的源码修正历史记录保持原样，但它修正的两个
  黑底成片已不参与课件；其数学修正结论仅对已归档文件有效。LyapunovLevelSets 的黑底成片
  从未被修正，其"固定同心圆 + 径向直线"的取景与本次采用的白色 `lyapunov_2d` 模型
  （螺旋线 + 单条动态边界）不同，因此该页正文不能沿用旧画法描述。

### 当前实际改动页数（相对 git HEAD 基线）

- **Lecture2_3：净 +3 页**（141 → 144）。这三个标题是白底场景页：p37 全局渐近稳定 Duffing、
  p49 三维 Lyapunov 水平面、p59 全局稳定但非渐近 Duffing。另改写 4 个既存页：p26、p28、p47
  改引用课件本地 `animations/`（其中 p26 原副本还是 20 s 旧版，已换新），p29 吸收一阶对比要点。
- **Lecture1：页数不变**（74 → 74），改写 2 页的图注/正文（p58、p62、p59 各加一段）；
  视频文件本身未替换，只核对 SHA 后确认已是最新成片。
- **Lecture7：+3 页**（123 → 126，p78、p79、p95）；**Lecture9：+4 页**（99 → 103，p9、p10、p79、p80）。
  这两个讲次本轮无改动，5 个页面全是白底，保持先前状态。

**中途加过又撤掉的黑底页**：首轮曾新增 3 页黑底成片（旧 p27 量词与示意、旧 p30 一阶对比、
旧 p47 等值圆与径向直线）。这 3 页从未进入 git HEAD，本轮已删除，因此不计入净增量；
它们是"存在过又移除"，不是"相对基线的删除"。

因此本轮的净结果是：**新增 10 个白底页**（L2_3 3 + L7 3 + L9 4，来自 8 个场景，其中两个
三维场景各含模型页 + 视频页），**改写 6 个既存页**（L2_3 p26/p28/p29/p47、L1 p58/p62，
另 L1 p59 加一段），**删除 3 个仅存在于中途预览的黑底页**。课件共嵌入 **13 段视频**
（L2_3 6、L7 2、L9 3、L1 2）。先前文档里的"11 个新场景 / 13 页"表述不再适用。

## 1. 源文件 → 课件内文件 → 页码（`@slidev/parser@52.15.0` 解析）

### 1.1 新增页（10 页 / 8 个场景，白底）

| 场景 | Manims 源 | 课件内文件 | 页码 | 页面标题 |
|------|-----------|------------|------|----------|
| GlobalAsymptoticStability | `stability_definition/global_asymptotic_stability/videos/global_asymptotic_stability/1080p30/GlobalAsymptoticStability.mp4` | `Lecture2_3/animations/global_asymptotic_stability_duffing.mp4` | Lecture2_3 **p37** | 1.4 全局渐近稳定：阻尼 Duffing 振子（六初值运行） |
| LyapunovLevelSurface3D | `lyapunov_level_surface_3d/media/videos/LyapunovLevelSurface3D.mp4` | `Lecture2_3/animations/lyapunov_level_surface_3d.mp4` | Lecture2_3 **p49** | 1.5 三维 Lyapunov 水平面：当前水平面与不变的子水平集 |
| GlobalStability | `stability_definition/global_stability/videos/global_stability/1080p30/GlobalStability.mp4` | `Lecture2_3/animations/global_stability_duffing_gamma0.mp4` | Lecture2_3 **p59** | 1.5 全局稳定但非渐近：保守 Duffing 振子 |
| AutonomousCoordinateLinearization3D | `autonomous_coordinate_linearization_3d/media/videos/AutonomousCoordinateLinearization3D.mp4` | `Lecture7/animations/autonomous_coordinate_linearization_3d.mp4` | Lecture7 **p78** / **p79** | 6.6 自治坐标线性化：模型 / 轨迹与网格形变 |
| LieBracketFourStepMotion | `Lie_bracket_four_step_motion/lie_bracket_four_step_motion.mp4` | `Lecture7/animations/lie_bracket_four_step.mp4` | Lecture7 **p95** | 6.8 李括号的四步流动 |
| FeedbackLinearizationWarp | `feedback_linearization_warp/FeedbackLinearizationWarp/feedback_linearization_warp.mp4` | `Lecture9/animations/feedback_linearization_warp.mp4` | Lecture9 **p9** | 8.1 反馈线性化的坐标拧曲（外环 v = 0，不做镇定） |
| FeedbackLinearizationClosedLoop | `feedback_linearization_closed_loop/FeedbackLinearizationClosedLoop/feedback_linearization_closed_loop.mp4` | `Lecture9/animations/feedback_linearization_closed_loop.mp4` | Lecture9 **p10** | 8.1 反馈线性化闭环（线性阻尼） |
| FeedbackLinearization3DClosedLoop | `feedback_linearization_3d/FeedbackLinearization3DClosedLoop/1080p30/FeedbackLinearization3DClosedLoop.mp4` | `Lecture9/animations/feedback_linearization_3d_closed_loop.mp4` | Lecture9 **p79** / **p80** | 8.3 补充例：三维反馈线性化（模型 / 轨迹） |

> 注（2026-12-17 结构整理）：表中 `videos/`、`FeedbackLinearizationWarp/`、`FeedbackLinearizationClosedLoop/`、`FeedbackLinearization3DClosedLoop/1080p30/` 路径已整理到各动画目录根部的成片文件（`stability_definition/global_*/<dir>.mp4`、`feedback_linearization_{warp,closed_loop}/<dir>.mp4`、`feedback_linearization_3d/FeedbackLinearization3DClosedLoop.mp4`）；表体保留原记录。

### 1.2 既存页：改为引用 Manims 的**白色成熟成片**（3 页）

课件原先通过 `Lecture2_3/figures/`（指向 `latex/Lecture2、3/figures` 的符号链接）引用这三段视频。
为满足"课件内媒体放在 `animations/`、不复用符号链接目录"的要求，现复制到课件本地 `animations/` 并改为本地引用。

| 场景 | Manims 源 | 课件内文件 | 页码 | 说明 |
|------|-----------|------------|------|------|
| lyapunov_stability（稳定性示意） | `stability_definition/lyapunov_stability/lyapunov_stability_animation.mp4`（1440×1080、30 fps、27 s） | `Lecture2_3/animations/lyapunov_stability_epsilon_delta.mp4` | Lecture2_3 **p26** | **视频版本已更新**：原 `figures` 副本是 20 s 旧版（2,085,025 B），与 Manims 当前 27 s 成片不同；已换为当前版本并补齐量词说明 |
| lyapunov_asymptotic_local | `stability_definition/asymptotic_local/lyapunov_asymptotic_local.mp4` | `Lecture2_3/animations/lyapunov_asymptotic_local.mp4` | Lecture2_3 **p28** | 字节与 `figures` 旧副本相同，仅移动引用位置；正文补模型与 δ/ε 数值 |
| lyapunov_2d | `Lyapunov_surface/lyapunov_2d.mp4` | `Lecture2_3/animations/lyapunov_2d.mp4` | Lecture2_3 **p47** | 字节与 `figures` 旧副本相同；**正文按实际模型重写**（见 §2） |

被删除的黑底页原先占用的位置：p27（LyapunovDefinition 量词页）、p30（一阶对比页）、p47（等值圆与径向直线页）。

### 1.3 Lecture1 的两处既存嵌入（核对，未替换文件）

| 场景 | Manims 源 | 课件内文件 | 页码 | 结论 |
|------|-----------|------------|------|------|
| limit_cycle_attraction | `limit_cycle_attraction/limit_cycle_attraction.mp4` | `Lecture1/figures/limit_cycle_attraction.mp4` | Lecture1 **p58** | 哈希一致，位置合适；仅补归一化参数与能量导数说明 |
| chaos_lorenz | `chaos_lorenz/LorenzChaos.mp4` | `Lecture1/figures/lorenz_chaos.mp4` | Lecture1 **p62** | 哈希一致，位置合适（紧跟 p61 的 Lorenz 模型页）；正文初值与成片不一致，已改正。**2026-10-29 画布改纯白并重渲，当前哈希见 §8；本行记的是当轮核对状态** |

### 1.4 成片校验（SHA-256，实测）

```
5bbf742a5aa8553f827b29f1f858b6fe1bdd647de3c2bb7c4e549de92f054ca7  Lecture2_3/animations/lyapunov_stability_epsilon_delta.mp4
07ff83d6b516f9434da0db5453ca489bb49031d28b98dc256ae7f56b6454a41c  Lecture2_3/animations/lyapunov_asymptotic_local.mp4
d6a98c711ab696c8a184920b1328213cf9f7c6d9fb93873ce2c30f2689db7baa  Lecture2_3/animations/lyapunov_2d.mp4
7cc8c00d553970ff005ecb96d0957ecfd88626f6a5e01b9e77086444066dd751  Lecture2_3/animations/global_asymptotic_stability_duffing.mp4
ac0d05236becb14bf22ae33a9c7e00f5fc8f30e8e1eb8b5fcee6e9e3d3d369e6  Lecture2_3/animations/lyapunov_level_surface_3d.mp4
d48295a01e59c6e25ac2eb630ebf47d48ca48adeffae36faae05826f6ba962f1  Lecture2_3/animations/global_stability_duffing_gamma0.mp4
9216c6f42f128e95ed3d6f3e969928f5fc195376ebff6dbd76967189a890b694  Lecture7/animations/autonomous_coordinate_linearization_3d.mp4
85535178256fdfc7d0a9436539679d0f2c5b27349d512b36e8d1bbd6d769ca32  Lecture7/animations/lie_bracket_four_step.mp4
c15576014f581884441d85306257cbdcfe3a810d592103a27f4dedd1793d6f56  Lecture9/animations/feedback_linearization_warp.mp4
7721d97d4374afbe1d732b51e49f5ebbcc5153bc4d513ecd8e4674f2de807433  Lecture9/animations/feedback_linearization_closed_loop.mp4
c4f4dc9712d7bab611e10275a8fd99bc98a9c585f58a9c9a1f22f8bfa8e85973  Lecture9/animations/feedback_linearization_3d_closed_loop.mp4
9b6cc0434cea73eeb22d9497be041c3518e17aff1643346743c434f79c507b9c  Lecture1/figures/limit_cycle_attraction.mp4
c2a7bfa197c0f499db08f54ac7885b23f18c5b5821e5eb4c16240074a5d47bd3  Lecture1/figures/lorenz_chaos.mp4
c2a7bfa197c0f499db08f54ac7885b23f18c5b5821e5eb4c16240074a5d47bd3  Lecture2_3/animations/lorenz_chaos.mp4
```

源 ↔ 目标逐对一致（`lyapunov_stability_epsilon_delta.mp4`、`lyapunov_asymptotic_local.mp4`、
`lyapunov_2d.mp4` 与各自 Manims 源相同；其余以先前记录的最终成片为准）。

`lorenz_chaos.mp4` 的两项已按 2026-10-29 纯白重渲更新为当前值；该文件此前的暖白版哈希为
`30e5e981c6d2b449a422882c3b23eaa304c0a441d272fae0c6f20a1cfa0e8fd6`（613,316 B），保留为历史记录。
其余各行仍为当轮实测值，未改动。

已从课件删除的 3 个黑底副本：
`lyapunov_definition_epsilon_delta.mp4`（旧 SHA `fd4da1be…`）、
`asymptotic_stability_comparison.mp4`（旧 SHA `b5af25c2…`）、
`lyapunov_level_sets_dotx_minus_x.mp4`（旧 SHA `397a5376…`）。
Manims 侧对应文件已由归档工作线整体移入 `achieve/lyapunov/`（历史位置，非课件素材）；
本工作线只删除课件内的这 3 个副本，未删除或改动任何 Manims 文件。

### 1.5 白底核验方法（13 段视频全部实测）

对每段视频按 `ffmpeg -vf "fps=1/2,scale=1:1"` 取**整帧**平均灰度（不是采样单像素），
取全片最小值与均值：

| 视频 | 整帧最低均值 | 全片均值 |
|---|---|---|
| `limit_cycle_attraction.mp4` | 255 | 255.0 |
| `lorenz_chaos.mp4`（2026-10-29 前的暖白版） | 237 | 246.8 |
| `global_asymptotic_stability_duffing.mp4` | 255 | 255.0 |
| `global_stability_duffing_gamma0.mp4` | 255 | 255.0 |
| `lyapunov_2d.mp4` | 249 | 249.9 |
| `lyapunov_asymptotic_local.mp4` | 254 | 255.0 |
| `lyapunov_level_surface_3d.mp4` | 248 | 254.1 |
| `lyapunov_stability_epsilon_delta.mp4` | 253 | 253.6 |
| `autonomous_coordinate_linearization_3d.mp4` | 255 | 255.0 |
| `lie_bracket_four_step.mp4` | 255 | 255.0 |
| `feedback_linearization_warp.mp4` | 255 | 255.0 |
| `feedback_linearization_closed_loop.mp4` | 255 | 255.0 |
| `feedback_linearization_3d_closed_loop.mp4` | 255 | 255.0 |

全部 ≥237/255，说明没有任何黑底画布或黑底片头（黑底成片整帧均值在 5–10/255 量级）。
另外逐段检查 t=0 s 的第 0 帧：12 段为 253–255，`lyapunov_level_surface_3d.mp4` 为 248
（该帧已含浅色坐标面）。`lorenz_chaos.mp4` 在 2026-10-29 之前使用暖白 `#F7F6F2` 画布，故当时整帧均值略低；
该文件此后已改为纯白 `#FFFFFF` 并重渲，本表数值属**旧版本**，不是最新核验（最新核验见 §8）。
按像素采样（`scale=8:6`）也会看到 143–254 的最低值，那些是图中的深色轨迹线与坐标轴，不是画布。

## 2. 页面所陈述的数学

- **p26 稳定性（白底示意）**：定义块保持原式 $\forall\varepsilon>0\ \exists\delta(\varepsilon)>0:\ \|x(0)\|<\delta\Rightarrow\|x(t)\|<\varepsilon\ \forall t>0$；正文只加一句「$\delta$ 依赖 $\varepsilon$，且结论须对全部 $t>0$ 成立」。成片 $\dot x_1=x_2$、$\dot x_2=-x_1-3x_1^3$，$\delta=0.65<\varepsilon=0.85$，初值 $\|x(0)\|\approx0.600$；图注改用纯 Unicode（δ、ε、‖·‖、≈），不含 `$`。
- **p28 渐进稳定性**：可见正文两行——第一行「辅助坐标 $(u,v)$ 的极径 $r=\sqrt{u^2+v^2}$（**非** $\lVert x\rVert$）」，第二行「径向模型 $\dot r=-r^3(r-1)(r-2)$；$\delta=0.60$、$\varepsilon=1.30$ 按画面 $x$ 计」；图注 A 项给出 $\lVert x(0)\rVert<\delta$ 收敛到原点，B 项给出 δ 外趋于 $r=2$ 的外侧极限环。完整模型（$\dot\theta=3r^2/(1+r^2)$、$r$ 的三个平衡点 0/1/2、可逆映射 $x_1=1.25u+0.10v^2/(1+v^2)$、$x_2=0.74v$、A/B 初值范数、B 不构成反例的理由）放入该页 speaker note（`<!-- -->`），未占用版面。图注同样为纯 Unicode。
- **p29 渐进稳定性说明**：吸收被删"一阶对比"页的唯一实质内容——$\dot x=-1.5x$（渐近稳定）、$\dot x=0$（稳定）、$\dot x=x$（不稳定）；该内容改由正文公式承载，不再需要一段黑底成片。
- **p37 全局渐近稳定**：γ=1 阻尼 Duffing，Ḣ=−p²；严格 Lyapunov 函数 $W=H+\tfrac12qp+\tfrac14q^2$，$\dot W\le-\tfrac12W$ ⇒ 全局渐近稳定（不宣称全局指数稳定）；六初值同步运行，终点范数 < 3×10⁻⁴ 落在原点标记半径内；**渐近收敛 ≠ 有限时间到达**。
- **p47 定理的解释与说明 1（白底螺旋）**：$\dot x_1=-0.14x_1-0.85x_2$、$\dot x_2=0.85x_1-0.14x_2$，$V=x_1^2+x_2^2$，$\dot V=-0.28V<0$ ⇒ 螺旋轨迹。画面只有**一条**随状态移动的显示边界（半径 $\|x(t)\|+0.22$），它不是固定等值圆；定理依赖的是固定的子水平集 $\{V\le c_0\}$。旧黑底页"固定同心圆 + 径向直线"的描述已彻底移除。
- **p49 三维水平面**：$\dot x=Ax$，$A=\mathrm{diag}(-0.1,-0.2,-0.3)$，$V=x^{\mathsf T}Px$，$P=\mathrm{diag}(4,2,1)$，$\dot V<0$（$x\ne0$）；区分**当前水平面**（随状态收缩，非不变集）与**子水平集**（固定前向不变）。
- **p59 全局稳定但非渐近**：γ=0 保守 Duffing，Ḣ≡0，$\|z(t)\|\le\alpha(\|z_0\|)$，$\alpha(r)=\sqrt{r^2+1.5r^4}\in K_\infty$；非零初值沿正能级周期运动 ⇒ 全局一致稳定但非渐近稳定。
- **Lecture7 p78/p79、p95，Lecture9 p9/p10/p79/p80**：数学与页面内容未改动（与先前记录 §3 相同）。
- **Lecture1 p58**：只保留一行「动画取归一化参数 $m=k=1$、$2c=1$」，不重复归一化后的完整系统。
- **Lecture1 p59**：能量导数的定量说明在本页，且**不再出现任何范数单调断言**。归一化 $m=k=1$、$2c=1$ 下取 $E=\tfrac12(x^2+\dot x^2)$，$\dot E=-\dot x^2(x^2-1)$；于是 $|x|>1\Rightarrow\dot E\le0$、$|x|<1\Rightarrow\dot E\ge0$（两式在 $\dot x=0$ 时取等号），并保留「$(x=\pm1,\dot x=0)$ 不是平衡点」。原「系统消耗/产生能量 ⇒ $\lVert x\rVert$ 减小/增大」的 `aligned` 块已删除，因为它与 $\dot E$ 的结论矛盾（能量导数符号不蕴含状态范数单调）；末句为「$\dot E$ 的符号只反映瞬时收支：既不能证明极限环存在，也不表示范数单调」。原先与公式重复的能量导数"注意"段已合并，同一事实不再出现两次。
- **Lecture1 p62**：$\sigma=10$、$R=28$、$B=8/3$；两套初值**分区标注**而不改数值——左栏标题「教材数值算例：」保留 $10^{-4}$ 一组，右栏以「右侧成片：」引出成片实际使用的 $(1,2,3)$ 与 $(1.5,2,3)$（差 $0.5$），页面不再出现"初值只差 $10^{-4}$ 即对应成片"的歧义；视频 `max-height: 180px` 以留出页脚净空。

### 2.1 数学表述修正（2026-10-25 交付后审计，已重建复核）

事后独立核查发现三处用户可见的矛盾/歧义，已直接改源文件：

1. **Lecture1 p59**：原 `aligned` 块写「$x$ 较大 ⇒ 耗散 ⇒ $\lVert x\rVert$ 减小 / $x$ 较小 ⇒ 注入 ⇒ $\lVert x\rVert$ 增大」，
   与本页后来补的 $\dot E$ 说明冲突（$\dot E$ 的符号只约束能量，不约束状态范数；且 $x$ 的"较大/较小"未界定）。
   现整块改为精确表述：$E=\tfrac12(x^2+\dot x^2)$、$\dot E=-\dot x^2(x^2-1)$，
   $|x|>1\Rightarrow\dot E\le0$、$|x|<1\Rightarrow\dot E\ge0$（$\dot x=0$ 时取等），保留 $\pm1$、$\dot x=0$ 非平衡点；
   全文不再有任何 $\lVert x\rVert$ 单调性断言。重复的"注意"段已合并。
   末句同样做过一次修正：中间版本写过「$E$ 不单调 ⇒ 周期振荡（极限环）」，这仍是无效推断——
   $\dot E$ 的分区符号只说明瞬时注入/耗散，既不能证明极限环存在，也不给出其吸引性。
   最终改为「$\dot E$ 的符号只反映瞬时收支：既不能证明极限环存在，也不表示范数单调」，
   本页不再从能量导数推出周期轨或极限环；该方程的极限环存在性在 p58 作为已知结论陈述（并配成片），不由 p59 的能量收支论证。
2. **Lecture2_3 p28**：可见正文原写「成片模型为 $\dot r=\dots$」而 $r$ 未定义，易被读成 $\lVert x\rVert$ 的动力学。
   源文件 `stability_definition/asymptotic_local/lyapunov_asymptotic_local.py:9-28` 表明 $r=\sqrt{u^2+v^2}$ 是**辅助坐标** $(u,v)$ 的极径，
   画面状态为 $x_1=1.25u+0.10v^2/(1+v^2)$、$x_2=0.74v$。正文现分两行显式写出：第一行「辅助坐标 $(u,v)$ 的极径 $r=\sqrt{u^2+v^2}$（**非** $\lVert x\rVert$）」，
   第二行「径向模型 $\dot r=-r^3(r-1)(r-2)$；$\delta=0.60$、$\varepsilon=1.30$ 按画面 $x$ 计」。图注 B 项补「趋于 $r=2$ 的外侧极限环」。
   完整映射与初值范数仍只在 speaker note（`<!-- -->`）中，未占用版面。
3. **Lecture1 p62**：教材 $10^{-4}$ 算例与成片 $0.5$ 初值原混在同一段叙述中。现左栏首行加「教材数值算例：」、右栏首行改为「右侧成片：」，
   **初值数值未改**，也不再有任何"成片用 $10^{-4}$"的歧义。

以上三处只改 Markdown 正文/公式、图注与 speaker note：未替换视频、未改动画模型、未改字号或全局主题，页数不变
（Lecture1 74、Lecture2_3 144）。最终 Lecture1、Lecture2_3 重建均退出 0；浏览器重新加载精确页号后更新了 p59、p62、p28 三张截图，KaTeX 报错 0、无页脚越界。
独立源码/数学复核 PASS，三页独立视觉复核全部 PASS；辅助坐标到画面坐标的完整映射保留在讲者备注，正文明确极径不是画面状态范数。
`exports/white-animation-integration-20261025` 与 `docs/slidev-white-previews/` 现均已同步这些最终修正。

## 3. 页面版式约定

- **播放策略（2026-10-26 用户最新指示，覆盖先前的"手动播放、播到结尾即停"，以及随后一版的原生 `<video>` 方案）**：
  全部 13 个视频改用 Slidev 内置组件 `<SlidevVideo>` 承载，属性统一为
  `controls autoplay loop muted playsinline preload="metadata" autoreset="slide"`。
  语义分三层：**进入页面 → 自动播放**（`autoplay`，静音 `muted` 满足浏览器自动播放策略）；
  **离开页面 → 暂停**（并请求复位：`autoreset="slide"` 在离开本页时把 `currentTime` 归零）；
  **返回页面 → 重新从头播放**（该页 `<video>` 若已被卸载，返回时新建的实例本身就从 0 开始，组件再 `play()`，
  所以每次回到该页都从头播；详见 §5 生命周期实测条目）。
  片内 `loop` 仍然生效（播放到结尾自动回卷），`controls` 保留原生控制条以便手动暂停/拖动。
  覆盖范围为 Lecture1 p58/p62、Lecture2_3 p26/p28/p37/p47/p49/p59、Lecture7 p79/p95、
  Lecture9 p9/p10/p80 共 13 处。`src` 值、`class`、`style`、页面结构与页数均未改动。
  实现细节（已实测）：`SlidevVideo` 的根元素就是单个 `<video>`，因此 `loop`/`muted`/`playsinline`/
  `preload`/`class`/`style` 按 Vue 属性透传规则落到该 `<video>` 上，原有 `.anim-video video`、
  `.anim-wide video`、`.def-video__el`（含 `<style scoped>`）选择器继续命中；
  但相对路径 `src` 写在**组件标签**上不会被 Vite 的资源转换处理（会保留原字符串、构建后 404），
  所以视频地址改为组件内的 `<source src="…" />` 子元素——该子元素是原生标签，仍走正常的资源哈希管线。
  播放策略的副作用是：`autoplay` 不再作为原生属性出现（它是组件 prop，组件改为在进入页面时调用 `play()`）；
  `loop`/`playsinline`/`preload` 仍是真实 DOM 属性；`muted` 由 Vue 写成 DOM 属性（`el.muted = true`），
  因此 `outerHTML` 里看不到 `muted` 特性，但 `video.muted === true` 成立——判断静音状态要看属性值，不要 grep HTML。
- 视频高度用幻灯坐标显式上限 `max-height: 300px`（`object-fit: contain`），不使用 vh。
- 图注一律不含 `$` 数学定界符，避免原生 HTML 把 `$` 原样渲染（`anim-caption` 已逐条校验）。
- Lecture7 与 Lecture9 的三维页沿用整幅宽版式 `.anim-wide`；Lecture2_3 的三维水平面页是双栏版式，
  不需要 `.anim-wide`，其无用规则已从该 deck 的全局样式块中删除。
- 未改动全局主题与正文字号。

## 4. 导出物

- 旧导出树 `slidev/exports/v3-html` 与 `slidev/exports/v3-pdf` **保持原样未动**（规范导出仍归主代理）。
- `slidev/exports/animation-integration-11-20261025` 是**修正前**快照，作为历史保留：其中
  `Lecture2_3/assets/` 仍留有已删除黑底场景的 hash 资源
  （`asymptotic_stability_comparison-DgyZl1IJ.mp4`、`lyapunov_definition_epsilon_delta-BpJneoiU.mp4`、
  `lyapunov_level_sets_dotx_minus_x-XQwmKpTe.mp4`）与被其引用的旧 `md-*.js`。
  Vite 增量构建不清理孤立 hash 资源，所以**不能在该目录上增量重建**。
- 本轮正式预览构建输出到**全新目录**
  `slidev/exports/white-animation-integration-20261025`（四份 decks 全量构建，退出码均为 0），
  预览服务端口 **3052**。该目录实测只有 **13 个 MP4**，且**不含**任何黑底场景文件名或编译引用
  （对 `lyapunov_definition_epsilon_delta`、`asymptotic_stability_comparison`、
  `lyapunov_level_sets_dotx_minus_x` 做递归 grep，命中为 0）。

### 4.1 构建产物 13 段 MP4 的 SHA-256（与课件副本逐一致）

```
5bbf742a…54ca7  Lecture2_3/assets/lyapunov_stability_epsilon_delta-BnYfD7NS.mp4
07ff83d6…4a41c  Lecture2_3/assets/lyapunov_asymptotic_local-Bi_9RJ2e.mp4
d6a98c71…db7baa Lecture2_3/assets/lyapunov_2d-BUJDoSkz.mp4
7cc8c00d…dd751  Lecture2_3/assets/global_asymptotic_stability_duffing-D4EVXKSf.mp4
ac0d0523…369e6  Lecture2_3/assets/lyapunov_level_surface_3d-lelNROKK.mp4
d48295a0…62f1   Lecture2_3/assets/global_stability_duffing_gamma0-F2NHmxwf.mp4
9216c6f4…0b694  Lecture7/assets/autonomous_coordinate_linearization_3d-BH9oWzHl.mp4
85535178…9ca32  Lecture7/assets/lie_bracket_four_step-Ck-8Jaw9.mp4
c1557601…d6f56  Lecture9/assets/feedback_linearization_warp-TPcSqMuM.mp4
7721d97d…074333 Lecture9/assets/feedback_linearization_closed_loop-CC5UUCcK.mp4
c4f4dc97…85973  Lecture9/assets/feedback_linearization_3d_closed_loop-B57Btn7s.mp4
9b6cc043…7b9c   Lecture1/assets/limit_cycle_attraction-CTYtFZwW.mp4
30e5e981…0e8fd6 Lecture1/assets/lorenz_chaos-DxVarDja.mp4
```

上表为 2026-10-25 那轮导出的构建产物，`lorenz_chaos` 一行（`30e5e981…0e8fd6`）对应**旧暖白成片**，
因此该行与当前课件副本已不再一致——课件副本已于 2026-10-29 改为纯白重渲（见 §8）。
其余各行未变，仍与课件副本逐一致；该轮（2026-10-25）未重建导出树，2026-10-29 的重建结果见 §8。

## 5. 校验状态（已实测）

- **源码层**：四份 decks 全部通过 `@slidev/parser@52.15.0` 解析——Lecture1 74、
  Lecture2_3 144、Lecture7 126、Lecture9 103（基线依次 74 / 141 / 123 / 99），页数账见 §0。
- **结构校验**（脚本逐页）：每页 `<div>` 开闭平衡；13 处 `<video>` 目标文件全部存在；
  `anim-caption` 与 `def-video__caption` 两类图注**均无 `$`**（p26/p28 已改纯 Unicode，
  reviewer 指出的 raw-`$` 位置在结构上已不存在）。
- **引用完整性**：已删除的 3 个黑底文件名在课件源中不再出现；全新构建产物中亦为 0 命中。
- **白底**：见 §1.5，13 段视频逐段实测（整帧均值 237–255/255）。
- **构建**：四份 decks 全量构建退出码全 0，输出 `exports/white-animation-integration-20261025`；
  产物 MP4 数量恰为 13，哈希与 §4.1 一致。
- **浏览器实测**（17 个实际页面，端口 3052）：13 段视频 `play()` 后 `currentTime` 均推进；
  媒体错误 0、KaTeX 报错 0、正文裸 `$` 0、公式与视频矩形相交 0。
  页面截图见 `docs/slidev-white-previews/`（17 张，详见 §6）。
- **排版收敛（第二轮，针对烟雾报告 `/tmp/manims-white-page-smoke.json`）**：

  | 页 | 首轮问题 | 处置 |
  |---|---|---|
  | Lecture1 p58 | 新增段落溢出页底 37 px | 删掉归一化系统与能量导数整段，只留一行参数；能量导数说明移到 p59 |
  | Lecture1 p62 | 视频下沿距页边仅 4.8 px（落在页脚 22 px 内） | 初值两式合并为一条 `aligned`，说明压到两行，视频 `max-height: 210px` |
  | Lecture2_3 p26 | 量词重述段落溢出 42 px | 换成一句量词说明；图注改纯 Unicode |
  | Lecture2_3 p28 | 模型段落溢出 63 px | 只留一句模型 + δ/ε + 可逆坐标映射提示；完整极坐标模型与 A/B 细节移入 speaker note |

  未新增页面，未改字号或全局主题。**图注改纯 Unicode 的修正已在浏览器实测中通过**
  （0 个正文裸 `$`，两页图注正常渲染）。
- **排版收敛（第三轮，针对独立视觉复核的 4 项用户可见问题）**：

  | 页 | 视觉复核问题 | 处置 |
  |---|---|---|
  | Lecture1 p58 | 原式 $m\ddot x+2c(x^2-1)\dot x+kx=0,\ m,c,k>0$ 整行越出文本列、压到白底视频上 | 在 `=0` 处拆成两个 display 块：第一块只放方程，第二块单独一行 `m,\ c,\ k>0`（同字号，未缩放） |
  | Lecture1 p62 | 右栏比左栏高，右栏底部图注与跨整幅的 display 结论行重叠 | 左栏初值由 `aligned` 改为两条列表项（不再越列）；右栏视频降到 `max-height: 180px`；结论 display 行保留在列容器之外，右栏不再压到它 |
  | Lecture2_3 p26 | 末句在页脚 0 px 处留下孤字「立」 | 换成更短的一句「$\delta$ 可依赖 $\varepsilon$；条件须始终成立。」，不再换行、不再贴页脚 |
  | Lecture2_3 p28 | display 公式后新行以「，」开头 | 第一轮把逗号改成句号，但句号又被换行带到了下一行行首；**最终改为句号彻底删除**，模型与下一句之间只用 `<br>` 分隔，不再有任何行首标点 |

  其余 6 页与全部白底素材维持 PASS。未新增场景或页面，未改字号与全局主题。
- **第四轮（针对第三轮复核的 1 项残余）**：有界视觉复核对 L1 p58、L1 p62、L2_3 p26 三项给 PASS；
  L2_3 p28 仍报"句号落在下一行行首"。原因是句号紧跟在行内公式之后，换行点正好落在句号前。
  处置：删除模型与「取 δ=0.60…」之间的全部标点，改用 `<br>` 硬换行，使下一行以「取」开头。
  模型本身与后续句子内容未改，未新增段落外边距。
- **最终状态**：Lecture2_3 已完成最终重建（退出码 0），并从重新加载的页面重截 `Lecture2_3-28.png`。独立视觉复核确认下一行以「取」开头、无行首句号或逗号、无页脚碰撞，结论 PASS。本轮 10 个修改页面全部通过视觉复核；17 张截图中本次变化的四张已更新为最终版本。
- **循环播放最终复核（2026-10-26，Vite preview 端口 3053）**：13 个真实课件页面均直接使用原始 HTTP MP4 地址；
  未替换 `src`、未使用 blob、未修改视频或课件。每段均在 `seeked` 后记录近片尾位置，再记录回到片头以及继续向前播放，
  `controls`/`autoplay`/`loop`/`muted` 全部为真、`srcUnchanged` 为真、`paused` 为假、媒体错误为 0。
  例如 Lecture1 p58：40.200958 s（seeked）→40.805782 s（片尾附近）→0.000133 s（回卷）→0.122431 s（继续播放）。
  证据：`/tmp/manims-loop-range-verification.json`，13/13 通过。本次采用近片尾跳转验证，未逐段等待完整时长自然播完。
- **预览服务器根因与旧证据范围**：端口 3052 的 Python 服务对 `Range: bytes=0-15` 返回 200、完整文件长度，
  无 `Accept-Ranges`/`Content-Range`，浏览器 `seekable=[0,0]`，不能据此判断 Slidev 不支持循环或重置了播放位置。
  同一导出目录改由现有 Vite preview 提供后返回 206、`Accept-Ranges: bytes`、`Content-Range: bytes 0-15/3068064`，
  浏览器可定位范围恢复为完整时长。HTTP 证据：`/tmp/manims-http-range-evidence.json`。
  早期 `before=0` 的记录只证明起播，不能证明回环；随后 blob 记录只覆盖同字节媒体的原生循环，不代表原地址验证；
  二者均不再作为最终验收依据，以本次未替换地址的实测为准。
- **Slidev 支持调研（2026-10-26，本轮已据此改造）**：HTML 的 `loop` 属性控制播完回卷，`controls` 只控制控制条显示；
  `autoplay` 不等于循环。内置 `SlidevVideo.vue` 以单一 `<video>` 为根元素，未声明的 `loop` 属性按 Vue 规则透传，
  而 `autoreset="slide"` 控制**离开页面时**的复位，不是片尾循环——三者互相独立，本轮因此把
  `loop`（片内循环）、`autoplay`（进入即播）、`autoreset="slide"`（离开复位）同时声明。调研依据：
  [Slidev 官方组件文档](https://sli.dev/builtin/components#slidevvideo)、
  [MDN video loop](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/video#loop)、
  [Vue 属性透传](https://vuejs.org/guide/components/attrs.html)；
  本机 `node_modules/@slidev/client/builtin/SlidevVideo.vue:8-16,29-50,64-74`。
- **上一版原生 `<video>` 结论的适用范围**：本节前面"循环播放最终复核"与"预览服务器根因"两段实测的是
  **改造前**的 13 处原生 `<video>` 元素（当时 `autoplay` 是原生属性、切页由浏览器自行保持播放状态）。
  这些结论（片尾回卷、HTTP Range/206、Python 静态服务 `seekable=[0,0]` 的假象）在改造后依然成立且仍有参考价值，
  但"`autoplay` 原生属性为真"这一项已不再适用：改造后 `autoplay` 是组件 prop，DOM 上不出现该属性，
  实际播放由组件在进入页面时调用 `play()` 完成。切页行为也从"浏览器自行保持"变为"组件显式 `pause()` + 复位"。
- **SlidevVideo 生命周期实测（2026-10-26，四份 deck 全量重建退出码 0，Vite preview 端口 3053）**：
  13 个真实课件页面逐页验证，13/13 全部满足「进入即自动播放 → 片尾真实回卷循环 → 离开暂停 → 返回从头播放」；
  每页 `loop`/`muted`/`controls` 均为真，媒体错误 0。证据：`/tmp/manims-slidevvideo-lifecycle.json`
  （13 条记录，字段 `loopObserved`/`leavePaused`/`returnRestartPlaying` 全为真）。
  注意一处与直觉不同的实现细节：**离开页面时 Slidev 可能把该页的 `<video>` 卸载**，因此对"离开后"的旧元素引用
  读到的 `currentTime` 不一定是 0（元素已从文档分离，取值不代表复位动作失败）；可靠的判据是**暂停**（`paused` 为真）。
  "从头播放"则由**返回时新建的元素实例**保证——新实例的 `currentTime` 从 0 开始，这也是返回后能观察到起始位置的原因。
  验证脚本因此只断言 `leavePaused`，不断言 `currentTime === 0`。

## 6. 页面截图清单（`docs/slidev-white-previews/`，17 张）

对应 `exports/white-animation-integration-20261025` 的实际页面：

| 讲次 | 截图 | 说明 |
|---|---|---|
| Lecture1 | `Lecture1-58.png` | Van der Pol 极限环（归一化参数一行） |
| Lecture1 | `Lecture1-59.png` | 非线性阻尼定性分析（含能量导数说明） |
| Lecture1 | `Lecture1-62.png` | Lorenz 数值仿真（视频 210 px 上限） |
| Lecture2_3 | `Lecture2_3-26.png` | 稳定性定义 + 白底 ε–δ 示意 |
| Lecture2_3 | `Lecture2_3-28.png` | 渐进稳定性定义 + 白底双初值 |
| Lecture2_3 | `Lecture2_3-29.png` | 渐进稳定性说明（含一阶系统对比） |
| Lecture2_3 | `Lecture2_3-37.png` | 全局渐近稳定 Duffing（六初值） |
| Lecture2_3 | `Lecture2_3-47.png` | 定理的解释与说明 1（白底螺旋） |
| Lecture2_3 | `Lecture2_3-49.png` | 三维 Lyapunov 水平面 |
| Lecture2_3 | `Lecture2_3-59.png` | 全局稳定但非渐近 Duffing |
| Lecture7 | `Lecture7-78.png` | 自治坐标线性化：模型 |
| Lecture7 | `Lecture7-79.png` | 自治坐标线性化：轨迹与网格形变 |
| Lecture7 | `Lecture7-95.png` | 李括号四步流动 |
| Lecture9 | `Lecture9-9.png` | 反馈线性化坐标拧曲 |
| Lecture9 | `Lecture9-10.png` | 反馈线性化闭环 |
| Lecture9 | `Lecture9-79.png` | 三维反馈线性化：模型 |
| Lecture9 | `Lecture9-80.png` | 三维反馈线性化：轨迹 |

2026-10-29 更新：`Lecture1-62.png` 按纯白重渲后的成片重采，并新增 `Lecture1-63.png`、`Lecture2_3-4.png`；
三张均为整页截图（实测 2250×1266），取最终成片约 13.2 s 的画面，不是裸视频帧；vision 复核 PASS（见 §8.1）。

`docs/slidev-integration-11-previews/` 的 13 张旧图是**首轮黑底方案的文档历史**，
对应已删除或已改写的页面（`Lecture2_3-27/30/39/47/52/62` 的页码与内容均已失效），
不再作为当前证据使用；文件本身保留，不清理。

## 7. 插图替换：`hudie.png` → 新绘 Lorenz 成片（2026-10-29）

按用户要求，只把两页的静态蝴蝶吸引子插图换成与 Lecture1 p62 同一段新绘 Lorenz 动画（27 s），
不新增页、不改标题/正文/公式/模型，其它页面（含 Lecture1 p62）不动。

| 页码 | 原内容 | 现内容 | 说明 |
|---|---|---|---|
| Lecture1 **p63**（`# 0.6 混沌`，`cols-4-6` 左栏） | `![hudie](./figures/hudie.png)` | `SlidevVideo` + `./figures/lorenz_chaos.mp4` | 直接复用 p62 同一文件，未新增副本；行内 `width:100%; max-height:240px; object-fit:contain` |
| Lecture2_3 **p4**（`# 复习`，`cols-6-4` 右栏） | `<img src="./figures/hudie.png" style="max-height:350px">` | `SlidevVideo` + `./animations/lorenz_chaos.mp4` | 由 `Lecture1/figures/lorenz_chaos.mp4` 复制而来（字节一致）；外层沿用本 deck 全局 `.anim-video`（`width:100%`、`max-height:300px`、`object-fit:contain`） |

两处属性均为 `controls autoplay loop muted playsinline preload="metadata" autoreset="slide"`，
媒体经子节点 `<source src="./…mp4" />` 交给 Vite 处理（与 p62 及其余 13 处嵌入一致）。

```
c2a7bfa197c0f499db08f54ac7885b23f18c5b5821e5eb4c16240074a5d47bd3  Lecture1/figures/lorenz_chaos.mp4
c2a7bfa197c0f499db08f54ac7885b23f18c5b5821e5eb4c16240074a5d47bd3  Lecture2_3/animations/lorenz_chaos.mp4
```

成片 `ffprobe` 实测 1280×720、H.264、27.000 s，与 Manims 源 `chaos_lorenz/LorenzChaos.mp4` 同哈希。
上述哈希为 2026-10-29 纯白重渲后的当前值；重渲前的暖白版为 `30e5e981…0e8fd6`（613,316 B），见 §8。
两份 `slides.md` 的 diff 合计 `+10 −2`，只涉及上述两行；该轮未构建、未导出、未提交（其后的 HTML/PDF 重建见 §8）。

## 8. 画布改纯白并重渲（2026-10-29）

用户要求 Lorenz 3D 动画底色与其它白底动画统一为纯白。源码改动仅为 `chaos_lorenz/lorenz_chaos.py:7-8`：
配色注释由 “warm canvas” 改为 “unified pure white canvas”，`BG` 由 `#F7F6F2` 改为 `#FFFFFF`。
方程、初值 `(1,2,3)`/`(1.5,2,3)`、RK4 `dt=0.005`、相机 `phi=62°/theta=-45°`、坐标轴与轨迹配色、
27 s 与 720p30 均未改动；未添加任何文字。

渲染（父执行）：`manim --disable_caching chaos_lorenz/lorenz_chaos.py LorenzChaos`，退出码 0。

| 路径 | 说明 |
|---|---|
| `media/videos/lorenz_chaos/720p30/LorenzChaos.mp4` | 渲染输出 |
| `chaos_lorenz/LorenzChaos.mp4` | 源成片（同步副本） |
| `Lecture1/figures/lorenz_chaos.mp4` | 课件副本（Lecture1 p62、p63） |
| `Lecture2_3/animations/lorenz_chaos.mp4` | 课件副本（Lecture2_3 p4） |

四条路径同哈希：`c2a7bfa197c0f499db08f54ac7885b23f18c5b5821e5eb4c16240074a5d47bd3`，616,566 B，
H.264、1280×720、30 fps、27 s。此前暖白版哈希为 `30e5e981…0e8fd6`（613,316 B）。

纯白核验（父实测）：ffmpeg 解码 t=0、13、26.9 s，各取四角 20×20 块，RGB 最小/最大全为 `[255,255,255]`。
本次**未**重新统计整帧均值，故不给出新的均值数字；§1.5 表中的 `237 / 246.8` 属旧暖白版，不是本版核验。

引用页（3 页，同一文件）：`Lecture1/slides.md:1255`（p62）、`Lecture1/slides.md:1280`（p63）、
`Lecture2_3/slides.md:105`（p4）。

**旧审计快照不作为本次核验：** `achieve/background-audit.json` 与 `achieve/background-audit-contact-sheet.png`
是迁移期的历史审计快照，其中 lorenz 条目（`size_bytes: 613316`、`corner_mean_max: 0.96078`、
`full_mean_max: 0.93886`、`background: "white"`）描述的是**旧暖白成片**，保留原值不予改写；
它们不是本次纯白重渲的核验证据。

`docs/slidev-white-previews/` 中三张整页预览已在最终成片约 13.2 s 处重采（整页截图，实测 2250×1266）：
`Lecture1-62.png`（更新）、`Lecture1-63.png`（新增）、`Lecture2_3-4.png`（新增）；不使用裸视频帧替代。

### 8.1 重建与页面核验（已完成）

- **HTML**：`bash scripts/build_v3_html.sh` 全部 11 套退出码 0。
- **PDF**：两套 PDF 导出 + `normalize` 退出码 0；Lecture1 = 74 页，Lecture2_3 = 144 页。
  导出过程有 FloatingVue 插件的 console 噪音，不阻断构建。
- **三页引用新成片**：Lecture1 p62、p63 与 Lecture2_3 p4 的构建产物均引用新 bundle
  `assets/lorenz_chaos-CqM6hjG_.mp4`（即上文 `c2a7bfa1…47bd3`）。
- **画布实测（浏览器）**：三页 `<video>` 画布像素 (5,5) 的 RGBA 均为 `[255,255,255,255]`。
- **生命周期**：三页 `loop`/`muted` 为真，离开页面 `paused` 为真，返回后从 <2 s 重新播放，全部通过。
- **自然循环（Lecture1 p63）**：完整自然播放 27 s 并回绕——t=26.018484 s → 回绕 → 0.509633 s 继续播放；
  不是 seek 替代验证。
- **视觉核查**：新 MP4 的三个关键帧经 vision 判定 PASS（证据 `agent://HysteresisDiagram`）；
  三张最新整页预览亦经 vision 复核 PASS——三页内容纯白、无显著布局问题。
  控件条上的深色渐变遮罩为浏览器原生 UI，不是视频背景残留，因此不移除 `controls`。
  该结论为抽查性质，不是逐帧数学证明。
- **旧审计**：`achieve/background-audit.json` 与 `achieve/background-audit-contact-sheet.png` 保留为历史快照，未改写。
