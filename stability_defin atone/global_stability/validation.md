# Validation record — global stability

## Current artifact — 2026-10-27 (single-colour revision)

- Path (unchanged): `stability_defin atone/global_stability/videos/global_stability/1080p30/GlobalStability.mp4`
- H.264, 1440×1080, 30/1 fps, 1200 frames, 40.000 s, 2,180,444 bytes
- SHA-256: `3d3e02f02c66a51233d464378cecc44a0bdd5116b1adfa1bb40c6537e97a3124`
- Development session: `01a17635-0b69-7557-8553-46f80f53479f` (archive `~/.omp/agent/sessions/-Documents-Code.nosync-Manims-stability_defin atone/2026-10-26T03-15-50-249Z_01a17635-0b69-7557-8553-46f80f53479f`, verified to exist).
- Manims commit: `719401f` (`719401fb213e7d54b276dfa6aa7e47e735b8a437`), pushed to `origin/main` once; `HEAD` and `origin/main` both resolve to that commit.

### Verification evidence

- Render: produced by the parent session for this revision; the artifact itself was measured here with `ffprobe` and `shasum` (codec, size, frame count, duration, hash above all read back from the file).
- Full decode: `ffmpeg -v error -xerror -i <path> -f null -` → exit 0 over the whole file.
- Tests: `/opt/miniconda3/bin/python -m pytest _shared/test_global_duffing.py -q` → 6 passed in 0.93 s. Behavioural checks (energy conservation, energy/radius bounds, closed-orbit return, viewport containment, anisotropic pushforward contract) are the same as the previous revision; the source and timing are unchanged by this revision, which touches colour only.
- Vision review: PASS on the still frame `global_stability/images/global_stability/GlobalStability_ManimCE_v0.22.0.png` — read-only independent inspection (`agent://SingleColorVisual`). It confirms exactly four closed magenta orbits, four magenta moving dots, four magenta start rings, four magenta labels with magenta leaders, one hue throughout with no second orbit colour, a neutral dark-grey origin dot, the grey-blue field unchanged, only the two system equations in the upper-left panel, axis names limited to `x_1`/`x_2`, and no crop of limits or names. The PNG is 1440×1080 and its mtime is later than the source's, so it reflects the current code. **This is a single still frame only** — not a continuous-frame inspection and not a full-media vision or mathematical sign-off. The previous revision's 5-of-1200 sampled-frame review described per-initial colours and does not transfer.
- No exact full-video mathematical sign-off is claimed for this artifact.

### What changed in this revision

- All four drawn motions now share one colour. `C_ORBIT = "#C026A7"` drives the trail, the moving point, the start ring, the initial-state label and its leader through the single palette `COLORS = (C_ORBIT,) * len(INITIALS)`; the three secondary orbit constants `C_ORBIT_2 #D58A38`, `C_ORBIT_3 #2F6BD8` and `C_ORBIT_4 #1B7F5B` were deleted.
- Neutral roles are unchanged: `C_AXIS #333333` for the origin dot, axes, arrows and tick marks; `C_FLOW #8C99A6` for the background field; `C_TEXT #2B2B2B` for the panel, axis names and tick numbers; camera background stays `WHITE`.
- Layout, model, sampling and timing are untouched: same window, same 11.7×8.4 anisotropic plot centred on the frame, same panel, same 19 s + 19 s groups with a 2 s hold.
- This is a scene-local palette decision. It is not a global default and does not alter the Lyapunov 2D snapshot.

### What the artifact contains

- 40 s total: four real DOP853 trajectories, model time [0, 4.4] with 2401 uniform samples each. The original two initials play first as one 19 s group, then the two added initials as a second 19 s group; 2 s terminal hold.
- State window x₁∈[-12,12], x₂∈[-36,36] drawn into an 11.7×8.4 scene-unit plot whose centre coincides with the frame centre, so the state origin is the exact centre of the screen. The two coordinate scales differ by construction (11.7/24 = 0.4875 vs 8.4/72 ≈ 0.116667 scene units per unit), so the drawn plane is anisotropic and the screen is not a Euclidean picture of state space: apparent ovals are not circles. The scale ratio is 117/28 ≈ 4.17857, chosen so the four drawn orbits' bounding-box aspect ratios (0.9763, 1.4899, 0.8357, 0.6734) sit close to the minimax optimum 4.171538. The effect is a well-proportioned orbit appearance, not an equal-scale display.
- The background field is the exact anisotropic pushforward of the real right-hand side: the state vector is carried by the two axis basis vectors, which is the derivative of the drawn position map. No normalisation is used and the shared `flow.frame_rhs` (which requires isotropy) is left untouched; the scene keeps its own local `frame_rhs`.
- Because the axes are centred, the field layer is built directly on the real axes — no local copy and no post-hoc `shift`. Seed grid, clip rectangle, `FIELD_CELL=(0.46,0.46)`, `jitter=0.24` and the band-width gate are unchanged; keep-outs are the drawn leaves themselves.
- Two-line `MathTex` panel at `font_size=36`, left-aligned, inside the reserved upper-left zone x∈[-6.70,-2.60], y∈[3.85,5.00]: only the system equations. No first integral, no `V̇`, no ε–δ block on screen; the energy argument lives in the design document.
- Axis names `x_1` (right of the x end) and `x_2` (above the y end) only; no `q`/`p` text is visible. Numeric scales x₁ = ±8, ±12 and x₂ = ±12, ±24, ±36, each number keeping its mark's true position. Zero is omitted; ±4 is omitted because the +4 mark lands on the (4,0) start ring.
- Four initial states labelled with their actual tuples, all in the single orbit colour, each with a hairline leader in the same colour that crosses no trajectory; no label/label or leader/leader contact. Hollow start rings retained; no δ/ε circles. Because the colour no longer distinguishes the four motions, the tuples themselves carry the identification.

