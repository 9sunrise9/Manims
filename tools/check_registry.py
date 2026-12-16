#!/usr/bin/env python3
"""Read-only consistency check for ``tools/render_takes.py`` (exit 0 = consistent).

    python3 -B tools/check_registry.py

Checks the take registry itself (unique names, existing sources that declare the
declared scene class, valid owner, resolvable spec keys, ``# spec:`` in a cfg
owner's ``manim.cfg``, and module-level ``config.pixel_width``/``pixel_height``/
``frame_rate`` literals for every ``legacy/*`` spec, read by AST without
importing scenes) and the coverage of the repository (every active scene class
is registered exactly once).  Problems are listed one per line and the exit code
is 1; a consistent tree prints the take/module/scene counts and exits 0.
Nothing is written.
"""
from __future__ import annotations

import ast
import importlib.util
import itertools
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
PIXEL_ATTRS = ("pixel_width", "pixel_height", "frame_rate")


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


def _expr_values(node: ast.AST, env: dict[str, list]) -> list:
    """Possible int/tuple values of one module-level expression, without running it."""
    if isinstance(node, ast.Constant):
        value = node.value
        return [value] if isinstance(value, int) and not isinstance(value, bool) else []
    if isinstance(node, ast.Name):
        return env.get(node.id, [])
    if isinstance(node, ast.Attribute):
        if isinstance(node.value, ast.Name) and node.value.id == "film_utils":
            value = getattr(film_utils, node.attr, None)
            if isinstance(value, int) and not isinstance(value, bool):
                return [value]
            if isinstance(value, tuple) and all(isinstance(v, int) for v in value):
                return [value]
        return []
    if isinstance(node, ast.Tuple):
        parts = [_expr_values(elt, env) for elt in node.elts]
        if not parts or any(not part for part in parts):
            return []
        return list(itertools.product(*parts))
    if isinstance(node, ast.IfExp):
        return _expr_values(node.body, env) + _expr_values(node.orelse, env)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return [-value for value in _expr_values(node.operand, env) if isinstance(value, int)]
    return []


def _config_attr(target: ast.AST) -> str | None:
    if (
        isinstance(target, ast.Attribute)
        and isinstance(target.value, ast.Name)
        and target.value.id == "config"
        and target.attr in PIXEL_ATTRS
    ):
        return target.attr
    return None


def _walk_module(statements, states: list[dict[str, int]], env: dict[str, list]):
    """Propagate module-level config pixel/fps assignments through simple branches."""
    states = [dict(state) for state in states]
    env = {name: list(values) for name, values in env.items()}
    for stmt in statements:
        if isinstance(stmt, ast.Assign):
            values = _expr_values(stmt.value, env)
            for target in stmt.targets:
                if isinstance(target, ast.Name):
                    if values:
                        env[target.id] = values
                elif isinstance(target, ast.Tuple):
                    if all(isinstance(elt, ast.Name) for elt in target.elts):
                        if values and all(isinstance(v, tuple) and len(v) == len(target.elts) for v in values):
                            for index, elt in enumerate(target.elts):
                                env[elt.id] = [v[index] for v in values]
                    elif all(_config_attr(elt) is not None for elt in target.elts):
                        attrs = [_config_attr(elt) for elt in target.elts]
                        if values and all(isinstance(v, tuple) and len(v) == len(attrs) for v in values):
                            expanded = []
                            for state in states:
                                for value in values:
                                    nxt = dict(state)
                                    for attr, item in zip(attrs, value):
                                        nxt[attr] = item
                                    expanded.append(nxt)
                            states = expanded
                else:
                    attr = _config_attr(target)
                    if attr is not None and values and all(isinstance(v, int) for v in values):
                        expanded = []
                        for state in states:
                            for value in values:
                                nxt = dict(state)
                                nxt[attr] = value
                                expanded.append(nxt)
                        states = expanded
        elif isinstance(stmt, ast.If):
            body_states, body_env = _walk_module(stmt.body, states, env)
            if stmt.orelse:
                else_states, else_env = _walk_module(stmt.orelse, states, env)
            else:
                else_states, else_env = [dict(state) for state in states], env
            states = body_states + else_states
            env = {
                name: list(dict.fromkeys(body_env.get(name, []) + else_env.get(name, [])))
                for name in set(body_env) | set(else_env)
            }
    return states, env


def scene_pixel_profiles(source: Path) -> list[dict[str, int]]:
    """Non-empty module-level config pixel/fps states pinned by a scene source."""
    tree = ast.parse(source.read_text(errors="ignore"), filename=str(source))
    states, _ = _walk_module(tree.body, [{}], {})
    unique: list[dict[str, int]] = []
    for state in states:
        if state and state not in unique:
            unique.append(state)
    return unique


def check_legacy_pins(takes, root: Path) -> list[str]:
    """Legacy specs must agree with the scene's module-level pixel/fps literals.

    A scene that pins nothing (CLI- or cfg-owned, e.g. stable_node/unstable_node
    or equilibrium_constant's cfg delivery) is skipped explicitly; a partially
    pinned scene (gradient_descent pins pixels, ``-ql`` supplies 15 fps) must
    match every key it pins, and the unpinned key must be covered by CLI args or
    cfg ownership.
    """
    root = Path(root).resolve()
    problems = []
    for take in takes:
        source = take_source(take, root)
        if not source.is_file():
            continue
        profiles = scene_pixel_profiles(source)
        for attribute in ("spec", "preview_spec"):
            key = getattr(take, attribute)
            if key is None or not key.startswith("legacy/"):
                continue
            if take.owner == "cfg" and attribute == "spec":
                continue
            try:
                spec = film_utils.resolve_spec(key)
            except KeyError:
                continue
            want = {
                "pixel_width": spec.pixels[0],
                "pixel_height": spec.pixels[1],
                "frame_rate": spec.fps,
            }
            extra = take.preview_args if attribute == "preview_spec" and take.preview_args is not None else take.args
            cli_or_cfg = take.owner in ("cfg", "flags") or bool(extra)
            if not profiles:
                if not cli_or_cfg:
                    problems.append(
                        f"{take.name}: {source.relative_to(root)} pins no pixel/fps literals"
                        f" for {key} and the take has no cfg/flags"
                    )
                continue
            matching = [profile for profile in profiles if all(want[k] == v for k, v in profile.items())]
            if not matching:
                problems.append(
                    f"{take.name}: {source.relative_to(root)} pinned pixel/fps literals"
                    f" {profiles} do not match {key} ({spec.pixels[0]}x{spec.pixels[1]}@{spec.fps})"
                )
                continue
            missing = set(want) - set(matching[0])
            if missing and not cli_or_cfg:
                problems.append(
                    f"{take.name}: {source.relative_to(root)} does not pin {sorted(missing)}"
                    f" for {key} and the take has no cfg/flags"
                )
    return problems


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
    problems = check_takes(takes, root) + check_coverage(takes, root) + check_legacy_pins(takes, root)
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