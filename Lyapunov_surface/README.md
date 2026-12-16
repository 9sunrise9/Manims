# 二维 Lyapunov 直接方法相平面动画

通用规范（用户偏好、数学与排版原则、当前实例参数、经验日志）见唯一权威路径 [`../ANIMATION_STYLE_GUIDE.md`](../ANIMATION_STYLE_GUIDE.md)；本文只记录本场景实现、验证与交付证据。

Scheme C：二维渐近稳定系统的相平面动画。纯白画布上显示深灰坐标轴、实际系统的流线、解析状态轨迹与单个动态 Lyapunov 边界。Lyapunov 函数保持用户指定的无归一化形式 `V(x)=x1^2+x2^2`，边界级值为 `V_edge(t)=(sqrt(V(x(t)))+0.22)^2`；状态标记始终完整位于边界内。**画面只保留这一条动态 Lyapunov 边界**；固定 `V=4,1,0.25` 参考圆、其数值标签及穿越/高亮逻辑均已删除。

边界内外共用同一白底：内部与外部都从纯白画布出发，唯一差别是动态边界之外覆盖的一层半透明、低饱和阴影。阴影色为专用 token `C_SHADE=#A29E96`（暖中性灰，通道差 12/255，实际近乎无彩色），不透明度 `SHADE_OPACITY=0.22`；在白底上的合成色约为 `(234,233,232)`，即比内部白底暗约 21–23/255（≈8–9%），可读作阴影又远未成为不透明填充。Annulus 的内半径每帧严格取 `boundary_radius_at(t)`，外半径大于画面半对角线，因此阴影延伸至所有视口角落而不是只形成有限环带；内半径严格等于边界半径，故边界内底色完全不被染色。该层 `z_index=-2`，在 `z_index=-1` 的灰色流线之后绘制，保留流线对比度；轴、轨迹、状态点和动态边界仍处于原有前景层次。动态半径、着色几何、z 序、时长与其余视觉元素均未改动。

## 模型与画面

系统解析解为：

```text
x1' = -alpha*x1 - omega*x2
x2' =  omega*x1 - alpha*x2
x(t) = r0*exp(-alpha*t) [cos(omega*t + phi0), sin(omega*t + phi0)]
V(x) = x1^2 + x2^2 = |x|^2
Vdot = -2*alpha*V < 0  (x != 0)
```

参数：`alpha=0.14`、`omega=0.85`、`r0=2.70`、`phi0=-pi/4`、`T=21.5`。边界半径 `R_b(t)=sqrt(V_edge(t))=|x(t)|+0.22`，不修改 `V` 本身。背景流线从真实向量场 `f(x)` 经 RK4 积分一次，固定几何上运行平滑亮带；局部箭头始终从状态点精确起始并沿实际 `f(x)` 指向。完整历史轨迹、最近 2 个系统时间单位的渐变尾迹、状态柔光与左上角 `x_1(t), x_2(t), V(x(t))` 读数均保留原行为。

视频从首帧即显示完整构图。系统时间在前 28.5 视频秒内线性推进，之后冻结 1.5 秒；目标规格为 H.264 High、yuv420p、1440×1080、30 fps、900 帧、30 秒、无音轨。

## 像素与几何验证

测试 `RenderedExteriorShadeTests` 在真实 `Lyapunov2D` 渲染结果上检查首帧、中段与末帧：曲外像素的中位色必须相对白底下沉 6–45/255 且通道差 ≤6%（可见但克制的低饱和阴影），四个视口角落同样被着色；曲内（避开状态柔光、只取底色）像素中位色必须 ≥254/255、≥60% 像素不低于 248/255；并比较内外“被阴影压暗且近中性”的像素比例，要求曲外 >0.60、曲内 <0.25 且曲内 <0.35×曲外。它与对象几何测试互补：`ExteriorShadeTests` 验证专用 `C_SHADE` token 存在且不同于 `C_CURVE`/`C_FIELD`、不透明度 <0.35 且白底合成后仍为低饱和阴影、阴影层为带孔 Annulus（内半径 ≥ 边界半径、无描边）、相机底色为 `#FFFFFF`，并确认其 z 序低于流线、外半径超出视口半对角线；`DynamicContourTests` 与 `SurfaceGeometryTests` 确认唯一 Lyapunov 线随 `boundary_radius_at(t)` 变化，且参考圆及相关更新入口已不存在。合法流线、坐标轴和轨迹墨迹保留在像素样本中，因此统计量取中位数与比例，而不是要求整块区域每个像素同色；流线在曲内同样产生近中性灰墨迹，这正是内外比例判据而非“零压暗像素”判据的原因。

