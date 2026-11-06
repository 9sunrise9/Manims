# 一致稳定：时变保守 Duffing 载体

## 当前模型与数学边界

模型为

\[
\dot x=-a(t)y,\qquad \dot y=a(t)(x+2x^3),\qquad a(t)=1+0.35\sin t>0.
\]

守恒量是

\[
H(x,y)=\frac{x^2+y^2}{2}+\frac{x^4}{2}.
\]

对任意初始状态，只要 \(\|z_0\|<\delta\)，就有
\[
\|z(t)\|^2\le \|z_0\|^2+\|z_0\|^4.
\]
因此可选取与启动时刻 \(t_0\) 无关的
\[
\delta(\epsilon)=\sqrt{\frac{\sqrt{1+4\epsilon^2}-1}{2}}.
\]
本片显示 \(\epsilon=1\)、\(\delta=0.75\)。此时
\(\sqrt{\delta^2+\delta^4}=\sqrt{0.87890625}=0.9375<1\)，故整个开 \(\delta\)-圆盘中的初态均留在 \(\epsilon\) 内。\(\delta\) 是初态邻域，并不表示其边界内的每条轨道都留在 \(\delta\) 圆盘。

令
\[
U(t)=t+0.35(1-\cos t),\quad
\omega=\sqrt{1+2A^2},\quad m=\frac{A^2}{1+2A^2},\quad
v=U(t_0+\tau)-U(t_0).
\]
从 \((A,0)\) 出发的精确 Jacobi 解为
\[
x=A\,\mathrm{cn}(\omega v\mid m),\qquad
y=A\omega\,\mathrm{sn}(\omega v\mid m)\,\mathrm{dn}(\omega v\mid m).
\]
这里 \(m\) 是 Jacobi 参数。时间调制仅改变沿流线运动的速率；它通过 \(U\)-时间重参数化运动，不改变流线几何。

## 画面时间与两条实验

- 片长 19.1 秒：静止开场 1.3 秒，随后 16 秒将唯一共享的经过时间时钟 \(\tau\) 从 0 线性推进至 4，最后真实冻结 1.8 秒。视频时间 \(s\) 与经过时间的映射为 \(\tau=\operatorname{clip}((s-1.3)/4,0,4)\)。每个实验的绝对物理时间分别为 \(t=t_0+\tau\)，不是两条各自独立的经过时间时钟。
- 两条实验共享初态 \(z_0=(0.65,0)\)、同一守恒能量轨道 \(H=H_0=0.300503125\) 和同一 \(\tau\)；启动时刻分别为 \(t_0=0\) 与 \(t_0=\pi\)。因此二者沿同一条轨道，只因绝对启动时刻不同而有不同的实时状态。
- 两条实验各有同色的实心品红状态点与轨迹；点的位置由精确 Jacobi 解计算。每个状态点旁紧邻显示实时有符号坐标，保留两位小数，没有可见的 \(t_0\) 前缀，不使用连接线。\(t_0=0\) 的标签位于其状态点右上方，\(t_0=\pi\) 的标签位于其状态点右下方；开场两点重合时两个标签上下分开、互不重叠。
- 画面文字仅包括左上方获准的方程面板、\(\delta\) 与 \(\epsilon\) 环标签，以及两条实时坐标读数；没有底部时间轨。边界以未填充的圆环表示，没有任何集合填色。
- 实时坐标标签没有底板、描边、光晕或连接线。线条不是被遮挡，而是在标签处就地切断：轨迹、共享参考轨道、\(\delta\) 与 \(\epsilon\) 圆环、坐标轴、静态网格与等能流线都在标签包围盒外扩 \(0.14\) 场景单位处断开，断口之外保持连续，不隐藏整行、整环或整条轨迹。坐标轴自身的几何保留不动（坐标映射依赖它的端点），其笔触由同样的切断笔画绘制。
- 全帧静态网格和坐标轴保持可见；背景中的淡色静态非圆形 Duffing 等能流线均满足 \(H>1\)，位于 \(\epsilon=1\) 圆外。不存在行进带。

