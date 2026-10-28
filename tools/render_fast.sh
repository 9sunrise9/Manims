#!/bin/bash

# 快速渲染脚本 - 用于开发阶段快速预览
# 用法: tools/render_fast.sh [scene_name] [quality]
# 源文件 Laypnuov.py 已归档到 Manims/achieve/lyapunov/。脚本会切到 Manims/achieve/ 执行，
# 这样 manim-slides 的清单/片段写回归档的 achieve/slides/，而 Manim 媒体缓存
# 仍留在 achieve/lyapunov/media/。

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACHIEVE_DIR="$(cd "$SCRIPT_DIR/../achieve" && pwd)"

SCENE=${1:-LyapunovGuidance2DSlide}
QUALITY=${2:-pl}  # pl=preview低质量 pq=preview中等质量 ql=质量低帧率低 qm=质量中帧率中等

conda activate py313
cd "$ACHIEVE_DIR"

echo "🎬 快速渲染 $SCENE (质量: $QUALITY)"
echo "预计时间: 30-60秒"

# 方案1：超快速预览（最快，仅用于检查布局）
if [ "$QUALITY" = "ultra" ]; then
    echo "⚡ 超快速模式：480p 15fps"
    manim-slides render --CE -- lyapunov/Laypnuov.py $SCENE -p$QUALITY \
        --renderer=opengl --media_dir lyapunov/media
    exit 0
fi

# 方案2：普通快速渲染（推荐用于开发）
manim-slides render --CE -- lyapunov/Laypnuov.py $SCENE -p$QUALITY \
    --media_dir lyapunov/media

echo "✅ 渲染完成！"
echo ""
echo "如果是Slide版本，现在可以生成HTML预览（同样在 achieve/ 下执行）："
echo "  cd achieve && manim-slides convert $SCENE slides.html --open"
