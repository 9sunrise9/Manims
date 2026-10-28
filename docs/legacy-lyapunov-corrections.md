# 普及版旧教学片段修正记录（2026-10-25，范围收紧后仅 2 个场景）

独立审阅（`agent://LegacySceneReview`）发现 LyapunovDefinition 与
AsymptoticStability 两处内容性错误，已按收紧后的范围完成修正并重新渲染。
其余 9 个曾讨论的旧片段（ReachingLaws、SMCWithDisturbance、GainMarginDemo、
LyapunovISS、FeedbackLinStep、ZeroDynamics、CoordinateTransform、
BacksteppingDesign、BacksteppingWithDisturbance）**保持原样**：源码改动已
`git checkout` 回退，我在临时渲染目录生成的对应 MP4 已删除，
`<Scene>/<Scene>.mp4` 交付物自始至终未被覆盖，原始视频完好。

## 修正内容

### LyapunovDefinition（`achieve/lyapunov/lyapunov_stability.py`）

- 定义式补全时间量词，改为
  `\forall\varepsilon>0\ \exists\delta>0:\ |x_0|<\delta \Rightarrow |x(t)|<\varepsilon\ \forall t\ge0`。
- 原示例初值恰在 δ 上（0.8），违反 \(|x_0|<\delta\)；改为示例
  \(x(t)=0.6e^{-0.3t}\cos t\)，δ 仍取 0.8、ε 仍取 1.5，示例严格落在 δ 内。
- 示例标注"示意轨迹（schematic，非证明）"，防止被读作稳定性证明。

### AsymptoticStability（同文件）

- 渐近稳定示例实际是 \(x(t)=2e^{-1.5t}\)；原标签 `ẋ=−x` 错误，改为
  `渐近稳定 ẋ=−1.5x`。
- 三个曲线标签整体移入画框内（原先在右缘被裁切），示例数值未变。

## 渲染与交付

命令（480p15，与旧交付一致）：

```bash
manim -ql --media_dir achieve/lyapunov/media achieve/lyapunov/lyapunov_stability.py LyapunovDefinition
manim -ql --media_dir achieve/lyapunov/media achieve/lyapunov/lyapunov_stability.py AsymptoticStability
```

交付物（覆盖自 `achieve/lyapunov/media/videos/lyapunov_stability/480p15/`）：

| 文件 | 规格 | SHA-256 |
|---|---|---|
| `achieve/lyapunov/LyapunovDefinition/LyapunovDefinition.mp4` | 854×480, 15 fps, 10.0 s, 150 帧 | `fd4da1bef957dc51f3ae4bc03c1d6d4c83d99c765e94045abf6d1721fe91a860` |
| `achieve/lyapunov/AsymptoticStability/AsymptoticStability.mp4` | 854×480, 15 fps, 7.0 s, 105 帧 | `b5af25c2d83014cced8b45a17d44519810102953a6b7d7ef8602569cf30c997f` |

修正前 SHA（供比对）：LyapunovDefinition
`da90d000cb9a1c44eda6c7438547e79b4235e3f06b2352827e9a9c492eaf5303`；
AsymptoticStability
`4f46db90a90ce12ba67f336d2c51097f48e3b332c71770581c06e5e1ff9d4053`。

## 验证

- 数学抽查（一次性冒烟检查，脚本已按一次性用途删除，不作为常驻回归）：
    - LyapunovDefinition 示例：有限网格 t∈[0,8]（3001 点）上
      \(x(t)=0.6e^{-0.3t}\cos t\) 与 δ=0.8、ε=1.5 比较——样本起步
      |x(0)|=0.600<0.8，网格上 max|x|=0.600<1.5。这只是**有限采样**结果，
      不是全时间证明；全时间界单独由解析式给出：对所有 t≥0，
      \(|x(t)|\le 0.6e^{-0.3t}\le 0.6 < 0.8 < 1.5\)。
    - AsymptoticStability 稳定示例：与解析式 \(2e^{-1.5t}\) 相同，
      对数衰减率恰为 1.5（数值偏差 ≤6.7e−16）；中性/发散示例常数
      x≡1.5 与 2e^t 数值一致。
    - 该脚本是自建的独立重算（复述场景常数），不充当场景代码的消费端测试。
  结果：5/5 PASS。
- 逐帧抽查：两条 MP4 各取多帧（开场、轨迹写出、定义式、末帧）确认
  定義式完整、标签在画框内、无误读元素（480p15 预览级）。
- `git diff` 确认 `lyapunov_stability.py` 仅改动上述两个类；
  同文件 LyapunovLevelSets、InvariantSetTheorem 等保持原样。

## 附注

- 无配套 PNG/海报需更新：这两个主题目录下不存在生成型静态图（已核查）。
- 未提交 git；持续保留其余未跟踪的无关变更（`.DS_Store`、agent `.bak`、
  `portable-omp-work` 等）。
- 其它旧片段的审阅发现仍未修复（本轮明确排除）；若后续扩权，请参考
  `agent://LegacySceneReview` 的清单。

## 归档说明（2026-10-25）

`lyapunov/` 整个目录（黑底旧教学片段）已移动到 `Manims/achieve/lyapunov/`，
文件内容与 SHA-256 均未改变。本记录中的路径已按归档后位置更新，渲染命令可直接在仓库根目录执行。