（2026-11-06 变更：状态点标签改为仅坐标、无可见 \(t_0\) 前缀，并紧邻各自状态点；穿过标签的线条改为就地切断而不是被遮挡。）
（2026-11-06 Cairo 归属修复：grid/field/axis_ink 被 cut() 每帧改点，但自身不带 updater，Cairo 的 moving-mobject 选择把它们当作静态根并复用开场像素，导致成片在 13.6 s 仍出现 x-axis 穿过坐标标签和旧标签位置的空洞。现为三者加无操作 updater，使它们成为 moving 根，每帧从当前点重绘；几何由单一 update_dynamic 所有，不新增别的更新链。标签设计、数学、时钟、不填色环、不收敛均未变。）

## 诚实的演示限制

时变系数 \(a(t)=1+0.35\sin t\in[0.65,1.35]\) 只改变沿流线运动的速率，不改变保守 Duffing 流线几何。绘制的轨道参考曲线与历史曲线是采样折线；实时状态使用精确 Jacobi 解计算。有限个启动时刻的动画样本不证明对所有 \(t_0\) 的结论；一致稳定性来自守恒量给出的能量估计，而不是有限样本。

本载体均匀稳定但不渐近稳定：正定能量守恒排除任意非零初态趋于原点；最终静止段中状态保持非零，成片不声称收敛。

M14 r1.2 将 \(\tau=(\pi/4)(s-1.3)\)、\(\tau:0\to2\pi\) 标为时钟“建议/量级”；本片实际采用 \(\tau=\operatorname{clip}((s-1.3)/4,0,4)\)，即 16 秒线性运动段内 \(\tau:0\to4\)。此处是本片节奏选择，不是 r1.2 建议数值；两条样本仍共用同一经过时间时钟，不改变能量估计对 \(t_0\) 的一致性。

## 当前文件与复现命令

当前源码、测试、配置、预览、正式成片及交付证据位于 `uniform_stability/` 内。当前 ink 剪切实现的复现命令使用 `media/nonlinear_20261106-inkclip/`；2026-11-05 交付记录保留为历史，不是当前 inkclip 证据。本次文档更新仅涉及本 README；未声称修改共享 helper、根指南、设计稿、其它场景或 Git，也未声称完成 Slidev 集成或用户验收。

以下命令从本目录执行。测试和预览/正式版渲染命令、探测与解码命令记录如下；根目录 MP4 由相应渲染产物进行 FFmpeg 视频流复制封装（不重编码，并去除音轨）：

```bash
/opt/miniconda3/bin/python3 -m pytest -q -o cache_dir=media/nonlinear_20261106-inkclip/pytest_cache test_uniform_stability.py
/opt/miniconda3/bin/python3 -m manim render --media_dir ./media/nonlinear_20261106-inkclip -ql --disable_caching --resolution 960,540 --fps 15 --format mp4 -o uniform_stability_preview_inkclip uniform_stability.py UniformStability
/opt/miniconda3/bin/python3 -m manim render --media_dir ./media/nonlinear_20261106-inkclip -qh --disable_caching --resolution 1920,1080 --fps 30 --format mp4 -o uniform_stability_final_inkclip uniform_stability.py UniformStability
ffmpeg -v error -y -i media/nonlinear_20261106-inkclip/videos/uniform_stability/540p15/uniform_stability_preview_inkclip.mp4 -c:v copy -an -movflags +faststart uniform_stability_preview.mp4
ffmpeg -v error -y -i media/nonlinear_20261106-inkclip/videos/uniform_stability/1080p30/uniform_stability_final_inkclip.mp4 -c:v copy -an -movflags +faststart uniform_stability.mp4
ffprobe -v error -show_entries stream=codec_type,codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of default=noprint_wrappers=1 uniform_stability.mp4
ffprobe -v error -show_entries stream=codec_type,codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of default=noprint_wrappers=1 uniform_stability_preview.mp4
ffmpeg -v error -xerror -i uniform_stability.mp4 -f null -
ffmpeg -v error -xerror -i uniform_stability_preview.mp4 -f null -
```

