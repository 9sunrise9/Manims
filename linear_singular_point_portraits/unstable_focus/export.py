"""Export parameters for UnstableFocus."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "UnstableFocus":
        film_utils.SceneExport(
            source="unstable_focus.py",
            output="unstable_focus.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1440), fps=30, frame=(11.8, 11.8), background=film_utils.PAPER),
        ),
}
