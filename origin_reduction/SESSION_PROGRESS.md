# M04 · 原点归约开发进展与 OMP 归档

记录日期：2026-11-06。

## 已核实会话

- 统一画面返工 OMP：`01a1950f-e9ca-7320-91ad-ad045cc873a3`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-11-01T03-03-30-507Z_01a1950f-e9ca-7320-91ad-ad045cc873a3.jsonl`；inventory 标题“M04统一画面返工成片交付”，cwd 为 Manims 根目录。
- 前期开发 OMP：`01a18846-e0f1-77bb-be10-190e93a69938`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-29T15-28-28-913Z_01a18846-e0f1-77bb-be10-190e93a69938.jsonl`；与 README 开发记录及 inventory 相符。
- 本次保存主协调 OMP（不是开发 owner）：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`。

id/cwd/title 核对依据：主协调归档 `local/progress-save-20261106-session-headers.json`。均为 OMP UUID，非 Rex ID 或子代理标签。

## 当前实现

深色主轴居中，旧纸面与浅虚线旧轴共用平移；推导同步做 token 匹配，点旁无引线显示当前坐标。统一画面轮已做满幅网格与文字安静区局部裁线，并把旧轴虚线像接入同一裁切、修复竖直轴名与箭尖净空；无底部进度轨、末态保持而无白尾。14.3 秒 / 429 帧 / 1440×1080@30 的模型和时钟未改。

## 当前 SHA-256

本次 `shasum -a 256` 读取的工作区字节：

| 文件 | SHA-256 |
|---|---|
| `origin_reduction.py` | `50bcb98f584023236e245379157b1a153e5069505879bb76d8e5c3d2f03d9802` |
| `test_origin_reduction.py` | `9fdd6a037d32ec5552fe8b65a009e8881d6a5d9470aad3d6b2a74897c21c231b` |
| `origin_reduction.mp4` | `d69bdfea9de3773d00f1f0dd3ef94130d64b6dfd7d0b64a9697f1c629f348e3c` |

## 已有核验与尚存限制

README“最终修复构建”记录此前 44 tests OK（3.109 s）、真实渲染/转码、全片解码 exit 0、headless Chromium 自然 1× 播放到 14.3 秒（ended=true/error=null）。证据为 `media/review/unified-20261101/core-checks-repaired.log`、`render-repaired.log` 与 `unified-20261101-final/` 的播放/抽帧记录。

`M04Vision` 为四项规范及 N1/N2 回归的有界 PASS，`M04Math` 为最终精确哈希/像素绑定 FINAL PASS。常规 reviewer 与 Sol 升级曾因 provider usage_limit 没有产出；最后是 `M04FallbackReview` PASS，不能冒充常规 reviewer 签核。

已知 I1：平衡点坐标在约 4.4–6.9 秒会跨主轴；P3 记录性残余见 README“已知限制”。因此不宣称全片文字零交叉。用户最终验收未记录。本记录者仅阅读与计算哈希，没有重跑测试、构建、渲染、解码或播放。

本次保存按用户选择在主工作区分 M01–M08 / M09–M14 两次本地提交，由主协调操作；这里不声称提交完成，不推送或合并。

## 本次主协调检查点补记

主协调已实际完成当前根层 `.py` AST 解析、本片非 preview 根 MP4 的 `ffprobe` 与 `ffmpeg -xerror` 全片解码，probe/decode exit 0，哈希与本表相同。证据：`local://animation-checkpoint-verification-20261106.json`；绝对路径 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。本记录者仅阅读结果。

集中现有测试运行 240 秒超时（bg_12），**不是全套 PASS**。AST/解码不等于视觉/数学/用户接受。提交后关闭动画开发 Rex 窗口、启动新 Slidev 集成 OMP 由主协调执行；本文件保留 UUID/绝对 jsonl 恢复路径，不宣称新交接动作或集成已完成。
