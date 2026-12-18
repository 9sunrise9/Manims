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
import math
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


# --- Render spec registry ---
@dataclass(frozen=True)
class Spec:
    """One frozen render contract; the quadruple (role, pixels, fps, frame) is unique.

    frame 记录的是 Camera 初始化后的实际渲染范围（camera.frame_width/frame_height），
    不是 config.frame_*；探测新 take 时不要改回 config 值。
    ``legacy/*`` entries keep ``frame=None``: their frame is scene-owned and not
    registered here (check_registry verifies their pinned pixels/fps by AST).
    """

    key: str
    role: str
    pixels: tuple[int, int]
    fps: int
    frame: tuple[float, float] | None


SPECS: Final[tuple[Spec, ...]] = (
    Spec("delivery/4:3-wide", "delivery", (1440, 1080), 30, FRAME_WIDE_4_3),
    Spec("preview/4:3-wide", "preview", (960, 720), 15, FRAME_WIDE_4_3),
    Spec("delivery/4:3-classic", "delivery", (1440, 1080), 30, FRAME_CLASSIC),
    Spec("delivery/16:9", "delivery", (1920, 1080), 30, (14.222222222222221, 8.0)),
    Spec("preview/16:9-sm", "preview", (960, 540), 15, (14.222222222222221, 8.0)),
    # ``autonomous_coordinate_linearization_3d`` keeps manim's config frame and
    # sets ``camera.frame_width/height`` to 18x12 inside ``construct``
    # (PIXEL_WIDTH / 100), so this frame is the camera contract, not config.
    Spec("delivery/3:2@1800x1200", "delivery", (1800, 1200), 30, (18.0, 12.0)),
    # Shared scene contracts probed from the final recipes (see render_takes.py).
    # delivery/4:3-standard: instability, continuous_dependence, ltv_counterexample,
    # asymptotic_local, global_asymptotic_stability (manim.cfg 14.4x10.8).
    Spec("delivery/4:3-standard", "delivery", (1440, 1080), 30, FRAME_STANDARD),
    # delivery/1:1@6.9: center, saddle, stable_focus (FRAME_SQUARE_6_9).
    Spec("delivery/1:1@6.9", "delivery", (1440, 1440), 30, FRAME_SQUARE_6_9),
    # delivery/composite-top-16x12: local_es, global_es (top pane 1920x1440).
    Spec("delivery/composite-top-16x12", "delivery", (1920, 1440), 30, (16.0, 12.0)),
    # delivery/composite-bottom-16x6: local_es_distance, global_es_comparison.
    Spec("delivery/composite-bottom-16x6", "delivery", (1920, 720), 30, (16.0, 6.0)),
    # legacy/instability-preview: instability.py INSTABILITY_PREVIEW (720x540@30, scene-owned frame).
    Spec("legacy/instability-preview", "preview", (720, 540), 30, None),
    # preview/16:9-ql-854x480: -ql previews of feedback_closed_loop, feedback_warp,
    # feedback_3d and the LYAPUNOV_SMOKE preview (camera height 14.2222*480/854).
    Spec("preview/16:9-ql-854x480", "preview", (854, 480), 15, (14.222222222222221, 7.993754879000781)),
    # preview/composite-top-16x12: local_es, global_es previews (960x720@15).
    Spec("preview/composite-top-16x12", "preview", (960, 720), 15, (16.0, 12.0)),
    # preview/composite-bottom-16x6: local_es_distance, global_es_comparison previews.
    Spec("preview/composite-bottom-16x6", "preview", (960, 360), 15, (16.0, 6.0)),
    # Single-take delivery contracts (probed from the take's own recipe).
    # tangent_bundle/tangent_bundle.py: frame_width 4.8, scene-owned frame.
    Spec("legacy/tangent_bundle", "delivery", (1440, 1080), 30, None),
    # gradient_descent_loss_surface_3d.py: 1920x800 pinned, -ql supplies 15 fps.
    Spec("legacy/gradient_descent", "delivery", (1920, 800), 15, None),
    # equilibrium_constant.py: 1440x1080@30 (cfg-owned pixels/fps).
    Spec("legacy/equilibrium_constant", "delivery", (1440, 1080), 30, None),
    # linear_singular_point_portraits/stable_node/stable_node.py: CLI-owned 1440x1440@30.
    Spec("legacy/stable_node", "delivery", (1440, 1440), 30, None),
    # linear_singular_point_portraits/unstable_focus/unstable_focus.py: 1440x1440@30.
    Spec("legacy/unstable_focus", "delivery", (1440, 1440), 30, None),
    # linear_singular_point_portraits/unstable_node/unstable_node.py: CLI-owned 1440x1440@30.
    Spec("legacy/unstable_node", "delivery", (1440, 1440), 30, None),
    # lyapunov_level_surface_3d.py: 1920x1440@30.
    Spec("legacy/lyapunov_level_surface_3d", "delivery", (1920, 1440), 30, None),
    # pendulum.py: 1400x1260@30.
    Spec("legacy/pendulum", "delivery", (1400, 1260), 30, None),
    # chaos_lorenz/lorenz_chaos.py: 1200x800@30.
    Spec("legacy/chaos_lorenz", "delivery", (1200, 800), 30, None),
    # Single-take preview contracts (probed from the take's preview recipe).
    # tangent_bundle.py TANGENT_BUNDLE_PREVIEW: 720x540@15.
    Spec("legacy/tangent_bundle-preview", "preview", (720, 540), 15, None),
    # equilibrium_constant.py EQUILIBRIUM_CONSTANT_PREVIEW: 960x720@15.
    Spec("legacy/equilibrium_constant-preview", "preview", (960, 720), 15, None),
    # moving_reference.py MOVING_REFERENCE_PREVIEW: 960x720@30.
    Spec("legacy/moving_reference-preview", "preview", (960, 720), 30, None),
    # Lyapunov_surface/lyapunov_2d_manim.py LYAPUNOV_PREVIEW: 720x540@15.
    Spec("legacy/lyapunov_2d-preview", "preview", (720, 540), 15, None),
    # Lie_bracket_four_step_motion.py LIE_BRACKET_PREVIEW: 960x540@30.
    Spec("legacy/lie_bracket-preview", "preview", (960, 540), 30, None),
    # pendulum.py PENDULUM_PREVIEW: 700x630@15.
    Spec("legacy/pendulum-preview", "preview", (700, 630), 15, None),
)


