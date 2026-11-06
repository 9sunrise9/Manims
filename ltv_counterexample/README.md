# ltv_counterexample — four exact solutions in a time-varying linear system

**Current source:** `LTVCounterexample` in `ltv_counterexample.py`, with a low-contrast model-spaced coordinate grid filling the frame, flowing frozen-field direction cues, a live numeric matrix, coordinate pairs beside the state dots, a 32-seed resampled field, a 32-point formula panel, and independent x/y display scales. The bold-style choices — real `\boldsymbol` point labels at 25 points, `STATE_RADIUS = 0.08`, `HISTORY_STROKE = 4.8`, and background-only label keep-outs clipped at segment level — are carried over unchanged. The 2026-11-01 frame-guideline revision added only the grid layer; that revision has been tested (26 passed), cold-rendered, encoded, fully decoded, played once headless, reviewed on the source/tests and mathematics, and given a scoped seven-frame sampled visual PASS. See section 5.

## 1. Current mathematical and visual contract

The system is \(\dot{x}=\left[\begin{smallmatrix}-1&e^{2t}\\0&-1\end{smallmatrix}\right]x\). The upper-left panel displays the complete symbolic system followed directly by its live numeric matrix, with the `e^{2t}` value slot reserved through 54.60. The symbolic and numeric matrix entries share one type size (`MATRIX_FONT_SIZE = 32`), enlarged from the previous 25 points; no separate \(A\) definition, solution equations, or readout rows are shown.

**Four true model trajectories.** Initial states `(0, +0.1)`, `(0, -0.1)`, `(+0.1, 0)`, and `(-0.1, 0)` retain their exact solutions, age-faded histories, and solid colored dots. Each dot carries its matching-color coordinate pair, drawn in genuinely bold LaTeX (`\boldsymbol{…}` glyphs via `BoldMathTex`/`BoldDecimalNumber`, not a larger roman face) at `POINT_LABEL_FONT_SIZE = 25`. Labels are outward-channelled, clamped within the frame using their measured width/height, and the placement logic accounts for the enlarged upper-left formula panel as well as both axes and histories. The full-motion label-clearance regression, including panel overlap, passes for this revision.

**Instantaneous frozen-time field.** The low-contrast background curves are streamlines of the real frozen field \(A(t)x\) at the current instant — **not** material trajectories. At each physical time \(t\) they are regenerated from the exact frozen integral curve

\[
\exp(qA(t))x_s=e^{-q}\begin{bmatrix}x_{s1}+q e^{2t}x_{s2}\\x_{s2}\end{bmatrix}.
\]

\(q\) is the integration time of the **instantaneous frozen** field, not physical nonautonomous particle time. The half-width is solved per seed and clock time from an arc-length target (`FIELD_ARC_LENGTH = 0.38` model units), capped at `FIELD_Q_MAX = 0.6`; the cap and viewport clip can shorten curves. Thirty-two fixed seeds (8 rows × 4 columns) use columns `x ∈ {-0.32, -0.11, 0.11, 0.32}` and rows `y ∈ {-0.125, -0.095, -0.065, -0.035, 0.035, 0.065, 0.095, 0.125}`. The y rows are resampled to the shortened vertical viewport and leave a central gap around the origin. Each drawn curve carries a faint slate-grey base stroke plus a brighter soft white highlight band (2.8 stroke width, 0.85 opacity, 48 spatial segments, 0.30 band period). Band phase remains \(q-\tau-\phi_i\), with staggered \(\phi_i\): it advances in the downstream frozen-flow direction, not as a material trajectory. The current scene uses different model/display scales vertically and horizontally; arc-length targets remain defined in original model coordinates.

