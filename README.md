# Manims

**非线性控制课程的 Manim 教学动画源码库**

Manims 使用 [Manim Community](https://www.manim.community/) 制作面向「非线性控制系统」课程的数学动画，覆盖李雅普诺夫稳定性、各类稳定性定义、相平面与极限环、线性奇点分类、反馈线性化、微分几何与 Frobenius 定理、混沌等主题。

仓库共收录 **40 个已注册镜头**（分布在 28 个场景目录中）。每个镜头都包含可重复渲染的场景源码、固定的导出参数、记录数学模型与视觉规格的 `SCENE.md`、自动化测试，以及已交付的 MP4 成片。成片按讲次用于配套的 Slidev 课件与 LaTeX 讲义。

## 内容一览

### 稳定性与李雅普诺夫方法

| 场景目录 | 内容 |
|---|---|
| `stability_definition/` | 李雅普诺夫稳定性的 ε-δ 定义（`lyapunov_stability`）、局部渐近稳定（`asymptotic_local`）、全局稳定（`global_stability`）、全局渐近稳定（`global_asymptotic_stability`） |
| `uniform_stability/` | 一致稳定：时变保守 Duffing 系统 |
| `instability/` | 不稳定性：任意小的初值仍会离开给定容差圆盘 |
| `ltv_counterexample/` | 时变线性系统反例：四个精确解的对照 |
| `local_exponential_stability/` | 局部指数稳定及真实距离衰减 |
| `global_exponential_stability/` | 全局指数稳定（GES）与距离衰减对照 |
| `hysteresis/` | M01 滞环 / 硬非线性：输入本身不能决定输出，需要内部记忆 |
| `phase_plane/` | M02 相平面方法示意：无阻尼硬弹簧 Duffing 系统 |
| `limit_cycle_attraction/` | Van der Pol 极限环的吸引性 |
| `linear_singular_point_portraits/` | 六类线性奇点：中心、鞍点、稳定焦点、稳定结点、不稳定焦点、不稳定结点 |
| `Lyapunov_surface/` | 二维 Lyapunov 直接方法相平面动画与水平集 |
| `lyapunov_level_surface_3d/` | 三维 Lyapunov 水平曲面动画 |
| `pendulum/` | 倒立摆的受控竖直平衡与被动回摆 |
| `chaos_lorenz/` | Lorenz 混沌吸引子（全幅与半栏两个版本） |
| `gradient_descent_loss_surface_3d/` | 二次损失曲面上的梯度下降 |

基础概念短片：`equilibrium_constant/`（M06 常值平衡点）、`moving_reference/`（M07 将动参考解化为零平衡点）、`origin_reduction/`（M04 原点归约）、`continuous_dependence/`（M03 有限时域连续依赖，三遍同窗对照）。

### 反馈线性化与微分几何

| 场景目录 | 内容 |
|---|---|
| `feedback_linearization_warp/` | 反馈线性化：闭环坐标变换 |
| `feedback_linearization_closed_loop/` | 闭环反馈线性化：扭曲坐标下的运动、还原与再运动 |
| `feedback_linearization_3d/` | 三阶系统的完全线性化 |
| `feedback_linearization_example_8_2/` | 例 8.2 的坐标变换动画 |
| `Lie_bracket_four_step_motion/` | 李括号的四步流 |
| `frobenius_animations/` | 对合性与 Frobenius 可积性 |
| `involutivity/` | R³ 中秩 2 分布的对合性 |
| `tangent_bundle/` | 切丛可视化 |
| `autonomous_coordinate_linearization_3d/` | 三维自治系统的坐标线性化 |

### 归档动画

`achieve/` 保存早期以黑色为背景的图形动画归档（`phase_plane`、`lyapunov`、`smc_reaching`、`lie_geometry`、`feedback_linearization`、`io_stability`、`backstepping`、`statistics`、`lasalle_invariance` 以及 manim-slides 产物）。这些主题按完整目录原样保留，不再属于当前的白底动画管线，详见 [`achieve/README.md`](achieve/README.md)。

## 目录结构

```text
Manims/
├── <scene>/                  # 一个动画主题目录
│   ├── *.py                  # Manim 场景源码
│   ├── export.py             # 导出契约：镜头 → 成片文件名、交付/预览参数
│   ├── SCENE.md              # 该场景的模型、时钟、视觉与验收规格
│   ├── *.mp4                 # 已交付成片
│   ├── poster.png / final_frame.png  # 预览图或末帧
│   ├── test_*.py / verify_*.py       # 场景测试与独立验证脚本
│   └── media/                # 渲染缓存（git 忽略）
├── stability_definition/     # 多场景主题目录：共享代码（_shared）+ 多个子场景
├── linear_singular_point_portraits/  # 六类线性奇点子场景
├── achieve/                  # 早期黑底动画归档
├── docs/                     # 设计文档、动画计划、Slidev 集成记录
├── tools/                    # 渲染、注册表检查、成片核验、缓存清理等工具
├── utils.py                  # 共享的导出/编码/画幅/颜色/时钟/读数工具
├── ANIMATION_STYLE_GUIDE.md  # 动画风格、数学与视觉规范、验收清单
├── DESIGN_NOTES.md           # 设计提示词与分镜稿
├── PROGRESS.md               # 开发进展与决策记录
├── LESSONS.md                # 踩坑与经验记录
├── requirements.txt
├── pytest.ini / conftest.py
└── media/                    # 仓库级渲染缓存目录（git 忽略）
```

每个场景目录都是自包含的：源码、`SCENE.md`、`export.py`、测试和成片放在一起，便于单独查阅和修改。

## 快速开始

### 环境要求

- Python 3（当前验证环境：Python 3.14 + Manim Community 0.22）
- [Manim Community](https://www.manim.community/) 及其依赖
- `ffmpeg` / `ffprobe`：用于成片编码、合成与核验
- LaTeX：使用 `MathTex` / `Tex` 的场景需要本机可用的 LaTeX 发行版（如 TeX Live 或 MiKTeX）；只使用 `Text` 的场景不需要 LaTeX
- 运行测试需额外安装 `pytest`

### 安装

```bash
git clone https://github.com/9sunrise9/Manims.git
cd Manims
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

`requirements.txt` 中的 `manim-slides` 仅用于 `achieve/` 中归档的交互式幻灯片，版本注意事项见 [`docs/README_SLIDES.md`](docs/README_SLIDES.md)。

## 渲染与导出

所有正式镜头统一登记在 `tools/render_takes.py` 的 `TAKES` 中；每个镜头的分辨率、帧率、画幅、背景色、编码方式等参数声明在对应目录的 `export.py` 里（`utils.SceneExport` / `ExportParams`）。场景源码通过 `apply_scene_export()` 应用这些参数，因此不需要手动传 `-ql` / `-qh`（命令行质量参数会被模块级配置覆盖，见 [`LESSONS.md`](LESSONS.md)）。

```bash
# 查看全部已注册镜头
python3 -B tools/render_takes.py --list

# 只打印渲染命令，不执行
python3 -B tools/render_takes.py --dry-run --only hysteresis

# 低分辨率预览（输出到 /tmp/render-takes/<take>/，不覆盖正式成片）
python3 -B tools/render_takes.py --only hysteresis --preview

# 正式渲染并写回场景目录中的成片文件
python3 -B tools/render_takes.py --only hysteresis --deliver
```

常用参数：

- `--only <文本>`：按镜头名或场景目录做子串匹配
- `--preview`：使用 `export.py` 中声明的预览参数（分辨率或帧率更低）
- `--out-dir <目录>`：修改默认输出根目录（默认 `/tmp/render-takes`，不会写入仓库）
- `--deliver`：把结果写到场景目录的正式成片路径，覆盖已提交的同名 MP4

 示例 `hysteresis/` 只使用 Pango `Text`（无公式），因此不依赖 LaTeX；使用 `MathTex` / `Tex` 的场景（例如 `pendulum`、`chaos_lorenz`、`Lyapunov_surface`）需要先安装 LaTeX。

如需直接调用 Manim，不要附加 `-r` / `--fps`（以及 `-ql` / `-qh`）：场景导入时 `apply_scene_export()` 会覆盖这些旗标。正式命令以对应场景的 `SCENE.md` 为准，例如：

```bash
cd hysteresis
python3 -B -m manim render --renderer cairo --format mp4 --disable_caching \
  --media_dir ./media m01_hysteresis.py M01Hysteresis
```

### 新增场景

```bash
python3 tools/new_scene.py my_scene \
  --class MyScene --pixels 1440x1080 --fps 30
```

该命令会生成目录骨架（`export.py`、`scene.py`、测试与 `SCENE.md`）。随后把 `Take(...)` 条目加入 `tools/render_takes.py`，并运行 `python3 -B tools/check_registry.py` 检查一致性。

## 测试与质量检查

```bash
# 安装测试依赖
python3 -m pip install pytest

# 所有场景测试：每个目录在独立 pytest 进程中运行
python3 -B tools/test_all.py
python3 -B tools/test_all.py --list          # 列出测试目录
python3 -B tools/test_all.py --dir phase_plane   # 只跑匹配目录

# 检查导出注册表与参数一致性
python3 -B tools/check_registry.py

# 核验一个成片的分辨率、帧率与解码完整性
python3 tools/check_delivery.py hysteresis/m01_hysteresis.mp4 \
  --export hysteresis/export.py --scene M01Hysteresis --decode

# 查看/归档可再生的渲染缓存
python3 tools/clean_media.py --dry-run
```

说明：

- Manim 的 `config` 是进程级全局状态，多个场景在同一进程内测试会互相污染，所以 `tools/test_all.py` 按目录拆分进程；`conftest.py` 会拒绝一次跨目录的 pytest 收集。
- 单个场景测试也可以直接在该目录下运行，例如 `cd hysteresis && python3 -m pytest -q`。
- 仓库的 GitHub Actions（`.github/workflows/pinned-scene-quality-flag.yml`）会运行质量旗标检查、注册表一致性检查及其自测。
- 成片检查只验证编码事实（宽高、帧率、可解码性）；画幅是场景单位契约，需结合 `export.py` / `SCENE.md` 核对。

## 设计与写作规范

- [`ANIMATION_STYLE_GUIDE.md`](ANIMATION_STYLE_GUIDE.md)：动画风格、配色令牌、时间语法、版式与交付验收规范。
- 各场景的 `SCENE.md`：该镜头的核心契约，包括数学模型、时钟映射（视频时间 ↔ 模型时间）、颜色与线宽、精确渲染命令、已知的有意取舍。
- [`DESIGN_NOTES.md`](DESIGN_NOTES.md)：早期设计提示词、分镜稿与视觉设计。
- [`PROGRESS.md`](PROGRESS.md)：开发过程、验证证据与决策记录。
- [`LESSONS.md`](LESSONS.md)：经验教训与易踩陷阱。
- `docs/`：动画计划、数学设计、视觉设计合并稿与 Slidev 集成记录。

## 归档：`achieve/`

`achieve/` 是早期黑底动画的只读归档区，按主题目录整体保存源码、成片、缓存与各自的 README/验证脚本；移动前后非缓存文件字节保持不变，背景分类经过帧级测量而非目测。详见 [`achieve/README.md`](achieve/README.md)。

## 许可

本仓库采用双许可证：

- **代码**（Python 源码、测试、`tools/`、`utils.py` 等）：MIT License，见 [`LICENSE`](LICENSE)。
- **非代码内容**（文档、`SCENE.md`、图片、动画成片 MP4 等）：Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International（CC BY-NC-SA 4.0），见 [`LICENSE-CONTENT`](LICENSE-CONTENT)。

如需商业使用或超出上述许可范围的授权，请联系维护者。

---

相关项目：本仓库的成片用于配套的《非线性控制系统》Slidev 课件与 LaTeX 讲义。
