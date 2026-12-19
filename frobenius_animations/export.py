"""Export parameters for frobenius animations."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "FrobeniusInvolutivity":
        film_utils.SceneExport(
            source="frobenius_involutivity.py",
            output="frobenius_involutivity.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30),
        ),
    "FrobeniusIntegrability":
        film_utils.SceneExport(
            source="frobenius_integrability.py",
            output="frobenius_integrability.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30),
        ),
}
