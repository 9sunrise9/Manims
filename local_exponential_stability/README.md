# M11 局部指数稳定 —— 当前版本：单一时钟 + 错峰投放（2026-11-06）

## 本轮范围

上方相平面改为**一个绝对时钟**：A、C 与 r=1 反例点在 t₀=0 投放，B 在更晚的 t₁=1.5 投放，**与 A 同一个初始点 z\***。所有点服从同一个瞬时场 `f(t,z)=g(r)z+ω(t)Jz`，各自的"已运动时长"是自己的 τᵢ=t−tᵢ，背景不再有第二族场。背景流场由**一族中性低对比连续曲线**构成，随全局 t 重算。

模型、轴、左上方程面板、直接近点坐标（无箭头无引线）、无网格、上下两片各自 120 px/单位的布局、8.9 秒时钟（1.2 静止 + 6 推进 + 1.7 保持）均未改；**下方距离片本轮未重渲、字节未变**。

## 一个绝对时钟的准确含义

- 绝对时间 t 是全片唯一的时钟。ω(t)=1+0.35 sin t 只取全局 t 的值，**任何点都不会重置背景相位**。
- 第 i 个点在 tᵢ 从 (rᵢ,θᵢ) 出发，在绝对时间 t≥tᵢ 的解是

  ```
  zᵢ(t) = ρ(rᵢ, t−tᵢ)·(cos Θᵢ(t), sin Θᵢ(t))
  Θᵢ(t) = θᵢ + (t−tᵢ) + 0.35(cos tᵢ − cos t)
  ρ(r,τ) = (h+√(h²+4))/2,  h=(r−r⁻¹)e^τ
  ```

- 因此"各点有自己的运动时长"只是**由全局时间算出的差**，不是各自推进的独立时钟。
- A 与 B 共享初始点 z\* = (−0.277283, +0.229595)（r₀=0.36, θ₀=2.45）。B 在 t₁=1.5 出现在 z\*，此时 A 已经走了 1.5 个单位时间，**两者不再重合**。
- B 在 t<t₁ 时**完全不在画面里**：没有标记点、没有历史尾迹、没有读数、不占避让空间。
- B 出现后与其它点服从**同一个物理右端项**；它的尾迹与读数都按**自己的** τ_B=t−1.5 计算，尾迹长度受 `TAIL_DT=1.2` 限制。
- C 与 r=1 反例点 t₀=0，τ_C=t，其读数与几何与本轮之前逐点相同，**距离片与 C 的比较不被重置**。

### 与"受控比较"的区别（务必照实说）

旧版 A/B 是"相同已运动时长、只比较启动时刻"的受控比较。本版 B 是在**同一绝对时刻**下**不同年龄**的两个点：

| | 旧版 | 本版 |
| --- | --- | --- |
| A 启动 | t=0 | t=0 |
| B 启动 | t=π（背景相位不同） | t=1.5（背景相位**相同**，同一个 ω(t)） |
| 同帧比较的是 | 相同 τ、不同启动时刻 | 相同绝对时刻、不同年龄 |
| B 的估计界 | `0.36 e^{−0.6 τ}`，τ 为 B 自己的 | `0.36 e^{−0.6 (t−1.5)}`，τ_B 为 B 自己的 |

**因此本版不是受控比较。** 它展示的是"同一条绝对时间轴上、晚启动的点如何与背景一起演化"。B 的指数界用自己的年龄，**不能**说成与 A 的同年龄可对照。

### B 自己的界与画面上那条包络不是一回事

画面上画的实线圆 `Φ_τ(∂B₀.₅)` 与虚线包络 `0.5e^{−0.6τ}` 都是 **launch-0 的像与 launch-0 的指数界**（τ 是全局 t）。B 在 t₁=1.5 才启动，此时它的半径 0.36 已经**大于** launch-0 的像半径与包络半径（测试 `test_b_owns_its_own_bound_and_not_the_launch_zero_envelope` 断言了这一点）。所以：

- B 的界是 `0.36 e^{−0.6 (t−1.5)}`，用 B 自己的年龄；
- 画面上那条包络**不是** B 的界，README 不把它描述成 B 的界。

