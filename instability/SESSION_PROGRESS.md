# M09 · 不稳定性开发进展与 OMP 归档

记录日期：2026-11-06。

## 会话身份

- 本片及六片收尾集成 owner OMP：`01a19259-024a-7470-b92d-1f5218528ba6`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-7470-b92d-1f5218528ba6.jsonl`。
  与 header inventory（title“核查六片当前证据并补齐交付审查”，cwd Manims 根目录）、`session-map.json` 的 M09 omp_id 及收尾报告 owner 相符。
- 本次保存主协调 OMP（另列）：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`。

身份核对输入为主协调归档 `local/progress-save-20261106-session-headers.json` 与 `local/nonautonomous-groups-20261104/session-map.json`；只采用其 OMP 字段，不把 Rex ID/子代理标签混作 OMP。

## 当前进度

保留原自治不稳定模型及影片字节：越来越小的三个初态仍逃离同一固定 ε 邻域。固定启动时刻已经足以否定稳定性，不需为形式上的非自治而换载体；本片不是“每个 t₀ 稳定却不一致稳定”的反例，也未新增 M15/M16。统一画面、无底轨、非零末态 hold 已在当前片中；组间白切与片尾白场严格区分。

## 当前 SHA-256

本次 `shasum -a 256` 实读：

| 文件 | SHA-256 |
|---|---|
| `instability.py` | `5b50a998b6f00f8ca39def66d5d1b7fe14bcca63a7858055a01e134f178a729b` |
| `test_instability.py` | `392bc84e4e2c61692d3c1f0ae02238b060e9c9941e06f625e783fbbe123277f4` |
| `instability.mp4` | `7c24751e9601fd2768547643203f95817312dad01730ec1ed7bfe5eb26a6b243` |

## 已有核验与未决项

README §8 记录此前 2026-11-04 的 10 passed（1.37 s）、全片解码 exit 0、1440×1080@30 / 603 帧 / 20.1 秒、自然 1× 播放 ended=true/error=null（该次播放器 607 帧、丢帧 0，与编码帧数不同）、五张新抽帧视觉 PASS。Sol `ClusterMathContract` 为当前源及八张 HD 帧的有界数学 PASS。代码审查明确只继承同字节历史源码/spec+preview 范围，不冒充新完整源码终审。

证据入口：`README.md` §6、§8；`media/nonautonomous_20261104/review/`。主协调归档 `local/nonautonomous-groups-20261104/continuation-animation-result.md`、`continuation-animation-closure.json`、`m09-retained-math-review.md`、`m09-retained-vision-review.md` 与当前源/片哈希一致，可按各自范围引用。该 closure 对其它已更换字节的场景不自动有效。

未记录用户最终验收；抽帧不是全片逐帧人工检查。本记录者没有重跑测试、构建、渲染、解码或播放，仅阅读与计算哈希。本次分组本地提交由主协调执行，不在此宣称已提交，不推送、不合并。

## 本次主协调检查点补记

主协调实际完成当前根层 `.py` AST 解析、非 preview 根 MP4 的 `ffprobe` 与 `ffmpeg -xerror` 全解码；本片 probe/decode exit 0，哈希与本表一致。证据：`local://animation-checkpoint-verification-20261106.json`；绝对路径 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。本记录者未重跑。

集中现有测试运行 240 秒超时（bg_12），**不是全套 PASS**；AST/解码不替代视觉、数学或用户接受。提交后关闭动画开发 Rex 窗口并新开 Slidev 集成 OMP 是主协调的新交接任务；此处保留实际 UUID/绝对 jsonl 恢复路径，不声称交接/新片集成完成。
