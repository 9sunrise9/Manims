# 三维 Lyapunov 水平曲面动画

通用规范（用户偏好、数学与排版原则、跨场景原则、经验日志）见唯一权威路径 [`../ANIMATION_STYLE_GUIDE.md`](../ANIMATION_STYLE_GUIDE.md)；本文只记录**本场景**的数学契约、画面契约与交付证据。

本目录是独立的三维场景，与二维参考 `../Laypnuov_surface/` 互不影响；不修改该目录中的任何文件。**未做 Slidev 嵌入**：按根指南第 2 节，嵌入须在成片获用户批准之后另行执行。

本轮开发记录指针（会话 ID）：**`01a16426-4969-754c-805a-b415d6aea330`**——高清交付（1920×1440）的渲染、抽帧、回归、视觉审核与文档更新都在该会话内完成。更早一版 1440×1080 交付件的设计与经验记录见根指南第 7 节 `LYAP3D-20261024-SHELL` 条目，其细节保留不改；本 README 只描述**当前**的 1920×1440 交付件。


## 数学契约

状态 `x = (x1, x2, x3) ∈ R³`，模型时间 `0 ≤ t ≤ 30`：

```text
xdot = A x,   A = diag(-0.10, -0.20, -0.30),   x(0) = (1, 1, 2)
x(t) = (e^{-0.10 t}, e^{-0.20 t}, 2 e^{-0.30 t})          精确解析解

V(x) = x^T P x = 4 x1² + 2 x2² + x3²,   P = diag(4, 2, 1)   正定、径向无界
Vdot(x) = -0.80 x1² - 0.80 x2² - 0.60 x3² < 0   (x ≠ 0)     内部计算与断言，不上屏
```

- 唯一平衡点是原点；三个坐标各自以不同速率衰减（稳定结点）。
- 水平集 `S_c = {V = c}`（`c > 0`）是半轴为 `(√c/2, √(c/2), √c)` 的椭球；子水平集 `{V ≤ c(t)}` 正不变。
- 状态点始终满足 `V(x(t)) = c(t)`，且 `c(t) = V(x(t))` 严格单调递减，故椭球族以原点为中心做**位似收缩**，轴向比 `1/2 : 1/√2 : 1` 保持不变。
- 终点 `x(30) = (e^{-3}, e^{-6}, 2e^{-9})`，`c(30) = 4e^{-6} + 2e^{-12} + 4e^{-18} ≈ 0.009927358`。**没有有限时间到达原点**：画面不做吸附、淡出或归零，末帧冻结的是真实非零终点。

## 画面契约

### 屏幕方程（右上角固定面板）

面板在**画幅平面**内排版（相机 `add_fixed_in_frame_mobjects`），因此始终正立、不参与三维投影。恰好五行，逐字为源码中的 `EQUATION_TEX`：

```text
\dot x_1=-0.10x_1
\dot x_2=-0.20x_2
\dot x_3=-0.30x_3
V(x)=x^{\mathsf T}Px
P=\mathrm{diag}(4,2,1)
```

- **`Vdot` 不上屏**。用户明确要求不出现导数公式；`Vdot = grad V · f` 仍在源码内部计算并由测试断言，但画面上没有任何一行写 `\dot V` 或 `0.80`。
- `V` 以**向量形式**给出，矩阵 `P = diag(4,2,1)` 单独一行。
- 字号 26、行距 0.12；面板右边缘在画幅坐标 `x = 5.05`、上边缘在 `y = 3.72`；测试断言最小字高 ≥ 0.18 场景单位。在 1920 宽的交付栅格下是 ≥ 32.4 px（可读性下限按参考栅格 135 px/场景单位 等比缩放为 32.0 px），不再是 1440 栅格下的 24 px。
- 面板矩形与三维构图保持 `PANEL_KEEPOUT = 0.10` 场景单位净空：开口水平上的壳体采样曲线、三条坐标轴、整条选中轨迹、全部流线锚点与三个坐标标签，投影后到面板矩形的最小距离都受该断言保护。

### 右下角实时读数

两行：`x(t)=( … )` 与 `V(x(t))= …`。数值由**预建字形槽**（`FixedDecimal`）组成，每个槽一次性编译全部可能的字形，更新只切换不透明度，**逐帧不编译 TeX**，位置与宽度全程不变；`V` 从 `10.0000` 降到 `0.0099` 时行宽不变，不跳位。字号 22，右边缘 `x = 5.05`、下边缘 `y = -3.60`。读数矩形同样受 `PANEL_KEEPOUT` 保护：开口水平上的壳体曲线、三条坐标轴、整条选中轨迹与全部流线锚点都不得压到读数上。

