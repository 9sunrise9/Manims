# M14 · 一致稳定开发进展与 OMP 归档

记录日期：2026-11-06。当前是坐标标签与 Cairo moving-root 修复后的版本，不沿用旧权限阻断/旧影片状态。

## 会话身份

- 开发 OMP：`01a19259-024a-76ca-9eff-e8aeb1c41ee6`。
  绝对归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-76ca-9eff-e8aeb1c41ee6.jsonl`；inventory 标题“在状态点旁标注 t0 数值”，cwd Manims 根目录，session-map 的 M14 omp_id 一致。标题是历史，不代表仍显示 t₀ 前缀。
- 早期六片收尾集成 owner OMP：`01a19259-024a-7470-b92d-1f5218528ba6`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-31T14-24-29-258Z_01a19259-024a-7470-b92d-1f5218528ba6.jsonl`。
- 本次保存/权限协调 OMP：`01a18107-c939-70eb-944d-8d5e899108f1`。
  归档：`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1.jsonl`。

身份已核对主协调归档的 `local/progress-save-20261106-session-headers.json` 及 `local/nonautonomous-groups-20261104/session-map.json`。均是 OMP UUID，不是 Rex session/window/block 或子代理标签；上述路径可用于恢复。

## 最新请求、实现与当前状态

时变保守 Duffing 载体保持 H=(x²+y²+x⁴)/2；同初态两条实验 t₀=0/π，共用经过时间 τ，显示一致稳定而不收敛。最新坐标标签已经实现：每个点旁仅实时有符号坐标、无可见 t₀ 前缀、无引线，上/下右侧分离开场重合点读数。轨迹、参考轨、圆环、轴墨迹、网格与等能场在当前标签盒局部断开，不用白板。

已修 Cairo 静态缓存归属：grid/field/axis_ink 根带无操作 updater，实际几何仍由单一 update_dynamic 所有；不再复用开场裁口。当前源码、测试与正式片均已更新，不是 pending implementation。正式片 1920×1080@30、573 帧、19.1 秒。

## 当前 SHA-256

本次 `shasum -a 256` 实读，与当前 README 相符：

| 文件 | SHA-256 |
|---|---|
| `uniform_stability.py` | `649806298d8c291dc4643fe4701dccf1c4e9c03500d9964248e6f57760ccd65a` |
| `test_uniform_stability.py` | `7a14f302d11d65aee0faec707f01746b42be755ede5cd418507226fc23edee7f` |
| `uniform_stability.mp4` | `063401322d76efac3d27733570adab6ec1f4239332fa68492cb0ff4b2a295e69` |

## 已有证据与实际缺口

- README“2026-11-06 当前交付证据”记载此前 33 passed、4 warnings in 3.60 s（`artifact://841`）；真实预览/正式渲染后 stream-copy 封装，正式/预览完整解码 exit 0。渲染入口：`media/nonlinear_20261106-inkclip/`，完整命令见 README。
- `M14CairoFinalVisionAudit` 对 15 个时刻的正式根片抽样 PASS，含原失败 13.6 秒当前裁口/旧孔洞回归；不是连续播放证明。
- `M14MathReview` 数学模型/能量/共享时钟 PASS；`M14FinalCodeReviewAfterDocs` 未发现源码/测试缺陷，随后 `M14FinalReviewConfirmation` 为文档状态更正 PASS，不冒充源码重审。
- **当前片自然 1× 播放未验证**：README 明确因主机锁屏未执行；不能借 2026-11-05 或更早旧片播放作当前 PASS。用户最终验收与新片 Slidev 集成亦未完成。
- 主协调归档 `local/nonautonomous-groups-20261104/continuation-animation-result.md` / `continuation-animation-closure.json` 的 source `37f01a6a…`、film `141cd2b1…` 为旧版，不覆盖本表。`media/nonlinear_20261105/` 与 `media/nonlinear_20261104/` 仅各自历史哈希有效。
- 原 native isolation 的 root .DS_Store EPERM 不能写作系统权限已修复；本片是在用户批准的单 coder、仅本目录、session-only workflow 例外下继续，且已真实实现。权限历史证据在主协调归档 `local/nonautonomous-groups-20261104/m14-isolation-repair-result.json`、`m14-implementation-unblocked.json`；不把临时写入 probe 当作动画完成证据。

## 本次保存与后续交接

本记录者未运行测试、构建、渲染、解码或播放，只阅读现有材料并计算哈希。主协调另报本次 14 场景现有测试文件集中运行 240 秒超时（bg_12），没有全套通过结果；不能写成当前全部 green。

用户已选主工作区两次本地提交 M01–M08 / M09–M14，不重建旧工作树，不推送/合并。提交后关闭动画开发 Rex 窗口、启动新 Slidev 集成 OMP 是主协调的下一阶段任务，此处不宣称已完成。

## 本次主协调当前字节检查点

主协调实际完成当前源码/测试 AST 解析、正式非 preview 根 MP4 的 `ffprobe` 与 `ffmpeg -xerror` 全片解码，probe/decode exit 0，哈希与本表一致。证据：`local://animation-checkpoint-verification-20261106.json`；绝对路径 `/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/animation-checkpoint-verification-20261106.json`。这是主协调执行的当前媒体检查，不是自然播放 PASS；上述播放与用户验收缺口不变，本记录者未重跑。