## 2026-11-06 当前交付证据（Cairo 归属修复后）

- 测试：`/opt/miniconda3/bin/python3 -m pytest -q -o cache_dir=media/nonlinear_20261106-inkclip/pytest_cache test_uniform_stability.py` 输出 `33 passed, 4 warnings in 3.60s`（`artifact://841`）。4 条警告为已有的 Manim `get_z_index()` 废弃提示；无失败。
- 正式成片：由 `media/nonlinear_20261106-inkclip/videos/uniform_stability/1080p30/uniform_stability_final_inkclip.mp4` 经 FFmpeg 视频流复制封装（`-c:v copy -an -movflags +faststart`，不重编码，去除音轨）得到根目录 `uniform_stability.mp4`：H.264 High、yuv420p、1920×1080、30/1 fps、573 帧、19.100000 秒、876164 字节、无音轨，SHA-256 `063401322d76efac3d27733570adab6ec1f4239332fa68492cb0ff4b2a295e69`。
- 预览：由 `media/nonlinear_20261106-inkclip/videos/uniform_stability/540p15/uniform_stability_preview_inkclip.mp4` 经同等 stream-copy 封装得到根目录 `uniform_stability_preview.mp4`：H.264 High、yuv420p、960×540、15/1 fps、287 帧、19.133333 秒、320215 字节、无音轨，SHA-256 `35c5cde5946a76d88b84648423d964475c35fe11c261622fdff4b75ecf584c74`。
- 完整解码：`ffmpeg -v error -xerror -i uniform_stability.mp4 -f null -` 与预览同命令均退出码 0。
- 源码/测试/配置哈希：`uniform_stability.py` `649806298d8c291dc4643fe4701dccf1c4e9c03500d9964248e6f57760ccd65a`；`test_uniform_stability.py` `7a14f302d11d65aee0faec707f01746b42be755ede5cd418507226fc23edee7f`；`manim.cfg` `7c6c4e18d17dfaba63caa8e8cf17d9daa13464aabbca03d8180ada59eaad8dfe`。
- 视觉复核 PASS：`agent://M14CairoFinalVisionAudit` 对根目录正式成片抽样帧 0、0.65、1.3、3、5、7、9、11、12.5、13、13.6、14、15、17、18.5 秒；13.6 s 处 x-axis 在 `(-0.65,+0.11)` x680–923 处与坐标标签仅就地切断并恢复，右轴延续至 x1896，旧右侧标签位置无残留空洞，仅局部裁剪。抽样帧不等同于连续播放，不构成对未采样运动连续性的证明。
- 数学复核 PASS：`agent://M14MathReview` 确认源码模型/能量/共享时钟/不收敛论述未被标签与裁剪变更改动；未声称数学复核员观看了完整成片，有限样本不替代全称证明。
- 代码复核：完整复核记录见 `agent://M14FinalCodeReviewAfterDocs`：未发现源码/测试实现缺陷，但要求更新当时仍写“复核待完成”的 README 状态。之后 `agent://M14FinalReviewConfirmation` 对该状态措辞更正返回 PASS；该确认仅覆盖文档状态，不声称重新复核源码。自然播放仍未验证，见下条。
- 自然 1× 播放：因主机桌面已锁屏未执行，不得声称播放 PASS。
- 未声称用户验收，也未声称完成 Slidev 集成；本次文档更新仅涉及本 README，未修改共享 helper、根指南、设计稿、其它场景或 Git。

## 2026-11-05 交付记录（历史，非当前 inkclip 证据）
以下记录对应 2026-11-05 交付，保留作历史；当前 inkclip 证据见上文“当前文件与复现命令”与根目录成片，本表不再作为当前证据。

