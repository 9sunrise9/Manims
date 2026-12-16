#!/usr/bin/env python3
"""Render any registered take with the recipe its scene actually requires.

Every active scene is listed once with the flags it needs: pinned scenes take
no quality or resolution flags (the module assigns ``config.pixel_*`` at import
and would swallow them), ``-ql`` scenes keep ``-ql``, and cfg-driven scenes
pass their ``manim.cfg``.  The command itself comes from ``utils.render_mp4``.

    python3 -B tools/render_takes.py --dry-run            # print every command
    python3 -B tools/render_takes.py --list
    python3 -B tools/render_takes.py --dry-run --preview  # preview recipes only
    python3 -B tools/render_takes.py --only hysteresis --preview

Media goes to ``<out-dir>/<take>`` (default ``/tmp/render-takes``) so a run
never writes the repository's own media folders.  Some takes pin their media
directory (in code or in their ``manim.cfg``), so a run of those writes the
repository instead and needs the explicit ``--allow-repo-media`` flag; without
it the take is refused and the exit code is non-zero.  ``--dry-run`` always
prints the real repository path for a pinned take.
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
class Take:
    name: str
    directory: str
    source: str
    scene: str
    env: str | None = None
    args: tuple[str, ...] = ()
    media: str = "./media"
    cwd: str | None = None
    pins_media: bool = False
    preview_args: tuple[str, ...] | None = None
    owner: str | None = None  # "pinned" | "cfg" | "flags"; None keeps args as written
    spec: str | None = None
    preview_spec: str | None = None
    cfg: str = "manim.cfg"  # config file path relative to the take's cwd (owner cfg)

    @property
    def has_preview(self) -> bool:
        """True when the take has a preview recipe (env gate, args or preview spec)."""
        return self.env is not None or self.preview_args is not None or self.preview_spec is not None


TAKES: tuple[Take, ...] = (
    Take("hysteresis", "hysteresis", "m01_hysteresis.py", "M01Hysteresis", "M01_PREVIEW", pins_media=True,
         owner="pinned", spec="delivery/4:3-wide", preview_spec="preview/4:3-wide"),
    Take("instability", "instability", "instability.py", "Instability", "INSTABILITY_PREVIEW",
         spec="delivery/4:3-standard", preview_spec="legacy/instability-preview"),
    Take("tangent_bundle", "tangent_bundle", "tangent_bundle.py", "TangentBundle", "TANGENT_BUNDLE_PREVIEW",
         spec="legacy/tangent_bundle", preview_spec="legacy/tangent_bundle-preview"),
    Take("involutivity", "involutivity", "involutivity.py", "Involutivity", "INVOLUTIVITY_PREVIEW", pins_media=True,
         spec="delivery/16:9", preview_spec="preview/16:9-sm"),
    # -ql is the only source of 15 fps here: the module pins 1920x800 pixels but never frame_rate;
    # removing it changes the delivered spec.
    Take("gradient_descent", "gradient_descent_loss_surface_3d", "gradient_descent_loss_surface_3d.py",
         "GradientDescentLossSurface3D", args=("-ql",), spec="legacy/gradient_descent"),
    Take("phase_plane", "phase_plane", "m02_phase_plane.py", "M02PhasePlane",
         owner="pinned", spec="delivery/4:3-classic"),
    Take("limit_cycle", "limit_cycle_attraction", "limit_cycle_attraction.py", "LimitCycleAttraction",
         spec="delivery/4:3-classic"),
    Take("continuous_dependence", "continuous_dependence", "m03_continuous_dependence.py",
         "M03ContinuousDependence", owner="cfg", spec="delivery/4:3-standard", pins_media=True),
    Take("equilibrium_constant", "equilibrium_constant", "equilibrium_constant.py", "EquilibriumConstant",
         "EQUILIBRIUM_CONSTANT_PREVIEW", owner="cfg", media="./media/run", pins_media=True,
         spec="legacy/equilibrium_constant", preview_spec="legacy/equilibrium_constant-preview"),
    Take("moving_reference", "moving_reference", "moving_reference.py", "MovingReference", "MOVING_REFERENCE_PREVIEW",
         spec="delivery/4:3-wide", preview_spec="legacy/moving_reference-preview"),
    Take("origin_reduction", "origin_reduction", "origin_reduction/origin_reduction.py", "OriginReduction",
         owner="cfg", cfg="origin_reduction/manim.cfg", media="origin_reduction/media", cwd=".",
         pins_media=True, spec="delivery/4:3-classic"),
    Take("ltv_counterexample", "ltv_counterexample", "ltv_counterexample.py", "LTVCounterexample",
         owner="cfg", spec="delivery/4:3-standard"),
    Take("uniform_stability", "uniform_stability", "uniform_stability.py", "UniformStability",
         owner="flags", spec="delivery/16:9", preview_spec="preview/16:9-sm"),
    Take("lyapunov_2d", "Lyapunov_surface", "lyapunov_2d_manim.py", "Lyapunov2D", "LYAPUNOV_PREVIEW",
         spec="delivery/4:3-classic", preview_spec="legacy/lyapunov_2d-preview"),
    Take("center", "linear_singular_point_portraits/center", "center.py", "CenterPortrait",
         args=("-r", "1440,1440", "--fps", "30"), spec="delivery/1:1@6.9"),
    Take("saddle", "linear_singular_point_portraits/saddle", "saddle.py", "SaddlePortrait",
         spec="delivery/1:1@6.9"),
    Take("stable_focus", "linear_singular_point_portraits/stable_focus", "stable_focus.py", "StableFocus",
         spec="delivery/1:1@6.9"),
    Take("stable_node", "linear_singular_point_portraits/stable_node", "stable_node.py", "StableNode",
         args=("-r", "1440,1440", "--fps", "30"), spec="legacy/stable_node"),
    Take("unstable_focus", "linear_singular_point_portraits/unstable_focus", "unstable_focus.py", "UnstableFocus",
         spec="legacy/unstable_focus"),
    Take("unstable_node", "linear_singular_point_portraits/unstable_node", "unstable_node.py", "UnstableNode",
         args=("-r", "1440,1440", "--fps", "30"), spec="legacy/unstable_node"),
    Take("lyapunov_stability", "stability_definition/lyapunov_stability",
         "lyapunov_stability_animation.py", "LyapunovStabilityAnimation", "LYAPUNOV_SMOKE",
         spec="delivery/4:3-wide", preview_spec="preview/16:9-ql-854x480"),
    Take("asymptotic_local", "stability_definition/asymptotic_local",
         "lyapunov_asymptotic_local.py", "LyapunovAsymptoticLocal", spec="delivery/4:3-standard"),
    Take("global_stability", "stability_definition/global_stability", "global_stability.py", "GlobalStability",
         args=("-r", "1440,1080", "--fps", "30"), spec="delivery/4:3-wide"),
    Take("global_asymptotic_stability", "stability_definition/global_asymptotic_stability",
         "global_asymptotic_stability.py", "GlobalAsymptoticStability", spec="delivery/4:3-standard"),
    Take("local_es", "local_exponential_stability", "local_exponential_stability.py",
         "LocalExponentialStability", "LOCAL_ES_PREVIEW", pins_media=True,
         spec="delivery/composite-top-16x12", preview_spec="preview/composite-top-16x12"),
    Take("local_es_distance", "local_exponential_stability", "local_exponential_distance.py",
         "LocalExponentialDistance", "LOCAL_ES_PREVIEW", pins_media=True,
         spec="delivery/composite-bottom-16x6", preview_spec="preview/composite-bottom-16x6"),
    Take("global_es", "global_exponential_stability", "global_exponential_stability.py",
         "GlobalExponentialStability", "GLOBAL_EXPONENTIAL_STABILITY_PREVIEW",
         owner="cfg", media="./media/run", pins_media=True,
         spec="delivery/composite-top-16x12", preview_spec="preview/composite-top-16x12"),
    Take("global_es_comparison", "global_exponential_stability", "global_exponential_stability.py",
         "ExponentialDistanceComparison", "GLOBAL_EXPONENTIAL_STABILITY_PREVIEW",
         owner="cfg", media="./media/run", pins_media=True,
         spec="delivery/composite-bottom-16x6", preview_spec="preview/composite-bottom-16x6"),
    Take("feedback_closed_loop", "feedback_linearization_closed_loop",
         "feedback_linearization_closed_loop.py", "FeedbackLinearizationClosedLoop",
         owner="cfg", spec="delivery/16:9", preview_args=("-ql",),
         preview_spec="preview/16:9-ql-854x480", pins_media=True),
    Take("feedback_warp", "feedback_linearization_warp", "feedback_linearization_warp.py",
         "FeedbackLinearizationWarp", owner="cfg", spec="delivery/16:9",
         preview_args=("-ql",), preview_spec="preview/16:9-ql-854x480", pins_media=True),
    Take("lyapunov_level_surface_3d", "lyapunov_level_surface_3d", "lyapunov_level_surface_3d.py",
         "LyapunovLevelSurface3D", pins_media=True, spec="legacy/lyapunov_level_surface_3d"),
    Take("autonomous", "autonomous_coordinate_linearization_3d", "scene.py",
         "AutonomousCoordinateLinearization3D", owner="cfg", pins_media=True,
         spec="delivery/3:2@1800x1200"),
    Take("lie_bracket", "Lie_bracket_four_step_motion", "lie_bracket_four_step_motion.py",
         "LieBracketFourStepMotion", "LIE_BRACKET_PREVIEW",
         spec="delivery/16:9", preview_spec="legacy/lie_bracket-preview"),
    Take("frobenius_involutivity", "frobenius_animations", "frobenius_involutivity.py",
         "FrobeniusInvolutivity", args=("-r", "1920,1080", "--fps", "30"), spec="delivery/16:9"),
    Take("frobenius_integrability", "frobenius_animations", "frobenius_integrability.py",
         "FrobeniusIntegrability", args=("-r", "1920,1080", "--fps", "30"), spec="delivery/16:9"),
    Take("pendulum", "pendulum", "pendulum.py", "PendulumScene", "PENDULUM_PREVIEW",
         spec="legacy/pendulum", preview_spec="legacy/pendulum-preview"),
    Take("chaos_lorenz", "chaos_lorenz", "lorenz_chaos.py", "LorenzChaos",
         spec="legacy/chaos_lorenz"),
    Take("feedback_3d", "feedback_linearization_3d", "feedback_linearization_3d.py",
         "FeedbackLinearization3DClosedLoop", owner="cfg", spec="delivery/16:9",
         preview_args=("-ql",), preview_spec="preview/16:9-ql-854x480", pins_media=True),
    Take("example_8_2", "feedback_linearization_example_8_2", "scene.py", "Example82CoordinateWarp",
         args=("-r", "1920,1080", "--fps", "30"), spec="delivery/16:9"),
)


def selected(takes: tuple[Take, ...], only: str | None, preview: bool) -> list[Take]:
    found = [take for take in takes if only is None or only in take.name or only in take.directory]
    if preview:
        found = [take for take in found if take.has_preview]
    return found


def resolve_recipe(take: Take, preview: bool) -> tuple[tuple[str, ...], str | None]:
    """The flags and env gate this take really needs, derived from its owner and spec."""
    extra = take.preview_args if preview and take.preview_args is not None else take.args
    env = take.env if preview else None
    if take.owner is None:
        return extra, env
    if take.owner == "pinned":
        # The module assigns pixel size and frame rate at import; flags are ignored.
        return take.args, env
    if take.owner == "cfg":
        return ("--config_file", take.cfg, *extra), env
    if take.owner == "flags":
        key = take.preview_spec if preview and take.preview_spec else take.spec
        if key is None:
            raise ValueError(f"{take.name}: owner 'flags' needs a spec")
        spec = film_utils.resolve_spec(key)
        return ("-r", f"{spec.pixels[0]},{spec.pixels[1]}", "--fps", str(spec.fps), *extra), env
    raise ValueError(f"{take.name}: unknown owner {take.owner!r}")


def repo_media(take: Take) -> Path:
    """The repository media folder a pinned take really writes (``cwd/take.media``)."""
    cwd = ROOT if take.cwd == "." else ROOT / take.directory
    return cwd / take.media


def show(take: Take, command: list[str], preview: bool, media: Path) -> None:
    label = "preview" if preview else "final"
    env = f"{take.env}=1 " if preview and take.env else ""
    print(f"[{take.name}] {label} ({take.directory})")
    cwd = ROOT if take.cwd == "." else ROOT / take.directory
    print(f"  cd {cwd} && {env}{' '.join(command)}")
    print(f"  media: {media}")
    if take.pins_media:
        print(f"  pinned: writes {media}; requires --allow-repo-media")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    parser.add_argument("--list", action="store_true", help="list the registered takes")
    parser.add_argument("--only", help="render only takes whose name or directory contains this text")
    parser.add_argument("--preview", action="store_true", help="use each scene's preview recipe")
    parser.add_argument("--out-dir", default="/tmp/render-takes", help="media root (default /tmp/render-takes)")
    parser.add_argument("--allow-repo-media", action="store_true",
                        help="allow takes that pin their media directory to write the repository")
    args = parser.parse_args(argv)

    if args.list:
        for take in TAKES:
            recipe = "preview" if take.has_preview else "final only"
            print(f"{take.name:32s} {take.directory:48s} {recipe}")
        return 0

    takes = selected(TAKES, args.only, args.preview)
    if not takes:
        print("no take matched")
        return 1

    out_dir = Path(args.out_dir)
    refused = False
    for take in takes:
        cwd = ROOT if take.cwd == "." else ROOT / take.directory
        media = out_dir / take.name
        shown = repo_media(take) if take.pins_media else media
        if take.pins_media and not args.dry_run and not args.allow_repo_media:
            print(f"[{take.name}] refused: pinned media writes {shown}; pass --allow-repo-media to render it")
            refused = True
            continue
        if not args.dry_run and not take.pins_media:
            media.mkdir(parents=True, exist_ok=True)
        recipe, env_key = resolve_recipe(take, args.preview)
        command = film_utils.render_mp4(
            take.source, take.scene,
            cwd=cwd, media_dir=media,
            env_key=env_key,
            args=recipe,
            dry_run=args.dry_run,
        )
        if args.dry_run:
            show(take, command, args.preview, shown)
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())