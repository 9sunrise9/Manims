"""Export parameters for LTVCounterexample."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LTVCounterexample":
        film_utils.SceneExport(
            source="ltv_counterexample.py",
            output="ltv_counterexample.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, frame=film_utils.FRAME_STANDARD, background=film_utils.PAPER, delivery="reencode"),
        ),
}
