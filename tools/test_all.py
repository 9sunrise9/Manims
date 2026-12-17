#!/usr/bin/env python3
"""Run every test directory in its own pytest process.

Per-scene ``manim.config`` is process-global, so tests from different scene
directories cannot share one pytest process.  This runner discovers
``test_*.py`` files that contain at least one ``def test_`` or ``class Test``,
groups them by parent directory, runs pytest once per directory with that
directory as cwd, and prints a summary table.  Test-named manual scripts with
no test definitions (for example
``Lie_bracket_four_step_motion/check_verifier_failure.py``) are skipped, so
their directory is not reported as a test group.

    python3 -B tools/test_all.py
    python3 -B tools/test_all.py --list
    python3 -B tools/test_all.py --dir phase_plane
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", "achieve", ".omp", "__pycache__", "media"}
TEST_DEF = re.compile(r"^\s*(?:async\s+)?def\s+test_|^\s*class\s+Test", re.MULTILINE)


def has_tests(path: Path) -> bool:
    """True when a test_*.py file defines a pytest test function or class."""
    return bool(TEST_DEF.search(path.read_text(errors="ignore")))


def discover(root: Path) -> list[Path]:
    directories = set()
    for path in root.rglob("test_*.py"):
        rel = path.relative_to(root)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        if not has_tests(path):
            continue
        directories.add(path.parent)
    return sorted(directories)


def run_group(directory: Path) -> tuple[bool, float]:
    start = time.monotonic()
    command = [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    result = subprocess.run(command, cwd=directory)
    return result.returncode == 0, time.monotonic() - start


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="print test directories and exit")
    parser.add_argument("--dir", metavar="SUBSTR", help="only run directories containing SUBSTR")
    args = parser.parse_args(argv)

    groups = discover(ROOT)
    if args.dir:
        groups = [d for d in groups if args.dir in str(d.relative_to(ROOT))]
    if args.list:
        for directory in groups:
            print(directory.relative_to(ROOT))
        return 0
    if not groups:
        print("no test directories found")
        return 1

    results: list[tuple[str, bool, float]] = []
    for directory in groups:
        rel = str(directory.relative_to(ROOT))
        print(f"\n=== {rel} ===", flush=True)
        passed, seconds = run_group(directory)
        results.append((rel, passed, seconds))

    width = max(len(rel) for rel, _, _ in results)
    print("\n=== summary ===")
    print(f"{'directory':<{width}}  result  duration")
    for rel, passed, seconds in results:
        print(f"{rel:<{width}}  {'PASS' if passed else 'FAIL':<6}  {seconds:6.1f}s")
    failed = [rel for rel, passed, _ in results if not passed]
    print(f"\n{len(results) - len(failed)}/{len(results)} groups passed")
    if failed:
        print("failed: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
