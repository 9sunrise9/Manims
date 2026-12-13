# 闭环反馈线性化：拧歪坐标下运动 → 还原 → 再运动

## 当前成片

开场在真实直线型 \(z\) 轴上展示线性闭环运动，同时保留标为 \(x_1,x_2\) 的黑色原轴像。逆变换期间模型时间冻结于 \(t=10\)，面板显示 \(q=F_s(x)\) 和当前 \(s\)。到达 \(x\) 坐标后切换为非线性闭环方程，从同一初始状态重放。背景仅保留映射网格。

`feedback_linearization_closed_loop.mp4` 与 `FeedbackLinearizationClosedLoop/feedback_linearization_closed_loop.mp4` 逐字节一致。实测 H.264/yuv420p、1920×1080、30 fps、968 帧、32.266667 s。SHA-256 `acd53a69029085bec5d11914190e55a04c8836aa9b74f38d98e9bf88b83a9580`。海报取自 5 s，末帧截图取自 32.2 s。

`python -m pytest -q -p no:cacheprovider` 通过 39 项，含两套屏幕方程的符号核验。Manim CE 0.22.0 以 `--disable_caching -r 1920,1080 --fps 30` 重渲染，FFmpeg 全片解码无错。抽查 5、16、26 s 三个阶段。Chromium 以原速播至片尾，无媒体错误，浏览器报告 5 个掉帧。

## 历史版本记录

以下标签切换时间表、流线配置与校验值保留供查阅，对应旧版成片。

独立 Manim 场景 `FeedbackLinearizationClosedLoop`。在 X 相平面用 **随坐标一起变换的背景坐标网** + \(F_s\) **拧歪坐标轴** 先跑闭环轨迹与动点；再 \(s:1\to0\) **还原**到直立 X 轴（旧轨保留成欧氏像）；最后运动点从各 \(x_0\) **重跑**（只显点）。此目录独立运行，不导入 `feedback_linearization_warp`。

## 数学模型

\[
\dot x=(x_1^2+x_2,u),\quad \Phi(x)=(x_1,x_2+x_1^2),\quad \alpha(x)=-2x_1(x_2+x_1^2),
\]
\[
u=\alpha(x)+v(\Phi(x)),\qquad v(z)=-k_1z_1-k_2z_2,\quad
k_1=1.0,\ k_2=0.8,
\quad \dot z=\begin{bmatrix}0&1\\-1&-0.8\end{bmatrix}z.
\]
阻尼比 \(\zeta=0.4\)、自然频率 \(\omega_n=1\)，阻尼振荡频率
\(\omega_d=\sqrt{0.84}\)。使用矩阵指数等价的精确解析解，状态通过
\(\Phi^{-1}(z)=(z_1,z_2-z_1^2)\) 回到物理平面。推导见 `MATH_DERIVATION.md`。

## 坐标变换契约（背景网与坐标框同映射）

画面中**背景坐标网、坐标框、闭环轨迹、状态点全部由同一个 \(F_s\) 产生**：

\[
F_s(x_1,x_2)=(x_1,\ x_2+s x_1^2),\qquad s:1\to0 .
\]

- \(s=1\)：画面是 \(\Phi\) 作用下的相平面。直立格线 \(x_2=q\) 被拉成抛物线族
  \(z_2=q+z_1^2\)，竖线族 \(x_1=\mathrm{const}\) 保持竖直，拧歪的 \(x\) 轴成为
  \(z_2=z_1^2\) 的抛物线——**非线性剪切**而非旋转/缩放，故坐标网必须同步弯曲，
  否则会把变换误读成“只有轨迹动”。
- \(s=0\)：\(F_0=\mathrm{id}\)，坐标网、坐标框、轨迹同时回到直立 \(X\) 系。
- 网格源格点取到 \(\text{GRID\_Y\_MIN}=Y_{\min}-X_{\max}^2\)，保证
  \(F_s(\text{源格})\) 在整个 \(s\in[0,1]\) 都覆盖视口。

## 时间与几何

