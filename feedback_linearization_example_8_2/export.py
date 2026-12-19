"""Export parameters for Example82CoordinateWarp."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "Example82CoordinateWarp":
        film_utils.SceneExport(
            source="scene.py",
            output="example_82_coordinate_warp.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30),
        ),
}
