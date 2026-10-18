# 闭环反馈线性化：拧歪坐标下运动 → 还原 → 再运动

独立 Manim 场景 `FeedbackLinearizationClosedLoop`。在 X 相平面用 **静止直立网格** + \(F_s\) **拧歪坐标轴** 先跑闭环轨迹与动点；再 \(s:1\to0\) **还原**到直立 X 轴（旧轨保留成欧氏像）；最后运动点从各 \(x_0\) **重跑**（只显点）。此目录独立运行，不导入 `feedback_linearization_warp`。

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

## 时间与几何

| 视频秒数（约） | 画面 / 模型时间 |
|---|---|
| 0–0.75 | 直立静止网格 + \(F_s(s=1)\) 拧歪轴、z 标签、公式与种子点建立 |
| 0.75–10.75 | **拧歪坐标下**闭环螺旋 t=0→10（轴保持拧歪；网格拉住不动） |
| 10.75–21.75 | **还原** \(s:1\to0\)：轴回正、轨变成欧氏像；物理钟冻结在 10 |
| 21.75–22.10 | 切换为真实笛卡尔 x 轴及 x₁/x₂ 标签 |
| 22.10–31.10 | 运动点重置到 x0，按同一闭环重跑 t=0→10（旧轨保留、只显点） |
| 31.10–32.00 | 所有动画冻结 |

全程直角格静止；轨迹与轴共用同一 \(F_s\) tracker。颜色：PATH `#C026A7`、GRID `#8C99A6`、AXES `#6B7A8C`，白底。细节见 `DEV_NOTES.md`。

## 命令

在本目录运行：

```bash
/workspace/.venvs/manim/bin/python -m unittest test_feedback_linearization_closed_loop -v

PATH=/workspace/.venvs/manim/bin:$PATH manim -ql --config_file ./manim.cfg \
  feedback_linearization_closed_loop.py FeedbackLinearizationClosedLoop
```

`-ql` 预览目标为 854×480；本目录配置正式规格为 1920×1080、30 fps。预览根交付文件名为
`feedback_linearization_closed_loop_preview.mp4`，Manim 中间输出写入 `media/videos/`。
本交付保持 preview-only，不制作正式影片或 Slidev 素材。

## 已执行验证

见本次修订回报（测试 + ffprobe）。**未** git push / 未进 Slidev / 未渲正式 1080。