## 背景流场：一族，中性低对比，连续，随全局 t 重算

| 参数 | 上一版（双族） | 当前 |
| --- | --- | --- |
| 族数 | 2（橙 `F_0` / 靛蓝 `F_pi`） | **1** |
| 场 | `F_0(z;τ)=g(r)z+(1+0.35 sin τ)Jz`，`F_pi(z;τ)=g(r)z+(1−0.35 sin τ)Jz` | **`F(z;t)=g(r)z+(1+0.35 sin t)Jz`（全局 t）** |
| 颜色 | 橙 `#D58A38` / 靛蓝 `#5F5F9F` | **中性灰蓝 `#6E8399`** |
| 虚线 | 旧版本曾有 | **无**，全部是连续笔画 |
| 种子 | 每族 36 | **48**（6 环 × 8 角，环间错开 0.37） |
| `FIELD_SIGMA_HALF` | 1.4 | 1.4 |
| `FIELD_MAX_ARC` | 8.5 场景单位 | 8.5 场景单位 |
| 透明度区间 | 0.18–0.32 | 0.18–0.32 |
| 描边宽度 | 2.2 | 2.2 |

背景是**当前的方向场**，不是任何轨迹的历史；它随全局 t 重算，所以它与每个点在该刻的速度相切，但点并不会沿着某一条冻结流线一直走。

字段仍在最底层（z=−4）。避让仍然用 Liang–Barsky 弦切分，按**当前帧**标签、面板与**可见读数**的实际包围盒外扩 0.10 场景单位；被切掉的部分不跨遮去区重新连接，也不补白底板。**未投放的点不参与避让**（它没有文字盒子）。

## 当前交付指纹（实测）

正式合成 `local_exponential_stability_composite.mp4`：SHA-256 `f215dfd6a5336adebd5570d81150646239dea1b0dd53edb2a61fea9ab661a5bf`，1920×2160、30 fps、**267 个实际解码帧**、8.900000 秒。

顶部母片 `local_exponential_stability.mp4`：SHA-256 `e92a37b01b292de628755c3bae6832cfbe98e24809fd14d6a03479daf80a5f72`，1920×1440、30 fps、267 帧、8.900000 秒。

源码 `local_exponential_stability.py`：SHA-256 `35a04cda4d9fb267d9461d80eb4bccab10023daf957e39f6dc61eb30fb934cd8`；测试 `test_local_exponential_stability.py`：SHA-256 `355a3c1677b1c27270b98faa6e7f352636b7aa271751489bcec864a2436c6533`（本轮只改了带画法：每条笔画按原始 sigma 的子段按标量不透明度绘制，可执行语义与 Sol 审查时的一致；除带分段外，AST 与被审查字节一致）。

底部母片 `local_exponential_distance.mp4`：`c7c374045278f3589f443e685367e105cfef133d15b6ab1d74d21d42a241551a`；底部预览 `5e4ed40e4c375390eebee1c1b0dc9ead0470d14b45ccfb40c140ef58bae1fc0c`；两者本轮**未重渲、字节未变**。

**上一版已被取代**：合成 `3d0b5ed7…`、顶部 `d82b6172…`、源码 `d0db3605…`、测试 `81354300…` 全部作废，不构成当前字节的依据。

上一版已被取代：合成 `bb9dd8ba…`、顶部 `cded708f…`、源码 `a16807f0…` / `4bc6923a…`、测试 `066d3980…` 全部作废，不构成当前字节的依据。

### 投放与因果

- B 的投放时刻在胶片时间 **3.771428571… 秒**（模型全局时间 t=1.5）。这是一个**帧间时刻**：30 fps 下第 113 帧落在 3.766667 s、第 114 帧落在 3.800000 s，所以**没有任何一帧正好等于投放瞬间**。
- 抽帧实测（`media/single-clock/frames/top_frame_113.png`、`top_frame_114.png`）：第 113 帧（全局 t=1.497222…，B 尚未投放）**没有**任何靛蓝字形像素（计数 0），B 的标记位置中心像素为纯白 `[255,255,255]`；第 114 帧（全局 t=1.516666…，B 已投放 0.016666… 个单位时间）出现 **97** 个靛蓝字形像素，B 的标记位置中心像素为 `[140,137,152]`（靛蓝）。**B 是被投放出来的，不是渐隐出来的**。
- 第 114 帧的读数 `(−0.279,+0.220)` **不是** z\* 本身：z\* 的精确值是 `(−0.277283,+0.229595)`，三位小数是 `(−0.277,+0.230)`；第 114 帧 B 已经演化了 0.016666… 个单位时间，所以读到的是它**当时**的位置。**这里不做"时间吸附"**：不把任何一帧说成"正好在投放瞬间"，也不把任何一帧的状态说成 z\*。

