"""Tests for utils.find_spec uniqueness rules."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils


def test_find_spec_unique_exact_frame_match():
    spec = utils.find_spec("delivery", (1920, 1080), 30, (14.222222222222221, 8.0))
    assert spec.key == "delivery/16:9"
    classic = utils.find_spec("delivery", (1440, 1080), 30, utils.FRAME_CLASSIC)
    assert classic.key == "delivery/4:3-classic"


def test_find_spec_multiple_legacy_matches_raise_value_error():
    with pytest.raises(ValueError) as error:
        utils.find_spec("delivery", (1440, 1080), 30, (4.8, 3.6))
    message = str(error.value)
    assert "legacy/tangent_bundle" in message
    assert "legacy/equilibrium_constant" in message
    assert "resolve_spec(key)" in message


def test_find_spec_frame_none_query_matches_unique_legacy_only():
    spec = utils.find_spec("delivery", (1920, 800), 15, None)
    assert spec.key == "legacy/gradient_descent"
    with pytest.raises(ValueError, match="ambiguous legacy"):
        utils.find_spec("delivery", (1440, 1080), 30, None)
    with pytest.raises(ValueError, match="no spec matches"):
        utils.find_spec("delivery", (1920, 1080), 30, None)
