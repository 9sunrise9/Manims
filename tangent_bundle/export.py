"""Export parameters for TangentBundle."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "TangentBundle":
        film_utils.SceneExport(
            source="tangent_bundle.py",
            output="tangent_bundle.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, frame=(4.8, 3.6), background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
            preview=film_utils.ExportParams(pixels=(720, 540), fps=15, frame=(4.8, 3.6), background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
            preview_env="TANGENT_BUNDLE_PREVIEW",
        ),
}
