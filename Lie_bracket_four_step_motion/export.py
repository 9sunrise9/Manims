"""Export parameters for LieBracketFourStepMotion."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {
    "LieBracketFourStepMotion":
        film_utils.SceneExport(
            source="lie_bracket_four_step_motion.py",
            output="lie_bracket_four_step_motion.mp4",
            delivery=film_utils.ExportParams(pixels=(1920, 1080), fps=30, frame=(14.222222222222, 8.0), background=film_utils.PAPER, delivery="reencode"),
            preview=film_utils.ExportParams(pixels=(960, 540), fps=30, frame=(14.222222222222, 8.0), background=film_utils.PAPER, delivery="reencode"),
            preview_env="LIE_BRACKET_PREVIEW",
        ),
}