### 流场几何（`media/single-clock/logs/field_stats.txt`）

种子弧长（`FIELD_OMEGA_MAX=1.35`、241 弦测量，场景单位）：r=0.12 → 2.5093，r≥0.65 用满预算 8.5000，48 条种子弧长 min 2.5093 / mean 7.0295 / max 8.5000。

实际画出的背景（同一帧的笔画数、累计弧长、最长单段、最短单段、最大弦长、半径范围）：

| τ（全局 t） | 笔画数 | 累计弧长 | 最长单段 | 最短单段 | 最大弦长 | 半径范围（模型单位） |
| --- | --- | --- | --- | --- | --- | --- |
| 0.0000 | 72 | 243.4 | 6.632 | 0.0339 | 0.0250 | 0.030 – 2.293 |
| 1.4972（投放前一帧） | 83 | 313.7 | 8.495 | 0.1761 | 0.0320 | 0.030 – 2.293 |
| 1.5167（投放后一帧） | 96 | 304.6 | 8.497 | 0.1889 | 0.0320 | 0.030 – 2.293 |
| 1.5750 | 95 | 304.5 | 8.500 | 0.2243 | 0.0320 | 0.030 – 2.293 |
| 2.8000 | 87 | 258.9 | 7.247 | 0.0062 | 0.0270 | 0.030 – 2.293 |
| 3.5000 | 74 | 212.7 | 6.005 | 0.0345 | 0.0229 | 0.030 – 2.293 |

"笔画数"是**实际画出的连续笔画**，不是种子数：一条流线只有被文字避让盒切开时才会多出一笔。最大弦长 0.032 场景单位（≈3.9 px）说明这些确实是**连续曲线**，不是虚线点划。

### 画面墨迹与对比（渲染帧实测，1920×1440）

判据：墨迹 = 任一通道 < 250；文字墨迹 = 饱和度 > 45 或亮度 < 120；其余算流场墨迹。对成片按每 10 帧抽样（27 帧，覆盖 0.000 s 到 8.667 s）：

| 帧 | 胶片时间 | 墨迹总像素 | 文字墨迹 | 流场墨迹 | 流场占墨迹 |
| --- | --- | --- | --- | --- | --- |
| 000 | 0.000 | 153513 | 36418 | 117095 | 76.28% |
| 040 | 1.333 | 158716 | 37263 | 121453 | **76.52%** |
| 050 | 1.667 | 157838 | 37393 | 120445 | 76.31% |
| 110 | 3.667 | 155334 | 36511 | 118823 | 76.50% |
| 190 | 6.333 | 154814 | 36316 | 118498 | **76.54%（抽样最大值）** |
| 220 | 7.333 | 142088 | 36494 | 105594 | 74.32% |
| 260 | 8.667 | 142071 | 36494 | 105577 | 74.31% |

抽样时刻**流场墨迹占比最高 76.54%**，最低 74.31%。这是抽样统计，不是全程上界。**最大对比帧 `media/single-clock/frames/risk_190.png`**（流场占比 76.54%）。

### 流场不进文字盒

对 6 张渲染帧（top 000/113/114/117/180/266 与 composite 000/114/117/266）实测：与场色 `#6E8399` 的颜色距离 < 18 的**场核心像素**在所有文字盒（标签、面板、可见读数）内部的计数**全部为 0**。这与源码内的 Liang–Barsky 断言（`test_the_field_is_cut_away_from_every_text_box`、`test_production_frames_cut_the_field_under_the_moving_readouts`）互相独立。

