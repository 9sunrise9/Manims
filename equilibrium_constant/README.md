# M06 · 常值平衡点（equilibrium_constant）

**唯一命题**：`x*` 是与时间无关的**同一个**状态，且 `f(t, x*) = 0` 对所有 `t` 成立；
一个时刻的瞬时零点不足以构成常值平衡点。

```text
源文件    equilibrium_constant.py      场景类 EquilibriumConstant
测试      test_equilibrium_constant.py 14 项契约/回归测试（14 passed, 1.92 s）
成片      equilibrium_constant.mp4     1440×1080 @30，8.8 s（264 帧），136204 bytes，无音轨
抽帧      opening.png 0 s · high.png 2.7 s · low.png 5.7 s · hold.png 8.7 s（r1.4 重制）
局部配置  manim.cfg                    1440×1080 / 30 fps
渲染证据  media/<run-id>/              预览、成片、Tex 缓存（按运行目录独立，gitignore）
```

> **r1.3 修订（已完成限项移除，交付待验收）**：按用户最终决定，移除底部时间轨/进度点
> 与结尾白帧硬复位；片子停在 `t = 2π` 的 hold 上收尾，共 1.2 + 6.0 + 1.6 =
> **8.8 s（264 帧）**。数学模型、几何、6 秒线性时钟、1.2 s 开场与原有构图全部保持
> 不变；本次**没有**做任何叙事/教学层面的重设计。

> **r1.4 修订（2026-11-01 统一画面，已实现并完成本轮验证；最终成片视觉复核 PASS）**：
> 新增低对比模型等距满幅网格（轴名实际包围盒外扩净空处裁线，不用白板）；轴端原生正向箭头
> 延伸到画幅边缘内侧（`AXIS_EDGE_MARGIN = 0.34`）；公共帧映射把 `x*` 放到画幅中心并放大到
> `MODEL_SCALE = 2.2`（等比例、不各向异性拉伸）。保留无底部进度条、无结尾白帧、
> 8.8 s（1.2 + 6.0 + 1.6）时钟与模型/场箭/采样/平衡点契约；用户最新的 8.8 s 优先于
> r1.2 设计稿 9.3 s 默认。证据：14 passed（1.92 s）；960×720 预览与 1440×1080 成片均
> exit 0；成片 SHA-256 `66edd7…b31c`、136204 bytes，全片解码 exit 0；四张抽帧重制；
> headless Chromium 本地 HTTP 实播 0→8.8 s（ended=true，error=null，8806.3 ms）；
> `agent://UnifiedM06Review` 文档跟进 PASS；`agent://UnifiedM06Vision` 对**最终成片**
> （sha256 `66edd7…b31c`）四项视觉 PASS。视觉 PASS 不构成教学/概念验收。

## 1. 数学契约

```text
ẋ = [−a·I + ω(t)·J] (x − x*)
a  = 0.3
ω(t) = 1 + 0.3 sin t           ∈ [0.7, 1.3]，周期 2π
J  = [[0, −1], [1, 0]]         标准逆时针旋转
x* = (2, 1)                    非零平衡点，与原点明显不同
```

等价分量写法（源码 `field`，`y = x − x*`）：

```text
f₁ = −a·y₁ − ω(t)·y₂
f₂ =  ω(t)·y₁ − a·y₂
```

- `y = 0 ⇒ f ≡ 0`：`x*` 在所有时刻都不动 ⇒ 常值平衡点，不是瞬时零点。
- 场确实随时间变：`‖f(t, x)‖ = √(a² + ω(t)²)·‖x − x*‖`。
  `t = π/2`（`ω = 1.3`）与 `t = 3π/2`（`ω = 0.7`）之间：
  - 场长比 `√1.78 / √0.58 = 1.751846316673178`（≈ 1.751846）
  - 方向角 `arg(−a + iω)` 由 `102.9946°` 变到 `113.1986°`，摆动 **10.203974°**
  因此画面以「长度变化为主、方向变化为辅」表达 `ω(t)`。
- 固定平移仍是 `z = x − x*`，`ż = f(t, z + x*)`；本片**不积分**任何运动状态，
  因此没有轨迹、没有尾迹、没有状态点。
