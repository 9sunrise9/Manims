# 开发笔记

- 场景：`FeedbackLinearizationClosedLoop`；纯本地源码，无 warp 目录导入；导出预览和正式 1080p30 文件；不制作 Slidev 页面；**不 push** 除非用户明示。
- 外环严格为 \(v=-z_1-0.8z_2\)，闭环矩阵特征值 \(-0.4\pm i\sqrt{0.84}\)。解析解供所有状态点与尾迹共用。
- **叙事（r3）**：弯折坐标网 + \(F_s\) 拧歪轴（\(s=1\)）→ **拧歪坐标下先跑闭环轨/动点** → \(s:1\to0\) **还原**（网、轴、轨同步回正，旧轨保留成欧氏像）→ 运动点从 \(x_0\) **重跑**（只显点）。
- **坐标变换契约（r3 修订核心）**：背景网、坐标框、轨迹、状态点共用同一个 `F_s` 与同一个 `warp` ValueTracker。
  - 旧版 `make_static_cartesian_grid` + `CARTESIAN_GRID_SOURCES` 是静止直立格，全程不动；已删除。
  - 现用 `make_warped_net(axes, warp)`：源格点 `GRID_SOURCES`（竖线族 + 水平族，水平族下探到
    `GRID_Y_MIN = Y_MIN - X_MAX**2`），逐帧按 `F_s` 重投影，保证 `s∈[0,1]` 全程覆盖视口。
  - 弯轴 `make_warped_x_axis` 按 `visible_fs_x_endpoint(s)` 在框内裁剪，`s→0` 时自动恢复整条轴；竖轴在 `F_s` 下不动。
- 时间：建立 .75；拧歪运动 10s（模型 0→10）；还原 11s；轴标签切换 .35（前半淡出 z 公式、后半淡入 x 公式）；重跑 9s；末尾冻结 .9；总约 32s。
- 轨迹两层：淡色全历史（`make_history_curve`，宽 2.6、不透明度 .40）+ 亮尾迹（`make_recent_trail`，32 段固定分段、
  共享端点、模型时间窗 2.2、宽度 2.0→7.0、不透明度 .12→1.0、年龄指数 .85）。重跑段用 `replay_warp=ValueTracker(0.)` 复用同一构造。
- **左上角公式**：`make_formula(frame)` 依**画面当前坐标系**返回
  「坐标关系首行 + `cases` 联立系统」：两版均为**纯大括号联立两条分量方程，左侧不带 `\dot z=`／`\dot x=` 向量前缀**：
  `frame='z'` → `ż₁=z₂, ż₂=−z₁−0.8z₂`（= \(Az\)）；
  `frame='x'` → `ẋ₁=x₂+x₁², ẋ₂=−x₁−0.8(x₂+x₁²)−2x₁(x₂+x₁²)`（= \(\alpha(x)+v(\Phi(x))\)，即 `closed_rhs`）。
  切换与轴标签同步，且**先淡出后淡入**（`T_LABEL_SWITCH_SHARE_OUT/IN`），避免两套坐标系同屏混排。
  数学模型、轨迹、网格、时间轴均未改动；只是把原来单行 `v=−z₁−0.8z₂` 换成随坐标切换的联立式。
  按用户明确要求在画面上排系统方程，优先于样式指南「不强加模型方程」的默认值。
- **排版/字重修订（r4，本次）**：只动版面与字重，不动模型、公式内容、时间轴与几何映射。
  - 画幅填充：`AXES_X_LENGTH 12.7`、`AXES_Y_LENGTH 7.4`（原 9.3 / 6.6）。数据范围不变，
    只是把同一数据范围画得更大；左右白边由 147 px 降到 25/42 px（854×480 实测）。
  - 线宽：网 1.0→1.7、轴 1.8→2.8、历史 1.8→2.6、尾迹 1.4→5.6 → 2.0→7.0、轴端箭头 1.7→2.6、
    状态点半径 .075→.105、网步长 .52→.40（画面上网线间距基本不变，≈49 px）。
  - 字重：新增 `BOLD_TEX_TEMPLATE = TexTemplate()` + 文档级 `\boldmath`，场景内所有 MathTex
    （读数首行/主体、z₁/z₂/x₁/x₂ 标签）统一走这套模板。选它而不是给字形加描边：粗体来自
    LaTeX 字库本身，字形不被破坏；代价是字宽变大（x 版公式 229→300 px），故公式字号取 20→23、
    首行 15→17、轴标签 30→40。实测墨迹密度 0.071 → 0.083–0.097。
  - 读数静默区：网现在铺到画幅边缘，读数改放在白色底板 `FORMULA_PANEL_PADDING .13`（z 9，公式 z 10）上。
    底板只压网线：左上角在整段运行中都不在运动包络内（内容包络 x∈[−2.94, 2.76]、y∈[−3.26, 1.80]，
    读数底边在 y≈2.5 以上），因此不违反指南「底板挖断运动曲线」那条禁忌。
  - 坐标标签定位：`x_label_position(axes, s)` 把 x 标签放在弯曲轴端箭杆**正下方**
    （`X_LABEL_DISTANCE .60` 场景单位、沿轴向 `X_LABEL_X_SHIFT -.15`）。
    旧做法（沿 x 方向 +0.28、y 方向 −0.26 数据单位）在拧歪段会让 `z_1` 压在抛物线尖箭头上，
    放大画幅后还会把 `x_1` 顶出右缘；新规则两种情况都不越界也不压线。
  - 测试口径：`test_readout_fits_the_frame_and_clears_the_motion` 的「横向也分开」一条改为
    「读数整体在运动带之上（`bottom ≥ max_y + FORMULA_CONTENT_CLEARANCE`）＋ 两个包围盒不相交」，
    画幅放大后运动带随之外移，横向分离已无必要且与新排布冲突。
    新增 `AxisLabelLayoutTests`（4 项）：x 标签对 \(s\in[0,1]\) 逐点在画幅内、不压尖箭头、
    不压弯曲的 x 轴、不与任何轨迹点重叠；y 标签在画幅内且不压尖箭头。