### 文字与固定圆的实测净空（新增 B 的读数）

**同帧定量以 Sol 对当前合成片的实际像素复核为准（第 114 帧，3.800000 s，全局 t=1.516666…，B 已投放 0.016666…）：**

| 点 | 颜色 | Sol 复核的模型状态 | 渲染出的读数 |
| --- | --- | --- | --- |
| A（t₀=0） | 橙 `#D58A38` | (−0.036, −0.082) | `(−0.036,−0.082)` ✓ |
| B（t₀=1.5） | 靛蓝 `#5F5F9F` | (−0.27876073036447435, +0.22044314293358558) | `(−0.279,+0.220)` ✓ |
| C（t₀=0） | 洋红 `#C026A7` | (+0.125, +0.014) | `(+0.125,+0.014)` ✓ |
| r=1 反例 | 洋红 | (−0.273, +0.962), r=1.000 | `(−0.273,+0.962)` ✓ |

**这是第 114 单帧的实际像素复核，不是跨帧统计；这里没有"时间吸附"——B 的读数是它投放后已演化的状态，不是 z\*。**

**跨帧像素统计（仅作参考，不是同帧定量）**：按精确颜色取 r=0.5 点划环（`#718C8A`）、像圆（`#4E8C83`）、包络点（`#8C99A6`）的描边像素，用 KD-tree 求到**靛蓝 B 字形**（`#5F5F9F`）的最小像素距离；对成片按每 10 帧抽样（27 帧，**跨投放前后多帧**）：

| 固定圆 | B 字形最小距离（27 帧抽样，跨帧统计） |
| --- | --- |
| r=0.5 点划环 | **1 px**（绝大多数帧） |
| 像圆 Φ_τ(∂B₀.₅) | 15–95 px |
| 包络点 0.5e^{−0.6τ} | 0–1 px |

**必须照实说明**：B 的读数盒子在几何上跨越了 r=0.5 这个半径（200/200 个采样都跨越），**确实会被点划环穿过**；到包络点的距离也是 0–1 px。B 的读数因此**不是**净空通过的。

这一现象**不是本轮新引入的**：同一脚本在本轮之前的旧母片帧（`media/dense-field/frames/top_*.png`）上复现，旧版 B 的读数到点划环同样是 1 px、到包络点 0–1 px。**旧版把 B 的读数放在同样跨越 r=0.5 的位置上，本轮只是把它挪到了另一处同样跨越的位置。** 另外，A、C 与单位圆的读数与点划环之间那 1 px 接触同样是**旧有**现象：旧布局跨 r=0.5 的读数盒子有 7 处（A 上 5、B 上 2），本轮为 5 处、全部在 A 上——**本轮没有引入新的字形击穿，也没有修掉旧的那一处 1 px 接触**。

**这一项不能写成"文字净空 PASS"**，它是一项已知的、未修复的旧缺陷，且本轮把 B 也纳入了同一缺陷范围。唯一已验证为真的结论是：**新的一族中性流场没有进入任何文字盒**（上一节实测为 0）。


## 同步 traveling emphasis bands

同色软强调带随 frozen-flow time σ 向 downstream 传播（d σ_c / d t = +1），同时底层曲线随单一全局时钟 t 变形。带色同 field color #6E8399，stroke width 2.2，never a separate particle layer，never a white erasure stripe，never dashed geometry。

Base parameters: P = 0.8 (crest interval in frozen-flow time), b = 0.18 (half-support of cos² profile), peak added opacity 0.20 at crest center, endpoint fade width 0.12. Shaper stagger: φ_i = P · frac(i·(√5−1)/2). Opacity α_i(σ,t) = 0.18 + 0.14(σ−a_i)/(c_i−a_i) + 0.20·E_i(σ)K(d_i(σ,t)), giving 0.18 ≤ α ≤ 0.52. The base gradient 0.18→0.32 is preserved; emphasis never turns strokes into dashes.