### 精确三维流场

画面上的流线是**系统自身的场** `f(x) = A x` 的**精确轨道** `γ_q(u) = e^{Au} q`，`u` 是真正的流时间坐标（`dγ_q/du = f(γ_q)`）；不是 `−∇V`、不是箭头格点、不是切向量位移。流场只有两族，共 **11** 段窗口：

- **6 条全局背景轨道**（`FIELD_GLOBAL_SEEDS`）：从内缩盒画到固定的正截断水平，承担结点的整体积分曲线语境。
- **5 条邻域轨道**（`FIELD_NEIGHBOUR_COUNT = 5`）：选中轨迹旁的**精确横向解**，种子是站点 `p_j` 处满足 `η·f(p_j) = 0` 的邻态 `p_j + η`，`u = 0` 即站点本身；横向方向逐站旋转，因此向四周散开而不是平行并排。每条都按整段可见区间绘制（从外裁剪到同一截断水平），读作流线而不是短划线。

其余设计要点：

- **固定截断**：所有流线止于固定水平集 `V = STREAMLINE_INNER_LEVEL = c(30)/4 ≈ 0.00248184`，该水平全程不动——移动的金色壳体不搬运场，场也永不抵达平衡点。内端渐隐按水平给（在 `V = ε` 处为 0、在 `V = 2ε` 处为 1）。
- **旅行亮带按流时间推进**：`B(u, t) = (1 + cos(2π(u − t)/P))/2`，`P = FIELD_BAND_PERIOD = 4.0`（模型时间），波峰满足 `u = t + kP`，因此亮带在模型空间的速度恰为 `‖A x‖`，不是匀速弧长。
- **几何一次建好就不再动**：每段受 `FIELD_MAX_ARC = 0.06` 场景单位与一个相位 bin（`FIELD_PHASE_BIN = 0.0625` 模型时间）约束；所有片段按 (相位 bin, 包络档) 折叠成**复合桶路径**（上限 `FIELD_MAX_OBJECTS = 64 × 20 = 1280`），逐帧只改线宽与不透明度。
- **量化误差有界**：最终包络 = 端点渐隐 × 局部拥挤稀疏化 × 对选中轨迹的保护，在阈值处切分，每段取所属包络档（按段中点的包络值四舍五入到最近的档，档距 `FIELD_ENV_STEP = 0.05`）；相位量化贡献至多 `π/(2·64) ≈ 0.0245`，包络取整贡献至多半个档距 `0.025`，故绘制值与精确乘积的偏差处处 ≤ `FIELD_BAND_TOLERANCE = 0.05`。
- **净空**：流线的净空是量到前景标记的**投影足迹**（不是标记中心），取末段最小的状态标记与平衡点白底衬，留 2 px 间隙；对选中轨迹留 3 px；对面板与读数留 16 px 沟槽。达不到净空的段**不带墨**（其包络档被置零），模型轨迹本身不被弯折或搬动。**这些像素值是参考栅格（135 px/场景单位）上的值**：在 1920 宽的交付栅格下它们按 `PIXEL_SCALE = 180/135 = 4/3` 等比放大为 2.667 px / 4.0 px / 21.333 px，而对应的**场景单位间距保持不变**（见下方"像素尺度保持契约"）。
- 颜色 `#5F7183`（低饱和蓝灰），图层 `Z_FIELD = 4`：在曲面（3 / 3.5）之上、轨迹（6）与状态点（9）之下。

### 壳体材质、明暗与内外之分

