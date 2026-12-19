# 三阶完全线性化：正向坐标变换动画

`FeedbackLinearization3DClosedLoop`：例 8.1 的三阶扩展。原非线性闭环 $x$ 先在原坐标系中播放，随后冻结模型时间，用 $H_s$（$s:0\to1$）把坐标系变换到 $z$ 坐标系，最后在 $z$ 系重放线性闭环。数学模型见 `DESIGN_NOTES.md`（§ feedback_linearization_3d/MATH_DERIVATION.md），未改动（$k_1=2,k_2=4,k_3=3$）。

## 成片

交付片 `FeedbackLinearization3DClosedLoop.mp4`（本目录根；原嵌套路径 `FeedbackLinearization3DClosedLoop/1080p30/` 已移除）：H.264/yuv420p，1920×1080，30 fps，975 帧，32.5 s，SHA-256 `0a284c4297a9327754d7451d6a32d6a40e046a2bee204635164eb673bce8edcb`。`media/videos/FeedbackLinearization3DClosedLoop.mp4` 是同一次最新渲染的 975 帧副本（1920×1080，30 fps，32.5 s，SHA-256 `0a284c4297a9327754d7451d6a32d6a40e046a2bee204635164eb673bce8edcb`），与交付片一致，不再是旧的 960 帧渲染。`poster.png` 取自 6 s，`final_frame.png` 取自 32.4 s。

## 时间线

| 阶段 | 时长 (s) | 说明 |
|---|---|---|
| 建立 | 1.0 | 原坐标系、网格、公式卡 |
| 原系统回放 | 10.0 | 模型时间 $t:0\to8$，线性推进 |
| 坐标变换 | 8.0 | $s:0\to1$，模型时间冻结在 $t=8$，卡片显示 $q=H_s(x)$ 与当前 $s$ |
| 交接 | 1.2 | 前半段旧卡片与灰色 $x$ 标签淡出，后半段 $z$ 标签与线性方程淡入，不同时可见 |
| 复位 | 0.8 | 标记点淡出，时钟回零，再淡入 |
| 线性系统重放 | 10.0 | 与原系统回放时长、时间映射完全相同 |
| 保持 | 1.5 | |

## 视觉约定

- 相机 $\phi=60°,\ \theta=45°$：$z_3$ 竖直向上，$z_1$、$z_2$ 向左右下方展开；统一显示比例，不拉长任何坐标轴。
- 背景为两片稀疏网格 $x_2=0$、$x_3=0$，步长 1，经 $H_s$ 变换，变换后分别满足 $z_2=z_1^2$、$z_3=2z_1z_2$。
- 原坐标轴的像：灰色虚线，标签 $x_1,x_2,x_3$，$s=1$ 时降为 0.55 透明度的虚影后随交接淡出。新 $z$ 轴：深蓝实线，标签 $z_1,z_2,z_3$。重合的轴不错位。
- 四条轨迹颜色在变换前后不变；所有对象共用同一个 $H_s$。

## 测试与渲染

```bash
python -m pytest -q -p no:cacheprovider
manim --config_file ./manim.cfg feedback_linearization_3d.py FeedbackLinearization3DClosedLoop
```

75 项测试覆盖：链映射端点与全局逆、雅可比与行列式、轴像、公式卡三阶段、时钟冻结与复位、轴标签不越界不相撞、像素投影校准（标记点质心误差 ≤ 2 px）。

## 稳定性边界

$W=\tfrac12\lVert S\Phi(x)\rVert^2$ 正则且 $\dot W=-2W$，故全局渐近稳定。在物理欧氏范数下不是全局指数稳定：$x(0)=(R,0,0)$ 时 $x_1(\pi)=e^{-\pi}(3R+4R^2+4R^3)$，固定时刻的状态比值随 $R\to\infty$ 无界。