- 仅出现在测试里的闭式参考（不上屏、不进渲染路径）：

  ```text
  Θ(t, 0) = t + 0.3(1 − cos t)
  x(t) = x* + e^{−a t}·R(Θ(t,0))·(x₀ − x*)
  ```

## 2. 画面契约

| 项 | 内容 |
|---|---|
| 画幅 | 1440×1080、4:3、30 fps；场景框 10.8 × 8.1 单位（133.33 px/单位） |
| 坐标 | 公共帧映射：`x* = (2,1)` 在画幅中心；x/y 共用 `MODEL_SCALE = 2.2` 场景单位/模型单位 ⇒ **等比例**；可见轴端 = 画幅边缘内缩 `AXIS_EDGE_MARGIN = 0.34`（x 轴长 10.12、y 轴长 7.42 场景单位） |
| 轴箭头 | 原生 `Axes(tips=True)` 正向箭头；x 尖端在右缘内侧、y 尖端在上缘内侧；负向端延伸到左/下缘附近，无起点箭头 |
| 轴名 | 只有 `x_1`、`x_2` 两个短符号（MathTex，font_size 44），分别在正向箭尖上方/右侧；实际包围盒留在画幅内（`AXIS_LABEL_FRAME_MARGIN = 0.12`） |
| 背景网格 | 低对比浅灰 `#D9D9D9`、线宽 1.0；模型等距 `GRID_STEP = 0.5`（屏幕间距 1.1），铺满画幅；在轴名包围盒外扩 `GRID_LABEL_CLEARANCE = 0.14` 的净空处裁线，不铺白板 |
| 平衡点 | `x* = (2, 1)` 深灰 `#333333` 实心点，半径 0.085；**此处永远没有箭头** |
| 采样 | 4 个固定十字（`x*` 加减 (±1.5, 0)、(0, ±1.5)），十字半臂 0.10、线宽 2.2、色 `#8C99A6`；它们是**场采样位置**，不是初值也不是状态 |
| 场箭 | 4 支，色 `#8C99A6`、线宽 3.4、箭尖长宽 0.17；方向 = 该时刻真实 `f`，**长度 = 公共比例 0.5 × ‖f‖**（不做归一化） |
| 时间轨 | **无**：不画时间轴、起点/终点刻、端帽或进度点 |
| z（后 → 前） | 网格 −1 → 场箭 0 → 采样十字 1 → 轴/轴名 2 → 平衡点 3 |

构图：`x*` 在画幅中心，原点在画面左下（模型 (0,0) ⇒ 场景 (−4.4, −2.2)），
二者画面距离 `√5 × 2.2 ≈ 4.92` 场景单位（≈ 656 px），明显不同；
四个采样点在 `x*` 周围 1.5 模型单位半径上，放大后主体（3 × 3 模型单位）约占画幅高 81%，
全部真实场箭尖都留在画幅内（测试里有主体不裁切断言）。

## 3. 时钟契约

影片秒 `s`、模型时间 `t`；`t(s) = 2π(s − 1.2)/6`（运动段），线性、无缓动。
| 段 | 影片秒 | 帧（30 fps） | 模型时间 | 画面 |
|---|---|---|---|---|
| 静 | 0.0 – 1.2 | 0 – 35 | `t = 0` | 完整开场：等比例平面、`x*`、4 十字、4 支真实场箭 |
| 动 | 1.2 – 7.2 | 36 – 215 | `t: 0 → 2π` | 单一时钟驱动 4 支真实场箭；2.7 s ↔ `t = π/2, ω = 1.3`；5.7 s ↔ `t = 3π/2, ω = 0.7` |
| hold | 7.2 – 8.8 | 216 – 263 | `t = 2π` 冻结 | 场回到周期相位（与 `t = 0` 同向同长），`x*` 原位、仍无箭头；**全片停在该收束帧** |

合计 **8.8 s = 264 帧**。结尾不接白帧/复位（r1.3 移除白帧硬复位）；
`hold` 帧与 `t = 0` 的静帧同相位但构图上没有任何额外标记。

## 4. 渲染命令与产物

