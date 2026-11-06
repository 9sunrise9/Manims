# M11 · 局部指数稳定开发进展与 OMP 归档

记录日期：2026-11-06。本记录以当前工作区字节为准，不把早期 closure 的 PASS 搬给新片。

## 会话身份

- 本片开发 OMP：`01a19259-024a-723d-81a0-16890fca31db`。
  绝对归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-723d-81a0-16890fca31db.jsonl`；inventory 标题“给流场添加流动特效”，cwd 为 Manims 根目录，且 session-map 的 M11 omp_id 一致。
- 早期六片收尾集成 owner OMP：`01a19259-024a-7470-b92d-1f5218528ba6`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-7470-b92d-1f5218528ba6.jsonl`；不等于本片最新 band 版开发会话。
- 本次保存主协调 OMP：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`。

已与主协调归档 `local/progress-save-20261106-session-headers.json` 及 `local/nonautonomous-groups-20261104/session-map.json` 核对。上述均为 OMP UUID，不是 Rex ID/子代理标签；精确 jsonl 路径可用于恢复上下文。

## 最新请求与实现

当前是一个绝对物理时钟、一个中性瞬时连续流场；A/C/单位圆点在 t=0 投放，B 在 t=1.5 从 A 相同初态投放，各点年龄为 t−tᵢ。B 出现后已运动，不是某帧强吸附到初值；第 114 帧不是精确投放瞬间。launch-0 像圆/包络不代表 B 的界。

最新 traveling emphasis bands 叠加在同一全局场上；每条弦子段使用标量透明度，而非让 Cairo 对曲线顶点透明度作包围盒对角线渐变。顶部 1920×1440、底部 1920×720、合成 1920×2160，30 fps / 267 帧 / 8.9 秒。下方距离片本轮未重渲。

## 当前 SHA-256

本次 `shasum -a 256` 实读：

| 文件 | SHA-256 |
|---|---|
| `local_exponential_stability.py` | `35a04cda4d9fb267d9461d80eb4bccab10023daf957e39f6dc61eb30fb934cd8` |
| `test_local_exponential_stability.py` | `355a3c1677b1c27270b98faa6e7f352636b7aa271751489bcec864a2436c6533` |
| `local_exponential_distance.py` | `3efdaec8563e4f1017d481161c366c71e015306a1279bd65fa147755d271828a` |
| `test_local_exponential_distance.py` | `88f5f14715f7f0f5ae2f026179d03cde2408d96bf6d456b2ca11efcbb540387c` |
| `local_exponential_stability.mp4`（顶部） | `e92a37b01b292de628755c3bae6832cfbe98e24809fd14d6a03479daf80a5f72` |
| `local_exponential_distance.mp4`（底部） | `c7c374045278f3589f443e685367e105cfef133d15b6ab1d74d21d42a241551a` |
| `local_exponential_stability_composite.mp4`（主交付） | `f215dfd6a5336adebd5570d81150646239dea1b0dd53edb2a61fea9ab661a5bf` |

## 证据适用范围与实际待办

- README 当前指纹表与本次哈希一致；其审查节明确 `M11SingleClockCode/Math/Vision` 和 `media/single-clock/playback.json` 只覆盖 band 之前的字节，不覆盖当前 band 成片。独立代码/数学/视觉当前字节签核、用户验收不能写成完成。
- `media/single-clock/verification.json` 实际仍列旧源码 `d0db3605…`、旧顶部 `d82b6172…`、旧合成 `3d0b5ed7…`；是旧版证据清单，不是当前指纹表。README 测试节记录旧 `45 passed in 35.67s` 日志；不能由同路径推断它覆盖当前改动。
- README 记录渲染、六片解码链；本记录者未重跑、未把旧清单的解码/配对记录当作当前 band 全验证。已有指标与时序截图见 README 和 `media/single-clock/`，须逐项按哈希判定有效性。
- 已知未修旧缺陷：r=0.5 点划环/包络点会穿过读数字形。仅中性背景流场未进文字盒，不等于所有文字净空 PASS。
- 主协调归档 `local/nonautonomous-groups-20261104/continuation-animation-result.md`、`continuation-animation-closure.json` 对 M11 的旧片 `b63c74fb…` / 距离片 `fe8686a2…` 已被当前版替代，不覆盖本表。

## 本次保存与后续交接

本记录者只阅读材料、核对身份并计算哈希，未运行测试、构建、渲染、解码或播放。主协调另报本次 14 场景现有测试文件集中运行在 240 秒超时（bg_12），无完整通过结果；不得写成全套 green。

用户选择在主工作区分 M01–M08 / M09–M14 两次本地提交，不重建旧工作树、不推送/合并；提交由主协调执行，此处未宣称已完成。用户另要求提交后关闭动画开发 Rex 窗口并新开 Slidev 集成 OMP；这里仅保留可恢复的真实 session 路径，不声称关闭/启动/新片课程集成已完成。

## 本次主协调当前字节检查点

主协调随后实际完成本目录根层四份 `.py` 的 AST 解析，以及本表顶部、底部、合成三个非 preview 根 MP4 的 `ffprobe` 与 `ffmpeg -xerror` 全片解码：各片 probe/decode 均 exit 0，哈希与本表完全一致。证据：`local://animation-checkpoint-verification-20261106.json`；绝对路径 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。这是当前 band 字节的语法/媒体可解码证据，不是旧 verification 清单，也不补足上述独立审查、自然播放或用户验收缺口；本记录者仅阅读结果。