| 视频秒数（约） | 画面 / 模型时间 |
|---|---|
| 0–0.75 | 建立：弯折坐标网 + \(F_s(s=1)\) 拧歪轴、z 标签、**z 坐标闭环系统**与四个种子点 |
| 0.75–10.75 | **拧歪坐标下**闭环螺旋 t=0→10（网、轴、轨同步保持拧歪） |
| 10.75–21.75 | **还原** \(s:1\to0\)：网与轴回正、轨变成欧氏像；物理钟冻结在 10 |
| 21.75–21.925 | 轴标签 \(z_1,z_2\to x_1,x_2\)，**z 坐标公式淡出**，旧亮尾迹淡出 |
| 21.925–22.10 | **x 坐标等价系统淡入**（与上一步共用同一个 0.35 s 切换窗） |
| 22.10–31.10 | 运动点重置到 x0，按同一闭环重跑 t=0→10（淡色全轨迹保留） |
| 31.10–32.00 | 所有动画冻结 |

全程无标题、无图例、无结论字幕；左上角只有一块随坐标系切换的公式读数
（MathTex，`make_formula(frame)`，全部用 `BOLD_TEX_TEMPLATE` 排成粗体）：

- 坐标关系与主体联立式使用相同字号 23、不透明度 1，采用同一粗体 TeX 模板；
- 主体（`cases` 联立两行，无左侧向量前缀，纯分量方程）按**画面当前坐标系**取值：

| 阶段 | 画面坐标系 | 公式主体 |
|---|---|---|
| 建立 → 拧歪运动 → 还原（0–21.925 s） | 拧歪 \(z\) 系 | \(\begin{cases}\dot z_1=z_2\\ \dot z_2=-z_1-0.8z_2\end{cases}\) |
| 欧氏重跑（21.925–32 s） | 直立 \(x\) 系 | \(\begin{cases}\dot x_1=x_2+x_1^2\\ \dot x_2=-x_1-0.8(x_2+x_1^2)-2x_1(x_2+x_1^2)\end{cases}\) |

两版共用同一左上角锚点，切换时**先淡出 z 版再淡入 x 版**（`T_LABEL_SWITCH_SHARE_OUT/IN`
各占 0.35 s 切换窗的一半），所以两套坐标系不会同屏混排。坐标关系首行说明 x 版是 z 版的等价系统。
此处显示系统方程是用户的明确要求，优先于样式指南「不强加模型方程」的默认值。

读数放在一块白色静默底板（`FORMULA_PANEL_PADDING .13`，z_index 9）上：坐标网现在一直铺到画幅
边缘，底板给出指南 §3.3 要求的「读数安静区」，它只压掉网线，不压任何运动曲线——左上角在整段
运行中都不在运动包络内（见下）。

版面（实测于 854×480 预览成片；字号/行距按成片像素给出，非源码参数）：

| 项目 | 修订前 | 修订后 |
|---|---|---|
| 画面墨迹横向范围 | x∈[147, 705] px（左右各留 147 px 白边） | x∈[25, 811] px（左右各留 25/42 px） |
| 坐标网线 | 1 px 芯 (235,235,235) ≈0.6 px | 1 px 芯 (223,227,230)＋1 px 软边 ≈1.0 px |
| 坐标轴线 | 2 行 (145,145,145) ≈1.1 px | 2 行 (78,78,78) ≈1.7 px |
| 公式首行（坐标关系） | 高 7 px、宽 86 px | 高 12 px、宽 114 px |
| 公式主体（cases 两行） | 高 37 px、宽 229 px | 高 43 px、宽 300 px |
| 坐标轴标签 `x_1`/`x_2` | 高 11 px | 高 16 px（宽 25/26 px） |
| 状态点 | 半径 .075 ≈ 4.5 px | 半径 .105 ≈ 6.3 px（实测实心芯 ≈13 px） |

公式墨迹 z 版 x∈[26, 157] px、x 版 x∈[26, 325] px，首行 y∈[26, 37] px、主体 y∈[49, 91] px，
四周不出画；轨迹/尾迹/动点（洋红 `#C026A7`）墨迹 x∈[254, 589] px、y∈[152, 435] px，
与读数在**竖直方向**完全分开（读数底边 91 px < 运动顶边 152 px），互不遮挡。

## 排版与字重修订（本次）

按用户要求重排整幅画面：减少四周与主体内部留白、加大加粗各类线条与字体。

