#!/usr/bin/env python3
"""Render any registered take from its directory's ``export.py`` declaration.

Every active scene is listed once as a ``Take(name, directory, scene)``; the
render and encode parameters come from ``<directory>/export.py`` (a
``SceneExport`` mapping) and the command is built by ``utils.export_video``.

    python3 -B tools/render_takes.py --dry-run            # print every command
    python3 -B tools/render_takes.py --list
    python3 -B tools/render_takes.py --dry-run --preview  # preview recipes only
    python3 -B tools/render_takes.py --only hysteresis --preview
    python3 -B tools/render_takes.py --only hysteresis --deliver

Media goes to ``<out-dir>/<take>/media`` and the delivered file to
``<out-dir>/<take>/<entry.output>`` (default ``/tmp/render-takes``) so a run
never writes the repository's own media folders or delivered MP4s.  Pass
``--deliver`` to write the canonical ``<directory>/<entry.output>`` instead.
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
    scene: str
    match: str | None = None  # --only matching key when it differs from directory


TAKES: tuple[Take, ...] = (
    Take("hysteresis", "hysteresis", "M01Hysteresis"),
    Take("instability", "instability", "Instability"),
    Take("tangent_bundle", "tangent_bundle", "TangentBundle"),
    Take("involutivity", "involutivity", "Involutivity"),
    Take("gradient_descent", "gradient_descent_loss_surface_3d", "GradientDescentLossSurface3D"),
    Take("phase_plane", "phase_plane", "M02PhasePlane"),
    Take("limit_cycle", "limit_cycle_attraction", "LimitCycleAttraction"),
    Take("continuous_dependence", "continuous_dependence", "M03ContinuousDependence"),
    Take("equilibrium_constant", "equilibrium_constant", "EquilibriumConstant"),
    Take("moving_reference", "moving_reference", "MovingReference"),
    Take("origin_reduction", "origin_reduction", "OriginReduction"),
    Take("ltv_counterexample", "ltv_counterexample", "LTVCounterexample"),
    Take("uniform_stability", "uniform_stability", "UniformStability"),
    Take("lyapunov_2d", "Lyapunov_surface", "Lyapunov2D"),
    Take("center", "linear_singular_point_portraits/center", "CenterPortrait"),
    Take("saddle", "linear_singular_point_portraits/saddle", "SaddlePortrait"),
    Take("stable_focus", "linear_singular_point_portraits/stable_focus", "StableFocus"),
    Take("stable_node", "linear_singular_point_portraits/stable_node", "StableNode"),
    Take("unstable_focus", "linear_singular_point_portraits/unstable_focus", "UnstableFocus"),
    Take("unstable_node", "linear_singular_point_portraits/unstable_node", "UnstableNode"),
    Take("lyapunov_stability", "stability_definition/lyapunov_stability", "LyapunovStabilityAnimation"),
    Take("asymptotic_local", "stability_definition/asymptotic_local", "LyapunovAsymptoticLocal"),
    Take("global_stability", "stability_definition/global_stability", "GlobalStability"),
    Take("global_asymptotic_stability", "stability_definition/global_asymptotic_stability",
         "GlobalAsymptoticStability"),
    Take("local_es", "local_exponential_stability", "LocalExponentialStability"),
    Take("local_es_distance", "local_exponential_stability", "LocalExponentialDistance"),
    Take("global_es", "global_exponential_stability", "GlobalExponentialStability"),
    Take("global_es_comparison", "global_exponential_stability", "ExponentialDistanceComparison"),
    Take("feedback_closed_loop", "feedback_linearization_closed_loop", "FeedbackLinearizationClosedLoop"),
    Take("feedback_warp", "feedback_linearization_warp", "FeedbackLinearizationWarp"),
    Take("lyapunov_level_surface_3d", "lyapunov_level_surface_3d", "LyapunovLevelSurface3D"),
    Take("autonomous", "autonomous_coordinate_linearization_3d", "AutonomousCoordinateLinearization3D"),
    Take("lie_bracket", "Lie_bracket_four_step_motion", "LieBracketFourStepMotion"),
    Take("frobenius_involutivity", "frobenius_animations", "FrobeniusInvolutivity"),
    Take("frobenius_integrability", "frobenius_animations", "FrobeniusIntegrability"),
    Take("pendulum", "pendulum", "PendulumScene"),
    Take("chaos_lorenz", "chaos_lorenz", "LorenzChaos"),
    # The half-column take lives in the chaos_lorenz directory but must not be
    # selected by `--only chaos_lorenz`; `match` keeps its selection key separate.
    Take("lorenz_half_column", "chaos_lorenz", "LorenzHalfColumn", match="lorenz_half_column"),
    Take("feedback_3d", "feedback_linearization_3d", "FeedbackLinearization3DClosedLoop"),
    Take("example_8_2", "feedback_linearization_example_8_2", "Example82CoordinateWarp"),
)


def selected(takes: tuple[Take, ...], only: str | None, preview: bool) -> list[Take]:
    found = [
        take for take in takes
        if only is None or only in take.name or only in (take.match or take.directory)
    ]
    if not preview:
        return found
    result = []
    for take in found:
        try:
            entry = film_utils.load_export(ROOT / take.directory / "export.py")[take.scene]
        except (FileNotFoundError, KeyError):
            result.append(take)  # let main() report the broken export
            continue
        if entry.preview is not None:
            result.append(take)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    parser.add_argument("--list", action="store_true", help="list the registered takes")
    parser.add_argument("--only", help="render only takes whose name or directory contains this text")
    parser.add_argument("--preview", action="store_true", help="use each scene's preview params")
    parser.add_argument("--out-dir", default="/tmp/render-takes", help="output root (default /tmp/render-takes)")
    parser.add_argument("--deliver", action="store_true",
                        help="write to the canonical scene output path instead of <out-dir>/<take>")
    args = parser.parse_args(argv)

    if args.list:
        for take in TAKES:
            print(f"{take.name:32s} {take.directory:48s} {take.scene}")
        return 0

    takes = selected(TAKES, args.only, args.preview)
    if not takes:
        print("no take matched")
        return 1

    out_dir = Path(args.out_dir)
    failed = False
    for take in takes:
        directory = ROOT / take.directory
        try:
            entry = film_utils.load_export(directory / "export.py")[take.scene]
        except (FileNotFoundError, KeyError) as error:
            print(f"[{take.name}] error: {error}")
            failed = True
            continue
        params = entry.preview if args.preview else entry.delivery
        if params is None:
            print(f"[{take.name}] error: no preview recipe declared in {take.directory}/export.py")
            failed = True
            continue
        output = (directory / entry.output) if args.deliver else (out_dir / take.name / entry.output)
        media_dir = out_dir / take.name / "media"
        source = directory / entry.source
        commands = film_utils.export_video(
            source, take.scene, params,
            output=output, cwd=directory, media_dir=media_dir,
            raw_name=entry.raw_name, preview=args.preview, env_key=entry.preview_env,
            dry_run=args.dry_run,
        )
        if args.dry_run:
            label = "preview" if args.preview else "final"
            env = f"{entry.preview_env}=1 " if args.preview and entry.preview_env else ""
            print(f"[{take.name}] {label} ({take.directory})")
            for index, command in enumerate(commands):
                if index == 0:
                    print(f"  cd {directory} && {env}{' '.join(command)}")
                else:
                    print(f"  deliver: {' '.join(command)}")
            print(f"  output: {output}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
