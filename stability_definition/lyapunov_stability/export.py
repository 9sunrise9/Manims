"""Export parameters for LyapunovStabilityAnimation."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LyapunovStabilityAnimation":
        film_utils.SceneExport(
            source="lyapunov_stability_animation.py",
            output="lyapunov_stability_animation.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30),
            preview=film_utils.ExportParams(pixels=(854, 480), fps=15),
            preview_env="LYAPUNOV_SMOKE",
        ),
}
