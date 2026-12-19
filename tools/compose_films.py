#!/usr/bin/env python3
"""Build the two vertical composites from their pane films.

M11 (local exponential stability) stacks the phase plane over the distance
plot; M13 (global exponential stability) stacks the phase plane over the
launch-time comparison.  Both use the panes' own start times, ``vstack`` without
scaling, CRF 18 / preset slow / yuv420p, and the pane fps (15 for the preview
pair, 30 for the delivery pair).  The command comes from ``utils.stack_videos``.

    python3 -B tools/compose_films.py --dry-run
    python3 -B tools/compose_films.py --film m11 --preview
    python3 -B tools/compose_films.py --film m13 --out-dir /tmp/compose-films

Output goes to ``<out-dir>`` (default ``/tmp/compose-films``); the delivered
composites in the scene directories are never overwritten.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils


@dataclass(frozen=True)
class Film:
    key: str
    directory: str
    top: str
    bottom: str
    output: str


FILMS: tuple[Film, ...] = (
    Film("m11", "local_exponential_stability",
         "local_exponential_stability", "local_exponential_distance",
         "local_exponential_stability_composite"),
    Film("m13", "global_exponential_stability",
         "global_exponential_stability", "exponential_distance_comparison",
         "global_exponential_stability_composite"),
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--film", choices=("m11", "m13", "all"), default="all")
    parser.add_argument("--preview", action="store_true", help="compose the * _preview.mp4 panes at 15 fps")
    parser.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    parser.add_argument("--out-dir", default="/tmp/compose-films", help="output directory (default /tmp/compose-films)")
    args = parser.parse_args(argv)

    films = [film for film in FILMS if args.film in ("all", film.key)]
    out_dir = Path(args.out_dir)
    suffix = "_preview" if args.preview else ""
    fps = 15 if args.preview else 30
    params = film_utils.ExportParams(pixels=film_utils.TOP_PANE_PIXELS, fps=fps, delivery="reencode")

    for film in films:
        scene_dir = ROOT / film.directory
        top = scene_dir / f"{film.top}{suffix}.mp4"
        bottom = scene_dir / f"{film.bottom}{suffix}.mp4"
        destination = out_dir / f"{film.output}{suffix}.mp4"
        for pane in (top, bottom):
            if not pane.is_file():
                print(f"[{film.key}] missing pane: {pane.relative_to(ROOT)}")
                return 1
        if not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
        command = film_utils.stack_videos(top, bottom, destination, params=params, dry_run=args.dry_run)
        print(f"[{film.key}] {film.top}{suffix} + {film.bottom}{suffix} -> {destination} ({fps} fps)")
        print(f"  {' '.join(command)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())