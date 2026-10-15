# Manims animation source collection

This private repository is a curated copy of the current `Manims/` tree from the Nonlinear_course project. The course checkout retains its original sources and media; this repository is an independent copy, not a move. At the initial snapshot commit, Slidev assets had not been migrated or changed; that describes the initial-commit state only.

## Provenance

- Source checkout HEAD: `7a75e347e62781c40cb532168ea74a53d2009d0b` (dirty checkout; source `Manims/` contains unstaged changes).
- Full post-render recovery snapshot: `/Users/firstblood/Movies/Manims-review-20261015/source-snapshot/manims-20261015-0515/Manims`
- Snapshot SHA-256 manifest: `/Users/firstblood/Movies/Manims-review-20261015/source-snapshot/manims-20261015-0515/SHA256SUMS.txt`
- Manifest SHA-256: `23ee24468ca7c7aabef17e80ce806b560cbc537775f121cc6c75aed88fa82fbf`
- Snapshot caveat: captured after rendering; does not certify source bytes used for the 26 previews.
- Curated repository content: 136 source/media/doc/test files plus this README; the complete source tree snapshot contains 158 regular files.
- GitHub repository: `https://github.com/9sunrise9/Manims` (private).
- Initial snapshot commit: `538298b898cf7625bdb5404aeda41a528551e4f1`.

## Repository boundary and video handoff

This GitHub repository is the intended working home for Manim source, render scripts, tests, design/prompt documents, and review artifacts. The original `Nonlinear_course/Manims/` remains intentionally present as a separate copy during the transition. The copies are not automatically synced: while the course copy is retained, make this private repository the source for edits and explicitly mirror a change only when the retained course copy still needs updating; do not edit both copies independently.

The course deck retains reviewed and approved finished MP4 deliverables under `slidev/<lecture>/figures/`, referenced by deck tags with local relative paths such as `./figures/<file>.mp4`. Slidev builds must not depend on private GitHub URLs, authentication, submodules, or external fetches.

For each approved video handoff, render and review it in this repository, copy the final MP4 into the target lecture's `figures/` folder in Nonlinear_course, compare SHA-256 hashes, and build the affected deck. Keep Manim source and working files here. Do not delete the course source copy without a separate later user decision. There is no automatic cross-repository sync; no sync automation or other mechanism is introduced here.

## Snapshot curation

The repository copy was created from the full snapshot. Only regenerable cache/system noise was excluded: files under `__pycache__/`, `.pytest_cache/`, and `.DS_Store` entries. In total 22 regular files and their containing cache directories were excluded; the complete matching-path inventory is in `EXCLUSIONS.txt` in the full snapshot package. Every excluded file remains present in the recovery snapshot. No review-pack low-resolution preview files were copied; only files already in the source tree are present.

All animation code, completed MP4s, posters/keyframes, tests/verification scripts, and design/prompt/documentation files present in the source tree were retained. No tests/builds/linters were run for this repository creation.