本机配置：`/opt/miniconda3/bin/manim`（Manim Community 0.22.0）、
`/opt/miniconda3/bin/python3`、LaTeX 在 `/Library/TeX/texbin/latex`。
**在本目录运行**；每次渲染给一个独立运行目录 `./media/<run-id>/`，模块会把
`media_dir / tex_dir / text_dir` 全部收进这一个目录，不与其它运行共享缓存、也不写到
本目录之外（`--media_dir` 指到场景目录外时退回 `media/run-<时间戳>-<pid>/`）。

实际执行的命令（r1.4，2026-11-01，全部在本目录运行）：

```bash
cd equilibrium_constant
python3 -m pytest test_equilibrium_constant.py -q -p no:cacheprovider
/opt/miniconda3/bin/manim -r 960,720 --fps 30 --format mp4 \
  --media_dir ./media/unified-preview-fixed-1101 equilibrium_constant.py EquilibriumConstant
/opt/miniconda3/bin/manim -r 1440,1080 --fps 30 \
  --media_dir ./media/unified-final-1101 --format mp4 equilibrium_constant.py EquilibriumConstant
```

产物状态（r1.4，实际核对）：

```text
media/unified-final-1101/videos/equilibrium_constant/1080p30/EquilibriumConstant.mp4  # 本轮成片
equilibrium_constant.mp4  # 成片原样副本（136204 bytes）
opening.png / high.png / low.png / hold.png  # 本轮成片抽帧 0 / 2.7 / 5.7 / 8.7 s（已重制）
```

交付文件实测（本目录就地核对）：

```text
equilibrium_constant.mp4
size   136204 bytes
sha256 66edd76e672b7119bb721a3ebcf3f45202d424e7443e6f38a492b284bdb6b31c
spec   H.264 (High), yuv420p, 1440×1080, 30 fps, 264 帧, 8.8 s, 无音轨
decode ffmpeg -v error -xerror -i equilibrium_constant.mp4 -f null -  → 退出码 0（全片解码无错）
play   headless Chromium 本地 HTTP：0 → 8.8 s，rate = 1，ended = true，error = null，
       elapsed = 8806.3 ms，1440×1080；播放结束后 tab/server 已关闭
```

历史版本（不对应 r1.4 网格/满幅轴/放大几何）：

- r1.3（8.8 s，无时间轨/无白帧）：106632 bytes，sha256
  `1925521ef94dcaeccab8716adf32b33d592ec756d6db0175c4f4b8e7cc3968b6`。
- 更早 9.3 s（含时间轨与白帧）：116423 bytes，sha256
  `12d9a84af1371fd0f22bb73249ceebb1d00102e95084566a1028b8db0fe53e3c`；旧 `white.png`
  （白帧抽帧）已删除。

## 5. 实现决定

- **只画真实场，不做归一化**：箭长由 `FIELD_ARROW_SCALE × ‖f(t, x)‖` 决定，
  四个采样点共用同一比例；`ω` 变小 ⇒ 箭明显变短，这是本片最重要的可读性对比。
- **原生 Arrow 更新**：每帧只调 `Arrow.put_start_and_end_on(start, end)`，其中
  `start = c2p(sample)`、`end = c2p(sample + 0.5·f)`。`Arrow` 的 tip 尺寸由
  `tip_length=0.17` 固定，`put_start_and_end_on` 内部是刚体变换 + 均匀缩放，
  因此箭尖顶点始终落在真实端点、箭尖不被拉伸。不手工搬 tip、不改点集。
- **单一时钟与逐帧重绘（历史 bug 已修正并保留回归测试）**：一个 `ValueTracker`
  只驱动 4 支场箭。早期版本曾出现「场箭整片冻结、只有时间轨在动」：Cairo 的静帧
  缓存只把「z 序中第一个带 updater 的 mobject 及其之后」当作 moving
  （`Scene.get_moving_mobjects` 取首个 moving 成员的尾部），旧实现把 updater 挂在
  `axes`（z = 2），于是 z = 0 的场箭层与 z = 1 的十字被烤进静帧。修正：把 updater
  移到场箭组（最低绘图层 z = 0），并保留两条回归测试——
  `test_field_arrows_are_classified_as_moving_by_cairo`（真实
  `Scene.get_moving_and_static_mobjects` 断言 4 支箭在 moving、0 支在 static）与
  `test_field_arrows_move_at_quarter_and_three_quarter_phases`
  （α = 0.25 / 0.75 快照；避开 `t = π`，因为 `ω(π) = ω(0)` 使场与开场逐值相同）。
