# Three-dimensional feedback-linearization chart homotopy

`FeedbackLinearization3DClosedLoop` is a standalone Manim scene and a compatible relative-degree-three extension of the course example.

## 当前成片

`FeedbackLinearization3DClosedLoop/1080p30/FeedbackLinearization3DClosedLoop.mp4` 与 `media/videos/FeedbackLinearization3DClosedLoop.mp4` 逐字节一致。实测 H.264/yuv420p、1920×1080、30 fps、960 帧、32.000 s。SHA-256 `7c3a09e1ecad4766395fe5f39697cc8d3e34345b8412f0c5e209cb393c34fb05`。海报取自 6 s，末帧截图取自 31.9 s。

`python -m pytest -q -p no:cacheprovider` 通过 121 项，包括原轴映射、正逆同伦、雅可比、同初值重放和像素投影校准。Manim CE 0.22.0 以 `--disable_caching -r 1920,1080 --fps 30` 重渲染，FFmpeg 全片解码无错。6、17、25 s 的模型时间读数分别为 1.39、8.00、1.01，14、17、20 s 的冻结读数像素一致。Chromium 以原速播至片尾，无媒体错误，浏览器报告 4 个掉帧。

## Model and chart

The plant is $\dot x_1=x_1^2+x_2$, $\dot x_2=x_3$, $\dot x_3=u$, with $y=x_1$ and design coordinates $z=\Phi(x)=(x_1,x_2+x_1^2,x_3+2x_1(x_2+x_1^2))$. Under $u=-2z_2^2-2z_1z_3-2z_1-4z_2-3z_3$, the design closed loop is $\dot z=(z_2,z_3,-2z_1-4z_2-3z_3)=Az$.

The homotopy is the plain linear blend of identity and the chart map,

$$H_s(x)=(1-s)x+s\Phi(x),\qquad 0\le s\le1.$$

Its components are $q_1=x_1$, $q_2=x_2+sx_1^2$, $q_3=x_3+2sx_1(x_2+x_1^2)$. Thus $H_0=id$ and $H_1=\Phi$, and every drawn object is the $H_s$ image of a fixed source line — there is no extra, purely visual term. The explicit triangular inverse is $a=q_1$, $b=q_2-sa^2$, $p=q_2+(1-s)a^2$, $x=(a,b,q_3-2sap)$. Its triangular unit-diagonal Jacobian has $DH_{31}=2sx_2+6sx_1^2$, $DH_{32}=2sx_1$, and determinant one.

Transported physical axes are $(a,sa^2,2sa^3)$ for $x_1$, $(0,b,0)$ for $x_2$, and $(0,0,c)$ for $x_3$. Only the $x_1$ image bends for $s>0$. The top-right legend identifies the solid black images of the physical axes, the straight colored dashed $z$ axes, and the mapped source grid. Its clock follows model time through the design run, morph freeze, and replay.

## Coincident-axis distinction

At $s=1$ the design $z_2$ and $z_3$ axes are *geometrically coincident* with the physical $x_2$ and $x_3$ axes, and $z_1$ coincides with the $z_1$ direction. The two frames are told apart **by stroke style only, never by a geometric offset**:

- The three design-coordinate axes are **dashed**: 13 dashes at a dash/void ratio of 0.62, in the colours `#4C78A8` (z₁), `#E39C37` (z₂), `#5A9B72` (z₃), and they carry a **hollow** arrowhead (stroked outline, `AXIS_TIP_STROKE_WIDTH = 2.0`, no fill).
- The three physical-coordinate axes stay **solid black** `#333333` with a **solid filled** arrowhead.
- The dash pattern is applied to the *same* geometry as the design axis it decorates: the first and last anchor of each dashed axis coincide with the first and last anchor of that design axis to within $10^{-8}$, and the underlying solid line is drawn with stroke opacity 0. The black physical axes are longer, but they are collinear with the design axes at $s=1$, so the frames still share a direction and differ only in stroke style and extent.
- The design axes are drawn **above** the black physical axes (`DESIGN_AXIS_Z_INDEX = 2` against `1`), so the coloured dashes stay visible exactly where the two frames overlap.
- The six labels are pushed to *opposite* sides of their common axis direction (`AXIS_LABEL_GAP = 0.72` inside the tip, `AXIS_LABEL_SEPARATION = 0.66` further in, `AXIS_LABEL_SIDE_OFFSET = 0.20` across it), so no $x_i$ label overprints its $z_i$ partner and neither the axis stroke nor the arrowhead runs through a glyph. Both labels sit *inside* their axis, behind the arrowhead, so a lengthened axis never pushes a label off the frame. The labels are registered fixed-orientation and are **never rotated**: each keeps one fixed, screen-upright orientation for the whole timeline and only its position follows the axis tip (`AXIS_LABEL_FONT_SIZE = 44`), so it keeps its full size wherever its axis points.

