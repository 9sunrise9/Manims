"""Export parameters for FeedbackLinearizationWarp."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "FeedbackLinearizationWarp":
        film_utils.SceneExport(
            source="feedback_linearization_warp.py",
            output="feedback_linearization_warp.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30, background=film_utils.PAPER),
            preview=film_utils.ExportParams(pixels=(854, 480), fps=15, background=film_utils.PAPER),
        ),
}
