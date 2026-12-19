"""Export parameters for chaos_lorenz."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LorenzChaos":
        film_utils.SceneExport(
            source="lorenz_chaos.py",
            output="LorenzChaos.mp4",
            delivery=film_utils.ExportParams(pixels=(1200, 800), fps=30, frame=(10.5, 7.0)),
        ),
    "LorenzHalfColumn":
        film_utils.SceneExport(
            source="lorenz_half_column.py",
            output="lorenz_chaos-half-column.mp4",
            delivery=film_utils.ExportParams(pixels=(1116, 1020), fps=30, frame=(8.944376833155163*1116/1020, 8.944376833155163), background=film_utils.PAPER),
        ),
}