The black physical axes are drawn from `PHYSICAL_AXIS_SPANS = ((-8.00, 8.00), (-42.00, 42.00), (-4.00, 4.00))`. The coloured straight design axes use `AXIS_SPANS = ((-6.00, 6.00), (-32.00, 32.00), (-3.20, 3.20))`. The spans deliberately overshoot the clip box, so the box -- not the span -- decides where each tip lands; the $x_2$ span is long because the near-front view projects one chart unit of $x_2$ to only $6.89$ px. At the $x$-space endpoint $s=0$ each axis is a straight physical line and runs out towards the frame edge: measured in the rendered endpoint frame, $x_1$ reaches $93\%$ of the frame width on its long side, $x_2$ reaches $93\%$ of the frame height on its lower end, and $x_3$ reaches $91\%$ of the frame height. At $s=1$ the transported $x_1$ axis is the cubic $(a,a^2,2a^3)$, so the box's $z$ bound caps $|a|$ at $(3.30/2)^{1/3}\approx1.19$ and keeps it inside the raster, while the transported $x_2$ axis $(0,b,0)$ is capped only by the $x_2$ bound of the axis box. Every end keeps the shaft, the arrowhead and both labels inside the frame with a safe margin at every chart parameter.

The opening shows the dashed coloured $z$ axes and the solid black physical $x$ axes as $H_1$ images. The coloured axes fade away while the black axes deform through $H_s$ to the physical chart.

## Axis direction and continuity

Each drawn axis is the $H_s$ image of a straight physical source segment, and **one helper, `axis_geometry`, is the single source of truth** for the drawn shaft, its arrowhead and its label. Reading the same geometry from all three is what keeps a label attached to the tip it belongs to and keeps the head agreeing with the shaft.

- **The visible end is a root, not a sample.** The part of an axis that stays inside the clip box is bounded by roots of the box constraints, and `axis_visible_interval` finds them by bisection on a fine bracket (`AXIS_CLIP_SCAN = 1025`). The shaft is then drawn with `AXIS_SAMPLES = 121` points spread uniformly over that visible interval. The previous code clipped a *sampled* polyline and kept the last sample that happened to fall inside the box, so the end jumped a whole sample whenever the boundary crossed one: on the receding $x_2$ axis, whose sample spacing is 0.7 chart units (about 94 raster pixels), the measured jump was **161.9 px in a single frame**, at $s\approx0.71$ and again near $s\approx0.29$. The sampled end is now a continuous function of $s$.
- **The head points along the transported axis, at the positive end.** The apex of the head is the visible positive end of the source segment, and its screen direction is the projection of $DH_s e_i$ there. The head is built in *screen* space and lifted back into the scene at the tip's depth, so it is a flat triangle that always faces the viewer and never foreshortens into a blob.
- **The head is a screen-facing triangle, not a 3-D cone.** The previous construction put a three-point ring in the plane perpendicular to the transported tangent, with a helper vector that switched between $e_z$ and $e_y$ whenever the tangent came within 0.9 of either. Under the old homotopy the $x_2$ tangent carried a $2\lambda b$ third component, whose $e_z$ contribution exceeded 0.9 for much of the morph, so the head's orientation *flipped in mid-morph* and its ring projected almost onto the apex — the arrow read as a blob on the wrong end. Under the unified homotopy $DH_s e_2=(0,1,0)$ is projection-invariant, so the flip cannot recur. The head now has a constant projected length and width (`AXIS_TIP_LENGTH_PX = 36`, `AXIS_TIP_BASE_PX = 13`), so it stays a legible arrow even on an axis that recedes almost along the view direction.
- **The label rides the head's own tip.** The axis was clipped to the axis box while the label anchor was clipped to the narrower subject box, so at $s=0$ the $x_2$ arrowhead and the $x_2$ label were **217 raster pixels apart**. Both now read `axis_geometry`, so they cannot detach. The $x_2$ label's fixed screen push (`_LABEL_SCREEN_OFFSETS[1] = (2.8, -2.0)`, down and to the right) was chosen so the $x_2$ and $x_3$ glyphs stay clear of each other at every chart parameter.

