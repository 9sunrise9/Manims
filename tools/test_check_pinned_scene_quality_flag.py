#!/usr/bin/env python3
"""The 2026-10-24 Lyapunov 3D `manim -qh` miss must fail this check."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = Path(__file__).resolve().parent / "check_pinned_scene_quality_flag.py"

# Assignment still in lyapunov_level_surface_3d.py. During LYAP3D-20261024-HD
# the right-hand side was the previous 1440x1080 delivery, so `manim -qh`
# (1920x1080 @ 60) wrote that previous file unchanged.
HISTORICAL_ASSIGNMENT = (
    "config.pixel_width, config.pixel_height, config.frame_rate = "
    "PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE\n"
)
HISTORICAL_COMMAND = (
    "manim -qh --format mp4 lyapunov_level_surface_3d.py LyapunovLevelSurface3D\n"
)


def _load_checker():
    spec = importlib.util.spec_from_file_location("check_pinned_scene_quality_flag", CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECK = _load_checker()


def _write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class PinnedSceneQualityFlagTest(unittest.TestCase):
    def test_historical_assignment_replaces_the_qh_preset(self) -> None:
        namespace: dict[str, object] = {}
        exec(
            "class config:\n"
            "    pixel_width = 1920\n"
            "    pixel_height = 1080\n"
            "    frame_rate = 60\n"
            "PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE = 1440, 1080, 30\n"
            + HISTORICAL_ASSIGNMENT,
            namespace,
        )
        config = namespace["config"]
        self.assertEqual(
            (config.pixel_width, config.pixel_height, config.frame_rate),
            (1440, 1080, 30),
        )

    def test_historical_lyapunov_command_is_rejected_until_the_flag_is_gone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(root, "lyapunov_level_surface_3d.py", HISTORICAL_ASSIGNMENT)
            readme = root / "README.md"
            readme.write_text("```bash\n" + HISTORICAL_COMMAND + "```\n", encoding="utf-8")
            errors = CHECK.scan(root)
            self.assertEqual(len(errors), 1)
            self.assertIn("delete -qh", errors[0])
            self.assertIn("lyapunov_level_surface_3d.py", errors[0])
            self.assertIn("LYAP3D-20261024-HD", errors[0])

            readme.write_text(
                "```bash\n"
                "manim --format mp4 lyapunov_level_surface_3d.py LyapunovLevelSurface3D\n"
                "```\n",
                encoding="utf-8",
            )
            self.assertEqual(CHECK.scan(root), [])

    def test_preview_only_pin_still_honors_fps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root,
                "equilibrium_constant.py",
                "import os\n"
                "if os.environ.get('EQUILIBRIUM_CONSTANT_PREVIEW') == '1':\n"
                "    config.pixel_width, config.pixel_height, config.frame_rate = 960, 720, 15\n",
            )
            _write(
                root,
                "README.md",
                "manim -r 1440,1080 --fps 30 equilibrium_constant.py EquilibriumConstant\n",
            )
            self.assertEqual(CHECK.scan(root), [])

    def test_cli_guard_keeps_an_explicit_quality_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root,
                "pendulum.py",
                "def _cli_resolution_requested():\n"
                "    return False\n"
                "if not _cli_resolution_requested():\n"
                "    config.pixel_width, config.pixel_height, config.frame_rate = 1400, 1260, 30\n",
            )
            _write(root, "README.md", "manim -ql pendulum.py Pendulum\n")
            self.assertEqual(CHECK.scan(root), [])

    def test_repository_commands_do_not_target_a_pinned_scene(self) -> None:
        self.assertEqual(CHECK.scan(ROOT), [])


if __name__ == "__main__":
    unittest.main()
