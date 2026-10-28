# 02｜LaSalle：零导数集与最大不变集

## 教学目的与课程位置

- **中心问题：** 状态当前处于 \(\dot V=0\) 的集合，是否会一直留在那里？LaSalle 不变性原理究竟把轨迹引向什么集合？
- **课程位置：** `Lecture2_3`，课件 p118–135；摆模型见 `slides.md:2912–2945`，定理与应用见 `:3134–3145,3160–3180,3260–3302`。
- **教学目标：** 用“位于零导数集却立即离开”的同一条相轨迹说明：定理使用的是该集合中的最大不变子集，而非零导数集本身。

> **共用数学契约：** 执行[总览的跨主题数学与时间契约](../manim-animation-plan.md#跨主题数学与时间契约)；本例固定边界、状态能量读数、真实摆场及有限展示窗须分别标明。

## 知识点、假设与推导

令 \(\theta\) 为摆角、\(\omega=\dot\theta\)。本指南把 \(k>0\) 定义为**等效切向粘性系数**，摆长 \(l>0\)、质量 \(m>0\)、重力加速度 \(g>0\)。摆方程为

\[
ml^2\ddot\theta+kl^2\dot\theta+mgl\sin\theta=0,
\qquad
\dot\theta=\omega,\quad
\dot\omega=-\frac gl\sin\theta-\frac km\omega.
\]

取机械能

\[
V(\theta,\omega)=\frac12ml^2\omega^2+mgl(1-\cos\theta).
\]

沿轨迹

\[
\dot V=ml^2\omega\dot\omega+mgl\sin\theta\,\omega=-kl^2\omega^2\le0.
\]

系数约定必须保持一致：若改用 \(k_\tau\) 表示**转动阻尼矩系数**，则方程写成 \(ml^2\ddot\theta+k_\tau\dot\theta+mgl\sin\theta=0\)，相应 \(\dot V=-k_\tau\omega^2\)；两种 \(k\) 不可混用。

将初值限制在中央势阱的低能量区域

\[
\Omega_C=\{(\theta,\omega):V(\theta,\omega)\le C,\ |\theta|<\pi\},
\qquad 0<C<2mgl.
\]

因为分界角 \((\pm\pi,0)\) 的势能为 \(2mgl>C\)，该中央分支紧致且正不变。令 \(E=\{\dot V=0\}\cap\Omega_C\)，则 \(E=\{\omega=0\}\cap\Omega_C\)。若轨迹要**恒留在** \(E\)，除 \(\omega=0\) 外还必须有 \(\dot\omega=-(g/l)\sin\theta=0\)；在 \(|\theta|<\pi\) 内只剩 \((\theta,\omega)=(0,0)\)。因此 \(E\) 中的最大不变子集为原点，LaSalle 可推出所选 \(\Omega_C\) 内初值的轨迹趋向原点；这不是未经限制的全局结论。

## 仿真设计（仅拟定，尚未运行）

取 \(m=l=g=1\)、\(k=0.4\)、\(C=1.5\)，初值 \((\theta,\omega)=(\pi/2,0)\)，数值积分区间 \(0\le t\le25\)，待积分系统及其真实自治场为
\[
\dot\theta=\omega,\qquad \dot\omega=-\sin\theta-0.4\omega,\qquad
f(\theta,\omega)=(\omega,-\sin\theta-0.4\omega).
\]
积分前可解析核对 \(V(0)=1<C,\dot V(0)=0,\dot\omega(0)=-1\)，所以 \(\omega(t)=-t+O(t^2)\)，初值立即离开 \(E\)。区域包络为 \(|\theta|\le2\pi/3,\ |\omega|\le\sqrt3\)。有限窗内数值轨迹只展示趋近；不能画成在 \(t\le25\) 有限时间吸附原点。

**固定边界与状态值。** 对 \(C=1.5\)，固定的 \(\partial\Omega_C\) 为
\[
\tfrac12\omega^2+1-\cos\theta=1.5,\qquad
\omega=\pm\sqrt{1+2\cos\theta},\quad |\theta|\le2\pi/3.
\]
该边界非圆且不随状态缩小；\(C=1.5\) 是边界水平，状态值另为 \(V(t)\le V(0)=1\)。\(E=\{\omega=0\}\cap\Omega_C\)，不是未限制的整条速度轴；其最大不变子集仍为 \(\{(0,0)\}\)。

## 图形优先分镜

> 以相平面、集合与同一状态点的运动为主体；公式只保留必要标签。若看不清“集合上的点立即离开、最大不变部分更小”这一几何事实，就改用静态相图而非增加符号动画。

1. **先看零导数集：** 在 \((\theta,\omega)\) 平面画 \(\omega=0\) 与固定的非圆边界 \(\partial\Omega_C\)，把 \((\pi/2,0)\) 标在 \(E\) 上；同时区分固定水平 \(C=1.5\) 与 \(V(t)\le1\)。
2. **点在集合上但离开：** 用实际向量场 \(f=(\omega,-\sin\theta-0.4\omega)\) 绘制方向（初始箭头为 \((0,-1)\)），状态点离开水平轴。不得用 \(-\nabla V\) 或单独重力方向替代动力学。
3. **找最大不变部分：** 令数值轨迹在固定 \(\Omega_C\) 内运动，逐渐突出 \(E\) 中的最大不变子集原点；曲线只显示有限窗内的趋近，不做有限时间吸附。同步追踪 \(\theta,\omega,V\)。

## 误读防护

- 不把 \(E=\{\dot V=0\}\) 整体说成正不变集；初值正位于 \(E\) 却会立即离开。
- 不把 \(\dot V(0)=0\) 误作之后 \(V(t)\) 恒定。
- 固定 \(\partial\Omega_C\) 与状态 \(V(t)\) 分开；边界不随状态收缩，也不是状态轨迹。
- 相平面方向必须来自 \(f=(\omega,-\sin\theta-0.4\omega)\)，不是 \(-\nabla V\)。
- LaSalle 结论依赖紧致正不变集、所选势阱与最大不变子集检验；不省略初值区域而宣称全局收敛。
- 有限窗只展示趋近，不把轨迹有限时间吸附原点；不混淆两种阻尼系数。

## 课程证据与状态

- `../Nonlinear_course/slidev/Lecture2_3/slides.md:2917–2945` 的原始摆方程、状态式和能量导数系数不一致；本指南采用与状态式及能量导数一致的等效切向粘性系数约定。
- `:3134–3145` 对正极限集的说明过强；`:3160–3180,3260–3302` 的摆应用需要落实紧致势阱与最大不变集检验。
- Manim 源码：`../../achieve/lasalle_invariance/lasalle_invariance.py`；核验脚本：`../../achieve/lasalle_invariance/verify_lasalle_invariance.py`；预览：`../../achieve/lasalle_invariance/media/videos/lasalle_invariance/480p15/lasalle_invariance_preview.mp4`（该黑底主题已在 2026-10-25 整体归档到 `Manims/achieve/`）。
- 实测：低质量预览 854×480、15 fps、45.53 秒、无音轨。核验通过：\(f(0)=(0,-1)\)、\(V(0)=1\)、\(V(25)=4.6289\times10^{-5}\)、状态范数在 \(t=25\) 仍为 0.0096217，未作有限时间吸附展示。
- 状态：单一模型时间驱动轨迹、状态点及全部数值读数；已生成低质量预览，尚非高质量成片、未获课程交付批准、未嵌入 Slidev。
