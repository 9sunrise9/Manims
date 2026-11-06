# M13 · 全局指数稳定开发进展与 OMP 归档

记录日期：2026-11-06。

## 会话身份

- 本片开发 OMP：`01a19259-024a-7138-89bc-f9ac2165e8f6`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-7138-89bc-f9ac2165e8f6.jsonl`；inventory 标题“调整动画网格间距与公式字体”，cwd 为 Manims 根目录，session-map 的 M13 omp_id 一致。
- 早期六片收尾集成 owner OMP：`01a19259-024a-7470-b92d-1f5218528ba6`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-7470-b92d-1f5218528ba6.jsonl`。
- 本次保存主协调 OMP：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`。

已与主协调归档 `local/progress-save-20261106-session-headers.json` 和 `local/nonautonomous-groups-20261104/session-map.json` 核对。均为 OMP UUID，非 Rex ID/审查子代理名；绝对 jsonl 路径用于恢复开发上下文。

## 最新实现

相平面与真实范数下降片上下拼接，分别 1920×1440 与 1920×720，合成 1920×2160，30 fps、390 帧、13 秒。最新用户要求已实现：网格间距放宽到 0.4 模型单位、‖z‖ 轴名字号 36、范数公式 34；网格在文字/引线处只局部切段，不整行消失，不加白板。修正后的区间裁剪代码已由此前 owner 重渲得到字节一致产物（README 记载），不是仅凭推测说等价。

## 当前 SHA-256

本次 `shasum -a 256` 实读，与 README §8.1 和当前 verification 一致：

| 文件 | SHA-256 |
|---|---|
| `global_exponential_stability.py` | `badd7aa0e258cfb9a48c9596e56a02bec9b59b0a4adaaa36303e31e71a75264f` |
| `test_global_exponential_stability.py` | `10d14ecb7a7648713d25a0b1a58da509b921052d1422d00f5ace677b3d3d75f5` |
| `global_exponential_stability.mp4`（顶部） | `458576cc75a43cc3fc49a162302279805e97701fa018b3ffeffdaffe547ef452` |
| `exponential_distance_comparison.mp4`（底部） | `7d30aecc35314d02f1774f7ab4c61f8ada3b382a7ab6ade621d5e5b37a24dab2` |
| `global_exponential_stability_composite.mp4`（主交付） | `120f8351c8d19e1742cba42d59cdb68bb37cd5dc975dcd6b752b5bc74c65685b` |

## 已有证据、历史失效与未决项

- README §8.1 记载此前 195 passed（6.39 s）、源片/合成/预览全解码 exit 0；当前 `media/gridfont-release/verification.json` 实际列本表三片哈希与探针结果。
- `pairing.json` 与 `pairing-psnr.log` 比较全部 390 帧，PSNR 均值 58.683821 dB、最低 54.24 dB；这是有损合成身份配对，不是逐像素相等。`playback.json` 记录 composite 自然 1× 到 13 秒（ended=true/error=null，12988 ms，播放器 dropped=0/390）。
- `vision_review_localcut.md` 的 `LocalCutGridVisual` 是当前六帧抽样 PASS；不等于全片无碰撞、数学证明或用户接受。方程块按整块 bbox 裁网格仍有较宽矩形空档，是披露后保留的当前做法。
- 明确设计文档偏差：用户指定 0.4 与外部 `design-contract.md` / `M13-design-feedback.md` 的旧 0.2 不同，README 已披露，需协调统一；本记录不擅改 owner 文档。没有把旧 `GESStackMath` 等审查当当前字节签核。
- 主协调归档 `local/nonautonomous-groups-20261104/continuation-animation-result.md`、`continuation-animation-closure.json` 的 M13 source `13d20658…` / composite `488c261f…` 是历史，与本表不同；其旧 PASS 不覆盖当前网格/字号片。用户最终验收未记录。

## 本次保存与下一阶段

本记录者只阅读、核对身份和计算哈希，未跑测试、构建、渲染、解码或播放。主协调本次合并 14 场景现有测试文件的运行 240 秒超时（bg_12），没有全套通过结果；与上述历史 195 项结果分别记录。

用户选择主工作区两次本地提交 M01–M08 / M09–M14，不重建旧工作树、不推送/合并。提交、随后关闭动画开发 Rex 窗口并启动新的 Slidev 集成 OMP 均由主协调执行，此处不声称已经发生或新片已集成。

## 本次主协调当前字节检查点

主协调实际完成本目录根层源码/测试 AST 解析，以及本表三支非 preview 根 MP4 的 `ffprobe` 与 `ffmpeg -xerror` 全解码：各片 probe/decode exit 0，哈希与本表相同。证据：`local://animation-checkpoint-verification-20261106.json`；绝对路径 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。本记录者只阅读结果，AST/解码不构成新的独立代码/数学/视觉审查或用户接受。