**Background keep-outs.** The field is drawn behind the labels, so pale curves would otherwise run through them. `_sync` places the state dots and coordinate pairs first, then builds the keep-out set from the formula panel plus all four *current-frame* label bounding boxes, each expanded by `LABEL_KEEPOUT_MARGIN = 0.06`, and only then regenerates the field. Masking is segment-level, via one small Liang-Barsky test (`segment_hits_rect`) shared by both consumers: a degenerate segment tests point containment for each sample, a real segment tests the connecting chord. Sampling points inside a keep-out or outside the viewport, **and any chord that would cross a keep-out**, split the streamline into runs, and only the longest run is stroked, so no curve segment is reconnected across a label or the panel. Each highlight-band piece is masked to opacity 0 whenever its drawn chord intersects a keep-out. The mask applies to the background curves and their band pieces only — there is no opaque plate, and no actual trajectory, dot, history, or label is covered.

**Coordinate grid.** A single low-contrast grid layer sits below the frozen field (`GRID_Z = 0.15`, `FIELD_Z = 0.5`), the axes, the histories and the state dots. Its lines are spaced `GRID_SPACING_MODEL = 0.02` model units in *both* x and y and mapped through the same `to_scene` used by every other object, so the screen spacing differs between the two directions — that non-square screen grid is the already-approved scene-specific anisotropy, not an accidental stretch, and the grid shares the axis mapping rather than forcing square cells. Vertical lines span the full `frame_height` and horizontal lines the full `frame_width`; a line that would land exactly on the border is omitted so it is not half-clipped, leaving at most one grid spacing between the outermost line and the edge. Style is `GRID_COLOR = "#D6DBDD"`, `GRID_STROKE = 1.0`, `GRID_OPACITY = 0.9`.

**Grid masking.** Dynamic text must never be covered by grid lines, and no opaque backdrop is used. `_sync` first places the dots, the coordinate pairs and the axes, then passes the *current-frame* bounding boxes of the formula panel, the four coordinate pairs and the two axis names to `_update_grid`. Each straight grid line is clipped exactly by `grid_visible_runs`: every box is first expanded by `LABEL_KEEPOUT_MARGIN` in **both** x and y, then `rect_clip_interval` (the Liang-Barsky interval now shared with `segment_hits_rect`) yields one parameter interval per expanded box; the intervals are merged and the *complement* is returned. Expanding in both dimensions before clipping is what gives a line running parallel to a text edge the same clearance as one crossing it — padding only along the line would leave a parallel neighbour with zero perpendicular gap. Every visible run is drawn, not just the longest one — for a straight grid line the longest-run rule would leave text-free stretches of that line blank. Because label positions move with the clock, the grid geometry changes every frame; it lives inside the same `rig.group` updater as the field, histories and dots (`_build_rig` syncs once before installing it), so the initial frame is already masked and Cairo re-evaluates later frames instead of caching a stale grid.

## 2. Frame, axes, and clock

- 1440×1080 at 30 fps (4:3), white background, no audio.
- Centered origin; horizontal mapping remains 15 scene units/model unit and vertical mapping is independently chosen so the visible model range is `y ∈ [-0.14, 0.14]`. The screen-axis lengths stay fixed at 13.10 and 9.82 scene units, with 42-point mathematical labels.
- **Scene-specific display exception:** independent x/y display scales intentionally distort model-space angles and aspect ratios; coordinates, trajectories, and the differential equation remain in their original model units. Distances or shapes inferred from screen pixels are not model-isotropic.
- Point markers and histories were strengthened in this revision: `STATE_RADIUS = 0.08` and `HISTORY_STROKE = 4.8`. Dot colours, model, clock, axis lengths, formula panel and background are unchanged; no progress rail or blank/white frame was added.
- Histories are precomputed from the exact solution and revealed to the single physical clock; each current dot and adjacent coordinate pair are evaluated directly from that solution. Point-label state/bold glyphs are prewarmed before the first wait.
- The coordinate grid is the 2026-11-01 addition. Apart from adding that layer this revision changed no frame content — no progress rail, no white-frame ending, and the axes keep their native tips at `AXIS_X_HALF = 6.55` / `AXIS_Y_HALF = 4.91`; the tail remains a 1.7 s hold on the real final state (total 7.4 s, 222 frames), and the trajectories keep their original on-screen size. Everything in that list is contained in the fresh full render described in section 5; nothing is reused footage or left unrendered.

