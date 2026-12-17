#!/usr/bin/env python3
"""Regression test: the media verifier must fail visibly on a missing video."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def test_verify_reports_failure_for_missing_video() -> None:
    missing_video = HERE / "definitely-missing.mp4"
    result = subprocess.run(
        [sys.executable, str(HERE / "verify_lie_bracket_four_step_motion.py"), "--video", str(missing_video)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert "VERIFICATION FAILED" in result.stdout, result.stdout
    assert "Traceback" not in result.stderr, result.stderr
    assert "FAIL" in result.stdout, result.stdout
    assert "ALL CHECKS PASSED" not in result.stdout, result.stdout
