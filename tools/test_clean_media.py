"""Tests for tools/clean_media.py."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import clean_media


def build_tree(root: Path) -> None:
    (root / "achieve" / "media" / "old").mkdir(parents=True)
    (root / "achieve" / "media" / "old" / "keep.bin").write_bytes(b"achieve")
    (root / "scene" / "media" / "videos").mkdir(parents=True)
    (root / "scene" / "media" / "videos" / "final.mp4").write_bytes(b"final")
    partial = root / "scene" / "media" / "videos" / "partial_movie_files" / "S"
    partial.mkdir(parents=True)
    (partial / "seg.mp4").write_bytes(b"seg")
    tag = root / "scene" / "media" / "tag-20260101"
    (tag / "logs").mkdir(parents=True)
    (tag / "logs" / "render.txt").write_text("log")
    (tag / "verification.json").write_text("{}")
    (tag / "pair.framemd5").write_text("md5")
    (tag / "cache.bin").write_bytes(b"12345")
    (tag / "clip.mkv").write_bytes(b"mkv")


def test_discover_excludes_protected_paths_and_evidence(tmp_path):
    root = tmp_path / "repo"
    build_tree(root)
    candidates = clean_media.discover(root)
    relpaths = [str(candidate.relpath) for candidate in candidates]
    assert not any("achieve" in relpath for relpath in relpaths)
    assert not any(relpath.endswith("final.mp4") for relpath in relpaths)
    assert "scene/media/videos/partial_movie_files" in relpaths
    assert "scene/media/tag-20260101" in relpaths
    tag_files = sorted(
        str(file_rel)
        for candidate in candidates
        if str(candidate.relpath) == "scene/media/tag-20260101"
        for file_rel, _ in candidate.files
    )
    assert tag_files == [
        "scene/media/tag-20260101/cache.bin",
        "scene/media/tag-20260101/clip.mkv",
    ]


def test_apply_moves_files_and_writes_manifest(tmp_path):
    root = tmp_path / "repo"
    build_tree(root)
    archive = tmp_path / "archive"
    manifest = archive / "manifest.csv"
    candidates = clean_media.discover(root)
    assert clean_media.apply(candidates, root, archive, manifest) == 0
    assert (root / "scene" / "media" / "videos" / "final.mp4").read_bytes() == b"final"
    assert (root / "scene" / "media" / "tag-20260101" / "verification.json").exists()
    assert (root / "scene" / "media" / "tag-20260101" / "logs" / "render.txt").exists()
    assert (root / "scene" / "media" / "tag-20260101" / "pair.framemd5").exists()
    assert not (root / "scene" / "media" / "tag-20260101" / "cache.bin").exists()
    assert (archive / "scene" / "media" / "tag-20260101" / "cache.bin").read_bytes() == b"12345"
    assert (archive / "scene" / "media" / "videos" / "partial_movie_files" / "S" / "seg.mp4").exists()
    assert (root / "achieve" / "media" / "old" / "keep.bin").exists()
    with manifest.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    moved = {row["orig_relpath"] for row in rows}
    assert "scene/media/tag-20260101/cache.bin" in moved
    assert "scene/media/videos/partial_movie_files/S/seg.mp4" in moved
    assert "scene/media/videos/final.mp4" not in moved
