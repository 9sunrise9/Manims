# 局部渐近稳定

## 当前交付

正式文件：`lyapunov_asymptotic_local.mp4`。直接 E 模型、当前状态与已走历史、单一时钟、真实非零末态已实现并重新渲染。旧 `433b0a21…` 成片不再是交付；旧变形辅助模型、扭曲映射、时间 warp 与兼容脚手架已经移除。

唯一集成 owner 为协调会话 `01a19259-024a-7470-b92d-1f5218528ba6`。最终实际修复者为 `ClosureEscalatedImplementation`；此前 `SceneClosureWriter` / `ClosureRepairReplacement` 的完成声明已拒绝，不作为证据。未作用户最终教学效果验收。

## 数学合同

\[
\dot z=-\|z\|^2z+Jz,\qquad J=\begin{pmatrix}0&-1\\1&0\end{pmatrix},
\quad X(\tau,z_0)=\frac{R(\tau)z_0}{\sqrt{1+2\|z_0\|^2\tau}}.
\]

实际 RHS 为 `(-r²x−y, −r²y+x)`，角速度严格为1，径向速度为−r³。`c=0.8` 是选定的初值邻域半径，不是角速度。固定 ε=1.3、δ=0.6。A 初值 `(r0,theta0)=(0.5,π/2)`，B 为 `(0.7,1.85)`；均严格在 c 内。A 在 δ 内，B 在 δ 外，两者均向原点渐近收敛。δ 不是吸引域边界。

\[
r_A(24)=0.5/\sqrt{13}=0.1386750490563073,\quad
r_B(24)=0.7/\sqrt{24.52}=0.1413636685513534.
\]

旧 A 终值0.408及 r=2 周期轨道叙述错误，已撤回。模型实际上为 GAS/GUAS，本片只用于说明局部 AS，不声称“局部但不全局”。全称结论来自解析界，不来自两条样本。非零初态在有限时间不会到达原点。

## 映射、历史与时钟

唯一映射 `to_scene(z)=3*(z1,z2,0)` 同时用于状态、历史、初值、坐标轴、网格和两圆。1440×1080、4:3、场景14.4×10.8，横纵均为300 px/模型单位。保留已有 ε、δ、x_A(0)、x_B(0)、x1、x2 标签；不新增文字。低对比网格间距0.2模型单位、颜色`#E4E9EC`、描边0.9，按真实标签包围盒外扩0.10场景单位裁切；无文字白底板、底部进度条或片尾白场。

一个 τ tracker 由线性动画驱动，两次实验之间在编辑式白场下重置。当前点使用解析解；历史只包含 `0<=u<=tau`，在预设采样之后追加精确当前端点，不取未来样本。开场历史退化在真实初值，不在屏幕原点。

| 视频秒 | 内容 | 模型时间 |
|---|---|---|
| 0–6 | A完整静止开场 | τ=0 |
| 6–18 | A运动 | τ=2(s−6)，0→24 |
| 18–19 | A末态冻结 | τ=24 |
| 19–19.3 | 编辑式组间白场、重置 | 不推进物理时间 |
| 19.3–21.3 | B初态静止 | τ=0 |
| 21.3–33.3 | B运动 | τ=2(s−21.3)，0→24 |
| 33.3–35.3 | B真实非零末态冻结 | τ=24 |

## 当前字节与核验

| 文件 | SHA-256 |
|---|---|
| `lyapunov_asymptotic_local.py` | `0adeb6f26063f8e651ef519c9c621467f3f2282102e89ea75e65398605782fc6` |
| `lyapunov_asymptotic_local.mp4` | `efd0e6dd729213a06410784cda8de3057d9fbe7bede8233b6c07ce3653012cf9` |
| `test_lyapunov_asymptotic_local.py` | `529bbed0f3099cb8b83df78e720e54880cc8cbeaf67eec9c40fb2dbfce752b16` |
| `manim.cfg` | `5dc28766f70392079aed0eaea1562dbe706248e933a4e0abafff57368afe8719` |

实测 H.264 High / yuv420p，1440×1080，30fps，1059帧，35.300000秒，508480bytes。真实渲染成功，完整 `ffmpeg -xerror` 解码exit0。集中核心检查 **34 passed in 2.15s / exit0**（合并运行，不是每片34项）。

Headless Chromium正常1×播放，自然`ended=true,error=null`，终点35.3秒，墙钟35310.8ms；浏览器丢帧0/1063。浏览器计数不同于编码帧数，不作普遍零丢帧保证。

独立代码复核PASS、Sol数学内容终审PASS、vision实际抽帧可见构图PASS，均限各自证据范围，不等于用户接受。原始规格/源码与视频哈希/PNG索引在 `media/closure-repair/verification.json`；播放在 `playback.json`；检查在 `core-checks.txt`；审查为 `code-review-final.md`、`math-review-final.md`、`vision-review-final.md`。

视觉报告元数据或读帧数有错的部分已明确排除，只接受实际读取图像的观察；细节见vision记录。数学全称证明与完整播放证据分别由Sol与协调owner提供。

## 实际执行与复现

从本目录实际执行：

```bash
/opt/miniconda3/bin/python -m manim render --media_dir ./media/closure-repair --disable_caching --progress_bar none lyapunov_asymptotic_local.py LyapunovAsymptoticLocal
ffmpeg -v error -y -i media/videos/LyapunovAsymptoticLocal.mp4 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart lyapunov_asymptotic_local.mp4
ffmpeg -v error -xerror -i lyapunov_asymptotic_local.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames:format=duration,size -of json lyapunov_asymptotic_local.mp4
```

本次渲染时旧 cfg 将视频固定路由到 `media/videos/`；随后仅修复 cfg 的1440×1080/4:3默认值和 `{media_dir}` 路由，未改源片几何。今后相同命令输出到 `media/closure-repair/videos/`。测试实际从仓库根集中运行，完整命令与结果在 `media/closure-repair/core-checks.txt`。

## 证据范围与历史

审查仅覆盖当前字节及列明采样；不等于全片逐帧人工观看、连续无碰撞证明或用户接受。保留的完整历史为折线近似，当前端点精确解析。旧 `PROGRESS.md`（§ stability_definition/asymptotic_local/lyapunov_asymptotic_local_validation.md）、final.png、旧辅助模型片及先前未落盘 writer 报告均不是本次证据。源码、测试、配置和媒体均在本场景；未改共享 helper、冻结快照、课程或 Git，无 M15/M16 新增。