- **配置边界**：模块层设置 `frame_width / frame_height / background_color`，
  并把 `--media_dir`（或 `manim.cfg` 默认值）解析成绝对路径后把
  `media_dir / tex_dir / text_dir` 一起收到该运行目录内；`pixel_width`、`frame_rate`
  不在模块层设置，因此 `-ql / -qh / -r / --fps` 照常生效。
- **结尾（r1.3 新）**：`hold` 之后不再 add 白矩形/白帧；时间轨构建函数、时间轨常量
  （`RAIL_*`）、`Z_RAIL / Z_WHITE / WHITE_DURATION`、`_build_white_reset` 等全部删除。
  片子最后一帧即 `t = 2π` 收束帧。

- **公共帧映射（r1.4）**：`MODEL_SCALE = 2.2`，x/y 同比例；`x*` 放在画幅中心，轴长各为
  `帧宽/帧高 − 2×0.34` 场景单位，因此正向箭尖与轴名都留在画幅内，负向轴腿延伸到左/下缘附近。
  可见模型范围由比例与画幅导出（旧的 4.4 × 4.4 方轴不再使用）。
- **背景网格（r1.4）**：按 `GRID_STEP = 0.5` 模型单位生成水平/竖直线，端点越过画幅
  `GRID_OVERDRAW = 0.3`；对每个轴名的**实际包围盒**外扩 `GRID_LABEL_CLEARANCE = 0.14`，
  与网格线求交后拆成多段（`_clip_line_segments`），不使用白色底板。
- **轴端与轴名（r1.4）**：`Axes(tips=True)` 只保留正向原生箭头；轴名 `next_to` 箭尖后按实际
  包围盒平移回画幅内（`_keep_label_inside_frame`），不缩放、不改字形。
- **保留（r1.4 不变）**：模型/场/采样/平衡点、`FIELD_ARROW_SCALE = 0.5`、单一时钟
  1.2 + 6.0 + 1.6 = 8.8 s、无底部进度条、无白帧；updater 仍在最底层动态组（场箭，z = 0）上，
  网格是更低 z = −1 的静帧。

## 6. 验证记录

以下为 **r1.4（2026-11-01 统一画面）本轮已执行**的证据：

- **契约测试**：`python3 -m pytest test_equilibrium_constant.py -q -p no:cacheprovider`
  ⇒ **14 passed in 1.92 s**。原有模型/平衡点、闭式参考解、公共比例场箭、Cairo moving、
  四分之一/四分之三相位、线性时钟与 hold/收束测试全部保留；新增等比例映射/画幅中心/
  轴端安全线/主体不裁切、网格模型等距与满幅覆盖、网格对轴名包围盒净空裁切、正向箭尖与
  轴名在画幅内三类回归。hold 测试只保留行为断言（waits / 唯一 6 s 线性 play / 唯一开场 add /
  结尾 hold / final `t = 2π` / 264 帧），不再锁 add 列表里 VGroup 的类型计数
  （`Axes` 本身是 `VGroup` 子类）。
- **预览渲染**：960×720 命令 ⇒ **exit 0**；同源 1440×1080 成片命令 ⇒ **exit 0**。
- **成片编码/解码**：H.264 High、yuv420p、1440×1080、30 fps、264 帧、8.8 s、无音轨；
  `ffmpeg -v error -xerror -i equilibrium_constant.mp4 -f null -` 退出码 0。
  root `equilibrium_constant.mp4` 是成片输出的原样副本，SHA-256
  `66edd76e672b7119bb721a3ebcf3f45202d424e7443e6f38a492b284bdb6b31c`、
  136204 bytes。
- **抽帧**：`opening.png / high.png / low.png / hold.png` 从本轮成片按
  0 / 2.7 / 5.7 / 8.7 s 重制。
- **真实播放**：headless Chromium 通过本地 HTTP 播放本轮成片——0 → 8.8 s，rate = 1，
  ended = true，error = null，elapsed = 8806.3 ms，画面 1440×1080；播放结束关闭 tab/server。