def find_spec(
    role: str,
    pixels: tuple[int, int],
    fps: int,
    frame: tuple[float, float] | None = None,
) -> Spec:
    """The registered Spec matching this quadruple; ``ValueError`` if none or ambiguous.

    Pixels, fps and role must match exactly; the scene frame is compared with
    ``math.isclose`` (1e-9) because the same frame reaches the spec through
    literals of different precision (module constant vs ``manim.cfg`` text).
    An exact frame match wins over scene-owned ``legacy/*`` specs.  Only when no
    exact match exists are ``frame=None`` legacy candidates considered, and the
    result must be unique; several matching legacy specs raise ``ValueError``
    naming them and pointing at ``resolve_spec(key)``.  A ``frame=None`` query
    matches legacy specs only, with the same uniqueness rule.
    """
    want = (role, (int(pixels[0]), int(pixels[1])), int(fps))
    wanted_frame = None if frame is None else (float(frame[0]), float(frame[1]))
    candidates = [
        spec for spec in SPECS
        if (spec.role, spec.pixels, spec.fps) == want
    ]
    legacy = [spec for spec in candidates if spec.frame is None]

    def ambiguous(matches: list[Spec], kind: str) -> ValueError:
        keys = ", ".join(spec.key for spec in matches)
        return ValueError(
            f"ambiguous {kind} spec for role={want[0]!r} {want[1][0]}x{want[1][1]}@{want[2]}"
            f" frame={wanted_frame}: {keys}; use resolve_spec(key) to choose one"
        )

    if wanted_frame is None:
        if len(legacy) == 1:
            return legacy[0]
        if len(legacy) > 1:
            raise ambiguous(legacy, "legacy")
    else:
        exact = [
            spec for spec in candidates
            if spec.frame is not None
            and all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9) for a, b in zip(spec.frame, wanted_frame))
        ]
        if len(exact) == 1:
            return exact[0]
        if len(exact) > 1:
            raise ambiguous(exact, "frame-matched")
        if len(legacy) == 1:
            return legacy[0]
        if len(legacy) > 1:
            raise ambiguous(legacy, "legacy")

    listing = "\n".join(
        f"  {spec.key}: {spec.role} {spec.pixels[0]}x{spec.pixels[1]}@{spec.fps} frame={spec.frame}"
        for spec in SPECS
    )
    raise ValueError(
        f"no spec matches role={want[0]!r} {want[1][0]}x{want[1][1]}@{want[2]} frame={wanted_frame};"
        f" candidates:\n{listing}"
    )


