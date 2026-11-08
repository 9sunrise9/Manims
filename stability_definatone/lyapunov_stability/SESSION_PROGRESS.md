# M08 · 单初值 Lyapunov 稳定性开发进展与 OMP 归档

记录日期：2026-11-06；本目录当前无 README，事实入口为上级 `绘制进展记录.md` 的“单初值稳定性：初值外移版”。

## 已核实会话

- 当前初值外移/稀疏背景版开发 OMP：`01a17635-2104-77fa-949c-2c30d3b67181`。
  绝对归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims-stability_defin atone-lyapunov_stability/2026-10-26T03-15-55-780Z_01a17635-2104-77fa-949c-2c30d3b67181.jsonl`。
  本次直接读取实际归档第 2 行 session header：id 如上；cwd `/Users/firstblood/Documents/Code.nosync/Manims/stability_defin atone/lyapunov_stability`；原 title“Halve background vector field streamline density”。第 1 行最新 title“Update records, style guide for Slidev”。此 session 不在仅列根目录会话的 inventory 内，故另核对实际 header。
- 更早 Nonlinear_course 原始制作会话：上级历史日志有线索，但本次未定位并核对其实际归档 header/绝对 jsonl 路径；不把该线索写成已验证开发身份。
- 本次保存主协调 OMP（不是 M08 开发会话）：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`；与主协调归档 `local/progress-save-20261106-session-headers.json` 核对。

OMP UUID 与 Rex session/window/block ID、子代理名严格分开；未把同目录另一配置咨询会话当作本片开发 owner。

## 当前实现与接受状态

保守 Duffing 模型、ε=0.85、δ=0.65，初值已外移至 (0.64,0.02)，两圈共 14 秒，总片长 27 秒。上级进展记录给出初值范数 0.640312、轨道最大半径 0.813424，并记载稀疏背景实绘 262 条流线。初始点盘与 δ 虚线局部重叠是已告知并获准的视觉取舍，不把点盘边缘当作初态中心越界。

上级记录明确用户于 2026-10-26 说“可以”，接受这一版并要求记录/嵌入；该历史接受仅绑定下列旧而仍当前的影片，不扩展到其它场景或新规范返工。未发现该片更晚统一画面重制的证据。

## 当前 SHA-256

本次 `shasum -a 256` 实读工作区：

| 文件 | SHA-256 |
|---|---|
| `lyapunov_stability_animation.py` | `bf496a8cea17c7ff1e35390b8846261d05077fdf0ced3479fd48a9e7fe1f58c2` |
| `lyapunov_stability_animation.mp4` | `dfb602742d77240f23cd26f5c6fb3a8c4ce74105ee73d374dad9cc523ce13bfd` |
| `../_shared/test_stability_flow_field.py`（共享契约测试，非本目录独立测试） | `2ea22761e2cc46a2e51b6a6c9cd106e5f36b7cce0949c1b0544fb52823814006` |

## 已有证据与边界

上级 `绘制进展记录.md:15–28` 记录此前源码复核 PASS、全片解码通过、六张实际成片帧视觉 PASS；该轮明确未运行测试。影片记录为 H.264/yuv420p、1440×1080、30 fps、810 帧、27 秒、4236783 B，与本次实读 MP4 哈希一致。有限采样覆盖率不是连续平面覆盖证明，有限轨迹不证明全 δ 邻域。

该历史轮已同步课程第 26 页媒体，浏览器播放推进、离页暂停/回页重播及循环有记录；这不是本次重新执行课程验证，也不代表静态导出已同步。源码渲染缓存位于本片 `media/`，旧兄弟目录 validation 不作为当前片证据。

本记录者仅阅读材料、核对 header 与计算哈希；未重跑测试、构建、渲染、解码、播放或课程集成。本次用户选定的主工作区两次本地提交由主协调执行，本文不声称提交完成，不推送或合并。

## 本次主协调检查点补记

主协调实际完成本片根层源码 AST 解析、当前根 MP4 的 `ffprobe` 与 `ffmpeg -xerror` 全片解码，probe/decode exit 0，影片哈希与本表一致。证据：`local://animation-checkpoint-verification-20261106.json`；绝对路径 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。记录者未重跑。

主协调集中现有测试运行 240 秒超时（bg_12），**不是全套 PASS**；也不改变本片历史轮“未运行测试”的事实。AST/解码不是新的视觉/数学/用户验收。提交后关闭动画开发 Rex 窗口并新开 Slidev 集成 OMP 由主协调执行；此处保留实际 UUID/绝对 jsonl 恢复路径，不声称新交接或集成完成。