### Shared code

- `_shared/duffing_global.py` and `_shared/stability_flow_field.py` are unchanged. `_shared/test_global_duffing.py` received a docstring-only correction in an earlier revision (the stale "translated right of the frame origin" claim now describes the centred, anisotropic pushforward); no executable test change.

### Course copy

- Slide 59 of the course deck uses the `x_1`/`x_2` notation: the system is `\dot x_1=x_2, \dot x_2=-x_1-3x_1^3`, the conserved quantity is written `V(x)`, and the bound is `‖x(t)‖ ≤ α(‖x_0‖)`; the derivation is mathematically identical to the former `q`/`p`/`z`/`H` wording. Section title, `cols-2`, `anim-video`, the `SlidevVideo` playback props and the local `./animations/…` reference are unchanged; page count stays 144.
- Media copy: `Nonlinear_course/slidev/Lecture2_3/animations/global_stability_duffing_gamma0.mp4` was copied after the push and verified locally — SHA-256 `3d3e02f0…a3124`, identical to the Manims source, same 1440×1080 / 30 fps / 1200 frames / 40.000 s. This replaces the earlier 28 s copy (`d48295a0…962f1`).
- Deck build: `node node_modules/@slidev/cli/bin/slidev.mjs build Lecture2_3/slides.md --out /tmp/duffing-slidev-release-20261027` → exit 0. The hashed media inside that build also carries SHA-256 `3d3e02f0…a3124`.
- Browser check: `http://127.0.0.1:3074/59` is the real page 59 of 144. The target video is the only visible video, reported 1440×1080 with duration 40, `paused=false`, `currentTime` advancing 25.001699 → 25.527072, no media error, KaTeX errors 0, and the screenshot layout was checked. A headed user-visible tab was opened.
- Scope of the post-push work: these course-side changes (the p59 notation edit and the new `animations/` copy) are **not committed** in the course repository, and this record is a **local follow-up, not a second push**. The canonical `slidev/exports/v3-html` and `v3-pdf` static exports were **not rebuilt**; only the affected deck source and the `/tmp` preview build changed.

---

## Historical artifact — 2026-10-26 centred four-initial revision, four-colour palette (superseded)

- Same path; H.264, 1440×1080, 30/1 fps, 1200 frames, 40.000 s, 2,157,700 bytes
- SHA-256: `34f1deca78e3f098a46c142987ba134b551a6ae66ad5581c1b049f9b902ff5d8`
- Identical layout, model and timing to the current artifact; the only difference is that the four motions used four colours — (3,9) magenta, (0,-6) orange, (4,0) blue, (-5,0) green — for trail, point, ring, label and leader. Superseded by the single-colour revision above; kept as history only. Its 5-of-1200 sampled-frame vision review described those per-initial colours and therefore does not carry over.

---

## Historical artifact — 2026-10-26 compact shifted-frame four-initial revision (superseded)

- Same path; H.264, 1440×1080, 30 fps, 1200 frames, 40.000 s, 2,223,602 bytes
- SHA-256: `5b49ceca9f289c94a568b45041fab64668db25dec45926824345cf7a1ef1ea7e`
- Four initials with a 7×7 plot shifted right to (2.15,0), q∈[-6,6], p∈[-36,36], six-line panel including `V`, `V̇` and the ε–δ statement. Superseded by the centred revision above; kept as history only.

## Historical artifact — 2026-10-26 two-initial revision (superseded)

- Same path; H.264, 1440×1080, 30 fps, 1200 frames, 40.000 s, 1,533,617 bytes
- SHA-256: `99e41c90c931c041449e0ba68fc7bfd000ab0ebc5284bf600ea51f3593739cca`
- Two sequential trajectories (3,9) and (0,-6), six-line panel, isotropic 11.7×9 axes, plot centred at the frame origin. Kept as history only.

## Historical artifact — 2026-10-18 (superseded)

- Same path; H.264, 1440×1080, 30 fps, 28.000 s, 378,793 bytes
- SHA-256: `d48295a01e59c6e25ac2eb630ebf47d48ca48adeffae36faae05826f6ba962f1`
- Tests at the time: 88 passed, 11 skipped (both `_shared` suites); full decode exit 0; Sol mathematical/video sign-off PASS for that exact artifact and hash. The ε–δ statement is Lyapunov stability language; the global bound was supported separately by `B10⊂K={H≤7550}⊂B130`. Kept as history only; it does not describe the current artifact.