`DecimalNumber` formats values into single-character glyphs stored in Manim's shared cache. Its numeric matrix slot is fixed-width by initializing at 54.60 and right-aligning updates. The implementation prewarms `0-9`, `+`, `-`, `.`, and `,` for both the plain panel cache and a separate bold point-label cache before the first wait, so no glyph is compiled mid-motion.

## 4. Commands

`manim.cfg` routes video, images, TeX and text caches through `{media_dir}`. Commands used for the current checks and render:

```bash
cd ltv_counterexample
/opt/miniconda3/bin/python3 -m pytest . -q -p no:cacheprovider
/opt/miniconda3/bin/python3 -m manim --media_dir ./media/grid_frame_final --disable_caching \
  ltv_counterexample.py LTVCounterexample
ffmpeg -v error -y -i media/grid_frame_final/videos/LTVCounterexample.mp4 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart \
  ltv_counterexample.mp4
ffmpeg -v error -xerror -i ltv_counterexample.mp4 -f null -
ffmpeg -v error -y -i ltv_counterexample.mp4 -vf 'select=eq(n\,103)' -frames:v 1 poster.png
ffmpeg -v error -y -i ltv_counterexample.mp4 -vf 'select=eq(n\,221)' -frames:v 1 final_frame.png
```

## 5. Current delivery evidence

Every hash, count and measurement below is actual for the current source and its 2026-11-01 grid revision. Each line states the kind of check that produced it; none of them is a full human viewing, a zero-dropped-frames claim, an exhaustive frame-by-frame collision proof, or user acceptance. The visual review is a scoped PASS over seven sampled stills, not an exhaustive per-frame check.

| Item | SHA-256 / details |
|---|---|
| `ltv_counterexample.py` | `7a13e3d44308d9845f57918a5b20e12cdd9e2a8087131650a1d1cb39015eae7b` |
| `test_ltv_counterexample.py` | `2031025fe6b7fa4e084d1d29f1b6d702787c99684397508251f1420708a16a34` |
| `ltv_counterexample.mp4` | `12d99a818d6730d72b94ff2ac7d86066be1b0af22c611677af7a7b5be8c95e48`; 1,131,900 bytes; H.264 High / yuv420p; 1440×1080 at 30 fps; 7.4 s, 222 frames; no audio |
| `poster.png` (frame 103) | `58e849e942668f54ea81f6172c21930f1a65f7353f4d3372e0a2573326fa2945` |
| `final_frame.png` (frame 221) | `655f07c47ab394d71537bd9cbcf7018a1b86a3fa42e51a2bf550d1f3095b4afa` |
| `media/grid_frame_final/` | cold `--disable_caching` render directory of this source |
| `media/grid_frame_final_review/` | frames 000, 036, 070, 103, 150, 171 and 221 (= 0, 1.2, 2.333, 3.433, 5.0, 5.7 and 7.367 s), pixel-identical to the current film |