- **画幅填充**：绘图区由 `x_length 9.3 / y_length 6.6` 放大到 `AXES_X_LENGTH 12.7 /
  AXES_Y_LENGTH 7.4`（场景单位），坐标网与坐标框几乎铺满 16:9 画幅；左右白边由 147 px 降到
  25/42 px。数据范围 `X_MIN..X_MAX`、`Y_MIN..Y_MAX` 与模型、几何映射、时间轴均未改动，
  改变的只是「同一数据范围画得更大」。
- **线宽加粗**：网 1.0→1.7、坐标轴 1.8→2.8、淡色全历史 1.8→2.6、亮尾迹 1.4→5.6 改为 2.0→7.0、
  轴端箭头 1.7→2.6、状态点半径 .075→.105；网步长 .52→.40（画面上网线间距基本不变，约 49 px）。
- **字体加粗**：全部数学文本改用 `BOLD_TEX_TEMPLATE`（`TexTemplate` + 文档级 `\boldmath`），
  由 LaTeX 字库出粗体，而不是给字形加描边伪造粗体。实测墨迹密度由 0.071 升到 0.083–0.097，
  字宽随之变宽（x 版公式 229→300 px），故公式字号取 20→23、坐标关系 15→17、轴标签 30→40。
- **读数静默区**：新增白色底板 `FORMULA_PANEL_PADDING .13`（z_index 9，公式 10），
  只遮网线，不遮运动。
- **坐标标签定位**：`x_label_position(axes, s)` 把 x 轴标签放在弯曲轴端箭杆**正下方**
  （`X_LABEL_DISTANCE .60`、沿轴向偏移 `X_LABEL_X_SHIFT -.15`），因此它既不会压在拧歪的
  抛物线上，也不会被推到画幅右缘外；`y` 标签按 `Y_LABEL_OFFSET` 放在 y 轴尖端右侧。
  这条规则由 `AxisLabelLayoutTests` 对 \(s\in[0,1]\) 逐点核验。
- **测试口径更新**：`test_readout_fits_the_frame_and_clears_the_motion` 原先要求读数与运动
  **横向**也分开；画幅放大后运动带随之外移，横向分离已无必要且与画面排布冲突，
  改为「读数整体位于运动带之上（`bottom ≥ max_y + FORMULA_CONTENT_CLEARANCE`）＋
  读数包围盒与运动包围盒不相交」——即真正的「不遮挡」判据。

## 画面元素与配色

| 元素 | 源码 token | 说明 |
|---|---|---|
| 背景坐标网 | `GRID_COLOR #8C99A6`，`GRID_WIDTH 1.7`，`GRID_OPACITY .34`，步长 `.40` | 与坐标框共用 `F_s` |
| 坐标轴 | `AXES_COLOR #333333`，`AXIS_WIDTH 2.8` | 拧歪时 \(x\) 轴抛物线在框内裁剪（`visible_fs_x_endpoint`） |
| 轴端箭头 | `AXIS_TIP_WIDTH 2.6`，`AXIS_TIP_LENGTH .22`（数据单位） | 随坐标框同步变形 |
| 坐标轴标签 | `AXIS_LABEL_FONT_SIZE 40`，`BOLD_TEX_TEMPLATE` | `z_1/z_2 → x_1/x_2`，粗体 |
| 轨迹/尾迹/状态点 | `PATH_COLOR #C026A7` | 淡色全历史（宽 2.6、透明度 .40）＋按年龄渐变的亮尾迹（32 段、模型时间窗 2.2、宽 2.0→7.0）＋实心点（半径 .105） |
| 公式文字 | `TEXT_COLOR #2B2B2B`，`FORMULA_FONT_SIZE 23`／`FORMULA_REL_FONT_SIZE 17`／`FORMULA_REL_OPACITY .85` | MathTex（`BOLD_TEX_TEMPLATE`）；联立系统 + 坐标关系首行，`FORMULA_BLOCK_BUFF .18`、`FORMULA_MARGIN .30` |
| 读数底板 | 白，`FORMULA_PANEL_PADDING .13` | 静默区，只压网线 |
| 底色 | 白 | |