## Composition: a single square lattice plane

The background coordinate net is **one plane**, not a stack of three-dimensional layers, and it is clipped in **screen space** so it runs past the raster border:

- The lattice lies in the physical $x_1$-$x_3$ plane $x_2=0$ and consists of two families of equally spaced straight lines: constant $x_3$ running along $x_1$, and constant $x_1$ running along $x_3$. Both families use the *same* coordinate step `NET_STEP = 1.0`, which is what makes the endpoint cells square. One plane rather than many depth layers is what keeps the endpoint frame free of overlapping ghost lattices.
- One and the same world coordinate step (1.0) is used in both families. Combined with the **uniform** display scale $(1.15,1.15,1.15)$ and an effectively **orthographic** camera (focal distance $10^6$), equal world spacing projects to equal screen spacing: the endpoint pitch is $139.64$ px in both directions, ratio $1.0000$.
- The square grid is the **$x$-space endpoint** $s=0$. The lattice is defined once and never replaced: every line drawn at any chart parameter is the $H_s$ image of one of these fixed source lines, so the bent opening grid and the square endpoint grid correspond one-to-one. At $s=1$ the transport moves the second coordinate through $q_2=x_2+s x_1^2$, bending the lines and changing their spacing; that warped $z$-chart lattice is the mathematically correct opening, not a defect.
- The constant-$x_3$ offset set is a **hybrid mesh**, because the endpoint and the opening constrain it differently. The endpoint only ever shows `|c| <= 3.86` (rows $540 - 139.64c$ must stay on the raster), so that band keeps a pure uniform $c$ step and carries the squareness contract. The opening needs uniform *screen columns*, and screen $x$ depends on the chart pair only through $a$ — `R02 = 0`, so $c$ can never move a line horizontally — which makes a uniform $c$ mesh bunch strokes near $a=0$ where $dc/da_0$ vanishes. The far offsets are therefore uniform in the opening crossing $a_0 = -\mathrm{cbrt}(c/2)$ instead, over $a_0 \in [-11.6, 5.9]$, which is the range that covers the full raster width. Every entry is still one fixed straight line $x_3 = c$ in the same plane, so line identity and the $H_s$ correspondence are untouched.
- The source spans overshoot the raster on purpose, and the net is clipped in **screen space with a real segment clip** (Liang-Barsky), not by discarding sampled anchors. The clip fraction is converted to a 3D chord parameter **perspective-correctly** (`w = 1/(f − z)`; the forward relation is `t = s w_A / ((1−s) w_B + s w_A)`, which inverts to the `s = t w_B / ((1−t) w_A + t w_B)` the code uses); applying the screen `t` directly to the 3D endpoints would misplace the boundary whenever the segment spans real depth. With focal distance $10^6$ the two coincide, but the mapping is now correct for any camera. A lattice line whose sampled endpoints are both outside the frame is therefore still drawn right up to the border, which is what lets the wider lattice actually reach the edges. Sampled anchors remain exact $H_s$ images of source samples; a *clipped boundary* point lies on the rendered chordal approximation of the exact mapped curve, deviating from it by that chord's sagitta (measured worst case **0.33 px** against the nearest segment of the exact curve, asserted in raster pixels). At $s=0$ the net covers the full frame; at interior $s$ the transport narrows the band the lattice occupies, and any part that leaves the raster is intentionally omitted.
- The net drawing box is deliberately huge: `CHART` bounds $\pm14$ in $x_1,x_2$ and $\pm20$ in $x_3$.
- The **subject** -- the three axes, the four highlighted trajectories and the state markers -- is clipped to its own much wider box, `SUBJECT` bounds $(-6.10,6.10)$, $(-13.40,13.40)$, $(-3.30,3.30)$. The extra room over the trajectories (whose chart coordinates stay within about $\pm1.5$, $\pm2.4$, $\pm3.1$) is what lets every physical axis run out towards the frame edge at the $x$-space endpoint instead of stopping near the origin.
- The net stroke stays subdued: `#718A9B`, width 1.4, opacity .38, against black axes of width 2.6 and magenta paths of width 3.0.