- **Tests:** 26 passed in 100.62 s. An earlier iteration of this revision reported 23 passed and 1 failed — the grid perpendicular-clearance case — and the fix (expanding each text box in both x and y before clipping, instead of padding only along the line) is what the current source and this pass cover.
- **Render:** actual cold full render to `media/grid_frame_final/` with `--disable_caching`. Every TeX write still happens before the first wait, so no glyph is compiled on the per-frame path.
- **Encode and decode:** `libx264 -crf 18 -preset slow -pix_fmt yuv420p -an -movflags +faststart`; the full `ffmpeg -xerror` decode exited 0. `ffprobe` confirmed H.264 High / yuv420p, 1440×1080 at 30 fps, 7.4 s, 222 frames, 1,131,900 bytes, no audio.
- **Playback:** a normal-speed headless browser played 0 → 7.4 s with `ended=true`, `error=null`, `playbackRate=1` and wall time 7407.8 ms, then the tab was closed. This is not a full human-playback conclusion and not a zero-dropped-frames claim.
- **Frame criteria confirmed by the sampled visual review (the four 2026-11-01 points):** (1) no bottom time rail, start/end ticks, progress dots or end cap; (2) the low-contrast model-spaced grid fills the frame and is cut around the live text boxes — boxes are expanded in both dimensions before clipping, so a grid line running parallel to a text edge keeps the same gap as one crossing it — while the grid shares `to_scene`, so the non-square screen cells remain the approved anisotropy rather than a stretch; (3) axis geometry is unchanged and included in the fresh full render: the existing native `Arrow` tips stay at `AXIS_X_HALF = 6.55` / `AXIS_Y_HALF = 4.91`, near the frame edge and unclipped; (4) the tail is a 1.7 s hold on the real final state — no white or blank ending, total 7.4 s / 222 frames unchanged.
- **Reviews (all three scoped PASS):** source/test review PASS after two fixes (agent `M05Review`); mathematician PASS (agent `M05Math`); sampled visual PASS (agent `M05Vision`) over the seven stills above, which are the actual current film and were checked at 1× and 6× for all four criteria plus grid legibility. Two minor observations are recorded and neither is a criterion failure: 1 px polyline notches that show when zoomed 6× but read smoothly at normal size, and a flat field truncation / angular stub near the rose label during 5–5.7 s that comes from the inherited field masking, not from the grid layer. Text clearance is still defined by the source's whole-bounding-box keep-outs; the review's per-glyph or pixel-axis readings are not restated here and are not the authority. These remain findings on sampled frames plus the source, not a claim about viewer comprehension of the whole clip, and none of them implies user acceptance.
- **Historical only:** `media/bold_clean/` with `media/bold_clean_review/` belongs to the previous grid-less revision (film `1ba685bc…`, poster `817c95c2…`, final frame `7e16b839…`, 1,092,919 bytes, 20 tests); `media/grid_frame/` is a **cancelled partial run** of this grid round — it was stopped before producing a finished film and is not a historical deliverable; earlier trees `media/bold_states_final/`, `media/vertical_range/`, `media/bold_states/` and `media/denser_field/` (with their `*_review/` siblings and hashes) are older still. None of those hashes, frame sets, counts or review findings is evidence for the current source.

All implementation, test and documentation work stayed inside `ltv_counterexample/`: the 2026-11-01 grid round changed the scene source, its test file, this README and the render artifacts only. No shared guide, design document, other scene, global configuration, git operation or Slidev page was touched. The verification results above were produced by the parent run and are recorded here without extension: seven sampled review frames are not an exhaustive per-frame check, the playback record is not a zero-dropped-frames or human-viewing claim, and none of the scoped reviews implies user acceptance.

## 6. 开发记录（2026-10-31）

### 6.1 会话、授权与记录口径

- **实际父 OMP session ID：**`01a18846-e123-774d-a4c9-87630d7b4045`，不是子代理标签或 Rex 会话 ID。
- **会话归档：**`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-29T15-28-28-963Z_01a18846-e123-774d-a4c9-87630d7b4045.jsonl`。父会话已核对 session header（`2026-10-29T15:28:28.963Z`）及本次“做开发记录，记录session id，更新样式指南”请求（归档条目 `105da9ba`，`2026-10-31T00:51:58.843Z`）。
- 本次仅增量更新本 README 与根指南；指南对应条目为 §7 `LTV-20261031-FIELD-BOLD`。下述“用户要求”表示制作方向已明确，不表示用户已验收最新成片。复现命令见 §4，当前五项指纹及实际验证证据见 §5；本轮文档登记不重跑测试、渲染、转码或播放。

### 6.2 用户要求的演进与旧方案淘汰

