"""Shared values for the Manim scenes of this repository.

Importing this module only defines values.  It does not touch ``manim.config``,
create a directory, build a mobject or start a clock.

A first-level scene directory imports it like this::

    import sys
    from pathlib import Path

    ROOT = Path(__file__).resolve().parents[1]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    import utils as film_utils

Pixel presets are ``(pixel_width, pixel_height, frame_rate)``; frame presets are
``(frame_width, frame_height)`` in scene units.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Callable, Iterable
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

# --- Render presets ---
P720_540_15: Final[tuple[int, int, int]] = (720, 540, 15)
P720_540_30: Final[tuple[int, int, int]] = (720, 540, 30)
P960_540_15: Final[tuple[int, int, int]] = (960, 540, 15)
P960_540_30: Final[tuple[int, int, int]] = (960, 540, 30)
P960_720_15: Final[tuple[int, int, int]] = (960, 720, 15)
P960_720_30: Final[tuple[int, int, int]] = (960, 720, 30)
P1440_1080_30: Final[tuple[int, int, int]] = (1440, 1080, 30)
P1440_1440_30: Final[tuple[int, int, int]] = (1440, 1440, 30)
P1920_1080_30: Final[tuple[int, int, int]] = (1920, 1080, 30)

FRAME_CLASSIC: Final[tuple[float, float]] = (11.8, 8.85)
FRAME_SQUARE_6_9: Final[tuple[float, float]] = (6.9, 6.9)
PANE_FRAME_WIDTH: Final[float] = 16.0
TOP_PANE_PIXELS: Final[tuple[int, int]] = (1920, 1440)
BOTTOM_PANE_PIXELS: Final[tuple[int, int]] = (1920, 720)
FRAME_WIDE_4_3: Final[tuple[float, float]] = (14.222222222222221, 10.666666666666667)
FRAME_STANDARD: Final[tuple[float, float]] = (14.4, 10.8)


# --- Export contract ---
@dataclass(frozen=True)
class ExportParams:
    """Complete render/encode contract for one export variant (delivery or preview)."""

    pixels: tuple[int, int]  # (pixel_width, pixel_height)
    fps: int
    frame: tuple[float, float] | None = None  # (frame_width, frame_height) scene units; None = Manim default
    background: str | None = None  # applied to config.background_color when not None
    encoder_options: tuple[tuple[str, str], ...] = ()  # manim config.video_encoder_options
    delivery: str = "copy"  # "copy" | "streamcopy" | "reencode"
    crf: str = "18"
    preset: str = "slow"
    pix_fmt: str = "yuv420p"
    audio: bool = False
    faststart: bool = True
    isolate_media: bool = False  # bare run writes media/run-<time>-<pid> instead of media/


@dataclass(frozen=True)
class SceneExport:
    """One scene's export declaration: source, delivery file, delivery and preview params."""

    source: str  # .py file name relative to the export.py directory
    output: str  # delivery file name relative to the export.py directory
    delivery: ExportParams
    preview: ExportParams | None = None
    preview_env: str | None = None  # scene-specific env var (e.g. "M01_PREVIEW")
    raw_name: str | None = None  # manim -o basename when the raw output must be named differently

    def active(self) -> ExportParams:
        """Preview when the preview env var (or MANIM_EXPORT_PREVIEW) is "1", else delivery."""
        if self.preview is None:
            return self.delivery
        if preview_enabled("MANIM_EXPORT_PREVIEW"):
            return self.preview
        if self.preview_env is not None and preview_enabled(self.preview_env):
            return self.preview
        return self.delivery


