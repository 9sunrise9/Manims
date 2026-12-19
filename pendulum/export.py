"""Export parameters for PendulumScene."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "PendulumScene":
        film_utils.SceneExport(
            source="pendulum.py",
            output="pendulum.mp4",
            delivery=film_utils.ExportParams(pixels=(1400, 1260), fps=30, frame=(7.0, 6.3), background=film_utils.PAPER),
            preview=film_utils.ExportParams(pixels=(700, 630), fps=15, frame=(7.0, 6.3), background=film_utils.PAPER),
            preview_env="PENDULUM_PREVIEW",
        ),
}
