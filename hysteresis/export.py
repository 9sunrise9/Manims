"""Export parameters for M01 hysteresis."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "M01Hysteresis": film_utils.SceneExport(
        source="m01_hysteresis.py",
        output="m01_hysteresis.mp4",
        delivery=film_utils.ExportParams(
            pixels=(1440, 1080), fps=30, frame=film_utils.FRAME_WIDE_4_3,
            background=film_utils.PAPER, delivery="reencode",
        ),
        preview=film_utils.ExportParams(
            pixels=(960, 720), fps=15, frame=film_utils.FRAME_WIDE_4_3,
            background=film_utils.PAPER, delivery="reencode",
        ),
        preview_env="M01_PREVIEW",
    ),
}
