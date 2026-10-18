# 开发笔记

- 场景：`FeedbackLinearizationClosedLoop`；纯本地源码，无 warp 目录导入；本交付为预览素材，不制作正式片或 Slidev 页面；**不 push** 除非用户明示。
- 外环严格为 \(v=-z_1-0.8z_2\)，闭环矩阵特征值 \(-0.4\pm i\sqrt{0.84}\)。解析解供所有状态点与尾迹共用。
- **叙事（r2）**：静止直立网格 + \(F_s\) 拧歪轴（\(s=1\)）→ **拧歪坐标下先跑闭环轨/动点** → \(s:1\to0\) **还原**（旧轨保留成欧氏像）→ 运动点从 \(x_0\) **重跑**（只显点）。不再做「空轴回正再进 z」。
- 时间：建立 .75；拧歪运动 10s（模型 0→10）；还原 11s；轴标签切换 .35；重跑 9s；末尾冻结 .9；总约 32s。
- 网格：`CARTESIAN_GRID_SOURCES` 全程固定直角格。轴与轨共用 `warp` ValueTracker + `F_s`。
- 形变结束后烘焙 `freeze_trail_at(..., t=T_MODEL_MORPH, s=0)`；`make_replay_dot` 仅跟 clock、固定欧氏坐标。
- 交付预览：Manim 输出 `media/videos/FeedbackLinearizationClosedLoop.mp4`；复制后的根文件为 `feedback_linearization_closed_loop_preview.mp4`。
