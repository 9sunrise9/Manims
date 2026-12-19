#!/usr/bin/env python3
"""Check one delivered MP4 against its export declaration (read-only).

    python3 -B tools/check_delivery.py hysteresis/m01_hysteresis.mp4 --export hysteresis/export.py --scene M01Hysteresis --decode
    python3 -B tools/check_delivery.py phase_plane/m02_phase_plane.mp4 --expect 1440x1080@30 --decode
    python3 -B tools/check_delivery.py feedback_linearization_warp/feedback_linearization_warp.mp4 --export feedback_linearization_warp/export.py --scene FeedbackLinearizationWarp --readme-block

``PATH`` may be a file or a directory holding exactly one top-level mp4.  The
default check is width, height and frame rate against ``--export``/``--scene``
(the scene's ``SceneExport`` entry, delivery params by default or preview params
with ``--preview``) or ``--expect WxH@fps``, which are mutually exclusive;
``--decode`` adds a full ``ffmpeg -xerror`` decode, and ``--readme-block`` prints
the SCENE.md table row.

Only the encoded facts are checked: width, height and frame rate.  The frame is
a scene-unit contract (the Manim frame the scene draws in); an encoded file does
not carry it and it cannot be recovered from the video, so this tool does not
pretend to verify it.  Assert the contract by passing ``--export``/``--scene``,
which pins the declaration the pixels and fps belong to.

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
            "Checks width, height and frame rate only: the scene frame is a scene-unit contract"
            " that the encoded file does not carry, so assert it with --export/--scene."
        ),
    )
    parser.add_argument("path", help="mp4 file, or a directory with one top-level mp4")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--expect", help="explicit WxH@fps")
    target.add_argument("--export", help="path to the scene directory's export.py")
    parser.add_argument("--scene", help="scene class name registered in --export's EXPORTS")
    parser.add_argument("--preview", action="store_true", help="check against the preview params instead of delivery")
    parser.add_argument("--decode", action="store_true", help="decode the whole file (ffmpeg -xerror)")
    parser.add_argument("--readme-block", action="store_true", help="print the SCENE.md table row")
    args = parser.parse_args(argv)

    if args.export and not args.scene:
        print("FAIL --export needs --scene")
        return 1
    if args.scene and not args.export:
        print("FAIL --scene needs --export")
        return 1
    if args.preview and not args.export:
        print("FAIL --preview needs --export/--scene")
        return 1

    try:
        movie = find_movie(Path(args.path))
    except (OSError, ValueError) as error:
        print(f"FAIL {error}")
        return 1
    if not movie.is_file():
        print(f"FAIL no such file: {movie}")
        return 1

    label = None
    role = "preview" if args.preview else "delivery"
    try:
        if args.export:
            entry = film_utils.load_export(Path(args.export))[args.scene]
            params = entry.preview if args.preview else entry.delivery
            if params is None:
                print(f"FAIL {args.scene} declares no preview params")
                return 1
            want_pixels, want_fps = params.pixels, params.fps
            label = f"{args.scene} {role} ({args.export})"
        else:
            want_pixels, want_fps = parse_expect(args.expect)
            label = f"{want_pixels[0]}x{want_pixels[1]}@{want_fps}"
    except (FileNotFoundError, KeyError, TypeError, ValueError) as error:
        print(f"FAIL {error}")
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
    verdict = "OK  " if ok else "FAIL"
    print(f"{verdict} {movie}  {pixels[0]}x{pixels[1]} @ {fps_text(fps)} fps  (expect {label})")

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
        frames = stream.get("nb_frames") or "-"
        duration = float(probe["format"]["duration"])
        print(
            f"| {role} | {pixels[0]}x{pixels[1]} | {fps_text(fps)} fps | {frames} |"
            f" {duration:.3f} | `{sha256_of(movie)[:16]}…` |"
        )

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
