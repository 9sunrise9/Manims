#!/usr/bin/env python3
"""Read-only consistency check for ``tools/render_takes.py`` (exit 0 = consistent).

    python3 -B tools/check_registry.py

Checks (a) every Take maps to a directory ``export.py`` with an EXPORTS entry
for its scene, (b) every active scene class is registered exactly once,
(c) each SceneExport source exists and declares the class, its output and
params are valid, preview params are valid when present, and no two entries
share an output path, (d) each registered scene source calls
``apply_scene_export(..., "<Class>")``, and (e) no scene module assigns
``config.pixel_width``/``pixel_height``/``frame_rate``/``frame_width``/
``frame_height``/``background_color``/``video_encoder_options``/``media_dir``
directly anywhere (module body or functions).  Problems are listed one per
line and the exit code is 1; a consistent tree prints the take/module/scene
counts and exits 0.  Nothing is written.
"""
from __future__ import annotations

import ast
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

SKIP_DIRS = {"achieve", "tools", "media", "__pycache__", ".git"}
SCENE_BASES = {
    "Scene", "ThreeDScene", "MovingCameraScene", "ZoomedScene",
    "LinearTransformationScene", "VectorScene", "GraphScene",
}
CLASS_DECL = re.compile(r"^\s*class\s+(\w+)\s*\(([^)]*)\)", re.MULTILINE)
PINNED_ATTRS = (
    "pixel_width", "pixel_height", "frame_rate", "frame_width", "frame_height",
    "background_color", "video_encoder_options", "media_dir",
)
DELIVERIES = ("copy", "streamcopy", "reencode")


