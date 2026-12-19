#!/usr/bin/env python3
"""Fail when a manim quality flag targets a scene that overwrites it on import.

Manim parses ``-ql`` / ``-qh`` / ``--resolution`` / ``--fps`` before it imports
the scene. A module assignment to ``config.pixel_width``, ``config.pixel_height``,
or ``config.frame_rate`` then replaces those values. On 2026-10-24,
``manim -qh`` for LyapunovLevelSurface3D wrote a file byte-identical to the
previous 1440x1080 deliverable (LYAP3D-20261024-HD).

Delete the flag. The scene's assignment is the output size. An assignment
kept under ``if not resolution_requested():`` still overwrites flags that
function does not check. ``pendulum/pendulum.py`` checks ``-q``, ``--quality``,
and ``--fps``, and still overwrites ``-r`` / ``--resolution``.

A module-level call to ``apply_scene_export(...)`` or ``apply_export(...)``
(from ``utils``) is treated the same way: it sets pixel_width/pixel_height/
frame_rate from the scene's ``export.py`` after manim parsed the flags.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

PINNED_FIELDS = frozenset({"pixel_width", "pixel_height", "frame_rate"})
SKIP_DIRS = frozenset({".git", "media", "partial_movie_files", "__pycache__", ".venv", ".venvs"})
ARCHIVE_FILES = frozenset({"PROGRESS.md", "DESIGN_NOTES.md"})
COMMAND_SUFFIXES = frozenset({".py", ".md", ".sh", ".txt"})
SELF_TEST = "test_check_pinned_scene_quality_flag.py"

FLAG = re.compile(
    r"-p?q(?:\s+['\"][lmhkp]['\"]|\s*[lmhkp]\b)"
    r"|--quality(?:\s+|=)\s*['\"]?[lmhkp]['\"]?"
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


def _resolution_call(test: ast.AST) -> tuple[bool, ast.Call] | None:
    """Return (negated, call) when ``test`` is ``[not] resolution_requested()``."""
    negated = False
    node: ast.AST = test
    while isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        negated = not negated
        node = node.operand
    if isinstance(node, ast.Call) and _call_name(node.func).endswith("resolution_requested"):
        return negated, node
    return None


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


def _contains_preview_signal(node: ast.AST) -> bool:
    for child in ast.walk(node):
        if isinstance(child, ast.Attribute) and child.attr == "environ":
            return True
        if isinstance(child, ast.Name) and PREVIEW_NAME.search(child.id):
            return True
    return False


def _preview_body_is_preview_only(test: ast.AST) -> bool | None:
    """True when the ``if`` body runs only with a preview env set.

    ``if PREVIEW`` and ``if not PREVIEW`` have opposite default paths.
    ``None`` means this test is not a preview condition.
    """
    count = 0
    node: ast.AST = test
    while isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        count += 1
        node = node.operand
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.NotEq):
        count += 1
    if not _contains_preview_signal(node):
        return None
    return count % 2 == 0


def _hidden_by_preview_if(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> bool:
    current: ast.AST | None = node
    while current in parents:
        parent = parents[current]
        if isinstance(parent, ast.If):
            body_is_preview = _preview_body_is_preview_only(parent.test)
            if body_is_preview is True and current in parent.body:
                return True
            if body_is_preview is False and current in parent.orelse:
                return True
        current = parent
    return False


def _suppressing_guard(
    node: ast.AST,
    parents: dict[ast.AST, ast.AST],
    funcs: dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]],
) -> frozenset[str] | None:
    """Flag kinds that skip this assignment, when it sits in the guard's false branch."""
    current: ast.AST | None = node
    while current in parents:
        parent = parents[current]
        if isinstance(parent, ast.If):
            parsed = _resolution_call(parent.test)
            if parsed is not None:
                negated, call = parsed
                in_body = current in parent.body
                runs_when_false = (negated and in_body) or (not negated and not in_body)
                if runs_when_false:
                    return _honored_kinds(funcs.get(_call_name(call.func), []))
                return None
        current = parent
    return None