1. **从 r1.2 转向真实初值解：**用户先否定底部进度轨与白色结尾，并反馈圆/椭圆表达不清楚；随后要求 LaTeX 轴名、更充实的画幅和四条真实初值轨迹，取消初始圆及其流动椭圆。当前保留 `(0, ±0.1)`、`(±0.1, 0)` 四个真实起点，不再用边界形变承担轨迹解释，也不保留数学上错误的自治对照。原 r1.2 仍作为历史文件，不反向改写，适用范围见 §7。
2. **系统与点旁读数替代解释面板：**用户明确允许本片显示系统方程，要求左上直接写符号系统并接实时数值矩阵，数值项随同一物理时钟更新；不再单列 `A` 定义或解析解面板，坐标直接随各自状态点显示，不设中央坐标栏。这是按用户要求把信息对应到当前系统与当前点，而非删掉解析计算；解析解仍驱动真实轨迹。
3. **增强瞬时方向场：**用户要求背景有流动方向提示并进一步加密，最终为 32 个种子的真实瞬时冻结场曲线和下游软白亮带；不把亮带说成非自治系统的物质粒子。
4. **公式变大、纵向取景收紧：**左上公式 nominal 字号由 25 增至 32；轴的屏幕长度不变，模型纵向范围改为 `±0.14`，按新范围重新布置种子。这是用户授权的本场景各向异性显示，不把屏幕形状当成模型空间等比例几何。
5. **当前粗体版：**历史线宽 `3.4→4.8`，点半径 `0.065→0.08`，点旁坐标 nominal 字号 `19→25`，并使用真正的 LaTeX `\boldsymbol` 字形。背景按当前标签与公式盒做逐段避让；真实轨迹、时钟和模型不因避让而改变。无底部进度轨、无白尾，末帧保留真实有限时刻状态。

### 6.3 最终实例参数与数学边界

- 模型为 \(A(t)=\left[\begin{smallmatrix}-1&e^{2t}\\0&-1\end{smallmatrix}\right]\)，\(t=t_0+\tau\)、\(t_0=0\)。从初值 \((a,b)\) 出发，精确解为 \(x_1=e^{-\tau}a+e^{2t_0}\sinh(\tau)b\)、\(x_2=e^{-\tau}b\)。常值特征值 `−1` 不保证 LTV 稳定：一般 `b≠0` 时第一分量含增长的 `exp(t)` 项；本片有限区间只作示例，不将 7.4 s 视频冒称完整稳定性证明。
- 时序为静止 `1.2 s`、物理 \(\tau:0→2\) 在线性 `4.5 s` 视频内推进、末态冻结 `1.7 s`，合计 `7.4 s`。状态点、历史、坐标与矩阵共用同一物理时钟，不吸附或跳到目标点。
- 画幅 `1440×1080 / 30 fps / 4:3`；轴半长横 `6.55`、纵 `4.91` 场景单位，轴名字号 `42`。显示比例横 `15`、纵 `4.91/0.14`；因此屏幕角度、长宽比和像素距离不代表模型各向同性度量。公式 nominal 字号 `32`，实时 `e^{2t}` 槽覆盖 `1→54.60`；点旁真粗体坐标字号 `25`、点半径 `0.08`、历史线宽 `4.8`。这些是源码参数，不是实测像素字号/线宽，也不是其它场景默认值。
- 背景 32 种子、目标模型弧长 `0.38`、冻结积分半宽上限 `0.6`；亮带线宽 `2.8`、透明度 `0.85`、空间分段 `48`、相位周期 `0.30`。种子坐标及冻结曲线公式见 §1，垂直重采样不改变模型。相位 \(q-\tau-\phi_i\) 中 \(q\) 是冻结场积分参数，\(\tau\) 才是物理时间。
- **2026-11-01 网格（本轮新增）：**模型单位间距 `0.02`（x/y 相同），屏幕间距随 `to_scene` 各向异性为横向 `0.30`、纵向约 `0.70` 场景单位；实际绘制竖线 `47` 条（模型 x∈[−0.46, 0.46]，恰落在画幅边框上的两条边线不画以免被半裁）与横线 `15` 条（模型 y∈[−0.14, 0.14]），到画幅边缘的余量分别是一个与不足一个网格间距；`GRID_COLOR="#D6DBDD"`、`GRID_STROKE=1.0`、`GRID_OPACITY=0.9`、`GRID_Z=0.15`。遮蔽盒取公式面板、四个点旁读数与两个轴名的**当帧实际包围盒**，`grid_visible_runs` 先把每个盒在 x/y 两向各外扩一次 `LABEL_KEEPOUT_MARGIN=0.06` 再裁切，不再沿线方向额外补 pad。以上为源码参数，像素级线宽/字号仍未实测；成片规格、测试与审核口径见 §5。

