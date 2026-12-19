"""Export parameters for local exponential stability."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LocalExponentialStability":
        film_utils.SceneExport(
            source="local_exponential_stability.py",
            output="local_exponential_stability.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1440), fps=30, frame=(16.0, 12.0), background=film_utils.PAPER),
            preview=film_utils.ExportParams(pixels=(960, 720), fps=15, frame=(16.0, 12.0), background=film_utils.PAPER),
            preview_env="LOCAL_ES_PREVIEW",
        ),
    "LocalExponentialDistance":
        film_utils.SceneExport(
            source="local_exponential_distance.py",
            output="local_exponential_distance.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 720), fps=30, frame=(16.0, 6.0), background=film_utils.PAPER),
            preview=film_utils.ExportParams(pixels=(960, 360), fps=15, frame=(16.0, 6.0), background=film_utils.PAPER),
            preview_env="LOCAL_ES_PREVIEW",
        ),
}
