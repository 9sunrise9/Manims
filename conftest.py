"""Reject one pytest run that collects tests from two scene directories.

Per-scene ``manim.config`` is process-global, so collecting tests from two
directories in one process lets whichever module imports first contaminate the
other.  Run ``python3 -B tools/test_all.py`` to run every directory in its own
process; a single scene directory still works.
"""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / "tools"


def pytest_collection_finish(session):
    directories = set()
    for item in session.items:
        path = Path(item.path).resolve()
        if path.is_relative_to(TOOLS):
            continue
        directories.add(path.parent)
    if len(directories) > 1:
        shown = ", ".join(sorted(str(d.relative_to(ROOT)) for d in directories))
        raise pytest.UsageError(
            f"collected tests from multiple directories ({shown}); per-scene manim.config "
            "is process-global, so run `python3 -B tools/test_all.py` or one directory per run"
        )