## 文件与 SHA-256

| 文件 | 说明 | SHA-256 |
|---|---|---|
| `lyapunov_2d_manim.py` | 2D 动画源码 | `33c2e000cb5aef7f9b0eb1c7e24484a3512cd3b03f935f3a29fbc81b1bbec2c1` |
| `test_lyapunov_2d_manim.py` | 数值、边界、流场、白底/曲外阴影及实际渲染像素测试（84 tests） | `e4954548b6b83b44d524a3f2a3ad05dba03372f613135669e59856c4752be443` |
| `lyapunov_2d.mp4` | 全规格交付成片 | `d6a98c711ab696c8a184920b1328213cf9f7c6d9fb93873ce2c30f2689db7baa` |
| `lyapunov_2d_poster.png` | 成片 15 秒抽帧海报（`select=eq(n,450)`），1440×1080 RGB | `ef7b3f5a0ab57b0f0e051cba7533f5ba53af7f899a9f5441e0ba209752ddeb79` |
| `lyapunov_2d_final.png` | 成片冻结段末帧（`-sseof -0.04` 末个解码帧），1440×1080 RGB | `69edca94a062b7e9b81e3442476e2fab970bd5f6a43f969e38207cea55fcb469` |

本轮（曲外阴影改为共用白底 + 低饱和中性阴影）TDD RED 记录：在改回 `C_CURVE`+`0.155` 的源码上，新增/改写的 9 项阴影测试中有 4 项按预期失败——专用色 token 断言 `#D39A24 != #A29E96`、曲外与四角中位色通道差 `0.106 > 0.06`、以及“曲外压暗像素比例仅 0.016 < 0.60”（金色阴影不满足近中性判据）。改为 `C_SHADE=#A29E96` + `SHADE_OPACITY=0.22` 后全套 84 项通过（22 s）。上一轮的动态-only 与 exterior Annulus RED 记录仍适用。

成片实测（全规格，非探针）：1440×1080、yuv420p、H.264 High、30 fps、900 帧、30.000 s、`ffmpeg -f null -` 全片解码无错。抽帧 0/7/15/29.97 s 的全分辨率统计一致：曲外中位色 `(234,232,230)`（比白底下沉 21–25/255，通道差 2–4/255），四角同色；曲内（避开状态柔光）中位色为纯白 `(255,255,255)`；曲外“近中性压暗”像素占比 0.98–0.99，曲内 0.008–0.07（残差为合法的灰蓝流线墨迹）。

## 构建与校验

```bash
python3 -B -m unittest test_lyapunov_2d_manim
manim --format mp4 --media_dir <临时目录> lyapunov_2d_manim.py Lyapunov2D
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=noprint_wrappers=1 lyapunov_2d.mp4
ffmpeg -v error -i lyapunov_2d.mp4 -f null -
ffmpeg -v error -y -i lyapunov_2d.mp4 -vf "select=eq(n\,450)" -vframes 1 lyapunov_2d_poster.png   # 15.0 s
ffmpeg -v error -y -sseof -0.04 -i lyapunov_2d.mp4 -update 1 -vframes 1 lyapunov_2d_final.png      # 冻结段末帧
```

本目录仅维护 2D 场景源码、测试、README 与对应 MP4/海报/末帧；不改动 Slidev 文件或素材副本，也不制作/恢复 3D 动画。历史设计稿见 `DESIGN_NOTES.md`（§ Lyapunov_surface/设计稿.md、§ Lyapunov_surface/提示词.md）。