def _honored_kinds(
    defs: list[ast.FunctionDef | ast.AsyncFunctionDef],
) -> frozenset[str]:
    kinds: set[str] = set()
    exact = {
        "--quality": "quality",
        "--fps": "fps",
        "--frame_rate": "frame_rate",
        "--pixel_width": "pixel_width",
        "--pixel_height": "pixel_height",
        "--resolution": "resolution",
        "-r": "resolution",
    }
    for func in defs:
        for node in ast.walk(func):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "startswith"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
                and node.args[0].value.startswith("-q")
            ):
                kinds.add("quality")
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if node.value in exact:
                    kinds.add(exact[node.value])
                elif node.value.startswith("-q"):
                    kinds.add("quality")
    return frozenset(kinds)


class _Policy:
    def __init__(self) -> None:
        self.always: set[str] = set()
        self.unless: list[tuple[set[str], frozenset[str]]] = []

    def pins_something(self) -> bool:
        return bool(self.always) or any(fields for fields, _honored in self.unless)


def _function_index(
    tree: ast.AST,
) -> dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]]:
    funcs: dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]] = {}

    def add(nodes: list[ast.stmt]) -> None:
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs.setdefault(node.name, []).append(node)
            elif isinstance(node, ast.ClassDef):
                add(node.body)

    add(tree.body)
    return funcs


def _executed_assignments(tree: ast.AST, funcs: dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]]) -> list[ast.AST]:
    found: list[ast.AST] = []
    seen: set[int] = set()

    def visit_block(body: list[ast.stmt]) -> None:
        for stmt in body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            visit_node(stmt)

    def visit_node(node: ast.AST) -> None:
        for sub in ast.walk(node):
            if isinstance(sub, (ast.Assign, ast.AnnAssign)):
                found.append(sub)
            if not isinstance(sub, ast.Call):
                continue
            for func in funcs.get(_call_name(sub.func), []):
                if id(func) in seen:
                    continue
                seen.add(id(func))
                visit_block(func.body)

    visit_block(tree.body)
    for func_list in funcs.values():
        for func in func_list:
            if func.name not in {"__init__", "construct"} or id(func) in seen:
                continue
            seen.add(id(func))
            visit_block(func.body)
    return found


def _assignment_targets(node: ast.AST) -> list[ast.AST]:
    if isinstance(node, ast.Assign):
        return list(node.targets)
    if isinstance(node, ast.AnnAssign) and node.target is not None:
        return [node.target]
    return []


def _policy_from_source(source: str) -> _Policy:
    policy = _Policy()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return policy
    parents = _parents(tree)
    funcs = _function_index(tree)
    for node in _executed_assignments(tree, funcs):
        fields: set[str] = set()
        for target in _assignment_targets(node):
            fields |= _config_fields(target)
        if not fields or _hidden_by_preview_if(node, parents):
            continue
        honored = _suppressing_guard(node, parents, funcs)
        if honored is None:
            policy.always |= fields
        else:
            policy.unless.append((fields, honored))
    for node in _module_export_calls(tree):
        fields = set(PINNED_FIELDS)
        honored = _suppressing_guard(node, parents, funcs)
        if honored is None:
            policy.always |= fields
        else:
            policy.unless.append((fields, honored))
    return policy


def _module_export_calls(tree: ast.AST) -> list[ast.Call]:
    """Module-level (or import-guarded) calls to apply_scene_export/apply_export."""
    found: list[ast.Call] = []

    def visit(body: list[ast.stmt]) -> None:
        for stmt in body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                if _call_name(stmt.value.func) in {"apply_scene_export", "apply_export"}:
                    found.append(stmt.value)
            elif isinstance(stmt, ast.If):
                visit(stmt.body)
                visit(stmt.orelse)
            elif isinstance(stmt, (ast.With, ast.Try)):
                for child in ast.iter_child_nodes(stmt):
                    if isinstance(child, ast.stmt):
                        visit([child])
                    elif isinstance(child, list):
                        visit([item for item in child if isinstance(item, ast.stmt)])
            elif isinstance(stmt, (ast.For, ast.While)):
                visit(stmt.body)
                visit(stmt.orelse)

    visit(tree.body)
    return found