- 当前水平集是**填充的半透明金色网格曲面**：56 个方位采样 × 29 个纬向采样，共 **1626 个顶点 / 1680 个面**（1568 个四边形 + 112 个两极三角形帽），顶点严格满足 `V = c(t)`；面是顶点之间的弦，与旧线框同属一类弦逼近。
- 明暗由**单一主光**给出：光向在相机坐标中取 `(−0.45, 0.55, 0.70)`（观者左上偏前），换算到世界坐标后与解析外法向 `n(x) ∝ P x` 点乘；漫反射色阶的两端是深琥珀 `#85550F` 与淡金 `#F2D88F`（房屋金 `#D39A24` 落在两者之间的色相区间），色阶刻意拉宽，使受光侧与背光侧读作不同材质而非一片平糊；另有由法向、光向与视向导出的 Blinn-Phong 高光（强度 0.10，指数 6）与 0.18 的弱补光。
- **前半壳与后半壳不透明度不同**（`OP_SURFACE_FRONT = 0.32`、`OP_SURFACE_BACK = 0.08`）：透视相机是透过前半看后半，单一不透明度会合成成一片平糊，分开才读作"有受光前壳的实体"。
- **绘制顺序**：壳是闭合凸体，每条非切向视线与它只相交于一个区间，故远端边界必在背向面、近端边界必在正向面——先画全部背面 facet、再画全部正面 facet。朝向在透视下**不是尺度无关**的，每个模型时刻按 `g(s) = n·(E − C) − s·h` 重算。两层由各 facet 自己的 `z_index` 表达（`Z_SURFACE_BACK = 3`、`Z_SURFACE_FRONT = 3.5`），不重排 `submobjects`。
- 有界内部 `{V ≤ c(t)}` 在屏幕上就是投影椭球的**轮廓**（凸体的投影等于其投影轮廓的凸包），填一层极轻的暖灰阴影（`#8A7A63` @ 0.06），并沿同一轮廓描一道清晰轮廓线（`#85550F`，宽 2.2，不透明度 0.85），因此壳体缩到末帧的小椭圆时仍然读作**有界实体**。
- 稀疏纬线/经线线框只画**朝向观者的一半**（不透明度 0.16）：透过半透明壳看背面线框会读成横贯壳体的条纹，而不是表面结构。可见性判据在**模型空间**用椭球解析法向与有限眼点判定，因此对各向异性基底也正确。
- 曲面是"当前水平集"，不是被流搬运的物质壳；子水平集正不变，但曲面本身不是不变轨迹。内部阴影只表示"壳内与白底外部在明度上可分辨"，不表示吸引域、不变性或物质壳。

### 相机、构图与时间轴

- 相机**固定**：`phi = 40°`、`theta = -32°`、`zoom = 1`，全程不旋转、不缩放；仰角刻意低于 Lorenz 场景的 62°，深度感来自斜方位角而不是俯视 `x1-x2` 平面。
- 构图按 `UNITS_PER_MODEL_UNIT = 1.42`（各向同性）与 `SCENE_SHIFT = (−0.02, −0.42, 0.0)` 平移缩放。**深度分量为 0 是刻意的**：沿视轴平移会改变整个图形的透视缩短比例，而透视比例正是判断"流线在屏上是否重合"所依据的量。
- 时间轴：`0–3 s` 静止展示完整开场构图，`3–28 s` 线性推进模型时间 `t: 0 → 30`（状态、轨迹、壳体、流线亮带、柔光、读数共用一个 `ValueTracker`），`28–30 s` 冻结真实非零终点并清空全部 updater。
- 画面文字只有坐标标签 `x_1, x_2, x_3`、五行方程面板与实时读数；无标题、字幕、粒子、图例。
- 终点标记在模型时间 `24 → 29` 之间由 `R_DOT = 0.075` 收细到 `R_DOT_END = 0.021`，平衡点盘更小（`R_EQUILIBRIUM = 0.012`，外加白色底衬 `0.020`），因此**终点与平衡点在画面上可分辨**。终点到原点的**相机投影后**屏幕距离为 `0.060236692` 场景单位，在 1920×1440 交付栅格下是 `10.842604 px`（1440×1080 交付件曾为 `8.131953 px`——场景单位距离不变，交付像素随栅格放大）。

### 像素尺度保持契约

栅格从 1440×1080 提到 1920×1440 **只改变每场景单位的像素数**，不改变构图几何：

