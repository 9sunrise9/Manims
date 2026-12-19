"""Export parameters for Involutivity."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "Involutivity":
        film_utils.SceneExport(
            source="involutivity.py",
            output="involutivity.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30, background=film_utils.PAPER, delivery="reencode"),
            preview=film_utils.ExportParams(pixels=(960, 540), fps=15, background=film_utils.PAPER, delivery="reencode"),
            preview_env="INVOLUTIVITY_PREVIEW",
        ),
}
