# `achieve/` — archived black-background animation topics

This directory holds the older graphics-only teaching clips that render on a **black**
background. They were moved here as whole, self-contained topic folders: source, delivered
MP4s, Manim media cache, and each topic's own README/verifier where it had one. Nothing was
deleted, renamed, re-encoded, or rewritten during the move; each non-cache file kept its exact
bytes (see [`move-manifest.csv`](move-manifest.csv)).

These are **archive**, not the active white-background pipeline. New work should normally go
into the white-background topic folders that remain at the repository root.

## Archived folders (exact names preserved)

| Folder | Contents | Non-cache files | Size |
|---|---|---|---|
| `backstepping/` | `backstepping.py`, `BacksteppingDesign/`, `BacksteppingWithDisturbance/`, `media/` | 49 | 0.6 MiB |
| `feedback_linearization/` | `feedback_linearization.py`, `FeedbackLinStep/`, `IOLinearization/`, `OutputTracking/`, `ZeroDynamics/`, `media/` | 73 | 1.7 MiB |
| `io_stability/` | `io_stability.py`, `GainMarginDemo/`, `ISSDefinition/`, `LyapunovISS/`, `PassivityDemo/`, `SmallGainTheorem/`, `media/` | 65 | 1.3 MiB |
| `lasalle_invariance/` | `lasalle_invariance.py`, `verify_lasalle_invariance.py`, `README.md`, `lasalle_invariance.mp4`, `media/` (incl. 1080p60 final + 480p15 preview) | 691 | 17.0 MiB |
| `lie_geometry/` | `lie_geometry.py`, `CoordinateTransform/`, `DistributionInvolutivity/`, `LieDerivativeGeom/`, `RelativeDegree/`, `media/` | 67 | 1.2 MiB |
| `lyapunov/` | `Laypnuov.py`, `lyapunov_stability.py`, `AsymptoticStability/`, `InvariantSetTheorem/`, `LyapunovDefinition/`, `LyapunovLevelSets/`, `LyapunovGuidance2DVideo.mp4`, `media/` | 54 | 4.1 MiB |
| `phase_plane/` | `phase_plane.py`, `ChatteringDemo/`, `SingularPoints/`, `SlidingModePlane/`, `SpringMassPhase/`, `media/` | 27 | 1.3 MiB |
| `smc_reaching/` | `smc_reaching.py`, `ReachingLaws/`, `SMCWithDisturbance/`, `media/` | 38 | 0.9 MiB |
| `statistics/` | `statistics_scenes.py`, `MeanVarianceDemo/`, `media/` | 44 | 0.4 MiB |
| `slides/` | `LyapunovGuidance2D.json` + `files/LyapunovGuidance2D/` manim-slides fragments (forward + `_reversed`) | 57 | 6.8 MiB |
| `slides_assets/` | 14 hashed manim-slides HTML assets used by `slides.html` | 14 | 2.4 MiB |
| `slides.html` | manim-slides standalone player for `LyapunovGuidance2DSlide` | 1 | 0.01 MiB |

Totals for the move: **1180 non-cache files, 39,340,767 bytes**, plus 481 regenerable cache files
(8,970,725 bytes before the move, 8,965,113 after: 465 partial-movie fragments, 10 `.DS_Store`,
6 `__pycache__` modules). The cache entries moved with their folders; they are excluded from the
byte-identity check because they are regenerable build output. The smoke renders run to validate
the move refreshed the six existing `__pycache__` modules in place (same six modules, recompiled
bytes), which accounts for the small size delta; no new cache entry was left behind.
`slides.html` is the only file absent from the pre-move manifest scan; its git blob hash is
unchanged (`ea86ca16cf72bb7628ad9422b886839c63e5e12a`).

Each topic keeps internal relative paths intact, so `--media_dir <topic>/media` and
`<Scene>/<Scene>.mp4` deliverable layouts still work after the move.

## Why these folders: measured background evidence

Classification was measured, not inferred from a name or a theme file. For every named final MP4
(partial-movie files, `_preview`/`_reversed` duplicates, and slides fragments excluded from the
primary pass) four frames were extracted with ffmpeg at **35%, 55%, 75% and 90% of the clip
duration**, deliberately avoiding the opening frames where a player may still be black-unloaded
and the trailing frames where a title fade can dominate.

For each frame the script measured luma statistics over the full frame, a 6%-of-min-dimension
border margin, and the four corner blocks. A clip is classified **black** only when, across all
samples, `min(corner dark-fraction) >= 0.95` and `max(corner mean luma) <= 0.10`.

- Machine-readable results: [`background-audit.json`](background-audit.json) — 56 clips, per-clip
  sample times, corner/full statistics, and both pre- and post-move paths.
- Visual check: [`background-audit-contact-sheet.png`](background-audit-contact-sheet.png) — one
  labelled mid/late frame per topic folder, incl. the white folders kept at root for contrast.

Result: **32 clips black, 24 clips white**. Two clips initially looked borderline on a naive
full-frame dark-fraction test and were resolved by inspecting the actual frames:

- `lyapunov/LyapunovGuidance2DVideo.mp4` — corner dark-fraction 0.992, corner mean 0.004; the
  frame is a black field plot, its lower full-frame dark share only drops because dense arrows
  cover the centre.
- `io_stability/LyapunovISS.mp4` — corner dark-fraction 1.000, mean 0.000; a black frame with a
  large bright `ISS` region, which is why the full-frame statistic under-reported darkness.

