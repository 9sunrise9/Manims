"""Tests for tools/check_registry.py."""
from __future__ import annotations

import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import check_registry
import render_takes


def scene_file(root: Path, directory: str, name: str = "DemoScene", extra: str = "") -> Path:
    path = root / directory / "scene.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(extra + f"class {name}(Scene):\n    def construct(self):\n        pass\n")
    return path


def export_file(root: Path, directory: str, *entries: tuple[str, str, str]) -> Path:
    """Write a directory export.py with (scene, output, delivery) entries."""
    lines = [
        "import sys",
        "from pathlib import Path",
        f"sys.path.insert(0, {str(ROOT)!r})",
        "import utils as film_utils",
        "EXPORTS = {",
    ]
    for scene, output, delivery in entries:
        lines += [
            f"    {scene!r}: film_utils.SceneExport(",
            "        source='scene.py',",
            f"        output={output!r},",
            f"        delivery=film_utils.ExportParams(pixels=(1440, 1080), fps=30, delivery={delivery!r}),",
            "    ),",
        ]
    lines.append("}")
    path = root / directory / "export.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    return path


def take(name: str, directory: str, scene: str = "DemoScene"):
    return render_takes.Take(name, directory, scene)


def test_repository_lists_every_take_once():
    takes = render_takes.TAKES
    assert len(takes) == 40
    assert len({take.name for take in takes}) == 40
    assert len({(take.directory, take.scene) for take in takes}) == 40


def test_only_selection_keeps_lorenz_takes_separate():
    wide = render_takes.selected(render_takes.TAKES, "chaos_lorenz", False)
    half = render_takes.selected(render_takes.TAKES, "lorenz_half_column", False)
    assert [take.name for take in wide] == ["chaos_lorenz"]
    assert [take.name for take in half] == ["lorenz_half_column"]


def test_missing_export_fails(tmp_path):
    scene_file(tmp_path, "demo")
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("missing demo/export.py" in problem for problem in problems)


def test_missing_exports_entry_fails(tmp_path):
    scene_file(tmp_path, "demo")
    export_file(tmp_path, "demo", ("OtherScene", "demo.mp4", "copy"))
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("no EXPORTS entry for 'DemoScene'" in problem for problem in problems)


def test_missing_source_fails(tmp_path):
    (tmp_path / "demo").mkdir()
    export_file(tmp_path, "demo", ("DemoScene", "demo.mp4", "copy"))
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("missing source demo/scene.py" in problem for problem in problems)


def test_source_without_scene_class_fails(tmp_path):
    scene_file(tmp_path, "demo", name="OtherScene")
    export_file(tmp_path, "demo", ("DemoScene", "demo.mp4", "copy"))
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("declares no scene class 'DemoScene'" in problem for problem in problems)


def test_invalid_params_and_delivery_fail(tmp_path):
    scene_file(tmp_path, "demo")
    (tmp_path / "demo" / "export.py").write_text(
        "import sys\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "import utils as film_utils\n"
        "EXPORTS = {'DemoScene': film_utils.SceneExport(\n"
        "    source='scene.py', output='demo.mov',\n"
        "    delivery=film_utils.ExportParams(pixels=(0, 1080), fps=30, delivery='bogus'),\n"
        ")}\n"
    )
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("invalid pixels" in problem for problem in problems)
    assert any("invalid delivery" in problem for problem in problems)
    assert any("not an .mp4" in problem for problem in problems)


def test_duplicate_name_and_output_fail(tmp_path):
    scene_file(tmp_path, "one")
    export_file(tmp_path, "one", ("DemoScene", "same.mp4", "copy"), ("SecondScene", "same.mp4", "copy"))
    (tmp_path / "one" / "scene.py").write_text(
        "class DemoScene(Scene):\n    pass\nclass SecondScene(Scene):\n    pass\n"
    )
    problems = check_registry.check_takes(
        [take("demo", "one"), take("demo", "one", "SecondScene")], tmp_path
    )
    assert any("duplicate take name 'demo'" in problem for problem in problems)
    assert any("duplicate output 'same.mp4'" in problem for problem in problems)


def test_unregistered_scene_fails(tmp_path):
    scene_file(tmp_path, "demo")
    problems = check_registry.check_coverage([], tmp_path)
    assert any("unregistered scene demo/scene.py::DemoScene" in problem for problem in problems)


def test_duplicate_registration_is_reported(tmp_path):
    scene_file(tmp_path, "demo")
    link = tmp_path / "link"
    link.symlink_to(tmp_path, target_is_directory=True)
    problems = check_registry.check_coverage([take("one", "demo"), take("two", "demo")], link)
    assert any("is registered 2 times" in problem for problem in problems)


def test_direct_config_pin_is_reported(tmp_path):
    scene_file(
        tmp_path, "demo",
        extra="from manim import config\nconfig.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, 30\n",
    )
    problems = check_registry.check_scene_pins(tmp_path)
    assert any("demo/scene.py assigns config.pixel_width" in problem for problem in problems)


def test_apply_scene_export_is_not_a_direct_pin(tmp_path):
    scene_file(
        tmp_path, "demo",
        extra="import utils as film_utils\nfilm_utils.apply_scene_export(Path(__file__), 'DemoScene')\n",
    )
    assert check_registry.check_scene_pins(tmp_path) == []


def test_function_level_config_pin_is_reported(tmp_path):
    scene_file(
        tmp_path, "demo",
        extra=(
            "from manim import config\n"
            "def _apply():\n"
            "    config.frame_width = 4.8\n"
            "    config.background_color = '#FFFFFF'\n"
            "    config.media_dir = '/tmp/x'\n"
        ),
    )
    problems = check_registry.check_scene_pins(tmp_path)
    assert any("demo/scene.py assigns config.frame_width" in problem for problem in problems)
    assert any("config.background_color" in problem for problem in problems)
    assert any("config.media_dir" in problem for problem in problems)


def test_missing_apply_scene_export_is_reported(tmp_path):
    scene_file(tmp_path, "demo")
    export_file(tmp_path, "demo", ("DemoScene", "demo.mp4", "copy"))
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("does not call apply_scene_export(..., 'DemoScene')" in problem for problem in problems)


def test_apply_scene_export_satisfies_requirement(tmp_path):
    scene_file(
        tmp_path, "demo",
        extra="import utils as film_utils\nfilm_utils.apply_scene_export(Path(__file__), 'DemoScene')\n",
    )
    export_file(tmp_path, "demo", ("DemoScene", "demo.mp4", "copy"))
    assert check_registry.check_takes([take("demo", "demo")], tmp_path) == []
