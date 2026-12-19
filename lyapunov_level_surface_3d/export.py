"""Export parameters for LyapunovLevelSurface3D."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LyapunovLevelSurface3D":
        film_utils.SceneExport(
            source="lyapunov_level_surface_3d.py",
            output="lyapunov_level_surface_3d.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1440), fps=30, frame=(10.666666666666666, 8.0), background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
        ),
}
