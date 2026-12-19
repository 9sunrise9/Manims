#!/usr/bin/env python3
"""Create a new scene folder that follows the repository layout.

    python3 -B tools/new_scene.py my_scene --class MyScene --pixels 1440x1080 --fps 30
    python3 -B tools/new_scene.py my_scene --class MyScene --pixels 1440x1080 --fps 30 \
        --preview-pixels 960x720 --preview-fps 15 --preview-env MY_SCENE_PREVIEW

Writes ``export.py``, ``scene.py``, ``test_<dir>.py`` and ``SCENE.md`` under
``<out>/<dir>`` (default ``--out`` is the repository root), refuses to
overwrite an existing directory, and prints the ``Take(...)`` line to add to
``tools/render_takes.py`` by hand.  It never edits that file itself.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORT_TEMPLATE = '''"""Export parameters for {class_name}."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "utils.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

EXPORTS = {{
    "{class_name}": film_utils.SceneExport(
        source="scene.py",
        output="{output}",
        delivery=film_utils.ExportParams(
            pixels={pixels}, fps={fps}, frame={frame},
            background=film_utils.PAPER, delivery="reencode",
        ),{preview_block}
    ),
}}
'''

PREVIEW_TEMPLATE = '''
        preview=film_utils.ExportParams(
            pixels={pixels}, fps={fps}, frame={frame},
            background=film_utils.PAPER, delivery="reencode",
        ),
        preview_env="{env}",'''

SCENE_TEMPLATE = '''"""{class_name} -- one video, one knowledge point."""

from __future__ import annotations

import sys
from pathlib import Path

from manim import Scene, config

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

# Export params (pixels, fps, frame, background, preview switch) live in export.py.
film_utils.apply_scene_export(Path(__file__), "{class_name}")


class {class_name}(Scene):
    """One video, one knowledge point."""

    def construct(self) -> None:
        pass
'''

TEST_HEADER = '''"""Import and export checks for {directory}."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from manim import config

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import utils as film_utils


def load(name: str):
    """Import ``scene.py`` under ``name`` so the module-level export runs again."""
    spec = importlib.util.spec_from_file_location(name, HERE / "scene.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_import_matches_delivery_params():
    load("{slug}_delivery")
    params = film_utils.scene_export(HERE / "scene.py", "{class_name}").delivery
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == (*params.pixels, params.fps)
    if params.frame is not None:
        assert (config.frame_width, config.frame_height) == params.frame
'''

TEST_PREVIEW = '''

def test_preview_matches_preview_params(monkeypatch):
    monkeypatch.setenv("{env}", "1")
    load("{slug}_preview")
    params = film_utils.scene_export(HERE / "scene.py", "{class_name}").preview
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == (*params.pixels, params.fps)
    if params.frame is not None:
        assert (config.frame_width, config.frame_height) == params.frame
'''

SCENE_DOC_TEMPLATE = """# {directory}

One video, one knowledge point: describe the subject here.

## Files

| file | role |
|---|---|
| `export.py` | `SceneExport` for `{class_name}` (pixels, fps, frame, background, delivery, preview) |
| `scene.py` | the scene `{class_name}` |
| `test_{slug}.py` | import and export checks |
| `media/` | generated output (local, not committed) |

## Render

Run through the toolbox (params come from `export.py`; pass no quality or
resolution flags):

    python3 -B tools/render_takes.py --only {directory}{preview_flag}

The generated `construct()` is deliberately empty: manim writes no MP4 for a
scene that never plays or waits, so add at least one `play(...)` or `wait(...)`
call before using these commands.

{preview_section}Add the printed `Take(...)` line to `tools/render_takes.py`.

## Verification

    /opt/miniconda3/bin/python3 -B -m pytest -q -p no:cacheprovider test_{slug}.py
    python3 -B tools/check_delivery.py {directory} --export {directory}/export.py --scene {class_name} --decode
