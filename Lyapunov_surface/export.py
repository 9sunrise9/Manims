"""Export parameters for Lyapunov2D."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "Lyapunov2D":
        film_utils.SceneExport(
            source="lyapunov_2d_manim.py",
            output="lyapunov_2d.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, frame=(11.8, 8.85), background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
            preview=film_utils.ExportParams(pixels=(720, 540), fps=15, frame=(11.8, 8.85), background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
            preview_env="LYAPUNOV_PREVIEW",
        ),
}
