#!/usr/bin/env python3
"""Fail when a manim quality flag targets a scene that overwrites it on import.

Manim parses ``-ql`` / ``-qh`` / ``--resolution`` / ``--fps`` before it imports
the scene. A module assignment to ``config.pixel_width``, ``config.pixel_height``,
or ``config.frame_rate`` then replaces those values. On 2026-10-24,
``manim -qh`` for LyapunovLevelSurface3D wrote a file byte-identical to the
previous 1440x1080 deliverable (LYAP3D-20261024-HD).

Delete the flag. The scene's assignment is the output size. An assignment
kept only under ``if not <name ending in resolution_requested>():`` may keep
an explicit flag; see ``pendulum/pendulum.py``.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

PINNED_FIELDS = frozenset({"pixel_width", "pixel_height", "frame_rate"})
SKIP_DIRS = frozenset({".git", "media", "partial_movie_files", "__pycache__", ".venv", ".venvs"})
COMMAND_SUFFIXES = frozenset({".py", ".md", ".sh", ".txt"})
SELF_TEST = "test_check_pinned_scene_quality_flag.py"

FLAG = re.compile(
    r"-p?q\s*[lmhkp]\b"
    r"|--quality(?:\s+|=)[lmhkp]\b"
    r"|--resolution\b"
    r"|(?:^|\s)-r(?:\s+|=)?\d+\s*,\s*\d+"
    r"|--pixel_width\b"
    r"|--pixel_height\b"
    r"|--frame_rate\b"
    r"|--fps\b",
    re.IGNORECASE,
)
MANIM = re.compile(r"\bmanim(?:-slides)?\b", re.IGNORECASE)
PREVIEW_NAME = re.compile(r"PREVIEW|SMOKE")


def _skip_dir(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def _is_test_module(path: Path) -> bool:
    name = path.name
    return name.startswith("test_") or name.endswith("_test.py") or name == SELF_TEST


def _call_name(func: ast.AST) -> str:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _test_calls_resolution_requested(test: ast.AST) -> bool:
    for node in ast.walk(test):
        if isinstance(node, ast.Call) and _call_name(node.func).endswith("resolution_requested"):
            return True
    return False


def _config_fields(target: ast.AST) -> set[str]:
    if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name):
        if target.value.id == "config" and target.attr in PINNED_FIELDS:
            return {target.attr}
    if isinstance(target, (ast.Tuple, ast.List)):
        fields: set[str] = set()
        for elt in target.elts:
            fields |= _config_fields(elt)
        return fields
    return set()


def _parents(tree: ast.AST) -> dict[ast.AST, ast.AST]:
    parents: dict[ast.AST, ast.AST] = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    return parents


def _under_cli_guard(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> bool:
    current: ast.AST | None = node
    while current in parents:
        current = parents[current]
        if isinstance(current, ast.If) and _test_calls_resolution_requested(current.test):
            return True
    return False


def _is_preview_if(node: ast.If) -> bool:
    for child in ast.walk(node.test):
        if isinstance(child, ast.Attribute) and child.attr == "environ":
            return True
        if isinstance(child, ast.Name) and PREVIEW_NAME.search(child.id):
            return True
    return False


def _hidden_by_preview_if(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> bool:
    current: ast.AST | None = node
    while current in parents:
        parent = parents[current]
        if isinstance(parent, ast.If) and _is_preview_if(parent) and current in parent.body:
            return True
        current = parent
    return False


def default_pinned_fields(source: str) -> set[str]:
    """Fields assigned on the import path that runs when no preview env is set.

    An assignment kept under ``if not ...resolution_requested():`` is omitted:
    an explicit manim flag wins there. An assignment that runs only inside a
    preview-env branch is omitted: the default render still honors the flag.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    parents = _parents(tree)
    fields: set[str] = set()
    for node in ast.walk(tree):
        targets: list[ast.AST] = []
        if isinstance(node, ast.Assign):
            targets = list(node.targets)
        elif isinstance(node, ast.AnnAssign) and node.target is not None:
            targets = [node.target]
        else:
            continue
        if _under_cli_guard(node, parents) or _hidden_by_preview_if(node, parents):
            continue
        for target in targets:
            fields |= _config_fields(target)
    return fields


def hard_pinned_scenes(root: Path) -> dict[str, set[str]]:
    pinned: dict[str, set[str]] = {}
    for path in root.rglob("*.py"):
        if _skip_dir(path) or _is_test_module(path) or path.name == Path(__file__).name:
            continue
        fields = default_pinned_fields(path.read_text(encoding="utf-8"))
        if fields:
            pinned[path.name] = fields
    return pinned


def _fields_for_flag(flag: str) -> set[str]:
    token = flag.lower()
    if token.startswith("--fps") or token.startswith("--frame_rate"):
        return {"frame_rate"}
    if (
        token.startswith("--resolution")
        or token.startswith("--pixel_")
        or re.match(r"-r(?:\s+|=)?\d", token)
    ):
        return {"pixel_width", "pixel_height"}
    return set(PINNED_FIELDS)


def _joined_lines(text: str) -> list[tuple[int, str]]:
    joined: list[tuple[int, str]] = []
    buffer = ""
    start = 1
    for number, line in enumerate(text.splitlines(), 1):
        if not buffer:
            start = number
        piece = line.rstrip()
        if piece.endswith("\\"):
            buffer += piece[:-1] + " "
            continue
        buffer += line
        joined.append((start, buffer))
        buffer = ""
    if buffer:
        joined.append((start, buffer))
    return joined


def scan(root: Path) -> list[str]:
    pinned = hard_pinned_scenes(root)
    if not pinned:
        return []
    errors: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in COMMAND_SUFFIXES:
            continue
        if _skip_dir(path) or path.name == SELF_TEST:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in _joined_lines(text):
            if MANIM.search(line) is None:
                continue
            flags = [match.group(0).strip() for match in FLAG.finditer(line)]
            if not flags:
                continue
            for name, fields in pinned.items():
                if re.search(rf"(?<![\w.]){re.escape(name)}(?![\w])", line) is None:
                    continue
                swallowed = [flag for flag in flags if _fields_for_flag(flag) & fields]
                if not swallowed:
                    continue
                shown = ", ".join(swallowed)
                errors.append(
                    f"{path}:{number}: delete {shown} from this command. "
                    f"{name} assigns those config fields after manim parses flags, so the "
                    "flag does not select the output. On 2026-10-24, manim -qh for "
                    "LyapunovLevelSurface3D wrote the previous 1440x1080 file unchanged "
                    "(LYAP3D-20261024-HD)."
                )
    return errors


def main(argv: list[str] | None = None) -> int:
    root = Path(argv[1]).resolve() if argv and len(argv) > 1 else Path(__file__).resolve().parents[1]
    errors = scan(root)
    if errors:
        print("\n".join(errors))
        print(f"{len(errors)} pinned-scene quality flag(s)")
        return 1
    print(f"ok: {len(hard_pinned_scenes(root))} pinned scenes, no manim quality flag targets them")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