The equations live on **two independent opaque white cards**, and each card's box is measured from its own typeset block: the card is `PANEL_PADDING_PX` (14 px) of paper larger on every side than the printed equations.

The **system card** is fixed at the top left. Its equations occupy raster box $(40,30)$–$(720,191)$ and the card itself $(26,16)$–$(734,205)$. It shows the design system at the opening and the expanded physical system at the endpoint, the two replacing each other in place so the block never shifts.

The **conversion card** is fixed at the **bottom left**. Its equations occupy $(40,801)$–$(350,1050)$ and the card itself $(26,787)$–$(364,1064)$. It carries both directions of the coordinate conversion, $z=\Phi(x)$ and $x=\Phi^{-1}(z)$, and stays visible for the whole timeline -- the morph included -- because it is not part of the design system and must not be faded with it.

Every displayed equation is typeset at one nominal font size (`EQUATION_FONT_SIZE = 24`) in one bold template and is never scaled after typesetting, so the design system, the physical system and both conversion directions have the same actual rendered glyph size and style; the assertion is made on the rendered character cells the four blocks share, not on the nominal constant.

The rectangle the background net is masked out of **is** the card rectangle, not a wider safety margin, and the two are deliberately the same number: `PANEL_RESERVED_PX` is the top-left card's own box and `RESERVED_CARD_PX[1]` the conversion card's own box, each matching the box `make_equation_panel` computes to within 0.03 px (hand-written literals rounded to 0.1 px). Masking exactly the card is what keeps every other pixel of lattice available. An earlier layout stacked the coordinate conversion underneath the design system, which made the top-left box 273.8 px tall; that taller box would now erase 68.5 px of lattice below a card that no longer reaches there, so it was corrected to the current card height. Because the composition is filled edge to edge, the cards are what guarantee legibility: the net is masked out of **both** reserved rectangles in screen space, **nested** rather than sequentially so neither card re-admits what the other removed, and a run is rejected outright when any of its drawn segments would cross into either card. Both cards and their equations are registered fixed-in-frame together, and each card is drawn behind its own equations.

## Timeline and visual contract

- Canvas: 1920×1080, 30 fps, 16:9.
- Establish: 1.0 s; design-chart run: 12.0 s; frozen-clock morph $s:1\to0$: 8.0 s; marker handoff: 0.8 s; physical replay: 9.0 s; final hold: 1.2 s. Total: 32.0 s.
- Both runs advance the same model clock from $t=0$ to $8$ with playback map $t=8r^2$. The model clock is frozen during the morph.
- White background; mapped coordinate net `#718A9B`, width 1.4, opacity .38; **solid black** physical axes; **dashed** coloured design axes; complete static magenta trajectories `#C026A7`; only solid state markers move. There are no vector-field, streamline, trail, or history layers.
- The physical coordinate net, black axes, full static trajectories, and markers share the same $H_s$ map; the design axes remain the straight $z$ coordinate frame and fade out during the morph.
- Camera angles are $\phi=87.75°$ and $\theta=-88°$, with zoom 0.90, focal distance $10^6$, and frame centre $(0,0,0)$. The uniform display scale is 1.15. Changing the inclination from 88° to 87.75° raises the screen length of the $x_2/z_2$ direction from 6.89 to 7.34 px per chart unit near the origin. The azimuth keeps the horizontal fold at approximately $x=-40$ px, outside the raster.

## Stability boundary

$W=\frac12\lVert S\Phi(x)\rVert^2$ is proper and satisfies $\dot W=-2W$, proving global asymptotic stability. It does not imply global exponential stability in physical Euclidean norm: for $x(0)=(R,0,0)$, $x_1(\pi)=e^{-\pi}(3R+4R^2+4R^3)$, so the fixed-time state ratio is unbounded as $R\to\infty$.

## Tests and rendering

From this directory:

```bash
python3 -m unittest test_raster_calibration test_two_axis_homotopy test_feedback_linearization_3d -v
manim --config_file ./manim.cfg feedback_linearization_3d.py FeedbackLinearization3DClosedLoop
```

Tests cover the chart endpoints, global inverse, finite-difference Jacobian and determinant, transported axes, equation and legend layout, clock freeze and reset, and frame coverage. `test_raster_calibration` uses the production camera settings and verifies the rendered centroids of three markers to within 2 px.

## Historical render evidence

