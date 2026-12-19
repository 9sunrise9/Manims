"""Export parameters for EquilibriumConstant."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "EquilibriumConstant":
        film_utils.SceneExport(
            source="equilibrium_constant.py",
            output="equilibrium_constant.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, frame=(10.8, 8.1), background=film_utils.PAPER, isolate_media=True),
            preview=film_utils.ExportParams(pixels=(960, 720), fps=15, frame=(10.8, 8.1), background=film_utils.PAPER, isolate_media=True),
            preview_env="EQUILIBRIUM_CONSTANT_PREVIEW",
        ),
}
