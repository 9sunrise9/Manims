# Manims animation source collection

This private repository is a curated copy of the current `Manims/` tree from the Nonlinear_course project. The course checkout retains its original sources and media; this repository is an independent copy, not a move. At the initial snapshot commit, Slidev assets had not been migrated or changed; that describes the initial-commit state only.

## Provenance

- Source checkout HEAD: `7a75e347e62781c40cb532168ea74a53d2009d0b` (dirty checkout; source `Manims/` contains unstaged changes).
- Full post-render recovery snapshot: `/Users/firstblood/Movies/Manims-review-20261015/source-snapshot/manims-20261015-0515/Manims`
- Snapshot SHA-256 manifest: `/Users/firstblood/Movies/Manims-review-20261015/source-snapshot/manims-20261015-0515/SHA256SUMS.txt`
- Manifest SHA-256: `23ee24468ca7c7aabef17e80ce806b560cbc537775f121cc6c75aed88fa82fbf`
- Snapshot caveat: captured after rendering; does not certify source bytes used for the 26 previews.
- Initial snapshot counts: 136 source/media/doc/test files plus this README; 158 regular files in the complete source-tree snapshot (2026-10-15 snapshot only; later additions are excluded).
- GitHub repository: `https://github.com/9sunrise9/Manims` (private).
- Initial snapshot commit: `538298b898cf7625bdb5404aeda41a528551e4f1`.

## Repository boundary and video handoff

This GitHub repository is the intended working home for Manim source, render scripts, tests, design/prompt documents, and review artifacts. The original `Nonlinear_course/Manims/` remains intentionally present as a separate copy during the transition. The copies are not automatically synced: while the course copy is retained, make this private repository the source for edits and explicitly mirror a change only when the retained course copy still needs updating; do not edit both copies independently.

The course deck retains reviewed and approved finished MP4 deliverables under `slidev/<lecture>/figures/`, referenced by deck tags with local relative paths such as `./figures/<file>.mp4`. Slidev builds must not depend on private GitHub URLs, authentication, submodules, or external fetches.

For each approved video handoff, render and review it in this repository, copy the final MP4 into the target lecture's `figures/` folder in Nonlinear_course, compare SHA-256 hashes, and build the affected deck. Keep Manim source and working files here. Do not delete the course source copy without a separate later user decision. There is no automatic cross-repository sync; no sync automation or other mechanism is introduced here.

## Current animation sources

- `limit_cycle_attraction/README.md` — seven-state Van der Pol limit-cycle source, 13 scene contract tests and independent verifier. The updated 41-second MP4 uses 16 fixed-geometry streamlines initially and 64 from scene time 30; markers retain their staggered schedule and one-second stationary holds.
The updated 41-second Van der Pol render is integrated at `Nonlinear_course/slidev/Lecture1/figures/limit_cycle_attraction.mp4`, referenced by `Nonlinear_course/slidev/Lecture1/slides.md:1152`. The destination is a silent H.264, 1440×1080, 30 fps, 41-second file (3,068,064 bytes); its SHA-256 is `9b6cc0434cea73eeb22d9497be041c3518e17aff1643346743c434f79c507b9c`, matching the source render. The deck was not built and browser playback was not verified. The LaSalle preview remains an unapproved working render (its folder is now `achieve/lasalle_invariance/`).

## Archived black-background sources (`achieve/`)

`achieve/` holds the older graphics-only teaching clips that render on a **black** background, kept as whole, self-contained topic folders (source, MP4s, media cache, README/verifier where present). They are archive material, not the active white-background pipeline; nothing was deleted, renamed, or retyped during the move.

Archived topics: `phase_plane`, `lyapunov` (incl. `Laypnuov.py` / `LyapunovGuidance2DVideo`), `smc_reaching`, `lie_geometry`, `feedback_linearization`, `io_stability`, `backstepping`, `statistics`, `lasalle_invariance`, plus the manim-slides artifacts `slides/`, `slides_assets/`, and `slides.html`.

Background classification was measured, not assumed: multiple mid/late frames of every named final MP4 were sampled with ffmpeg and the corner/margin pixel statistics were checked, with a visual contact sheet reviewed. White-background topics (`limit_cycle_attraction`, `stability_defin atone`, `lyapunov_level_surface_3d`, `chaos_lorenz`, `Laypnuov_surface`, `tangent_bundle`, `involutivity`, `Lie_bracket_four_step_motion`, `autonomous_coordinate_linearization_3d`, `feedback_linearization_3d`, `feedback_linearization_closed_loop`, `feedback_linearization_warp`) intentionally stay at the repository root.

See `achieve/README.md` for the exact folder list, the per-file move manifest, the measured background evidence, and post-archive render commands.

## Snapshot curation

The repository copy was created from the full snapshot. Only regenerable cache/system noise was excluded: files under `__pycache__/`, `.pytest_cache/`, and `.DS_Store` entries. In total 22 regular files and their containing cache directories were excluded; the complete matching-path inventory is in `EXCLUSIONS.txt` in the full snapshot package. Every excluded file remains present in the recovery snapshot. No review-pack low-resolution preview files were copied; only files already in the source tree are present.

All animation code, completed MP4s, posters/keyframes, tests/verification scripts, and design/prompt/documentation files present in the source tree were retained. No tests/builds/linters were run for this repository creation.