No folder contained a mix of black and white clips, so no scene had to be split out and kept at
the root. White-background topic folders left untouched at the repository root:
`limit_cycle_attraction/`, `stability_defin atone/`, `lyapunov_level_surface_3d/`,
`chaos_lorenz/`, `Laypnuov_surface/`, `tangent_bundle/`, `involutivity/`,
`Lie_bracket_four_step_motion/`, `autonomous_coordinate_linearization_3d/`,
`feedback_linearization_3d/`, `feedback_linearization_closed_loop/`,
`feedback_linearization_warp/`. Shared/infrastructure trees (`shared/`, `tools/`, `docs/`,
`media/`, `.omp/`, `portable-omp-work/`) were deliberately **not** moved.

## Rendering an archived scene

Run from the repository root. Manim is given the source path explicitly; the media cache stays
inside the archived topic folder.

```bash
# Lyapunov stability scenes (480p15, matching the delivered 854x480 files)
manim -ql --media_dir achieve/lyapunov/media \
  achieve/lyapunov/lyapunov_stability.py LyapunovDefinition
manim -ql --media_dir achieve/lyapunov/media \
  achieve/lyapunov/lyapunov_stability.py AsymptoticStability

# Lyapunov guidance, full 1920x1080@60
manim --resolution 1920,1080 --frame_rate 60 \
  achieve/lyapunov/Laypnuov.py LyapunovGuidance2DVideo

# Phase plane / SMC / Lie geometry / feedback linearization / IO stability /
# backstepping / statistics follow the same shape:
manim -ql --media_dir achieve/phase_plane/media achieve/phase_plane/phase_plane.py SingularPoints
manim -ql --media_dir achieve/smc_reaching/media achieve/smc_reaching/smc_reaching.py ReachingLaws
manim -ql --media_dir achieve/lie_geometry/media achieve/lie_geometry/lie_geometry.py RelativeDegree
manim -ql --media_dir achieve/feedback_linearization/media \
  achieve/feedback_linearization/feedback_linearization.py IOLinearization
manim -ql --media_dir achieve/io_stability/media achieve/io_stability/io_stability.py ISSDefinition
manim -ql --media_dir achieve/backstepping/media achieve/backstepping/backstepping.py BacksteppingDesign
manim -ql --media_dir achieve/statistics/media \
  achieve/statistics/statistics_scenes.py MeanVarianceDemo
```

LaSalle keeps its own documented workflow (run from the repository root):

```bash
python achieve/lasalle_invariance/verify_lasalle_invariance.py
manim -ql --disable_caching --media_dir achieve/lasalle_invariance/media \
  achieve/lasalle_invariance/lasalle_invariance.py LaSalleInvariance \
  -o lasalle_invariance_preview.mp4
```

`tools/render_fast.sh` resolves the archived source directory itself, so it works from any working
directory and writes slides back into `achieve/`:

```bash
tools/render_fast.sh LyapunovGuidance2DSlide pl
```

### manim-slides artifacts

`slides/`, `slides_assets/` and `slides.html` are a coherent set produced by manim-slides from the
archived `Laypnuov.py`. `slides/LyapunovGuidance2D.json` references its fragments with
folder-relative paths (`slides/files/LyapunovGuidance2D/*.mp4`), and `slides.html` references its
videos as `slides_assets/<hash>.mp4`. They therefore resolve correctly only when the HTML sits
next to `slides_assets/`, which is why both moved to the same `achieve/` level and the HTML moved
with them rather than being re-pointed at new paths.

`manim-slides render` always writes to `./slides` relative to the current directory, and
`manim-slides convert` reads its manifest from `--folder` (default `./slides`), so both steps must
run from inside `achieve/`:

```bash
cd achieve
manim-slides render --CE -- lyapunov/Laypnuov.py LyapunovGuidance2DSlide -qh
manim-slides convert LyapunovGuidance2DSlide slides.html --open
```

These commands do **not** work with the installed toolchain: `manim-slides` 5.7.0 writes
`config["write_to_movie"]`, which Manim 0.22.0 removed, so rendering fails with
`AttributeError: type object 'ManimConfig' has no attribute 'write_to_movie'` (reproduced during
this archive move; see `docs/README_SLIDES.md`). The existing artifacts predate that breakage and
were moved, not regenerated. Use the plain `LyapunovGuidance2DVideo` scene until the versions are
aligned.

## Path updates made by this archive move

- `README.md` — new "Archived black-background sources" section pointing here.
- `docs/README.md`, `docs/README_SLIDES.md` — render and convert commands now use `achieve/…`.
- `docs/legacy-lyapunov-corrections.md` — commands, deliverable table paths, plus a dated archive
  note; the recorded SHA-256 values are unchanged and still match the moved files.
- `docs/manim-animation-plan.md`, `docs/manim-animation-topics/02-lasalle-invariance.md` — source
  and preview paths re-pointed.
- `requirements.txt` — dependency comment refers to `achieve/lyapunov/Laypnuov.py`.
- `tools/render_fast.sh` — `cd`s into `achieve/` before invoking manim-slides, so the slide
  manifest/fragments land in the archived `achieve/slides/` while Manim media stays in
  `achieve/lyapunov/media`.
- `tools/render_lyapunov_pipeline.py` — default `scene_file` resolves to
  `achieve/lyapunov/lyapunov_stability.py` instead of the never-existing `./Manims/lyapunov_stability.py`.

`docs/slidev-integration-11-20261025.md` and the course tree are intentionally untouched: they
describe the Slidev handoff and are owned by a separate workstream. Historical session reports and
recovery-snapshot manifests keep their original wording; paths inside them are historical records,
not live instructions.