- 场景框仍是 `FRAME_HEIGHT = 8.0` 场景单位、`FRAME_WIDTH = 8.0 × 4/3`（4:3 不变），因此 `PIXELS_PER_SCENE_UNIT` 从 135 变成 `180`，缩放因子 `PIXEL_SCALE = 180/135 = 4/3`。
- 所有**以像素计**的设计目标都写成参考栅格上的值，再乘 `PIXEL_SCALE` 搬到交付栅格：邻轨间距 `26 → 34.667 px`、窗口端点渐隐 `10 → 13.333 px`、面板沟槽 `16 → 21.333 px`、密度半径 `18 → 24 px`、密度格 `4 → 5.333 px`、标记净空 `2 → 2.667 px`、标记淡出 `8 → 10.667 px`、轨迹净空 `3 → 4.0 px`、轨迹淡出 `6 → 8 px`。
- 这些值除以 `PIXELS_PER_SCENE_UNIT` 后必须**精确还原**参考栅格下的场景单位距离（契约测试逐项断言，`places=12`）。也就是说：画出来的像素间距随栅格变大，而**场景单位间距一点没动**——流的疏密、面板与三维构图的净空、前景标记与轨迹之间的间隙在两版交付件里是同一张图，只是采样更密。
- 推论：**不能**只把 `PIXEL_WIDTH`/`PIXEL_HEIGHT` 调大而让像素计目标保持原值——那会把净空压缩成原来的 3/4。也不能把目标按栅格线性放大后忘记除回去——那会把画面撑开。


## 交付物与证据

### 输出规格（实测）

```text
ffprobe: h264 / High / yuv420p / 1920x1440 / 30 fps / 900 帧 / 30.000 s / 无音轨
          文件大小 2,771,722 字节，码率 739,125 bps
ffmpeg -f null -: 全片解码无错
```

**CLI 质量档位不决定交付规格**：模块在导入时就把 `pixel_width / pixel_height / frame_rate` 钉死为 1920 / 1440 / 30，并把 `config.video_encoder_options` 钉死为 `{"crf": "18", "preset": "slow"}`，所以 `manim -ql` 的 480p 与 `-qh` 的 1080p 都被模块级配置覆盖。**具体到本轮**：`manim -qh --format mp4 …` 第一次渲染出来的成片与旧的 1440×1080 交付件**逐字节相同**——这是**实测到的输出事实**（两份文件逐字节一致，不只是分辨率相同）；**原因**是场景模块在导入时的赋值覆盖了命令行指定的尺寸（模块级 `config.pixel_width / pixel_height` 与源码中的 `PIXEL_WIDTH / PIXEL_HEIGHT` 为权威），因此这次 `-qh` 渲染并没有产出 1920×1440 的新画面。真正拿到 1920×1440 是把源码里硬编码的 `PIXEL_WIDTH / PIXEL_HEIGHT` 改成 1920 / 1440 之后。因此：**交付规格与哈希必须实测，不能从命令行标志推断**。

渲染命令（模块已钉死 1920×1440 / 30 fps，媒体目录固定在本目录的 `media/`）：

```bash
manim -qh --format mp4 lyapunov_level_surface_3d.py LyapunovLevelSurface3D
```

### 资产与 SHA-256

| 文件 | 说明 | SHA-256 |
|---|---|---|
| `lyapunov_level_surface_3d.mp4` | 交付成片（与 `media/videos/LyapunovLevelSurface3D.mp4` 同哈希） | `ac0d05236becb14bf22ae33a9c7e00f5fc8f30e8e1eb8b5fcee6e9e3d3d369e6` |
| `lyapunov_level_surface_3d_poster.png` | 海报，抽自第 450 帧（15.0 s），1920×1440 RGB | `be805d407fb30028b78b2ebc47ae944db4b783f8e246cddb5d1c04e9e85cee06` |
| `lyapunov_level_surface_3d_final.png` | 冻结段末帧（`-sseof -0.04`），1920×1440 RGB | `80ec3d22a4f81e1ff8a62b9512718e03bea85054305282f07bd11ff0b7b29d0a` |
| `lyapunov_level_surface_3d.py` | 场景源码（本记录对应版本） | `0b09ab05db18f0810a4fba6e49600b98b0d84282eb3f70c2e97aa8abfa52c4d4` |
| `test_lyapunov_level_surface_3d.py` | 契约测试（本记录对应版本） | `b001dd0814c8ebac848c799bceb3c6b38188681d230a5014aa3b6334441c4443` |

海报与末帧由**当前成片**重新抽取，哈希与上表逐一核对一致；末帧读数 `x(t)=(0.050, 0.002, 0.000)`、`V(x(t))=0.0099`，即真实的非零终点。