"""

PREVIEW_SECTION = """`{env}=1` (or `MANIM_EXPORT_PREVIEW=1`) switches to the preview params, which
change the pixels and the frame rate but keep the delivery aspect ratio:

    python3 -B tools/render_takes.py --only {directory} --preview

"""


def parse_pixels(text: str) -> tuple[int, int]:
    width, _, height = text.lower().partition("x")
    return int(width), int(height)


def parse_frame(text: str) -> tuple[float, float]:
    width, _, height = text.lower().partition("x")
    return float(width), float(height)


def take_snippet(name: str, directory: str, class_name: str) -> str:
    """The ``Take(...)`` line a human adds to ``tools/render_takes.py``."""
    return f'    Take("{name}", "{directory}", "{class_name}"),'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", help="new folder name, one path component")
    parser.add_argument("--class", dest="class_name", required=True, help="scene class name")
    parser.add_argument("--pixels", required=True, help="delivery pixels WxH, e.g. 1440x1080")
    parser.add_argument("--fps", type=int, required=True, help="delivery frame rate")
    parser.add_argument("--frame", help="frame WxH in scene units (default: Manim derivation)")
    parser.add_argument("--preview-pixels", help="preview pixels WxH")
    parser.add_argument("--preview-fps", type=int, help="preview frame rate")
    parser.add_argument("--preview-env", help="scene-specific preview environment gate")
    parser.add_argument("--out", default=str(ROOT), help="root that holds the new folder (default: repo root)")
    args = parser.parse_args(argv)

    directory = args.directory
    if "/" in directory or directory in ("", ".", ".."):
        print(f"FAIL {directory!r} is not a single folder name")
        return 1
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.class_name):
        print(f"FAIL {args.class_name!r} is not a Python class name")
        return 1
    if bool(args.preview_pixels) != bool(args.preview_fps):
        print("FAIL --preview-pixels and --preview-fps go together")
        return 1
    if args.preview_env and not args.preview_pixels:
        print("FAIL --preview-env needs --preview-pixels/--preview-fps")
        return 1
    try:
        pixels = parse_pixels(args.pixels)
        frame = parse_frame(args.frame) if args.frame else None
        preview_pixels = parse_pixels(args.preview_pixels) if args.preview_pixels else None
    except ValueError:
        print("FAIL pixels/frame must be WxH integers")
        return 1
    env = args.preview_env
    if preview_pixels and not env:
        env = f"{directory.upper()}_PREVIEW"

    target = Path(args.out) / directory
    if target.exists():
        print(f"FAIL {target} already exists; refusing to overwrite")
        return 1
    target.mkdir(parents=True)

    slug = directory.replace("-", "_")
    preview_block = ""
    if preview_pixels:
        preview_block = PREVIEW_TEMPLATE.format(
            pixels=preview_pixels, fps=args.preview_fps,
            frame=frame if frame is not None else None, env=env,
        )
    (target / "export.py").write_text(EXPORT_TEMPLATE.format(
        class_name=args.class_name,
        output=f"{slug}.mp4",
        pixels=pixels,
        fps=args.fps,
        frame=frame,
        preview_block=preview_block,
    ))
    (target / "scene.py").write_text(SCENE_TEMPLATE.format(class_name=args.class_name))
    (target / f"test_{slug}.py").write_text(
        TEST_HEADER.format(directory=directory, slug=slug, class_name=args.class_name)
        + (TEST_PREVIEW.format(env=env, slug=slug, class_name=args.class_name) if preview_pixels else "")
    )
    (target / "SCENE.md").write_text(SCENE_DOC_TEMPLATE.format(
        directory=directory,
        class_name=args.class_name,
        slug=slug,
        preview_section=PREVIEW_SECTION.format(env=env, directory=directory) if preview_pixels else "",
        preview_flag=" --preview" if preview_pixels else "",
    ))

    print(f"created {target}")
    print(f"  export.py, scene.py, test_{slug}.py, SCENE.md")
    print("add this take to tools/render_takes.py:")
    print(take_snippet(directory, directory, args.class_name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
