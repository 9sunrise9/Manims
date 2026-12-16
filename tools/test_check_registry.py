"""Tests for tools/check_registry.py."""
from __future__ import annotations

import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import check_registry
import render_takes


def scene_file(root: Path, directory: str, name: str = "DemoScene") -> Path:
    path = root / directory / "scene.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"class {name}(Scene):\n    def construct(self):\n        pass\n")
    return path


def take(name: str, directory: str, scene: str = "DemoScene", **kwargs):
    return render_takes.Take(name, directory, "scene.py", scene, **kwargs)


def test_repository_is_consistent(capsys):
    assert check_registry.main() == 0
    assert "39 takes, 38 modules, 39 scene classes" in capsys.readouterr().out


def test_missing_source_fails(tmp_path):
    problems = check_registry.check_takes([take("demo", "demo")], tmp_path)
    assert any("missing source" in problem for problem in problems)


def test_unknown_spec_fails(tmp_path):
    scene_file(tmp_path, "demo")
    problems = check_registry.check_takes([take("demo", "demo", spec="legacy/none")], tmp_path)
    assert any("not registered" in problem for problem in problems)


def test_duplicate_name_fails(tmp_path):
    scene_file(tmp_path, "one")
    scene_file(tmp_path, "two")
    problems = check_registry.check_takes([take("demo", "one"), take("demo", "two")], tmp_path)
    assert any("duplicate take name" in problem for problem in problems)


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


def test_cfg_owner_needs_spec_line(tmp_path):
    scene_file(tmp_path, "demo")
    (tmp_path / "demo" / "manim.cfg").write_text("[CLI]\n")
    problems = check_registry.check_takes(
        [take("demo", "demo", owner="cfg", spec="delivery/16:9")], tmp_path
    )
    assert any("has no '# spec: delivery/16:9' line" in problem for problem in problems)


def test_spec_from_cfg_reads_the_marker(tmp_path):
    cfg = tmp_path / "manim.cfg"
    cfg.write_text("# header\n# spec: delivery/16:9\n[CLI]\nframe_rate = 30\n")
    assert check_registry.spec_from_cfg(cfg) == "delivery/16:9"
    cfg.write_text("[CLI]\nframe_rate = 30\n")
    assert check_registry.spec_from_cfg(cfg) is None


def test_cfg_spec_marker_must_match_take_spec(tmp_path):
    scene_file(tmp_path, "demo")
    (tmp_path / "demo" / "manim.cfg").write_text("# spec: delivery/4:3-classic\n[CLI]\n")
    problems = check_registry.check_takes(
        [take("demo", "demo", owner="cfg", spec="delivery/16:9")], tmp_path
    )
    assert any("spec marker 'delivery/4:3-classic' != take spec 'delivery/16:9'" in problem for problem in problems)


def test_cfg_spec_marker_must_be_registered(tmp_path):
    scene_file(tmp_path, "demo")
    (tmp_path / "demo" / "manim.cfg").write_text("# spec: legacy/none\n[CLI]\n")
    problems = check_registry.check_takes(
        [take("demo", "demo", owner="cfg", spec="legacy/none")], tmp_path
    )
    assert any("spec marker 'legacy/none' is not registered" in problem for problem in problems)


def test_cfg_with_multiple_spec_markers_serves_each_take(tmp_path):
    scene_file(tmp_path, "demo")
    (tmp_path / "demo" / "manim.cfg").write_text(
        "# spec: delivery/composite-top-16x12\n# spec: delivery/composite-bottom-16x6\n[CLI]\n"
    )
    takes = [
        take("top", "demo", owner="cfg", spec="delivery/composite-top-16x12"),
        take("bottom", "demo", owner="cfg", spec="delivery/composite-bottom-16x6"),
    ]
    assert check_registry.specs_from_cfg(tmp_path / "demo" / "manim.cfg") == (
        "delivery/composite-top-16x12",
        "delivery/composite-bottom-16x6",
    )
    assert check_registry.check_takes(takes, tmp_path) == []


def test_cfg_with_multiple_spec_markers_rejects_unlisted_take_spec(tmp_path):
    scene_file(tmp_path, "demo")
    (tmp_path / "demo" / "manim.cfg").write_text(
        "# spec: delivery/composite-top-16x12\n# spec: delivery/composite-bottom-16x6\n[CLI]\n"
    )
    problems = check_registry.check_takes(
        [take("other", "demo", owner="cfg", spec="delivery/16:9")], tmp_path
    )
    assert any("do not include take spec 'delivery/16:9'" in problem for problem in problems)