def resolve_spec(key: str) -> Spec:
    """The Spec registered under ``key``; ``KeyError`` naming the unknown key otherwise."""
    for spec in SPECS:
        if spec.key == key:
            return spec
    known = ", ".join(spec.key for spec in SPECS)
    raise KeyError(f"unknown spec {key!r}; registered specs: {known}")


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


def set_flat_media(config: Any, scene_dir: Path) -> None:
    """Point every Manim output directory at ``scene_dir/media``.

    Keeps the movie, images, TeX and text caches of one scene inside its own
    folder instead of wherever the process happened to start.
    """
    media = scene_dir / "media"
    config.media_dir = str(media)
    config.tex_dir = str(media / "Tex")
    config.video_dir = str(media / "videos")
    config.images_dir = str(media / "images")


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


def render_mp4(
    source: Path | str,
    scene: str,
    *,
    cwd: Path | str,
    media_dir: Path | str,
    env_key: str | None = None,
    args: tuple[str, ...] = (),
    dry_run: bool = False,
) -> list[str]:
    """Render one Manim scene into ``media_dir`` with the project recipe.

    Runs the current interpreter as ``python -m manim render`` with the cairo
    renderer, mp4 output and caching off.  ``args`` is inserted verbatim, so a
    caller can pass ``--config_file``, ``-ql`` or explicit ``-r``/``--fps`` for a
    scene that expects them.  ``env_key`` is set to ``"1"`` for the child only.
    Returns the command; with ``dry_run`` nothing is executed.
    """
    command = [
        sys.executable, "-B", "-m", "manim", "render",
        "--renderer", "cairo", "--format", "mp4", "--disable_caching",
        "--media_dir", str(media_dir),
        *args, str(source), scene,
    ]
    if not dry_run:
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        if env_key is not None:
            env[env_key] = "1"
        subprocess.run(command, cwd=str(cwd), env=env, check=True)
    return command


def stack_mp4(
    top: Path | str,
    bottom: Path | str,
    destination: Path | str,
    *,
    fps: float | None = None,
    dry_run: bool = False,
) -> list[str]:
    """Stack two films vertically into one H.264 file, without scaling either.

    Both inputs are rewound to their own start, then joined with ``vstack``.
    ``fps`` sets the constant output rate; ``None`` leaves the encoder to infer
    it.  Returns the command; with ``dry_run`` nothing is executed.
    """
    command = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(top), "-i", str(bottom),
        "-filter_complex",
        "[0:v]setpts=PTS-STARTPTS[top];[1:v]setpts=PTS-STARTPTS[bottom];"
        "[top][bottom]vstack=inputs=2[v]",
        "-map", "[v]",
        "-c:v", "libx264",
        *(flag for key, value in H264_SLOW for flag in (f"-{key}", value)),
        "-pix_fmt", "yuv420p",
        "-fps_mode", "cfr",
        *(("-r", str(fps)) if fps is not None else ()),
        "-an", "-movflags", "+faststart", str(destination),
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