图层顺序（z_index）：网 0 → 轴 1 → 轴端箭头 2 → 轴标签 3 → 淡色全轨迹 4 → 亮尾迹 5 → 状态点 6 → 读数底板 9 → 公式 10（`FORMULA_Z_INDEX`）。

背景流线由 `stability_definatone/_shared/mapped_flow_field.py` 积分后冻结，源场是物理闭环
`closed_rhs(x)`。每个固定 \(s\) 显示
\[
\dot y=DF_s(x)\,closed\_rhs(x),\qquad y=F_s(x),
\]
不包含 \((\partial F_s/\partial s)\dot s\)；形状随同一 `warp` tracker 以 \(F_s\) 映射，亮带由模型钟驱动。

- 流场分两层：稀疏底层 `cell=(3.0,2.9)`、`opacity_scale=.34`、色 `#9AA7B2`；局部近轨迹层 `cell=(1.05,1.05)`、`opacity_scale=.75`、色 `#758491`。以更宽局部格点减少重叠螺旋族采样，并让局部真实流线比稀疏底层略突出，保留洋红相轨的视觉优先级。接受条件按**显示坐标中的最小间距**计算：流线与解析相轨分别经 \(F_s\) 和当前 `Axes.c2p` 映射，在包含端点的101个均匀 \(s∈[0,1]\) 样本上测量精确线段间距；两层均要求至少 `0.045` Manim 场景单位。该值是显示场景单位而非源数据单位，相当于 854×480 预览约 2.7 px、1920×1080 输出约 6.1 px（按画幅宽度/`config.frame_width` 换算）。这是采样网格检测，不代表连续 \(s\) 下界。实现预先映射复用轨迹的101组折线，并用分块 AABB 保守下界排除不可能达到当前最小间距的线段对；剩余线段对仍精确求解。测试度量局部覆盖率和显示间距。

## 命令

在本目录运行（manim 0.22.0、Python 3.14）：

```bash
python3 -m unittest test_feedback_linearization_closed_loop -v

manim -ql --config_file ./manim.cfg \
  feedback_linearization_closed_loop.py FeedbackLinearizationClosedLoop
```

`-ql` 预览目标为 854×480、15 fps；正式规格为 1920×1080、30 fps。
片头所有 updater 在显示前初始化，坐标网、坐标框、路径/状态点、向量场、轴标签与公式从第 1 帧起即完整可见；首个 `.75 s` 静止保持，无渐入。左上角首帧以大括号联立显示 \(z\) 系闭环方程；切至 \(x\) 坐标阶段时同步改为等价 \(x\) 系联立方程。

| 角色 | 路径 | 说明 |
|---|---|---|
| 预览副本 | `feedback_linearization_closed_loop_preview.mp4` 与 `FeedbackLinearizationClosedLoop/feedback_linearization_closed_loop_preview.mp4` | 两份字节相同 |
| 正式交付 | `feedback_linearization_closed_loop.mp4` 与 `FeedbackLinearizationClosedLoop/feedback_linearization_closed_loop.mp4` | 两份字节相同 |
| Manim 中间输出 | `media/videos/FeedbackLinearizationClosedLoop.mp4` | 渲染产物（gitignore） |

预览 H.264/yuv420p、854×480、15 fps、481 帧、32.066667 s；两副本 SHA-256 `b55facd778d853675767466f808991ff06be4a0fc8d35e3fd54c70979e5ab375`。
正式交付 H.264/yuv420p、1920×1080、30 fps、962 帧、32.066667 s；两副本 SHA-256 `7721d97d4374afbe1d732b51e49f5ebbcc5153bc4d513ecd8e4674f2de807433`。
正式片 `poster.png`（15 s）与 `final_frame.png`（末 0.2 s）SHA-256 分别为 `60fc444cc4e46457053c1f89fb1ba5eb1fe854556f61e90670d8584db98a3a72`、`c2a87bc19c0b39873ed2d23ad0742133246e76deb720af6e58a8cb987c802731`。

首帧已从正式 MP4 抽取检查：大括号联立 \(z\) 方程、坐标关系、网格、坐标轴、场线、轨迹点均可见。定稿引言后未重跑完整测试套件；此前完整闭环套件耗时过长而中止。本轮未做性能基准或完整最终碰撞验证。
