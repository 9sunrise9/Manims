# 给 OMP / Codex 的完整执行提示词：局部渐近稳定双初值动画

你是一名精通 **Manim Community Edition、非线性动力系统、SciPy 数值积分及 Slidev 前端集成** 的数学动画工程师。

## 任务

读取同目录下的《渐近稳定_双初值局部性_设计稿.md》，严格按照其中数学模型和分镜设计，完成一个**可直接嵌入 Slidev 页面、替代静态图片**的自治系统局部渐近稳定动画。

**最终目标是可播放的视频，不是讲解 PPT，不是概念海报，不是三维展示，不是多状态点并行动画。**

## 强制要求

1. 不要绘制标题、副标题、题注、解释段落、页眉页脚、公式卡片、图例、边框、背景装饰。
2. 坐标轴和原点在首帧直接出现，不做入场动画。只保留 \(x_1,x_2,\varepsilon,\delta,x_A(0),x_B(0)\) 等必要数学标记。
3. 先固定蓝色 \(\varepsilon\) 邻域，再固定绿色 \(\delta\) 邻域；它们是真正的欧几里得范数圆形邻域。
4. **全片只有两个初值，必须顺序演示，不能同时运动。** A 完成后运动点退出，历史轨迹淡化，再开始 B。
5. A 从 \(\delta\) 内出发，允许并应当短暂越过 \(\delta\) 边界，但整个运动不越过 \(\varepsilon\) 边界；最终渐近趋于原点。
6. B 从 \(\delta\) 外、\(\varepsilon\) 内出发，越过 \(\varepsilon\)，最终趋向外部稳定周期轨道，不得强行画成发散无穷。
7. 必须使用设计稿中给出的二维自治非线性系统（包括可逆非线性屏幕坐标变换）。**不能把圆、椭圆或手绘样条当作状态解轨迹。**
8. 用 `scipy.integrate.solve_ivp` 预计算数值轨迹，校核数值积分精度、\(\varepsilon\) 边界包含性、两初值位置和轨迹渐近行为。不要逐帧直接积分 ODE。
9. \(\dot r=-r^3(r-1)(r-2)\)、\(\dot\theta=3r^2/(1+r^2)\)。A 为 \((r_0,\theta_0)=(0.80,\pi/2)\)，B 为 \((1.35,1.85)\)，\(\varepsilon=1.30\)、\(\delta=0.60\)。屏幕状态为 \(x_1=1.25u+0.10v^2/(1+v^2),\ x_2=0.74v\)，\(u=r\cos\theta,\ v=r\sin\theta\)。
10. 采用二维 `Scene` 而非 `ThreeDScene`。白色背景，画幅 4:3。状态点、\(\varepsilon\)、\(\delta\) 等坐标应从模型参数构造，禁止硬编码造假。
11. 动画总时长约 47 秒，优先按设计稿 0—47 秒时间线实现。两段运动时保持可读的运动节奏，末尾至少 2 秒静止。
12. H.264 MP4，正式成片 1440×1080、30fps、无音频；同时提供源 Python、末帧 PNG。

## 交付文件与目录

把结果保存在项目可访问的 Slidev 公共静态资源目录（如 `public/animations/`，不存在则创建）：

- `lyapunov_asymptotic_local.mp4`
- `lyapunov_asymptotic_local_final.png`
- `lyapunov_asymptotic_local.py`（Manim 可独立运行源码）
- `lyapunov_asymptotic_local_validation.md`（列出模型、初值、\(\varepsilon,\delta\)、数值检查、渲染结果）

如目录不存在且不是 Slidev 项目，则在当前项目输出目录建立等效文件布局并说明如何复制。

## Slidev 嵌入参考

```html
<video
  src="/animations/lyapunov_asymptotic_local.mp4"
  autoplay
  muted
  playsinline
  preload="auto"
  style="width:100%;height:100%;object-fit:contain;display:block;"
></video>
```

保持视频不循环、不显示 `controls`，自然结束保留末帧。重新进入幻灯片需要重新播放时，优先使用 Slidev 页面的 Vue 生命周期/视频 `.currentTime=0` 和 `.play()` 实现，避免默认 autoplay 被复用 DOM 行为影响。不要在 MP4 画面内添加播放控件。

## 自检与纠错

- 抽帧检查 5s、12s、22s、28s、36s、46s 的状态；
- 核查恰好两个初值且两段运动不重叠；
- 验证 \(\|x_A(0)\|<\delta\)、\(\max\|x_A(t)\|<\varepsilon\)、\(\|x_A(t_{end})\|\) 已足够小；
- 验证 \(\delta<\|x_B(0)\|<\varepsilon\)，B 后续越出 \(\varepsilon\) 且趋近外部周期轨道；
- 说明 B 在 \(\delta\) 之外，所以不能把它当作**局部渐近稳定定义的反例**；
- 确认任意 \(\|x(0)\|<\delta\) 的数学保证基于设计稿中的不等式论证，不是仅凭 A 样例声称成立；
- 确认没有标题、题注等额外视觉元素；
- 确认最终 MP4 可被浏览器、Slidev 直接播放。

请**完成实际编码、渲染、验证和交付**，不要只给计划，也不要停留在伪代码或静态图片。若缺少 Manim 运行环境，先检查并按当前系统可行的方式安装/配置，再执行渲染；不要把 Python 预览误报为 Manim 正式渲染成片。
