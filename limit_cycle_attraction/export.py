"""Export parameters for LimitCycleAttraction."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LimitCycleAttraction":
        film_utils.SceneExport(
            source="limit_cycle_attraction.py",
            output="limit_cycle_attraction.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, frame=film_utils.FRAME_CLASSIC, background=film_utils.PAPER),
        ),
}
