# 全局渐近稳定的标量历史图

## 当前交付

正式文件：`global_asymptotic_stability.mp4`。本次已替换旧 Duffing 相平面及后来缺少精确当前端点的标量实现；当前为单一 τ 时钟、真实运动点及因果历史的标量图。原 `d35d21b4…` 及旧 `videos/`、`images/` 媒体目录已从仓库移除，不再作为当前交付证据。

唯一集成 owner 为协调会话 `01a19259-024a-7470-b92d-1f5218528ba6`；最终实际修复者为 `ClosureEscalatedImplementation`。此前失败 writer 的摘要不作为完成证明。未作用户最终教学效果验收。

## 数学合同

\[
\dot x=-\frac{x}{1+t},\quad t\ge0,\qquad
X(t_0,\tau,x_0)=x_0\frac{1+t_0}{1+t_0+\tau}.
\]

任意有限初态向前存在，每个固定 t0 的全部初值都趋零。`|X|<=|x0|` 给出与 t0 无关的 δ=ε，因此载体为 GAS 且 US。半衰时间 `1+t0` 无界，故非 UAS/GUAS。负初态是绝对值递减，不能泛称全部 x 都有负导数；显示样本均为正数。

| x0 | t0 | τ=1 | τ=12 |
|---|---|---|---|
| 1 | 0 | 1/2 | 1/13 |
| 1 | 9 | 10/11 | 5/11 |
| 1 | 99 | 100/101 | 25/28 |
| 2 | 0 | 1 | 2/13 |
| 4 | 0 | 2 | 4/13 |

前三个匹配案例在共同 τ=0 的同一图点起步，以同心不同半径的嵌套实心标记区分，不制造初态偏移。另两个初值为全局范围代表；有限样本不证明全称量词，慢案例有限窗口未减半也不等于不吸引。

## 图形与时钟

τ 对 x 的历史图，不是二维相平面；两个物理量单位不同，采用独立横纵显示比例。轴图域τ=0..12.6、x=0..4.5；网格由同一 axes 映射扩展至满画幅，按每轴0.2单位、颜色`#E4E9EC`、描边0.9。白底4:3，1440×1080、30fps。无轴名、方程、标题、说明、图例、进度条或片尾白场。

单一 tracker：0–1秒静止τ=0；1–13秒线性推进τ=s−1至12；13–15秒冻结。全部历史和当前标记由一个 updater 更新；历史只含已走过的时刻，并追加精确当前解。τ=0 几何在映射后的真实初值，不在任意屏幕原点。五个点和全部历史均从首帧存在，绝对 t0 不作可见性门控。

## 当前字节与核验

| 文件 | SHA-256 |
|---|---|
| `global_asymptotic_stability.py` | `249333d6ead304d2425110af1ac90ecf42d77b5cc2cb138a0ef6d383b262a868` |
| `global_asymptotic_stability.mp4` | `50577f22c23dc75196af0b04f4de022b7e923ac72eb835e0eeb76916f2a0b0dd` |
| `test_global_asymptotic_stability.py` | `8249584bc5279848b33e22f611d2efc805a73dfbc58f2633783300ff0dedaeed` |
| `manim.cfg` | `ff7856b566d168007d7cf50b6581d467fa97ff1d08eaa1251b83e9898a67b866` |

实测 H.264 High / yuv420p，1440×1080，30fps，450帧，15.000000秒，339875bytes。真实渲染成功，完整 `ffmpeg -xerror` 解码exit0。集中核心检查 **34 passed in 2.15s / exit0**（合并运行，不是每片34项）。

Headless Chromium正常1×播放，自然`ended=true,error=null`，终点15秒，墙钟15018.1ms；浏览器丢帧1/456。浏览器计数不同于编码帧数，不作普遍零丢帧保证。

独立代码复核PASS、Sol数学内容终审PASS、vision实际抽帧可见构图PASS，均限各自证据范围，不等于用户接受。原始规格/源码与视频哈希/PNG索引在 `media/closure-repair/verification.json`；播放在 `playback.json`；检查在 `core-checks.txt`；审查为 `code-review-final.md`、`math-review-final.md`、`vision-review-final.md`。

视觉报告元数据或读帧数有错的部分已明确排除，只接受实际读取图像的观察；细节见vision记录。数学全称证明与完整播放证据分别由Sol与协调owner提供。

## 实际执行与复现

从本目录执行：

```bash
/opt/miniconda3/bin/python -m manim render --media_dir ./media/closure-repair --disable_caching --progress_bar none global_asymptotic_stability.py GlobalAsymptoticStability
ffmpeg -v error -y -i media/closure-repair/videos/global_asymptotic_stability/1080p30/GlobalAsymptoticStability.mp4 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart global_asymptotic_stability.mp4
ffmpeg -v error -xerror -i global_asymptotic_stability.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames:format=duration,size -of json global_asymptotic_stability.mp4
```

上述为本次实际路径。渲染后新增本地 `manim.cfg` 固定同一1440×1080/4:3参数及模板化媒体路径；今后相同命令输出到 `media/closure-repair/videos/GlobalAsymptoticStability.mp4` (historical render path; not in repo)。完整集中检查命令与输出在 `media/closure-repair/core-checks.txt` (historical render path; not in repo)。

## 证据边界

独立审查只覆盖当前字节和列明采样，不等于连续无碰撞、全片人工观看或用户接受。历史是解析样本折线，当前点与末端精确；未采用未来几何或静态终点冒充运动。旧 Duffing 文件、旧标量片及先前摘要不是本次证据。仅本目录源码、测试、cfg、README和媒体被本单元修改；无共享 helper、课程、冻结快照或 Git 改动，无 M15/M16 新增。