- 测试：命令输出 `21 passed, 4 warnings in 2.42s`。警告为两个测试位置已有的 Manim `get_z_index()` deprecation warnings；无失败。
- 正式成片：H.264 High、yuv420p、1920×1080、30/1 fps、573 帧、19.100000 秒、730625 bytes、无音轨；完整解码命令退出码 0。
- 预览：H.264 High、yuv420p、960×540、15/1 fps、287 帧、19.133333 秒、269205 bytes、无音轨；完整解码命令退出码 0。
- 自然 1× 播放：专用 Google Chrome for Testing 播放本地正式成片；`playbackRate=1`、时长与到达末尾时间均为 19.1 秒、`readyState=4`、`error=null`。自然播放到达最后时间戳耗时 19103.4 ms；随后另一次状态读取确认 `ended=true`。19103.4 ms 不是记录到 `ended=true` 的总耗时。

| 文件 | SHA-256 |
|---|---|
| `uniform_stability.mp4` | `411a222989acf236ec9b255a16c2ae0783b438da51508613ba8dc9cf15ee8772` |
| `uniform_stability_preview.mp4` | `718bd7f25c93bc5dc83e1872ed3b65017795bf6b90c089b37854f094192c8b14` |
| `uniform_stability.py` | `a5b733710959acc5702a379c417a4060d5fec67841356ccc05ae5b93f68b7a42` |
| `test_uniform_stability.py` | `41369d140c647d8420cfef11373b38ae4e0b840be75b52e5575ceb0f803554ce` |
| `manim.cfg` | `7c6c4e18d17dfaba63caa8e8cf17d9daa13464aabbca03d8180ada59eaad8dfe` |

- 代码复核 PASS：`media/nonlinear_20261105/code_review_final.md`，范围为当前源码、测试和预览；不包括本 README。
- 视觉复核 PASS：`media/nonlinear_20261105/vision_review_final.md`。视觉复核检查预览的 0、5.3、9.3、13.3、17.3、19.0 秒画面；另由主执行者检查正式 1080p 成片对应时刻。抽样帧不构成对未采样运动连续性的证明。
- 数学复核 PASS：`media/nonlinear_20261105/math_review_final.md`，依据包括正式根目录 MP4、模型、能量估计与时钟；不以有限样本代替全称证明。
- 机器可读验证清单：`media/nonlinear_20261105/verification_final.json`；Chrome 播放记录：`media/nonlinear_20261105/playback_final.json`。

## 历史记录（已被 2026-11-05 交付取代）

以下 2026-11-04 交付记录保留作历史，不得作为当前源码、当前预览或当前正式成片的证据：

- 当时正式成片 SHA-256：`141cd2b1c6a760a19da60eccfb951ceb5e744683a435d709e25e7dc495d296c3`；当时预览 SHA-256：`b6b7ad99dc960cc60813542acba2d079cf33e158b31fb56b7bdfeddee8f50056`。这两个视频哈希均已被 2026-11-05 当前交付明确取代。
- 当时记录的正式成片规格为 H.264 High、yuv420p、1920×1080、30 fps、573 帧、19.100 秒、495818 bytes；预览为 H.264 High、yuv420p、960×540、15 fps、287 帧、19.133333 秒、182160 bytes；当时记录两者完整解码退出码均为 0。
- 当时测试记录为 19 passed、2 条 Manim `get_z_index` deprecation warnings；当时源码 SHA-256 为 `37f01a6ad97243fd4d6438349fc7961207017bd98d5987af47daa81a48f843a1`，测试 SHA-256 为 `d60d842d719dfb62eb9c7b23892b7ef716cc0c981edb1754ffc5869054e1c429`。这些是历史文件版本，不代表当前哈希或测试结果。
- `media/nonlinear_20261104/` 中的播放、代码、数学、视觉和验证记录仅对应当时交付；它们不替代 `media/nonlinear_20261105/` 的当前证据。此前纯旋转版本及其 SHA-256 `b86701c2e4cdd7b3b4c9d60352f280813c3a7bbed11127c261c4566fb93e685d` 也仅作历史记录；根目录 `media/math_review.md` 和 `media/vision_review.md` 对应旧纯旋转载体。2026-11-01 的渲染、probe、播放与哈希记录同样仅作历史参考。