### 6.4 技术问题与可复用经验

- **真粗体与缓存隔离：**放大普通字形不等于加粗；`BoldMathTex` / `BoldDecimalNumber` 使用独立 `BOLD_GLYPH_MAP`，避免普通/粗体字形共用缓存而串样式。两套数字、正负号、小数点与逗号都在首次等待前预热，避免动画中首次出现字符触发 TeX 编译。`glyph_ink` 的控制多边形周长不是墨迹面积或粗细指标，相关无效阈值已删除，而不是调低到通过。
- **避让必须检查连接弦：**仅剔除盒内采样点仍可能留下穿过文字的连接段。当前帧先更新点和坐标，再用公式盒及四个实时标签盒（外扩 `0.06`）更新背景；Liang–Barsky 同时判点与线段，保留最长连续可见段，不跨被遮去的间隙重连。软亮带的实际绘制弦也判交。避让仅作用于背景，不加不透明底板，不切断真实历史、不改状态解。
- **核验分层：**§5 的 26 项测试、冷渲染、完整解码、正常速度 headless 播放、代码/测试、数学与七帧采样视觉三路 scoped PASS 是各自范围的证据。视觉结论只覆盖 0、1.2、2.333、3.433、5、5.7、7.367 s 七个采样时刻，1× 与 6× 均看过，确认四条统一判据与网格可读性；两条轻微观察（6× 才可见的 1 px 折线缺口；5–5.7 s 玫瑰色标签附近沿用的流场截断/折角残段）均不构成判据失败，后者属既有流场遮蔽而非网格层。文字净空仍以源码整包围盒为准，视觉审核中的逐字形/像素轴读法不作为依据。数学审核结合源码与帧 103/221 确认模型、时钟与显示映射未被改动。原生 QuickTime 已打开不等于全片人工观看；采样审核不证明逐帧无碰撞，播放记录不证明零丢帧，任何 scoped PASS 都不等于用户接受。完整指纹以 §5 为准，旧目录与旧哈希仅作历史。
- **网格遮蔽要画全所有可见段，并按两向外扩（2026-11-01）：**背景流场沿用“只画最长连续段”，因为流线是多段采样且遮蔽会改变连续性；网格线是整条直线，最长段策略会把同一行/列在无文字区域也截空，因此对每条线求“遮蔽并集的补集”，逐段全部绘制。直线上用 Liang–Barsky 精确求参数区间并合并（`rect_clip_interval` → `grid_visible_runs`），比逐点采样更省且不会在区间边界留下半格。净空必须在裁切**之前按盒子的 x、y 两向**各外扩一次：只把参数区间沿线的两端补 pad，平行贴近文字侧边的网格线一个 pad 都拿不到（该线根本不与原始盒相交），屏幕上看就是零净空；两向外扩后再裁切，横向穿越与平行贴近拿到同一个 `margin`，且不会二次叠加把缺口撑大。网格几何随标签移动而变，放在同一个 `rig.group` updater 里更新，并在装入 updater 前先 `self._sync(rig)` 一次，保证首帧就是已遮蔽的网格。`CoordinateGridTest` 为此补了“平行贴近”两向用例和“未调用 sync 的初始几何”断言。

## 7. Superseded r1.2 scope (historical)

The earlier r1.2 clip had six starts, a flowing initial-disk boundary, an incorrect autonomous comparison, a stable-subspace overlay, no formula/readout panel, and no instantaneous background field. The current user explicitly replaced those choices, so the former r1.2 hashes, renders, stills and reviews are not evidence for the current design and are not restated here.