The following measurements and file hashes apply to the earlier two-axis-bend revision.
- `python3 -m pytest test_feedback_linearization_3d.py test_two_axis_homotopy.py test_front_oblique_layout.py -q`: **109 tests passed** (101 before this revision, plus 8 new regressions for the equal equation typography, the independent bottom-left conversion card, both-card net masking, and the axis/label/trajectory clearance against both cards). The label-rectangle helper is verified against `ThreeDCamera.transform_points_pre_display` itself, so the collision regressions measure the same bounds the renderer draws.
- **Equal rendered equation size, measured on the delivered frame.** The design system's row of $\dot z_1=z_2$ and the conversion's first line $z=\Phi(x)=(x_1,$ were measured in the pixels of the 0.5 s frame of the delivery copy. The equals sign is **10 px** tall in both at every ink threshold tried (128, 200, 245), and both blocks draw at one nominal font size in one bold template with no post-typesetting scaling, so the design system, the physical system and both conversion directions share one actual rendered glyph size and style. The behavioural test asserts this on the character cells the four blocks genuinely share rather than on a pinned constant.
- Rendered with Manim Community v0.22.0 natively at 1080p30: H.264, **1920×1080, 30/1 fps, 960 frames, 32.000 s, yuv420p**; no 60 fps intermediate or transcode was needed because the scene's own config already requests 30 fps. Full decode of the delivery copy with `ffmpeg -v error -xerror -i … -f null -` completed without errors.
- **Jitter, measured on the rendered video.** The `x_2` arrowhead apex was tracked in the pixels of all 240 morph frames of the delivery copy. The measured apex follows the continuous trajectory with a **median residual of 2.6 px**, against **48.0 px** for the old sampled trajectory. The largest single-frame step of the *measured* apex is 55.9 px, and the largest motion is the genuine acceleration of `smooth_rate` at the start of the morph, where the theoretical continuous trajectory itself moves 142.8 px in one frame. There is **no frame** whose measured step exceeds the theoretical continuous step by more than 10 px, i.e. no snap survives. The old code's sampled tip jumped 161.8 px in a single frame.
- **Direction, measured.** The drawn head agrees with the analytic projection of $DH_s e_i$ to within $10^{-9}$ at every sampled chart parameter, and the head's projected length and width are exactly 36 px and 26 px at every parameter -- a constant, legible arrow on an axis that recedes almost along the view direction. The $x_2$ head points along the transported $+x_2$ direction, which is up and to the right at the endpoint and straight up through the middle of the morph.
- Inspected the opening at 0.5 s, the design run at 13.5 s, the morph midpoint at 17 s, and the physical endpoint at 31.9 s. The opening still spans the full raster width with the warped lattice drawn as smooth curves; the endpoint still shows the square grid with the origin at pixel $(960,540)$, equal $139.64$ px cells and the long physical axes. The `x_2` head reads as a clean triangle pointing along $+x_2$ throughout the morph, its label rides with it, and the $x_2$ and $x_3$ glyphs stay clear of each other. In all inspected frames the four highlighted trajectories are complete static curves with moving markers, every axis arrowhead and label stays inside the raster, and **no lattice line enters either reserved card**. The bottom-left conversion card carries both directions of the conversion at the same rendered size as the top-left system, and it is present and legible in the morph frames -- it is not faded with the design system.
- Measured on the projected endpoint geometry: the on-raster horizontal gaps are all $139.64$ px and the vertical gaps all $139.64$ px, ratio $1.0000$, so the endpoint cells are exactly square. The origin is drawn at raster pixel $(960,540)$, exactly the frame centre, and no subject pixel leaves the 1920×1080 frame at any sampled $s$. Lattice column density is 4–5 strokes per 60 px at every chart parameter, and no line enters either reserved card rectangle.
- Video copies: `media/videos/FeedbackLinearization3DClosedLoop.mp4` (SHA-256 `c4f4dc9712d7bab611e10275a8fd99bc98a9c585f58a9c9a1f22f8bfa8e85973`) and the delivery copy `FeedbackLinearization3DClosedLoop/1080p30/FeedbackLinearization3DClosedLoop.mp4` (same SHA-256, byte-identical). This is the **second** render of this revision: the first (`e4e35446…`) was produced while `PANEL_RESERVED_PX` still carried the stale 273.8 bottom edge, so it was masking 68.5 px of lattice below a card that no longer reaches there. The current render is source-matching.
- Refreshed `poster.png` from 0.5 s (SHA-256 `e9ba589f50d94d94f602cdff7b6944db879ff966555f35f04f3ec2aca0b9e8fc`) and `final_frame.png` from 31.9 s (SHA-256 `4b564891434e37ebe94bf4ee727383d57807e9fd890959af21506acc93ecf700`), both taken from the current 1080p30 delivery copy.
- **Mask correction, measured on the rendered frame.** In the band the stale box erased and the current card does not cover (raster y in (205,274], x in [26,735]) the 0.5 s frame now shows **3,933 non-white pixels forming 22 distinct vertical lattice strokes**, and the card region itself contains only the equations (4,337 non-white px, no lattice bleeding into the paper). Frame inspection at t = 0.5 / 17.0 / 31.9 s confirms the opening, mid-morph and endpoint compositions are unchanged apart from that recovered lattice.

## 开发进展记录（2026-10-25，方程排版与变换卡修订）

**父会话 ID：`01a16365-38aa-7169-9452-4e379570324c`**
（会话目录 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-22T11-35-40-458Z_01a16365-38aa-7169-9452-4e379570324c`，已核实存在。）

用户明确要求并已实现：

1. **两个方程组同一实际字号与字式。** 原先变换公式以 `EQUATION_AUX_FONT_SIZE = 17` 排版，比方程组的 24 小一档，画面上读成次要说明。现在所有显示方程统一 `EQUATION_FONT_SIZE = 24` 与同一 `BOLD_TEX_TEMPLATE`，排版后不再 `scale()`；断言落在四块共有的**渲染字符 cell** 上，不钉 `font_size` 浮点返回值或绝对像素高。
2. **两个方向的变换公式从方程组分离，独立置于左下。** `z=\Phi(x)` 与 `x=\Phi^{-1}(z)` 各成独立左对齐三行块，放进**独立的 fixed-in-frame 卡片**并锚定左下（卡片 (26,787)–(364,1064)，方程 (40,801)–(350,1050)）。`design_group` 现只剩 `design` 一个子对象。
3. **变换段保持可见。** morph 段只淡出 `equations.design`；变换卡全程不淡出，坐标关系在变形途中始终可读。
4. **两张卡的净空与遮蔽。** 左下卡片右界由实测净空定（`x1` 轴左支在 s∈[0,1] 伸到 x≈403–477、y≈797–984，故卡片右界 ≤ x≈390）；背景网对两张卡**嵌套**遮蔽——原实现对多张卡**顺序**分割同一 run，会把前一张卡已剔除的部分重新 admitting 回来（source 23 在 s=1 时有 21 个点漏进系统卡），已修。

**保留未动的既有修复：** 连续轴几何与正确屏幕箭头方向、开场满幅格、端点等距方格、固定 `H_s` 同一性、居中原点、相机 88/−88、时间线 32 s、无向量场。

**证据：** 聚焦回归 `test_feedback_linearization_3d.py` + `test_two_axis_homotopy.py` + `test_front_oblique_layout.py` **109 passed**；成片 1920×1080 / 30 fps / 960 帧 / 32.000 s / yuv420p，全片 FFmpeg 解码无错；0.5 s 帧上设计系统首行与变换卡首行的等号高度均为 10 px（阈值 128/200/245 一致）；帧检 t=0.5/13.5/17.0/31.9 s 通过，无格线进入任一张卡。

**源码-成片同步（2026-10-25 二次渲染）：** 首次渲染（SHA-256 `e4e35446…`）时 `PANEL_RESERVED_PX` 仍带残留的 273.8 下边界，会多遮住卡片下方 68.5 px 的格线；修正为实际卡片高度 205.3 后重新渲染，现行成片 SHA-256 `c4f4dc9712d7bab611e10275a8fd99bc98a9c585f58a9c9a1f22f8bfa8e85973`（与 `media/videos/` 副本逐字节相同）。该修正使 0.5 s 帧上原被遮住的条带重新出现 **22 条竖向格线**（3,933 非白像素），而卡片区域仍只有方程本身。

**同步更新：** 根目录 `ANIMATION_STYLE_GUIDE.md` 第 3.3 节新增四条范围受限规则，并在第 7 节追加日志 `FL3D-20261025-EQTYPO`（含本会话 ID）。

**未做：** Slidev 课程嵌入；Git 提交；独立视觉代理审核。