def scene_policies(root: Path) -> dict[str, _Policy]:
    policies: dict[str, _Policy] = {}
    for path in root.rglob("*.py"):
        if _skip_dir(path) or _is_test_module(path) or path.name == Path(__file__).name:
            continue
        policy = _policy_from_source(path.read_text(encoding="utf-8"))
        if policy.pins_something():
            policies[path.name] = policy
    return policies


def _bare_flag(flag: str) -> str:
    return flag.lower().replace("'", "").replace('"', "").strip()


def _fields_for_flag(flag: str) -> set[str]:
    token = _bare_flag(flag)
    if token.startswith("--fps") or token.startswith("--frame_rate"):
        return {"frame_rate"}
    if (
        token.startswith("--resolution")
        or token.startswith("--pixel_")
        or re.match(r"-r(?:\s+|=)?\d", token)
    ):
        return {"pixel_width", "pixel_height"}
    return set(PINNED_FIELDS)


def _flag_kind(flag: str) -> str:
    token = _bare_flag(flag)
    if token.startswith("--fps"):
        return "fps"
    if token.startswith("--frame_rate"):
        return "frame_rate"
    if token.startswith("--pixel_width"):
        return "pixel_width"
    if token.startswith("--pixel_height"):
        return "pixel_height"
    if token.startswith("--resolution") or re.match(r"-r(?:\s+|=)?\d", token):
        return "resolution"
    if token.startswith("-p"):
        return "preview_quality"
    if token.startswith("--quality") or token.startswith("-q"):
        return "quality"
    return "other"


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


def _shell_commands(line: str) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    index = 0
    while index < len(line):
        char = line[index]
        if quote is not None:
            buf.append(char)
            if char == quote:
                quote = None
            index += 1
            continue
        if char in "'\"":
            quote = char
            buf.append(char)
            index += 1
            continue
        if char == ";" or line.startswith("&&", index) or line.startswith("||", index):
            parts.append("".join(buf))
            buf = []
            index += 1 if char == ";" else 2
            continue
        buf.append(char)
        index += 1
    parts.append("".join(buf))
    return [part for part in parts if part.strip()]


def _overwritten_fields(policy: _Policy, flags: list[str]) -> set[str]:
    fields = set(policy.always)
    kinds = {_flag_kind(flag) for flag in flags}
    for assigned, honored in policy.unless:
        if kinds.isdisjoint(honored):
            fields |= assigned
    return fields


def scan(root: Path) -> list[str]:
    policies = scene_policies(root)
    if not policies:
        return []
    errors: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in COMMAND_SUFFIXES:
            continue
        if _skip_dir(path) or path.name == SELF_TEST:
            continue
        if path.parent == root and path.name in ARCHIVE_FILES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in _joined_lines(text):
            if MANIM.search(line) is None:
                continue
            for command in _shell_commands(line):
                if MANIM.search(command) is None:
                    continue
                flags = [match.group(0).strip() for match in FLAG.finditer(command)]
                if not flags:
                    continue
                for name, policy in policies.items():
                    if re.search(rf"(?<![\w.]){re.escape(name)}(?![\w])", command) is None:
                        continue
                    overwritten = _overwritten_fields(policy, flags)
                    # A quality preset also sets frame rate. Delete it only when
                    # every field it sets is overwritten, so a pixel-only pin
                    # does not drop a frame rate the preset still applies.
                    swallowed = [
                        flag
                        for flag in flags
                        if _fields_for_flag(flag) <= overwritten
                    ]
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
    pinned = sum(1 for policy in scene_policies(root).values() if policy.pins_something())
    print(f"ok: {pinned} pinned scenes, no manim quality flag targets them")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