def load_takes(path: Path):
    """Import ``render_takes.py`` without running its CLI."""
    spec = importlib.util.spec_from_file_location("render_takes", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["render_takes"] = module
    spec.loader.exec_module(module)
    return module.TAKES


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


def load_exports(directory: Path) -> dict[str, film_utils.SceneExport] | None:
    """The EXPORTS mapping from ``directory/export.py``, or None when it is missing/broken."""
    export_py = directory / "export.py"
    if not export_py.is_file():
        return None
    spec = importlib.util.spec_from_file_location(f"_check_export_{abs(hash(str(export_py.resolve())))}", export_py)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    exports = getattr(module, "EXPORTS", None)
    return dict(exports) if isinstance(exports, dict) else None


def _params_problems(label: str, params, output: str | None) -> list[str]:
    if not isinstance(params, film_utils.ExportParams):
        return [f"{label}: params must be ExportParams, got {type(params).__name__}"]
    problems = []
    pixels = params.pixels
    if (
        not isinstance(pixels, tuple)
        or len(pixels) != 2
        or not all(isinstance(v, int) and v > 0 for v in pixels)
    ):
        problems.append(f"{label}: invalid pixels {pixels!r}")
    if not isinstance(params.fps, int) or params.fps <= 0:
        problems.append(f"{label}: invalid fps {params.fps!r}")
    if params.frame is not None:
        frame = params.frame
        if (
            not isinstance(frame, tuple)
            or len(frame) != 2
            or not all(isinstance(v, (int, float)) and v > 0 for v in frame)
        ):
            problems.append(f"{label}: invalid frame {frame!r}")
    if params.delivery not in DELIVERIES:
        problems.append(f"{label}: invalid delivery {params.delivery!r}")
    if output is not None and not output.endswith(".mp4"):
        problems.append(f"{label}: output {output!r} is not an .mp4")
    return problems


def check_takes(takes, root: Path) -> list[str]:
    """One problem string per broken take entry or export declaration."""
    root = Path(root).resolve()  # /var vs /private/var must not break relative_to
    problems: list[str] = []
    names: dict[str, int] = {}
    for take in takes:
        names[take.name] = names.get(take.name, 0) + 1
    for name, count in names.items():
        if count > 1:
            problems.append(f"duplicate take name {name!r} ({count} entries)")

    outputs: dict[Path, str] = {}
    for take in takes:
        directory = root / take.directory
        try:
            exports = load_exports(directory)
        except Exception as error:  # noqa: BLE001 - report any broken export.py
            problems.append(f"{take.name}: {take.directory}/export.py failed to load: {error}")
            continue
        if exports is None:
            problems.append(f"{take.name}: missing {take.directory}/export.py")
            continue
        entry = exports.get(take.scene)
        if entry is None:
            problems.append(f"{take.name}: {take.directory}/export.py has no EXPORTS entry for {take.scene!r}")
            continue
        if not isinstance(entry, film_utils.SceneExport):
            problems.append(f"{take.name}: EXPORTS[{take.scene!r}] must be a SceneExport")
            continue
        source = directory / entry.source
        if not source.is_file():
            problems.append(f"{take.name}: missing source {take.directory}/{entry.source}")
        elif take.scene not in scene_classes(source):
            problems.append(
                f"{take.name}: {take.directory}/{entry.source} declares no scene class {take.scene!r}"
            )
        else:
            try:
                tree = ast.parse(source.read_text(errors="ignore"), filename=str(source))
            except SyntaxError as error:
                problems.append(f"{take.name}: {take.directory}/{entry.source}: syntax error: {error}")
            else:
                if not calls_apply_scene_export(tree, take.scene):
                    problems.append(
                        f"{take.name}: {take.directory}/{entry.source} does not call"
                        f" apply_scene_export(..., {take.scene!r})"
                    )
        output_path = (directory / entry.output).resolve()
        problems.extend(_params_problems(f"{take.name} delivery", entry.delivery, entry.output))
        if entry.preview is not None:
            problems.extend(_params_problems(f"{take.name} preview", entry.preview, None))
        if entry.preview_env is not None and not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", entry.preview_env):
            problems.append(f"{take.name}: invalid preview_env {entry.preview_env!r}")
        if output_path in outputs:
            problems.append(
                f"duplicate output {entry.output!r}: {outputs[output_path]} and {take.name}"
            )
        else:
            outputs[output_path] = take.name
    return problems


def check_coverage(takes, root: Path) -> list[str]:
    """Every active scene class registered exactly once, and nothing twice."""
    root = Path(root).resolve()  # /var vs /private/var must not break relative_to
    problems = []
    coverage: dict[tuple[Path, str], int] = {}
    for take in takes:
        key = ((root / take.directory).resolve(), take.scene)
        coverage[key] = coverage.get(key, 0) + 1
    for (directory, name), count in coverage.items():
        if count > 1:
            problems.append(f"{directory.relative_to(root)}::{name} is registered {count} times")
    for path in active_modules(root):
        for name in scene_classes(path):
            key = (path.resolve().parent, name)
            if key not in coverage:
                problems.append(f"unregistered scene {path.relative_to(root)}::{name}")
    return problems


def _call_name(func: ast.AST) -> str:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def calls_apply_scene_export(tree: ast.Module, scene: str) -> bool:
    """True when the module calls ``apply_scene_export`` with ``scene`` as a string literal."""
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or _call_name(node.func) != "apply_scene_export":
            continue
        if any(isinstance(arg, ast.Constant) and arg.value == scene for arg in node.args):
            return True
    return False


def _config_pins(tree: ast.Module) -> list[str]:
    """Direct assignments to export-config attributes anywhere in the module."""
    found: list[str] = []
    for stmt in ast.walk(tree):
        if isinstance(stmt, ast.Assign):
            targets = list(stmt.targets)
        elif isinstance(stmt, (ast.AnnAssign, ast.AugAssign)):
            targets = [stmt.target]
        else:
            continue
        for target in targets:
            for node in ast.walk(target):
                if (
                    isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Name)
                    and node.value.id == "config"
                    and node.attr in PINNED_ATTRS
                ):
                    found.append(node.attr)
    return found


def check_scene_pins(root: Path) -> list[str]:
    """No scene module may assign export config attributes directly (any scope)."""
    root = Path(root).resolve()
    problems = []
    for path in active_modules(root):
        try:
            tree = ast.parse(path.read_text(errors="ignore"), filename=str(path))
        except SyntaxError as error:
            problems.append(f"{path.relative_to(root)}: syntax error: {error}")
            continue
        pins = _config_pins(tree)
        if pins:
            problems.append(
                f"{path.relative_to(root)} assigns config.{'/config.'.join(dict.fromkeys(pins))}"
                " directly; move export params to export.py + apply_scene_export"
            )
    return problems


def main(argv: list[str] | None = None) -> int:
    root = ROOT
    takes = load_takes(root / "tools" / "render_takes.py")
    problems = check_takes(takes, root) + check_coverage(takes, root) + check_scene_pins(root)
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
