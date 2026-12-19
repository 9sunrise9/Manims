"""Export parameters for SaddlePortrait."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "SaddlePortrait":
        film_utils.SceneExport(
            source="saddle.py",
            output="saddle.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1440), fps=30, frame=film_utils.FRAME_SQUARE_6_9),
        ),
}
