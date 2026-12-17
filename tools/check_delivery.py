#!/usr/bin/env python3
"""Check one delivered MP4 against its registered render spec (read-only).

    python3 -B tools/check_delivery.py hysteresis/m01_hysteresis.mp4 --spec delivery/4:3-wide --decode
    python3 -B tools/check_delivery.py phase_plane/m02_phase_plane.mp4 --expect 1440x1080@30 --decode
    python3 -B tools/check_delivery.py feedback_linearization_warp/feedback_linearization_warp.mp4 --spec delivery/16:9 --readme-block

``PATH`` may be a file or a directory holding exactly one top-level mp4.  The
default check is width, height and frame rate against ``--spec`` (a registry key
from ``utils.SPECS``) or ``--expect WxH@fps``, which are mutually exclusive;
``--decode`` adds a full ``ffmpeg -xerror`` decode, and ``--readme-block`` prints
the SCENE.md table row.

Only the encoded facts are checked: width, height and frame rate.  ``Spec.frame``
is a scene-unit contract (the Manim frame the scene draws in); an encoded file
does not carry it and it cannot be recovered from the video, so this tool does
not pretend to verify it.  ``legacy/*`` specs keep ``frame=None`` (scene-owned),
so only their pixels and fps are registered.  Assert the contract by passing
``--spec KEY``, which pins the registry entry the pixels and fps belong to; when
several keys share that entry's pixels and fps the tool prints a WARN naming
them, because the file cannot tell those entries apart either.

Exit code 0 means every requested check passed, 1 means a mismatch, a decode
failure or no determinable file.  Nothing is written.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils


def find_movie(path: Path) -> Path:
    """The file itself, or the single top-level mp4 inside a directory."""
    if not path.is_dir():
        return path
    found = sorted(p for p in path.iterdir() if p.is_file() and p.suffix.lower() == ".mp4")
    if len(found) != 1:
        listing = "\n".join(f"  {p.name}" for p in found) or "  (none)"
        raise ValueError(f"{path}: expected one top-level mp4, found {len(found)}:\n{listing}")
    return found[0]


def parse_expect(text: str) -> tuple[tuple[int, int], int]:
    """``WxH@fps`` -> ((W, H), fps)."""
    size, _, fps = text.lower().partition("@")
    width, _, height = size.partition("x")
    return (int(width), int(height)), int(fps)


def video_stream(probe: dict) -> dict:
    for stream in probe.get("streams", ()):
        if stream.get("codec_type") == "video":
            return stream
    raise ValueError("no video stream")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fps_text(fps: Fraction) -> str:
    return str(fps.numerator) if fps.denominator == 1 else f"{float(fps):.3f}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=(
            "Checks width, height and frame rate only: Spec.frame is a scene-unit contract"
            " (None for legacy/* specs) that the encoded file does not carry, so assert it"
            " with --spec KEY."
        ),
    )
    parser.add_argument("path", help="mp4 file, or a directory with one top-level mp4")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--spec", help="registered spec key, e.g. delivery/4:3-wide")
    target.add_argument("--expect", help="explicit WxH@fps when the spec is not registered")
    parser.add_argument("--role", choices=("delivery", "preview"), help="expected spec role")
    parser.add_argument("--decode", action="store_true", help="decode the whole file (ffmpeg -xerror)")
    parser.add_argument("--readme-block", action="store_true", help="print the SCENE.md table row")
    args = parser.parse_args(argv)

    try:
        movie = find_movie(Path(args.path))
    except (OSError, ValueError) as error:
        print(f"FAIL {error}")
        return 1
    if not movie.is_file():
        print(f"FAIL no such file: {movie}")
        return 1

    spec = None
    if args.spec:
        try:
            spec = film_utils.resolve_spec(args.spec)
        except KeyError as error:
            print(f"FAIL {error}")
            return 1
        if args.role and spec.role != args.role:
            print(f"FAIL spec {spec.key} is {spec.role}, not {args.role}")
            return 1
    try:
        want_pixels, want_fps = (spec.pixels, spec.fps) if spec else parse_expect(args.expect)
    except (TypeError, ValueError):
        print(f"FAIL --expect wants WxH@fps, got {args.expect!r}")
        return 1

    try:
        probe = film_utils.ffprobe(movie)
        stream = video_stream(probe)
    except (subprocess.CalledProcessError, ValueError) as error:
        print(f"FAIL {movie}: {error}")
        return 1

    pixels = (int(stream["width"]), int(stream["height"]))
    fps = Fraction(stream["r_frame_rate"])
    ok = pixels == tuple(want_pixels) and fps == Fraction(want_fps)
    label = spec.key if spec else f"{want_pixels[0]}x{want_pixels[1]}@{want_fps}"
    verdict = "OK  " if ok else "FAIL"
    print(f"{verdict} {movie}  {pixels[0]}x{pixels[1]} @ {fps_text(fps)} fps  (spec {label})")

    if spec is not None:
        twins = [
            other.key for other in film_utils.SPECS
            if (other.role, other.pixels, other.fps) == (spec.role, spec.pixels, spec.fps)
        ]
        if len(twins) > 1:
            print(
                f"WARN {len(twins)} specs share {spec.pixels[0]}x{spec.pixels[1]}@{spec.fps}"
                f" ({', '.join(twins)}); Spec.frame is not carried by the file"
            )

    if args.decode:
        result = subprocess.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(movie), "-f", "null", "-"],
            capture_output=True, text=True,
        )
        if result.returncode:
            print(f"FAIL decode {movie}\n{result.stderr.strip()}")
            ok = False
        else:
            print("OK   decode")

    if args.readme_block:
        role = args.role or (spec.role if spec else "delivery")
        frames = stream.get("nb_frames") or "-"
        duration = float(probe["format"]["duration"])
        print(
            f"| {role} | {pixels[0]}x{pixels[1]} | {fps_text(fps)} fps | {frames} |"
            f" {duration:.3f} | `{sha256_of(movie)[:16]}…` |"
        )

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())