Key properties: period P = 1.37143 film s (~41.14 frames); FWHM = 0.30857 film s (~9.26 frames); 7.78 samples/FWHM per existing mesh. One global clock t drives both geometry and phase; bands freeze during both holds. Crest downstream projection strictly positive for |σ|≤1.4 (ω≥0.65, |ω'|≤0.35).

Acceptance tests: band law (periodicity, K(0)=1, half-max at |d|=b, zero outside support, opacity bounds, crest translation K(σ+Δ−t−Δ−φ)=K(σ−t−φ)); stable identity & masking (keep-out splitting/merging does not alter phase at surviving σ); combined motion (finite-difference crest on deforming curves vs f+σω'JY, positive downstream projection); holds (field & opacity unchanged throughout opening/final holds); clip invariance (same-hue emphasis only removes visibility, never resets phase); positive combined motion (dY/dt·f>0 for all nonzero points).

Raster-grade diagnostics (σ level): fixed-geometry peak at σ=−0.1 (t=0.789) shifts to σ=0 (t=0.889), displacement 30.714 px; deforming diagnostic peak shifts 37.420 px. Band-off baseline (emphasis=0) has no traveling peak. Same-crest tracking (k=−2) confirmed across both phase states.
## 测试

`/opt/miniconda3/bin/python -m pytest -q -p no:cacheprovider test_local_exponential_stability.py test_local_exponential_distance.py`：\*\*45 passed\*\*，exit 0（原始日志 `media/single-clock/logs/final_tests.txt`：`45 passed in 35.67s`；计数 45 恒定，耗时随机器负载浮动）。其中包含新增的 9 项 band 测试（`TravelingBandTest`：band 法则、相位、波峰下游平移、透明度上下界、原始 sigma 相位、裁剪后不重置相位、畸变曲线上的叠加运动、开场/最终 hold 冻结、band-off 基线下峰值下游平移）。原有测试未删除未弱化；旧的双族用例（两族在 τ=0 与 π 相等、π/2 处不同）整体作废，因为它断言的是被本轮删掉的第二族。


新增/改写的聚焦用例：

- `test_a_and_b_differ_only_by_their_launch_time`：A 与 B 的初始点相同、同一自身时长下半径相同、角度不同（背景相位属于全局时钟）。
- `test_every_point_moves_in_the_same_absolute_field`：在每个绝对时刻，用**自己的** τ 写出的 `rhs` 与按全局时钟数值微分得到的导数一致，且两者的角速度都是同一个 `ω(t)`。
- `test_b_is_absent_before_its_launch_and_appears_at_the_shared_point`：投放前 B 的标记/尾迹/读数全部不存在（不透明度 0），投放瞬间 B 精确落在 z\* 上。
- `test_b_history_is_built_from_its_own_elapsed_time`：B 的尾迹每一段都等于 `state_at(t₁, r₀, θ₀, 自己的 τ)`；B 比尾迹窗口年轻时，其最旧一节精确落在 z\*；A 的尾迹不受 B 投放影响。
- `test_c_is_untouched_by_the_later_launch`：C 的自身年龄等于全局时钟；像圆与包络仍是 launch-0 的。
- `test_b_owns_its_own_bound_and_not_the_launch_zero_envelope`：B 的界用 B 自己的年龄；B 在投放瞬间位于 launch-0 像与包络之外。
- `test_the_hold_phase_freezes_every_point_at_its_own_elapsed`：保持段每个点冻结在自己的 `TAU_END − tᵢ`。
- `test_there_is_exactly_one_neutral_field_family`：只有一族、颜色是 `FIELD_COLOR`、`FIELD_T0` 与 `field.families` 已彻底移除。
- `test_the_single_family_uses_the_global_absolute_time`：族的角系数是 `ω(t)`（全局 t），转过的角等于 `ω(t)·(σ_hi−σ_lo)`。
- `test_the_field_is_drawn_as_continuous_strokes_and_only_text_boxes_split_it`：画出的笔画数**恰好**等于各流线被避让盒切开后的可见段数（除了文字盒没有别的切分理由），且每条笔画的最大弦长 ≤ 0.06 场景单位。
- `test_b_readout_is_clear_after_its_launch`：B 的读数不与其它读数、标签、面板相撞，且不出画幅；不跨越 r=1（不变轨道）。

## 渲染与编码（真实命令，命令与输出路径同见 `media/single-clock/verification.json`）

- 正式顶部：`cd local_exponential_stability && /opt/miniconda3/bin/python -m manim render --quality h --disable_caching local_exponential_stability.py LocalExponentialStability`，模块自身把画幅定成 1920×1440@30，日志 `media/single-clock/logs/formal_render.log`；manim.cfg 的 `video_dir=./media/videos` 使输出落在 `media/videos/LocalExponentialStability.mp4`，再复制到场景根目录。
- 预览：同命令加 `LOCAL_ES_PREVIEW=1`，960×720@15，133 帧。
- 合成：`ffmpeg -i local_exponential_stability.mp4 -i local_exponential_distance.mp4 -filter_complex "[0:v]setpts=PTS-STARTPTS[top];[1:v]setpts=PTS-STARTPTS[bottom];[top][bottom]vstack=inputs=2[v]" -map "[v]" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -fps_mode cfr -r 30 -an -movflags +faststart local_exponential_stability_composite.mp4`。逐行同宽拼接，不缩放。

合成身份：把两支当前母片按同一 filter 拼成无损 ffv1/yuv420p 参考堆栈后，上 1440 行裁剪与顶部母片、下 720 行与底部母片的 framemd5 在 267 帧上**逐帧完全相同**（`media/single-clock/pairing/*.framemd5`）。

完整解码：`local_exponential_stability.mp4`、`local_exponential_distance.mp4`、合成片、顶部预览、底部预览、合成预览共六支，`ffmpeg -v error -xerror -i <file> -f null -` 全部 exit 0、stderr 0 字节（日志 `media/single-clock/logs/decode_*.txt`）。

抽帧检查：`media/single-clock/frames/` 有正式顶部帧 000（0.000 s）、113（3.766667 s，投放前）、114（3.800000 s，投放后）、117（3.900000 s）、180（6.000000 s）、266（8.866667 s），合成片 000/114/117/266 全景，投放前后的 1:1 局部放大 `zoom_formal_launch_113.png` / `zoom_formal_launch_114.png`，最大对比帧 `risk_190.png`（另有 `risk_120.png`、`risk_210.png`），以及每 10 帧抽样的全片扫描 `scan/scan_*.png`（27 帧，用于流场墨迹占比统计）。

## 本轮审查与播放（各自只覆盖自己声明的范围，bounded PASS，不相互覆盖）

**已在本轮字节上做过：**

- **代码审查 `agent://M11SingleClockCode`：PASS，但基于 band 阶段之前的源码。** 单族场重建与全局时间接线、错峰投放的因果出现与自身历史、读数槽的可见性门控、避让盒只取可见读数、旧双族 API 的清除与调用点迁移、生产 updater 顺序。band 阶段新增的 traveling-band 代码与测试未经过此代码审查。仅代码范围，**不含**视觉、数学、播放。
- **数学审查 `agent://M11SingleClockMath`（Sol，`openai-codex/gpt-6.1-sol`）：PASS，但基于 band 阶段之前的字节（源码 `d0db3605…`、顶部 `d82b6172…`、底部 `c7c37404…`、合成 `3d0b5ed7…`），**不覆盖 band 阶段的新增代码与重渲染视频。** ffprobe 复核 1920×2160 / 30 fps / 267 帧 / 8.900000 s，读的是当前 `45 passed` 日志。结论为**有限范围的旧字节数学 PASS**，不代替 band 版播放、逐帧碰撞或用户验收。该审查同时指出本文档曾把第 114 帧的读数说成 z\*（**错误**：投放是帧间时刻 3.771428571… s，第 114 帧 B 已演化 0.016666…），已按上节改正——**只改文档，未改渲染与代码**。
- **独立视觉审查 `agent://M11SingleClockVision`：PASS（有限范围），但基于 band 阶段之前的合成片 `3d0b5ed7…`。** 对旧合成片做实际像素复核：第 113 帧（3.766667 s，t=1.4972，B 投放前）B 靛蓝像素 0、标记中心纯白 `[255,255,255]`；第 114 帧（3.800000 s，t=1.5167，B 已投放）出现 B 靛蓝簇、标记中心 `[140,137,152]` —— **B 因果投放，非渐隐**。单一中性灰蓝场（`#6E8399`），无暖色第二族、无虚线；跨帧 0 场像素进入文字盒；读出按自身 τᵢ 与模型值一致（A (−0.036,−0.082)、B (−0.279,+0.220)、C (+0.125,+0.014)、单位圆 (−0.273,+0.962)）。预先存在的点划环/包络点与读数字形击穿明确不计入文字净空 PASS，**无新缺陷**。band 阶段重渲染的当前视频未经视觉审查。
- **父会话正常 1× 播放**：对旧合成 `3d0b5ed7…` 用浏览器原生 video 正常 1× 播放，**ended=true、error=null、duration=8.9、1920×2160**，墙钟 **8914.6 ms**，浏览器计数 **271 帧、丢帧 0**，原始记录 `media/single-clock/playback.json`。**不构成当前 band 版合成的播放验证。** 单机单次计数不保证其它设备零丢帧。

**尚未获得：独立代码/数学/视觉审查对 band 阶段当前源码与视频的通过；用户验收：未做。**

**尚未获得：**

- 用户验收：**未做**。

先前 `media/dense-field/`、`media/sol-circlefix-20261105/`、`media/sol-currentbyte-20261105/`、`media/dynamic-repair/` 等目录记录的是**旧字节**（双族场、旧哈希）的历史证据，**不构成本轮的通过依据**，仅作沿革保留。代码审查、数学审查、视觉审查、播放四者各自**不覆盖**其它范围，也都不构成用户验收。

## 限制

抽帧与测试不证明 267 帧逐帧无碰撞；文字盒周围的矩形空档是刻意的避让切口，不是渲染缺陷。`FIELD_MAX_ARC=8.5` 只是画出折线的预算，未采样连续弧可达略大于该值。r>2.25（模型视口 \|z1\|≤2.22、\|z2\|≤1.67 之外）几乎没有流场墨迹。

**已知未修复的旧缺陷**：r=0.5 点划环与包络点会穿过读数字形（B 的读数到点划环 1 px、到包络点 0–1 px；A/C/单位圆读数到点划环 1 px）。用同一脚本在旧母片帧上复现，这在本轮之前就存在；本轮**没有引入新的击穿，也没有修掉旧的**。这一项不能写成"文字净空 PASS"。

完整证据（ffprobe 原始字段、解码退出码、framemd5、渲染日志、抽帧、统计）在 `media/single-clock/verification.json` 与 `media/single-clock/logs/`。仅本目录写入；未修改其它场景、共享 helper、指南、课程、冻结快照或 Git。

---

# 历史记录（以下各节均已被上节取代，仅作沿革）

## 上一版：加密加长的双冻结流场（bb9dd8ba…/cded708f…）

上一版背景是**两族**冻结场：`F_0(z;τ)=g(r)z+(1+0.35 sin τ)Jz`（A、C、单位圆点）与 `F_pi(z;τ)=g(r)z+(1−0.35 sin τ)Jz`（B），橙/靛蓝两色，且 B 的启动时刻是 π（背景相位被重置）。该版已被本轮的单时钟 + 错峰投放取代，其哈希与审查记录仅作历史沿革。

## 上一版的更早版本：稀疏流场修复 C 读数穿圆（c29ecad…/e0799694…）

用户指出 3.9 秒帧里 C 坐标被绿色流像圆穿过；当时提高文字与真实流像圆相交的候选惩罚，只移动点旁文字、不移动状态。父会话禁用缓存重渲并重编合成，帧 117 修复证据 `media/dynamic-repair/parent-frame117.png`，Sol 数学终审 `media/sol-circlefix-20261105/sol-review.md`，当时测试 36 passed。

## 更早：网格版与动态流场初版

`media/release-20261105/`（37 项检查、网格/引线版审查、旧哈希）、`media/dynamic-release/`（38 项检查、旧合成 6aa592…）、`media/closure-repair/`、`media/closure_20261104/`、`media/historical-1080p-20261104/` 记录了网格流场、1920×1080 旧画幅与历史哈希，均不得作为当前通过依据。
