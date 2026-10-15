#!/bin/bash

# 快速渲染脚本 - 用于开发阶段快速预览
# 用法: ./render_fast.sh [scene_name]

set -e

SCENE=${1:-LyapunovGuidance2DSlide}
QUALITY=${2:-pl}  # pl=preview低质量 pq=preview中等质量 ql=质量低帧率低 qm=质量中帧率中等

conda activate py313

echo "🎬 快速渲染 $SCENE (质量: $QUALITY)"
echo "预计时间: 30-60秒"

# 方案1：超快速预览（最快，仅用于检查布局）
if [ "$QUALITY" = "ultra" ]; then
    echo "⚡ 超快速模式：480p 15fps"
    manim-slides render --CE -- Laypnuov.py $SCENE -p$QUALITY --renderer=opengl
    exit 0
fi

# 方案2：普通快速渲染（推荐用于开发）
manim-slides render --CE -- Laypnuov.py $SCENE -p$QUALITY

echo "✅ 渲染完成！"
echo ""
echo "如果是Slide版本，现在可以生成HTML预览："
echo "  manim-slides convert $SCENE slides_preview.html --open"