- 版面核对（854×480 实测像素）：画面墨迹 x∈[25, 811]；公式首行 y∈[26,37] 高 12 px、主体 y∈[49,91]
  高 43 px（x 版宽 300 px、z 版宽 132 px）；轴标签高 16 px（`x_1` 宽 25 px、`x_2` 宽 26 px）；
  坐标轴 2 行实心 (78,78,78) ≈1.7 px；网线 1 px 芯 (223,227,230) ≈1.0 px；状态点实心芯 ≈13 px；
  洋红运动墨迹 x∈[254,589]、y∈[152,435]，与读数竖直分离。
- 配色：轴 `#333333`、网 `#8C99A6`、轨迹 `#C026A7`、文字 `#2B2B2B`、白底（轴改深以在灰蓝网格上分层）。
- 交付预览：Manim 输出 `media/videos/FeedbackLinearizationClosedLoop.mp4`（854×480、15 fps、481 帧、32.07 s）；
  场景目录副本 `feedback_linearization_closed_loop_preview.mp4`；**交付副本（专属目录）**
  `FeedbackLinearizationClosedLoop/feedback_linearization_closed_loop_preview.mp4`。
  三者 SHA-256 一致：`158f2b31ffed40cbed8f0c7061cb5ae517f1bc595a3fe684b9d5e6d2efea0a28`（809,256 字节）。
- 验证：`python3 -m unittest test_feedback_linearization_closed_loop -v`（34 tests OK，含 `FormulaReadoutTests`
  与新增的 `AxisLabelLayoutTests`）＋ `-ql` 全片渲染 ＋ `ffmpeg -f null` 全片解码 ＋
  t=0.5/3/5/8/12/15/18/20/21.9/22.0/22.1/25/28/30/32 s 帧检（公式切换窗逐帧确认两套坐标系不同屏；
  t=5 与 t=25 确认两版均为无向量前缀的纯联立式且为粗体）。

## 瞬时推前流场 / 字体统一（本轮已验证）

- 坐标关系 `FORMULA_REL_FONT_SIZE` 与系统式 `FORMULA_FONT_SIZE` 均为 23；首行不再缩小或变淡。
- 新增真实闭环流线：源场 `closed_rhs`，显示映射 `F_s`，固定 \(s\) 的场为 `DF_s @ closed_rhs`。
  `mapped_flow_field` 以推前速度积分旅行时间；不加入同伦速度项。一个 `warp` tracker 映射线形，
  同一 `clock` 驱动亮带，现有时间轴未改。
- 保留稀疏底层 `cell=(3.0,2.9)`，新增近轨迹真实流线层 `cell=(0.55,0.55)`。流线对解析相轨的最小净距按显示空间复核：双方经 \(F_s\) 与当前画布轴映射，在包含端点的101个均匀 \(s∈[0,1]\) 样本上计算精确线段对折线最小距离；两层最小值均不低于 `.045` Manim 场景单位（854×480约2.7 px，1920×1080约6.1 px）。不是连续 \(s\) 下界证明。实现预先映射并复用全部相轨的101组折线；每条待检流线按线段 AABB 的保守距离下界分块筛除不可能成为最短间隙的线段对，再精算余下线段对，几何结果与阈值不变。局部层另外限制在距轨迹1.5场景单位内以保留密度。
- 本轮将初始 FadeIn 改为完整场景直接加入并静止 `T_ESTABLISH=.75 s`；公式淡入改为静态直接加入并保持相同切换时长。首帧 z 系大括号联立方程、坐标关系、网、框、真实流线、路径和状态点均显示。最新预览 854×480/15 fps/481帧/32.066667 s；正式 1920×1080/30 fps/962帧/32.066667 s，正式渲染约72分04秒。正式文件 `feedback_linearization_closed_loop.mp4` 与 `FeedbackLinearizationClosedLoop/feedback_linearization_closed_loop.mp4` SHA-256 相同：`7721d97d4374afbe1d732b51e49f5ebbcc5153bc4d513ecd8e4674f2de807433`；预览副本 SHA-256 `b55facd778d853675767466f808991ff06be4a0fc8d35e3fd54c70979e5ab375`。poster 与 final_frame 已自正式片重取，首帧已检查。修改 opening 后未重跑全套测试；本轮不报告性能或最终 clearance 验证。
