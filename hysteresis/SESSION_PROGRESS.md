# M01 · Hysteresis 开发进展与 OMP 归档

记录日期：2026-11-06。本文件是保存进度的快照，不是新的动画验收报告。

## 会话身份

- 统一画面返工开发 OMP：`01a1950f-e9d4-7788-8a23-51d4e8ca8bb3`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-11-01T03-03-30-516Z_01a1950f-e9d4-7788-8a23-51d4e8ca8bb3.jsonl`。
  已与本次 header inventory 的 id/cwd/title 核对；title 为“Rework M01 hysteresis unified visuals”，cwd 为 Manims 根目录。
- 早期造型开发 OMP：`01a187b4-e910-7619-959a-deebc0d813f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-29T12-49-02-736Z_01a187b4-e910-7619-959a-deebc0d813f1.jsonl`；inventory 标题为“Restyle M01 hysteresis with solid thicker lines”。
- 本次保存工作的主协调 OMP（不是本片开发会话）：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`；已与 inventory header 核对。

上述均为 OMP UUID，不是 Rex session/window/block ID，也不是审查子代理名。身份核对输入为主协调会话的 `local/progress-save-20261106-session-headers.json`。

## 最新实现与完成边界

当前片保留实线加粗继电器、两帧跳变残影、两个同步显影的空心记录圈；已完成满幅低对比网格、延至近边缘的原生箭头、无底部进度轨、真实末态 hold 而无白尾。模型、统一比例映射与 14 秒时间线保持。当前正式片为 `m01_hysteresis.mp4`，README 记录 1440×1080、30 fps、420 帧、14 秒。

## 当前文件 SHA-256

以下为本次对工作区执行 `shasum -a 256` 取得的值，不是复制旧版本的指纹。

| 文件 | SHA-256 |
|---|---|
| `m01_hysteresis.py` | `5781f808a76ab24edbcfac6b4293edcd216427ca50fd23e96697b6d2614058ee` |
| `test_m01_hysteresis.py` | `b093c1bf9f94a829d231762ce3a45adfd3285f8a6006eb2181d485d4593f9edc` |
| `m01_hysteresis.mp4` | `c9a8c4c178335b929f9a76c1f8210c5b9653d10273199b407ac3eac517cef2a5` |

## 已有证据与待办状态

- README §6 记录此前 26 项 unittest 通过（0.038 s）、真实渲染/编码、全片解码 exit 0、headless Chromium 1× 自然播放到 14 秒（ended=true，error=null）。没有测量播放丢帧，不能写成零丢帧。
- `M01FrameReview` 为源码范围 PASS；后续测试加固不在那次代码/视觉审查范围。`M01MathFinal` 是源码数学 PASS，不包含成片观看。`M01FrameVision` 为八张关键帧及相关全帧数值扫描的有界 PASS。
- 证据入口：`README.md` §6、§7.13、§8；`media/vision_review_m01_20261101/`。旧哈希的审查仅作历史。
- 尚无本轮用户最终教学效果验收记录。本次记录者没有重跑测试、构建、渲染、解码或播放，仅阅读现有证据与计算文件哈希。
- 用户已选择主工作区按 M01–M08 / M09–M14 分成两次本地提交；提交由主协调执行，本文件不声称提交已完成，不推送或合并。

## 本次主协调检查点补记

主协调实际执行当前根层 `.py` 的 AST 解析，以及当前非 preview 根 MP4 的 `ffprobe` 和 `ffmpeg -xerror` 全片解码；本片 probe/decode 均 exit 0，影片哈希与本表相同。证据：`local://animation-checkpoint-verification-20261106.json`，绝对文件 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。本记录者仅阅读该结果，没有重跑。

该检查点的现有测试集中运行在 240 秒超时（bg_12），**不是全套 PASS**；AST/解码不证明视觉、数学或用户接受。提交后关闭动画开发 Rex 窗口并启动新 Slidev 集成 OMP 是用户新要求，由主协调执行；本文件保留真实 UUID/绝对 jsonl 恢复路径，不声称关闭、启动或新片集成已完成。
