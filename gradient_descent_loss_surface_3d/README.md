# Gradient descent on a quadratic loss surface

本目录只描述本场景。通用偏好与跨场景规范见 `../ANIMATION_STYLE_GUIDE.md`。

## 数学契约

```text
L(x,y) = 0.5 (x² + 3y²)
grad L = (x, 3y)
theta[k+1] = theta[k] - 0.2 grad L(theta[k])
theta0 = (3, 2),  k = 0, 1, ..., 11   (12 次更新，13 个位置)
```

闭式解为

```text
theta[k] = (3·0.8^k, 2·0.4^k)
L(theta[k]) = 10.5·0.64^k + 6·0.16^k
```

源码 `gradient_descent_loss_surface_3d.py` 在导入时断言前四个位置及第 12 步闭式解；独立验证脚本 `verify_gradient_descent_loss_surface_3d.py` 用 `Fraction` 精确算术重新推导同一序列，核对闭式解、损失严格下降和 `grad·(theta[k+1]-theta[k]) < 0`，不依赖 Manim。

迭代序列（`verify_gradient_descent_loss_surface_3d.py` 实测输出）：

| k | x | y | L |
|---:|---:|---:|---:|
| 0 | 3.000000000000 | 2.000000000000 | 10.500000000 |
| 1 | 2.400000000000 | 0.800000000000 | 3.840000000 |
| 2 | 1.920000000000 | 0.320000000000 | 1.996800000 |
| 3 | 1.536000000000 | 0.128000000000 | 1.204224000 |
| 4 | 1.228800000000 | 0.051200000000 | 0.758906880 |
| 5 | 0.983040000000 | 0.020480000000 | 0.483812966 |
| 6 | 0.786432000000 | 0.008192000000 | 0.309338309 |
| 7 | 0.629145600000 | 0.003276800000 | 0.197928199 |
| 8 | 0.503316480000 | 0.001310720000 | 0.126666317 |
| 9 | 0.402653184000 | 0.000524288000 | 0.081065206 |
| 10 | 0.322122547200 | 0.000209715200 | 0.051881534 |
| 11 | 0.257698037760 | 0.000083886080 | 0.033204150 |
| 12 | 0.206158430208 | 0.000033554432 | 0.021250651 |

## 画面契约

- 交付画幅 1920×800，15 fps；`-ql` 实测 14.333 s / 215 帧（代码标称 14.10 s，余量为帧对齐）；横向宽幅，内容填满高度，避免上下留白。
- 白底，无标题、公式、图例、解释文字、宣传语或装饰文字。
- 左侧：`ThreeDAxes` + `Surface`（`checkerboard_colors=False`）绘制 `L ≤ L(theta0)` 的深蓝半透明椭圆抛物面片，带稀疏参数网格；曲面损失点、已走过的损失点轨迹及末端两个箭头都有按最终相机投影的 fixed-in-frame 2D 叠加，避免被半透明曲面遮挡；`CAMERA_LIFT` 只做轻微朝相机抬升，位置仍贴合曲面。
- 右侧：固定画幅内的 `NumberPlane` 参数平面，八条真实椭圆等高线（含经过初值的外圈）；洋红点是当前参数，洋红线是真实迭代路径，与左侧损失点共用同一个迭代时钟。
- 橙色箭头：`-grad L` 的方向。洋红箭头：参数更新方向。两者由同一个梯度计算；为保证靠近原点时仍可读，箭头长度采用显示定尺，**位置和轨迹长度不缩放**。洋红箭头在参数平面中相对当前点作了轻微法向偏移，避免与共线的梯度箭头重叠。
- 时间轴：0.0–2.6 s 完整开场并依次显示梯度、更新箭头；2.6–4.0 s 第一次迭代分步推进；4.0–13.35 s 连续播放剩余 11 次更新；13.35–13.75 s 显示末态两个箭头；13.75–14.333 s 保留真实末态。
- 配色：轴 `#333333`（`GREY_D`），曲面 `#1D4ED8`（`fill_opacity=0.8`，关闭 checkerboard），曲面网格 `#3B6FB6`，等高线 `#5F7183`，梯度 `#D97706`，更新与当前点 `#C026A7`。

## 环境与命令

渲染环境由 `uv` 临时建立，未修改全局 Python：

```bash
cd '/Users/sunyue/Documents/HEU/教学/备课/非线性系统控制理论/Manims/gradient_descent_loss_surface_3d'

# 实测版本
uv run --with 'manim>=0.18' --with 'numpy>=1.24' python -c \
  "import manim, numpy, sys; print(manim.__version__, numpy.__version__, sys.version.split()[0])"

# 数学验证（不需 Manim）
python3 verify_gradient_descent_loss_surface_3d.py

# 最终渲染（源码固定 1920×800、15 fps；-ql 不决定输出尺寸）
uv run --with 'manim>=0.18' \
  manim -ql --format mp4 -o gradient_descent_loss_surface_3d_final \
  gradient_descent_loss_surface_3d.py GradientDescentLossSurface3D

# 交付副本与末帧 PNG
cp media/videos/gradient_descent_loss_surface_3d/800p15/gradient_descent_loss_surface_3d_final.mp4 \
  gradient_descent_loss_surface_3d_final.mp4
ffmpeg -v error -y -ss 14.2 -i gradient_descent_loss_surface_3d_final.mp4 \
  -frames:v 1 -update 1 gradient_descent_loss_surface_3d_final.png
```

实测环境：Manim Community v0.22.1，NumPy 2.5.5，Python 3.12.12。成片实测：H.264 / yuv420p，1920×800，15 fps，215 帧，14.333 s。

## 交付物

- `gradient_descent_loss_surface_3d.py`
- `verify_gradient_descent_loss_surface_3d.py`
- `gradient_descent_loss_surface_3d_final.mp4`
- `gradient_descent_loss_surface_3d_final.png`

末帧保留 `theta12 = (0.206158430208, 0.000033554432)`、`L = 0.021250650862`，不吸附到原点，不追加白帧；左侧当前点、橙色梯度箭头头部与洋红更新箭头头部均由 fixed-in-frame 叠加保持可见。