> 上一版 1440×1080 交付件的哈希为：成片 `62f76c85895ab5018513f14168c924507b3bcb9f3a63cc454bf650a2c261e5b7`、海报 `bc4ff9ae3e016177256f3401fe377cafcc1058a9cffa3befb769681447102c2a`、末帧 `d8d84342a729e93db4531ef89f99ff7b0d009aeba2ff5adc6014a9a72744f90c`、源码 `053cd8f3eea6f800877c9bcde258b55a4a7f7525ee0e52fe228017b2739535af`、测试 `f4968f0974db5fb1d9a3a7bd28bd54b53c0b1f86ec54734ea49f624aa739c81d`。这些**已作废**，仅保留作历史对照；现行交付件是上表。

### 审核与测试

- **视觉审核 PASS**：独立视觉审核对**当前 1920×1440 成片**抽取的六帧逐帧检查，结论为 PASS——壳体、方程面板、流场、视口与终点各自独立可读，无 UI 碰撞、无实质视觉缺陷。审核报告中末帧读数的 OCR 转写有误，**以成片实际像素为准**：末帧显示的是 `x(t)=(0.050, 0.002, 0.000)`、`V(x(t))=0.0099`（已由重新打开末帧核对）。
- **数学复核 PASS**：独立数学复核对模型、精确解、水平集收缩、正定性、绘制顺序与净空论证签字通过。
- **聚焦回归（本次实际执行）**：**7 项通过、3.613 s、OK**，覆盖——交付格式契约（1920×1440 / 4:3 / 30 fps / 900 帧）、像素尺度保持契约（像素计目标还原参考场景单位距离）、画布与调色板契约、全景无裁剪、投影视口锚点边界、投影裁剪确实生效（non-no-op）、裁剪后轨道语义不变。
- 测试模块 `test_lyapunov_level_surface_3d.py` 另有覆盖数学、几何、场景、面板、读数、流场、绘制顺序与渲染像素的完整契约组；此处只报告实际执行过的运行结果，**不代报未运行的总数**。

## 复现命令

```bash
cd lyapunov_level_surface_3d

# 聚焦回归（本记录实际执行的那 7 项）
python3 -B -m unittest \
  test_lyapunov_level_surface_3d.DeclaredFormatTests.test_delivery_format_is_1920_by_1440_at_30_fps_for_30_seconds \
  test_lyapunov_level_surface_3d.DeclaredFormatTests.test_pixel_denominated_design_targets_keep_their_reference_scene_sizes \
  test_lyapunov_level_surface_3d.DeclaredFormatTests.test_the_canvas_is_white_and_the_palette_is_the_house_palette \
  test_lyapunov_level_surface_3d.SceneContractTests.test_every_drawn_pixel_stays_inside_the_camera_frame \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_every_drawn_anchor_stays_inside_the_projected_viewport \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_the_outer_clip_is_a_projected_clip_and_not_only_a_model_box \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_the_clipped_orbit_keeps_its_exact_semantics

# 上一版 1440x1080 交付件那次记录执行的 5 项（接缝/可见性判据，历史记录）
python3 -B -m unittest \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_a_seam_split_visible_run_is_kept_whole \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_a_seam_split_run_is_joined_but_a_real_gap_is_not \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_several_visible_runs_stay_disconnected \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_the_visibility_predicate_survives_an_anisotropic_basis \
  test_lyapunov_level_surface_3d.LocalWindowFieldTests.test_the_shell_has_a_crisp_silhouette_and_only_visible_wire

# 完整契约组
python3 -B -m unittest test_lyapunov_level_surface_3d

# 渲染（模块已钉死 1920x1440 / 30 fps，媒体目录固定在本目录的 media/）
# 注意：-qh 本身不改变输出分辨率，模块级 config 才是权威；渲染后必须实测 ffprobe 与哈希。
manim -qh --format mp4 lyapunov_level_surface_3d.py LyapunovLevelSurface3D

# 交付件：复制成片，抽海报与末帧
cp media/videos/LyapunovLevelSurface3D.mp4 lyapunov_level_surface_3d.mp4
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames \
  -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 lyapunov_level_surface_3d.mp4
ffmpeg -v error -i lyapunov_level_surface_3d.mp4 -f null -
ffmpeg -v error -y -i lyapunov_level_surface_3d.mp4 -vf "select=eq(n\,450)" -vframes 1 lyapunov_level_surface_3d_poster.png
ffmpeg -v error -y -sseof -0.04 -i lyapunov_level_surface_3d.mp4 -update 1 -vframes 1 lyapunov_level_surface_3d_final.png
```