def apply_export(params: ExportParams, *, scene_dir: Path | None = None, config: Any = None) -> None:
    """Apply one ExportParams contract to ``manim.config`` (imported lazily when omitted)."""
    if config is None:
        from manim import config
    config.pixel_width, config.pixel_height = params.pixels
    config.frame_rate = params.fps
    if params.frame is not None:
        config.frame_width, config.frame_height = params.frame
    if params.background is not None:
        config.background_color = params.background
    # Always set, even when empty, so a config file's encoder options cannot leak.
    config.video_encoder_options = dict(params.encoder_options)
    media_given = any(
        arg == "--media_dir" or arg.startswith("--media_dir=") for arg in sys.argv
    )
    if scene_dir is not None and not media_given:
        scene_dir = Path(scene_dir)
        if params.isolate_media:
            media_root = (scene_dir / "media").resolve()
            current = Path(config.media_dir).resolve()
            if not (current.parent == media_root and current.name.startswith("run-")):
                config.media_dir = str(resolve_run_media_dir(config.media_dir, scene_dir=scene_dir))
        else:
            config.media_dir = str(scene_dir / "media")
    config.log_to_file = False


def load_export(source_path: Path) -> dict[str, SceneExport]:
    """Load the ``export.py`` next to ``source_path`` and return its EXPORTS mapping."""
    import importlib.util

    source_path = Path(source_path)
    export_path = source_path if source_path.name == "export.py" else source_path.resolve().parent / "export.py"
    if not export_path.is_file():
        raise FileNotFoundError(f"missing export.py: {export_path}")
    module_name = f"_manims_export_{abs(hash(str(export_path.resolve())))}"
    spec = importlib.util.spec_from_file_location(module_name, export_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {export_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return dict(module.EXPORTS)


def scene_export(source_path: Path, scene: str) -> SceneExport:
    """The SceneExport registered for ``scene`` next to ``source_path``."""
    exports = load_export(source_path)
    if scene not in exports:
        raise KeyError(f"{source_path}: no export entry for scene {scene!r} (known: {', '.join(exports)})")
    return exports[scene]


def apply_scene_export(source_path: Path, scene: str) -> ExportParams:
    """Apply the active (delivery or preview) export params for ``scene`` and return them."""
    entry = scene_export(source_path, scene)
    params = entry.active()
    apply_export(params, scene_dir=Path(source_path).resolve().parent)
    return params


def render_command(
    source: Path,
    scene: str,
    params: ExportParams,
    *,
    media_dir: Path,
    raw_name: str | None = None,
) -> list[str]:
    """The ``manim render`` command for one scene under ``params``."""
    width, height = params.pixels
    return [
        sys.executable, "-B", "-m", "manim", "render",
        "--renderer", "cairo", "--format", "mp4", "--disable_caching",
        "--media_dir", str(media_dir),
        "-r", f"{width},{height}", "--fps", str(params.fps),
        *(["-o", raw_name] if raw_name else []),
        str(source), scene,
    ]


def encode_command(raw: Path, output: Path, params: ExportParams) -> list[str] | None:
    """The ffmpeg delivery command for ``params.delivery``; None means byte-copy the raw file."""
    if params.delivery == "copy":
        return None
    if params.delivery == "reencode":
        codec = ["-c:v", "libx264", "-crf", params.crf, "-preset", params.preset, "-pix_fmt", params.pix_fmt]
    elif params.delivery == "streamcopy":
        codec = ["-c:v", "copy"]
    else:
        raise ValueError(f"unknown delivery {params.delivery!r}; expected copy, streamcopy or reencode")
    return [
        "ffmpeg", "-y", "-v", "error", "-i", str(raw),
        *codec,
        *([] if params.audio else ["-an"]),
        *(["-movflags", "+faststart"] if params.faststart else []),
        str(output),
    ]


def export_video(
    source: Path,
    scene: str,
    params: ExportParams,
    *,
    output: Path,
    cwd: Path,
    media_dir: Path,
    raw_name: str | None = None,
    preview: bool = False,
    env_key: str | None = None,
    dry_run: bool = False,
) -> list[list[str]]:
    """Render ``scene`` with ``params``, then deliver the newest raw mp4 to ``output``."""
    source, output, cwd, media_dir = Path(source), Path(output), Path(cwd), Path(media_dir)
    command = render_command(source, scene, params, media_dir=media_dir, raw_name=raw_name)
    commands = [command]
    wanted = f"{raw_name or scene}.mp4"
    if dry_run:
        raw_placeholder = f"<newest {wanted} under {media_dir}>"
        deliver = encode_command(Path(raw_placeholder), output, params)
        commands.append(deliver if deliver is not None else ["cp", raw_placeholder, str(output)])
        return commands
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if preview:
        env["MANIM_EXPORT_PREVIEW"] = "1"
        if env_key:
            env[env_key] = "1"
    subprocess.run(command, cwd=str(cwd), env=env, check=True)
    candidates = [
        path for path in media_dir.rglob(wanted)
        if path.is_file() and "partial_movie_files" not in path.parts
    ]
    if not candidates:
        raise FileNotFoundError(f"{media_dir}: no rendered {wanted} under {media_dir}")
    raw = max(candidates, key=lambda path: path.stat().st_mtime)
    output.parent.mkdir(parents=True, exist_ok=True)
    deliver = encode_command(raw, output, params)
    if deliver is None:
        import shutil

        shutil.copyfile(raw, output)
        commands.append(["cp", str(raw), str(output)])
    else:
        subprocess.run(deliver, check=True)
        commands.append(deliver)
    return commands


# --- Shared encoding ---
H264_SLOW: Final[tuple[tuple[str, str], ...]] = (("crf", "18"), ("preset", "slow"))

# --- Shared colours ---
PAPER: Final[str] = "#FFFFFF"
AXIS_INK: Final[str] = "#333333"
MAGENTA: Final[str] = "#C026A7"
SLATE: Final[str] = "#8C99A6"
PHASE_FIELD: Final[str] = "#AAB7BD"
PHASE_GRID: Final[str] = "#D9E0E2"
STABILITY_GRID: Final[str] = "#E4E9EC"


def preview_enabled(key: str) -> bool:
    """True only when the environment variable ``key`` is exactly ``"1"``."""
    return os.environ.get(key) == "1"


def resolve_run_media_dir(selected, *, scene_dir):
    """Resolve --media_dir to a run directory inside the scene's media root."""
    scene_dir = Path(scene_dir)
    media_root = scene_dir / "media"
    path = Path(selected).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.resolve()
    if path == media_root or scene_dir not in path.parents:
        return media_root / f"run-{datetime.now():%Y%m%d-%H%M%S-%f}-{os.getpid()}"
    return path


def ffprobe(path: Path | str) -> dict[str, Any]:
    """Return ``ffprobe``'s JSON report (streams and format) for one media file."""
    output = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(output)


def stack_videos(
    top: Path | str,
    bottom: Path | str,
    output: Path | str,
    *,
    params: ExportParams,
    dry_run: bool = False,
) -> list[str]:
    """Stack two films vertically into one H.264 file, without scaling either.

    Both inputs are rewound to their own start, then joined with ``vstack``.
    ``params.fps`` sets the constant output rate; encoder args come from ``params``.
    Returns the command; with ``dry_run`` nothing is executed.
    """
    command = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(top), "-i", str(bottom),
        "-filter_complex",
        "[0:v]setpts=PTS-STARTPTS[top];[1:v]setpts=PTS-STARTPTS[bottom];"
        "[top][bottom]vstack=inputs=2[v]",
        "-map", "[v]",
        "-c:v", "libx264",
        "-crf", params.crf,
        "-preset", params.preset,
        "-pix_fmt", params.pix_fmt,
        "-fps_mode", "cfr",
        "-r", str(params.fps),
        *([] if params.audio else ["-an"]),
        *(["-movflags", "+faststart"] if params.faststart else []),
        str(output),
    ]
    if not dry_run:
        subprocess.run(command, check=True)
    return command


def bold_tex_template(*, bm: bool = False) -> Any:
    """A TeX template whose body starts in ``\\boldmath`` (real bold glyphs).

    ``bm=False`` is the ``TexTemplate()`` + ``add_to_document`` form used by the
    scenes that need nothing else; ``bm=True`` loads the ``bm`` package in the
    preamble and passes ``post_doc_commands`` instead, which is the form
    ``continuous_dependence`` was written with.  manim is imported lazily so
    ``import utils`` stays free of it.
    """
    from manim.utils.tex import TexTemplate

    if bm:
        from manim.utils.tex_templates import TexTemplateLibrary

        return TexTemplate(
            preamble=TexTemplateLibrary.default.preamble + "\n" + r"\usepackage{bm}",
            post_doc_commands=r"\boldmath",
        )
    template = TexTemplate()
    template.add_to_document(r"\boldmath")
    return template


def prewarm_numeric_glyphs(characters: str, factory: Callable[[str], Any]) -> None:
    """Compile one glyph per character into Manim's shared number cache.

    ``DecimalNumber`` builds its digits from ``string_to_mob_map``, so warming
    the characters before the first ``wait`` keeps later value changes from
    compiling TeX mid-animation.
    """
    from manim.mobject.text.numbers import string_to_mob_map

    for character in characters:
        if character not in string_to_mob_map:
            string_to_mob_map[character] = factory(character)


def free_spans(
    fixed: float,
    lo: float,
    hi: float,
    blockers: Iterable[tuple[float, float, float, float]],
    *,
    vertical: bool,
) -> list[tuple[float, float]]:
    """Spans of ``[lo, hi]`` left free at ``fixed`` after removing every blocker.

    A blocker is ``(left, bottom, right, top)`` in scene units and removes a span
    only when ``fixed`` falls inside its extent: the blocker's perpendicular
    extent, clipped to ``[lo, hi]``.  The returned spans are in ascending order.
    """
    blocked = []
    for left, bottom, right, top in blockers:
        if vertical:
            if left <= fixed <= right:
                blocked.append((max(bottom, lo), min(top, hi)))
        elif bottom <= fixed <= top:
            blocked.append((max(left, lo), min(right, hi)))
    blocked.sort()
    spans = []
    cursor = lo
    for start, stop in blocked:
        if stop <= cursor:
            continue
        if start > cursor:
            spans.append((cursor, start))
        cursor = max(cursor, stop)
    if cursor < hi:
        spans.append((cursor, hi))
    return spans


def subtract_interval(
    intervals: Iterable[tuple[float, float]],
    cut_low: float,
    cut_high: float,
) -> list[tuple[float, float]]:
    """Pieces of every closed interval outside the open interval (cut_low, cut_high).

    An interval that does not overlap the cut is returned unchanged; an interval
    the cut fully covers contributes nothing.
    """
    remaining: list[tuple[float, float]] = []
    for low, high in intervals:
        if cut_high <= low or cut_low >= high:
            remaining.append((low, high))
            continue
        if cut_low > low:
            remaining.append((low, cut_low))
        if cut_high < high:
            remaining.append((cut_high, high))
    return remaining


def play_linear_update(scene, mobject, update, *, duration):
    """Play an updater-driven mobject with linear alpha over ``duration``."""
    from manim import UpdateFromAlphaFunc, linear
    scene.play(UpdateFromAlphaFunc(mobject, update), run_time=duration, rate_func=linear)


def pane_viewport(frame_height, *, frame_width=PANE_FRAME_WIDTH, margin=0.15):
    """Readout placement viewport: the frame shrunk by the label margin."""
    half_width, half_height = frame_width / 2, frame_height / 2
    return (-half_width + margin, half_width - margin,
            -half_height + margin, half_height - margin)


def play_clock(scene, tau, *, wait_static, run_time, hold, target):
    """Play the shared static/motion/hold clock with a linear model-time ramp."""
    from manim import linear
    scene.wait(wait_static)
    scene.play(tau.animate.set_value(target), run_time=run_time, rate_func=linear)
    scene.wait(hold)


def readout_row(variable, value, color, *, font_size, tex_template):
    """``variable = value`` with a live two-decimal number."""
    from manim import DecimalNumber, MathTex, VGroup, RIGHT
    label = MathTex(variable, font_size=font_size, color=color,
                    tex_template=tex_template)
    number = DecimalNumber(value, num_decimal_places=2,
                           font_size=font_size, color=color)
    return VGroup(label, number).arrange(RIGHT, buff=0.08)