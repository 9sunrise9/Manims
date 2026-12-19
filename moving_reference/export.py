"""Export parameters for MovingReference."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "MovingReference":
        film_utils.SceneExport(
            source="moving_reference.py",
            output="moving_reference.mp4",
            delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, frame=film_utils.FRAME_WIDE_4_3, background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
            preview=film_utils.ExportParams(pixels=(960, 720), fps=30, frame=film_utils.FRAME_WIDE_4_3, background=film_utils.PAPER, encoder_options=film_utils.H264_SLOW),
            preview_env="MOVING_REFERENCE_PREVIEW",
        ),
}
