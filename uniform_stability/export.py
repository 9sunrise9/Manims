"""Export parameters for UniformStability."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "UniformStability":
        film_utils.SceneExport(
            source="uniform_stability.py",
            output="uniform_stability.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30, frame=(14.2222222222, 8.0), background=film_utils.PAPER, delivery="streamcopy"),
            preview=film_utils.ExportParams(pixels=(960, 540), fps=15, frame=(14.2222222222, 8.0), background=film_utils.PAPER, delivery="streamcopy"),
        ),
}
