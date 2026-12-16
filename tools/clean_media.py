#!/usr/bin/env python3
"""List or archive regenerable Manim media caches.

Dry run is the default and prints every candidate with its movable size:

    python3 -B tools/clean_media.py
    python3 -B tools/clean_media.py --apply --manifest ../Manims-media-archive/manifest.csv

Candidates are ``partial_movie_files`` directories, ``*.mkv`` files, and
immediate subdirectories of any ``media`` directory except ``media/videos``
(for example ``media/Tex``, ``media/run-*`` or ``media/unified-*``).
``achieve/`` is never scanned.  Evidence files are kept in place: everything
under a ``logs`` directory, ``*.framemd5`` and ``verification.json``.  The tool
refuses to move any ``media/videos/**/*.mp4`` deliverable (partial-movie
segments inside ``partial_movie_files`` are the one exception) and refuses
anything under ``achieve``.

``--apply`` moves each movable file to the archive root preserving its
repository-relative path, and updates the CSV manifest (columns
``orig_relpath,bytes,sha256``, matching the existing archive manifest).  The
manifest path must be given explicitly; the archive root defaults to
``../Manims-media-archive`` beside the repository.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT.parent / "Manims-media-archive"
SKIP_DIRS = {".git", "achieve", ".omp", "__pycache__", ".pytest_cache"}
MANIFEST_FIELDS = ("orig_relpath", "bytes", "sha256")


@dataclass(frozen=True)
class Candidate:
    relpath: Path
    kind: str
    files: tuple[tuple[Path, int], ...]

    @property
    def bytes(self) -> int:
        return sum(size for _, size in self.files)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_kept(rel: Path) -> bool:
    """Evidence files that stay in the repository instead of moving."""
    return (
        "logs" in rel.parts
        or rel.name == "verification.json"
        or rel.name.endswith(".framemd5")
    )


def is_protected(rel: Path) -> bool:
    """Paths the tool must never move: achieve/ and media/videos deliverables."""
    if "achieve" in rel.parts:
        return True
    if "partial_movie_files" in rel.parts:
        return False
    parts = rel.parts
    for index in range(len(parts) - 1):
        if parts[index] == "media" and parts[index + 1] == "videos":
            return rel.suffix.lower() == ".mp4"
    return False


def movable_files(directory: Path, root: Path) -> list[tuple[Path, int]]:
    found = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if is_kept(rel) or is_protected(rel):
            continue
        found.append((rel, path.stat().st_size))
    return found


def discover(root: Path = ROOT) -> list[Candidate]:
    root = Path(root).resolve()
    candidates: list[Candidate] = []
    seen_dirs: set[Path] = set()
    seen_files: set[Path] = set()

    def covered(rel: Path) -> bool:
        return any(rel == parent or parent in rel.parents for parent in seen_dirs)

    def add_candidate(directory: Path, kind: str) -> None:
        rel = directory.relative_to(root)
        if covered(rel):
            return
        files = tuple(
            (file_rel, size)
            for file_rel, size in movable_files(directory, root)
            if file_rel not in seen_files
        )
        if not files:
            return
        seen_dirs.add(rel)
        for file_rel, _ in files:
            seen_files.add(file_rel)
        candidates.append(Candidate(rel, kind, files))

    for current, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in SKIP_DIRS)
        current_path = Path(current)
        if current_path.name == "partial_movie_files":
            add_candidate(current_path, "partial_movie_files")
            dirnames[:] = []
            continue
        if current_path.name == "media":
            for name in dirnames:
                child = current_path / name
                if name == "videos":
                    continue
                if name == "partial_movie_files":
                    add_candidate(child, "partial_movie_files")
                else:
                    add_candidate(child, "media-tag")
        for name in sorted(filenames):
            if not name.endswith(".mkv"):
                continue
            path = current_path / name
            rel = path.relative_to(root)
            if is_protected(rel) or is_kept(rel) or rel in seen_files:
                continue
            seen_files.add(rel)
            candidates.append(Candidate(rel, "mkv", ((rel, path.stat().st_size),)))

    candidates.sort(key=lambda candidate: str(candidate.relpath))
    return candidates


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


def print_dry_run(candidates: list[Candidate]) -> None:
    if not candidates:
        print("no archive candidates")
        return
    for candidate in candidates:
        print(
            f"{candidate.kind:20s} {str(candidate.relpath):70s}"
            f" {human_size(candidate.bytes):>10s}  ({len(candidate.files)} files)"
        )
    total = sum(candidate.bytes for candidate in candidates)
    print(f"\n{len(candidates)} candidates, {human_size(total)} total")


def load_manifest(path: Path) -> dict[str, tuple[str, str]]:
    rows: dict[str, tuple[str, str]] = {}
    if not path.is_file():
        return rows
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rel = row.get("orig_relpath") or row.get("path")
            if rel:
                rows[rel] = (row.get("bytes", ""), row.get("sha256", ""))
    return rows


def write_manifest(path: Path, rows: dict[str, tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(MANIFEST_FIELDS)
        for rel in sorted(rows):
            size, digest = rows[rel]
            writer.writerow((rel, size, digest))


def apply(candidates: list[Candidate], root: Path, archive_root: Path, manifest: Path) -> int:
    root = Path(root).resolve()
    archive_root = archive_root.resolve()
    rows = load_manifest(manifest)
    moved = 0
    for candidate in candidates:
        for rel, _ in candidate.files:
            source = root / rel
            if is_protected(rel) or is_kept(rel):
                print(f"FAIL refusing protected path {rel}")
                return 1
            if not source.is_file():
                continue
            destination = archive_root / rel
            if destination.exists():
                print(f"FAIL destination already exists: {destination}")
                return 1
            destination.parent.mkdir(parents=True, exist_ok=True)
            size = source.stat().st_size
            digest = sha256_of(source)
            shutil.move(str(source), str(destination))
            rows[str(rel)] = (str(size), digest)
            moved += 1
        # Remove emptied directories, keeping any directory that still holds evidence.
        directory = root / candidate.relpath
        if directory.is_dir():
            for child in sorted(directory.rglob("*"), reverse=True):
                if child.is_dir():
                    try:
                        child.rmdir()
                    except OSError:
                        pass
            try:
                directory.rmdir()
            except OSError:
                pass
    write_manifest(manifest, rows)
    print(f"moved {moved} files to {archive_root}; manifest {manifest} ({len(rows)} entries)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="list candidates (default)")
    parser.add_argument("--apply", action="store_true", help="move candidates to the archive")
    parser.add_argument("--manifest", type=Path, help="CSV manifest to update (required with --apply)")
    parser.add_argument("--archive-root", type=Path, default=DEFAULT_ARCHIVE,
                        help=f"archive root (default {DEFAULT_ARCHIVE})")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root to scan")
    args = parser.parse_args(argv)

    if args.apply and args.dry_run:
        parser.error("--apply and --dry-run are mutually exclusive")
    if args.apply and args.manifest is None:
        parser.error("--apply requires --manifest PATH")

    root = args.root.resolve()
    candidates = discover(root)
    if args.apply:
        return apply(candidates, root, args.archive_root, args.manifest)
    print_dry_run(candidates)
    return 0


if __name__ == "__main__":
    sys.exit(main())