- **代码/规范/文档审核**：`agent://UnifiedM06Review` 对源码/规范 PASS，文档跟进亦 PASS；
  该结论不包含教学效果或用户验收。
- **最终成片视觉审核（PASS）**：`agent://UnifiedM06Vision` 在**最终成片**
  sha256 `66edd76e672b7119bb721a3ebcf3f45202d424e7443e6f38a492b284bdb6b31c`
  上 PASS 四项统一画面要求：
  · 满幅网格：0.5 模型单位 = 146.7 px，x/y 同距，铺到四边；轴名净空、无白板；
  · 轴箭头：右/上箭尖在画幅内约 42 px，箭尖完整；负向轴腿到左/下缘附近；
  · 无底部时间进度条：全部 264 帧底部均无进度条/进度点；
  · 无白尾：末帧 263 为完整图形，hold 216–263 冻结；`opening/high/low` 对应帧
    0/81/171，hold 帧 261 冻结；高/低相位箭长差保留，`x*` 全程居中不动。
  该 PASS 只覆盖四项统一画面与上述可见项，不构成数学/教学验收。

### 四项统一要求 → 当前证据

| 要求 | 实现 / 测试 | 视觉 / 播放证据 |
|---|---|---|
| 无底部时间进度条 | 源码无时间轨/端帽/进度点；hold 测试断言唯一开场 add、两次 wait（1.2 / 1.6）与唯一 6 s 线性 play | 最终成片全部 264 帧无底部进度轨（vision PASS） |
| 低对比等距网格铺满画幅 | `GRID_STEP = 0.5` 模型等距、`GRID_OVERDRAW = 0.3` 越界；等距/覆盖/轴名净空裁切三项测试 | 最终成片 0.5 模型单位 = 146.7 px，四边铺满，轴名净空、无白板（vision PASS） |
| 轴箭头到边、主体放大且不裁切 | 公共帧映射 `MODEL_SCALE = 2.2`、`x*` 居中、`AXIS_EDGE_MARGIN = 0.34`；轴端/箭尖/轴名在画幅内与主体不裁切断言 | 最终成片右/上箭尖内缩约 42 px 且完整，四边轴腿到位（vision PASS） |
| 无结尾空白/白帧 | hold 至 8.8 s、末帧保留；hold 测试断言 `events[-1]` 为 hold wait、final `t = 2π`、264 帧 | 末帧 263 非空白、hold 216–263 冻结（vision PASS）；headless 播放 ended=true |

### 历史：r1.3 旧版面证据（不对应 r1.4 几何）

- r1.3 契约测试 11 passed in 1.72 s；成片 106632 bytes、SHA-256
  `1925521ef94dcaeccab8716adf32b33d592ec756d6db0175c4f4b8e7cc3968b6`；
  H.264/yuv420p/1440×1080/30 fps/264 帧/8.8 s；全片解码 exit 0；
  0 / 2.7 / 5.7 / 8.7 s 抽帧。
- r1.3 限项视觉审核：`agent://TrimVision` 只对「移除时间轨 + 白帧收尾 + 运动可见性」PASS，
  不构成本版几何或教学验收。
- 更早 9.3 s 成片与旧 reviewer / 数学终审 PASS 均属旧版本；本版数学模型未改，
  但未重跑新的数学终审。

**明确不做/未做与限制（不得当作已完成）**：

- 用户此前仍报告**概念不清楚**；常值平衡点的**概念理解尚未被接受**。本轮只做四项统一
  画面几何，**未做教学/叙事重设计**，也未获该授权。
- 数学模型、时间映射（8.8 s：1.2 静 + 6.0 动 + 1.6 hold）、场箭公共比例、四个采样点、
  `x* = (2,1)`、无轨迹/无新文字均未改；用户最新的 8.8 s 要求优先于 r1.2 设计稿 9.3 s 默认。
- `agent://UnifiedM06Vision` 的 PASS 覆盖**最终成片**的四项统一画面与列出的可见项，
  不包含数学正确性、教学效果或用户验收。reviewer 的 PASS 覆盖源码/规范/文档，
  同样不包含教学效果或用户验收。
- 实播证据为 headless Chromium 本地 HTTP；未记录原生播放器（QuickTime）人工全片目视。
  未做 Slidev 引用/内嵌、deck 构建与静态导出。
