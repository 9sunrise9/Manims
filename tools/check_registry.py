#!/usr/bin/env python3
"""Read-only consistency check for ``tools/render_takes.py`` (exit 0 = consistent).

    python3 -B tools/check_registry.py

Checks the take registry itself (unique names, existing sources that declare the
declared scene class, valid owner, resolvable spec keys, ``# spec:`` in a cfg
owner's ``manim.cfg``) and the coverage of the repository (every active scene
class is registered exactly once).  Problems are listed one per line and the
exit code is 1; a consistent tree prints the take/module/scene counts and exits
0.  Nothing is written.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

OWNERS = (None, "pinned", "cfg", "flags")
SKIP_DIRS = {"achieve", "tools", "media", "__pycache__", ".git"}
SCENE_BASES = {
    "Scene", "ThreeDScene", "MovingCameraScene", "ZoomedScene",
    "LinearTransformationScene", "VectorScene", "GraphScene",
}
CLASS_DECL = re.compile(r"^\s*class\s+(\w+)\s*\(([^)]*)\)", re.MULTILINE)
CFG_SPEC = re.compile(r"^\s*#\s*spec:\s*(\S+)\s*$", re.MULTILINE)


def load_takes(path: Path):
    """Import ``render_takes.py`` without running its CLI."""
    spec = importlib.util.spec_from_file_location("render_takes", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["render_takes"] = module
    spec.loader.exec_module(module)
    return module.TAKES


def take_cwd(take, root: Path) -> Path:
    return root if take.cwd == "." else root / take.directory


def specs_from_cfg(path: Path) -> tuple[str, ...]:
    """Every ``# spec: <key>`` marker in a manim.cfg, in file order."""
    found = CFG_SPEC.findall(Path(path).read_text(errors="ignore"))
    return tuple(dict.fromkeys(found))


def spec_from_cfg(path: Path) -> str | None:
    """The first ``# spec: <key>`` marker in a manim.cfg, or ``None`` when absent."""
    markers = specs_from_cfg(path)
    return markers[0] if markers else None


def take_source(take, root: Path) -> Path:
    return take_cwd(take, root) / take.source


def scene_classes(path: Path) -> list[str]:
    """Scene class names declared in one source file."""
    names = []
    for match in CLASS_DECL.finditer(path.read_text(errors="ignore")):
        bases = {base.strip().split(".")[-1] for base in match.group(2).split(",")}
        if bases & SCENE_BASES:
            names.append(match.group(1))
    return names


def active_modules(root: Path) -> list[Path]:
    """Source files that declare a scene class, minus tests, tools and archives."""
    found = []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.name.startswith("test_") or "verify" in path.name:
            continue
        if scene_classes(path):
            found.append(path)
    return found


def check_takes(takes, root: Path) -> list[str]:
    """One problem string per broken take entry."""
    root = Path(root).resolve()  # /var vs /private/var must not break relative_to
    problems = []
    names: dict[str, int] = {}
    for take in takes:
        names[take.name] = names.get(take.name, 0) + 1
    for name, count in names.items():
        if count > 1:
            problems.append(f"duplicate take name {name!r} ({count} entries)")
    for take in takes:
        source = take_source(take, root)
        if not source.is_file():
            problems.append(f"{take.name}: missing source {source.relative_to(root)}")
            continue
        if take.scene not in scene_classes(source):
            problems.append(
                f"{take.name}: {source.relative_to(root)} declares no scene class {take.scene!r}"
            )
        if take.owner not in OWNERS:
            problems.append(f"{take.name}: unknown owner {take.owner!r}")
        for attribute in ("spec", "preview_spec"):
            key = getattr(take, attribute)
            if key is None:
                continue
            try:
                film_utils.resolve_spec(key)
            except KeyError:
                problems.append(f"{take.name}: {attribute} {key!r} is not registered")
        if take.owner == "cfg" and take.spec is not None:
            cfg = take_cwd(take, root) / getattr(take, "cfg", "manim.cfg")
            if not cfg.is_file():
                problems.append(f"{take.name}: owner cfg but {cfg.relative_to(root)} is missing")
            else:
                markers = specs_from_cfg(cfg)
                if not markers:
                    problems.append(
                        f"{take.name}: {cfg.relative_to(root)} has no '# spec: {take.spec}' line"
                    )
                else:
                    for marker in markers:
                        try:
                            film_utils.resolve_spec(marker)
                        except KeyError:
                            problems.append(
                                f"{take.name}: {cfg.relative_to(root)} spec marker {marker!r} is not registered"
                            )
                    if take.spec not in markers:
                        if len(markers) == 1:
                            problems.append(
                                f"{take.name}: {cfg.relative_to(root)} spec marker {markers[0]!r}"
                                f" != take spec {take.spec!r}"
                            )
                        else:
                            problems.append(
                                f"{take.name}: {cfg.relative_to(root)} spec markers {markers!r}"
                                f" do not include take spec {take.spec!r}"
                            )
    return problems


def check_coverage(takes, root: Path) -> list[str]:
    """Every active scene class registered exactly once, and nothing twice."""
    root = Path(root).resolve()  # /var vs /private/var must not break relative_to
    problems = []
    coverage: dict[tuple[Path, str], int] = {}
    for take in takes:
        key = (take_source(take, root).resolve(), take.scene)
        coverage[key] = coverage.get(key, 0) + 1
    for (source, name), count in coverage.items():
        if count > 1:
            problems.append(f"{source.relative_to(root)}::{name} is registered {count} times")
    for path in active_modules(root):
        for name in scene_classes(path):
            if (path.resolve(), name) not in coverage:
                problems.append(f"unregistered scene {path.relative_to(root)}::{name}")
    return problems


def main(argv: list[str] | None = None) -> int:
    root = ROOT
    takes = load_takes(root / "tools" / "render_takes.py")
    problems = check_takes(takes, root) + check_coverage(takes, root)
    modules = active_modules(root)
    scenes = sum(len(scene_classes(path)) for path in modules)
    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        print(f"{len(problems)} problem(s); {len(takes)} takes, {len(modules)} modules, {scenes} scene classes")
        return 1
    print(f"OK {len(takes)} takes, {len(modules)} modules, {scenes} scene classes; registry consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())