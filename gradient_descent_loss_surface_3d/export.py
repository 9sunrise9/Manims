"""Export parameters for GradientDescentLossSurface3D."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "GradientDescentLossSurface3D":
        film_utils.SceneExport(
            source="gradient_descent_loss_surface_3d.py",
            output="gradient_descent_loss_surface_3d_final.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 800), fps=15, frame=(28.8, 12.0), background=film_utils.PAPER),
            raw_name="gradient_descent_loss_surface_3d_final",
        ),
}
