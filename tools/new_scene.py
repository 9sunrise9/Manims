#!/usr/bin/env python3
"""Create a new pinned scene folder that follows the repository layout.

    python3 -B tools/new_scene.py my_scene --class MyScene --spec delivery/4:3-wide
    python3 -B tools/new_scene.py my_scene --class MyScene --spec delivery/4:3-wide \
        --preview-spec preview/4:3-wide --preview-env MY_SCENE_PREVIEW

Writes ``scene.py``, ``test_<dir>.py`` and ``SCENE.md`` under ``<out>/<dir>``
(default ``--out`` is the repository root), refuses to overwrite an existing
directory, and prints the ``Take(...)`` line to add to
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

SCENE_TEMPLATE = '''"""{class_name} -- one video, one knowledge point."""

from __future__ import annotations

import sys
from pathlib import Path

from manim import Scene, config

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

{preview_block}config.pixel_width, config.pixel_height, config.frame_rate = (
    SPEC.pixels[0], SPEC.pixels[1], SPEC.fps
)
config.frame_width, config.frame_height = SPEC.frame
config.background_color = film_utils.PAPER
config.media_dir = str(Path(__file__).parent / "media")


class {class_name}(Scene):
    """One video, one knowledge point."""

    def construct(self) -> None:
        pass
'''

PREVIEW_BLOCK = '''PREVIEW = film_utils.preview_enabled("{env}")
SPEC = film_utils.resolve_spec("{preview_spec}" if PREVIEW else "{spec}")

'''

PLAIN_BLOCK = 'SPEC = film_utils.resolve_spec("{spec}")\n\n'

TEST_HEADER = '''"""Import and spec checks for {directory}."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from manim import config

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import utils as film_utils


def load(name: str):
    """Import ``scene.py`` under ``name`` so the module-level config runs again."""
    spec = importlib.util.spec_from_file_location(name, HERE / "scene.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_import_matches_delivery_spec():
    load("{slug}_delivery")
    spec = film_utils.resolve_spec("{spec}")
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == (*spec.pixels, spec.fps)
    assert (config.frame_width, config.frame_height) == spec.frame
'''

TEST_PREVIEW = '''

def test_preview_matches_preview_spec(monkeypatch):
    monkeypatch.setenv("{env}", "1")
    module = load("{slug}_preview")
    assert module.PREVIEW is True
    spec = film_utils.resolve_spec("{preview_spec}")
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == (*spec.pixels, spec.fps)
    assert (config.frame_width, config.frame_height) == spec.frame
'''

SCENE_DOC_TEMPLATE = """# {directory}

One video, one knowledge point: describe the subject here.

## Files

| file | role |
|---|---|
| `scene.py` | the scene `{class_name}` |
| `test_{slug}.py` | import and spec checks |
| `media/` | generated output (local, not committed) |

## Render

The module pins the spec `{spec}` in code, so pass no quality or resolution
flags.  Run from this directory:

    manim render --renderer cairo --format mp4 --disable_caching --media_dir ./media scene.py {class_name}

The generated `construct()` is deliberately empty: manim writes no MP4 for a
scene that never plays or waits, so add at least one `play(...)` or `wait(...)`
call before using these commands.

{preview_section}Add the printed `Take(...)` line to `tools/render_takes.py`:
this scene is a pinned take (`pins_media=True`), so a run refuses to write the
repository media folder unless `--allow-repo-media` is passed:

    python3 -B tools/render_takes.py --only {directory}{preview_flag} --allow-repo-media

## Verification

    /opt/miniconda3/bin/python3 -B -m pytest -q -p no:cacheprovider test_{slug}.py
    python3 -B tools/check_delivery.py {directory} --spec {spec} --decode
"""

PREVIEW_SECTION = """`{env}=1` switches to the preview spec `{preview_spec}`, which changes the
pixels and the frame rate but keeps the delivery aspect ratio:

    {env}=1 manim render --renderer cairo --format mp4 --disable_caching --media_dir ./media scene.py {class_name}

"""


def take_snippet(directory: str, class_name: str, spec: str, env: str | None) -> str:
    """The ``Take(...)`` line a human adds to ``tools/render_takes.py``."""
    fields = f'"{directory}", "{directory}", "scene.py", "{class_name}"'
    if env:
        return f'    Take({fields}, "{env}", pins_media=True, owner="pinned", spec="{spec}"),'
    return f'    Take({fields}, pins_media=True, owner="pinned", spec="{spec}"),'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", help="new folder name, one path component")
    parser.add_argument("--class", dest="class_name", required=True, help="scene class name")
    parser.add_argument("--spec", required=True, help="registered delivery spec key")
    parser.add_argument("--preview-spec", help="registered preview spec key")
    parser.add_argument("--preview-env", help="environment gate for the preview spec")
    parser.add_argument("--out", default=str(ROOT), help="root that holds the new folder (default: repo root)")
    args = parser.parse_args(argv)

    directory = args.directory
    if "/" in directory or directory in ("", ".", ".."):
        print(f"FAIL {directory!r} is not a single folder name")
        return 1
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.class_name):
        print(f"FAIL {args.class_name!r} is not a Python class name")
        return 1
    env = args.preview_env
    if args.preview_spec and not env:
        env = f"{directory.upper()}_PREVIEW"
    if env and not args.preview_spec:
        print("FAIL --preview-env needs --preview-spec")
        return 1
    for key in filter(None, (args.spec, args.preview_spec)):
        try:
            spec = film_utils.resolve_spec(key)
        except KeyError as error:
            print(f"FAIL {error}")
            return 1
        if spec.frame is None:
            print(f"FAIL spec {key!r} is scene-owned (frame=None); new_scene needs a registered frame")
            return 1

    target = Path(args.out) / directory
    if target.exists():
        print(f"FAIL {target} already exists; refusing to overwrite")
        return 1
    target.mkdir(parents=True)

    slug = directory.replace("-", "_")
    preview = args.preview_spec is not None
    (target / "scene.py").write_text(SCENE_TEMPLATE.format(
        class_name=args.class_name,
        preview_block=PREVIEW_BLOCK.format(env=env, preview_spec=args.preview_spec, spec=args.spec)
        if preview else PLAIN_BLOCK.format(spec=args.spec),
    ))
    (target / f"test_{slug}.py").write_text(
        TEST_HEADER.format(directory=directory, slug=slug, spec=args.spec)
        + (TEST_PREVIEW.format(env=env, slug=slug, preview_spec=args.preview_spec) if preview else "")
    )
    (target / "SCENE.md").write_text(SCENE_DOC_TEMPLATE.format(
        directory=directory,
        class_name=args.class_name,
        slug=slug,
        spec=args.spec,
        preview_section=PREVIEW_SECTION.format(env=env, preview_spec=args.preview_spec,
                                               class_name=args.class_name) if preview else "",
        preview_flag=" --preview" if preview else "",
    ))

    print(f"created {target}")
    print(f"  scene.py, test_{slug}.py, SCENE.md")
    print("add this take to tools/render_takes.py:")
    print(take_snippet(directory, args.class_name, args.spec, env))
    return 0


if __name__ == "__main__":
    sys.exit(main())