# 反馈线性化拧曲动画 — 数学推导

本文与 `feedback_linearization_warp.py` / `feedback_linearization_warp.mp4` 同目录，锁定本片所用模型。  
**本片不做增益镇定**：外环输入取 \(v=0\)，叙事是「坐标变换如何把欧式弯曲相轨拧成线性坐标中的水平轨」，不是 \(k\) 反馈闭环镇定演示。

## 1. 仿射控制系统

状态 \(x=(x_1,x_2)^\top\in\mathbb{R}^2\)，标量输入 \(u\)：

\[
\dot x = f(x)+g(x)u,\qquad
f(x)=\begin{pmatrix}x_2+x_1^2\\0\end{pmatrix},\quad
g(x)=\begin{pmatrix}0\\1\end{pmatrix}.
\]

即开环（\(u=0\)）向量场为 \(\dot x_1=x_2+x_1^2,\ \dot x_2=0\)。源码中 `open_rhs` 仅作数学对照，画面不画开环轨、不切换开闭环场箭。

## 2. 输出与相对阶

取输出 \(y=h(x)=x_1\)。李导数：

\[
L_g h = 0,\qquad
L_f h = x_2+x_1^2,\qquad
L_g L_f h = 1\neq 0.
\]

故相对阶 \(r=2=\dim x\)，系统可全局反馈线性化（本例定义域 \(\mathbb{R}^2\)）。

## 3. 坐标变换 \(\Phi\)

取 Brunovsky 坐标（输出及其李导数）：

\[
z=\Phi(x)=\begin{pmatrix}h(x)\\ L_f h(x)\end{pmatrix}
=\begin{pmatrix}x_1\\ x_2+x_1^2\end{pmatrix}.
\]

逆映射 \(\Phi^{-1}(z)=(z_1,\ z_2-z_1^2)\)（源码 `phi` / `phi_inv`）。雅可比

\[
D\Phi(x)=\begin{pmatrix}1&0\\ 2x_1&1\end{pmatrix}
\]

处处可逆，\(\det D\Phi=1\)。

## 4. 精确线性化反馈 \(\alpha\)

在 \(z\) 坐标下，未补偿动力学为

\[
\dot z_1=z_2,\qquad
\dot z_2 = L_f^2 h + (L_g L_f h)\,u = 2x_1(x_2+x_1^2)+u.
\]

取

\[
u=\alpha(x)+v,\qquad
\alpha(x)=-L_f^2 h=-2x_1(x_2+x_1^2)=-2x_1 z_2
\]

（源码 `alpha`），则得到 Brunovsky 标准形

\[
\dot z_1=z_2,\qquad \dot z_2=v.
\]

## 5. 本片外环：\(v=0\)（无 \(k\) 镇定）

本片令 \(v\equiv 0\)，故

\[
\dot z_1=z_2,\qquad \dot z_2=0.
\]

不变量 \(c:=z_2=x_2+x_1^2\) 守恒。由初值 \(x(0)=(a,\,c-a^2)\) 得精确解

\[
x_1(t)=a+ct,\qquad x_2(t)=c-x_1(t)^2.
\]

- **欧式 \(x\) 空间**：相轨是抛物线族 \(x_2=c-x_1^2\)（弯曲）。
- **线性 \(z\) 空间**：\(z_1(t)=a+ct,\ z_2(t)=c\)，即水平直线。

闭环 \(x\) 向量场（`closed_rhs`）为

\[
\dot x_1=c,\qquad \dot x_2=-2x_1 c,\qquad c=x_2+x_1^2.
\]

**明确排除**：课件 Lecture11 中带增益的镇定律 \(u=-2z_1z_2-k_1z_1-k_2z_2\) 不在本片；无 \(k_1,k_2\)、无原点吸引环、无反步多余项 \(+x_1\)。

## 6. 同伦 \(F_s\)（画面主导段）

为可视化 \(\Phi\)，引入直线同伦

\[
F_s(x)=\begin{pmatrix}x_1\\ x_2+s x_1^2\end{pmatrix},\qquad s:0\to 1.
\]

\(F_0=\mathrm{id}\)，\(F_1=\Phi\)。微分

\[
DF_s(x)=\begin{pmatrix}1&0\\ 2s x_1&1\end{pmatrix}.
\]

画面中网格、轴、相史与标记均用同一 \(F_s\) 推送；向量场箭头为 **微分推前** \(DF_s(x)\,f_{\mathrm{closed}}(x)\)（`pushforward_field`），不是把有限长箭头两端点各自映射。Morph 段 **冻结物理钟**（模型时间停在 Morph 起点），只改坐标几何。

## 7. 与课件对照（摘要）

| 项 | 本片 | Nonlinear_course |
|---|---|---|
| 系统 / \(\Phi\) | \(\dot x_1=x_1^2+x_2,\dot x_2=u\)；\(\Phi=(x_1,x_2+x_1^2)\) | Lecture11 §10.1 FL 例一致 |
| 外环 | \(v=0\) 水平轨示意 | 同页常写 \(k\) 镇定；方法同构、叙事不同 |
| 反步坐标 | 不用 \(z_2=x_2+x_1^2+x_1\) | Lecture11 反步例有多余 \(+x_1\)，勿混 |

## 8. 种子与模型时间（实现常量）

种子 \((a,c)\in\{(-1.6,0.70),(-0.85,0.78),(1.10,-0.72)\}\)，\(x_2(0)=c-a^2\)。  
模型时间：开场 \(0\to 2.65\)，Morph 冻结于 \(2.65\)，\(z\) 段推进至 \(4.45\)（新增 \(1.8\) 个模型时间单位，对应 \(T_Z=9\,\mathrm{s}\) 视频时间，仿真速率 \(0.2\) 模型时间单位/视频秒）。详见 `DEV_NOTES.md`。
