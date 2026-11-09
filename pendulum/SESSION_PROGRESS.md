# Pendulum animation progress

## Session identity

UUID `01a1b94d-3dcf-774a-9e85-2056cc4cedd9`. Archive:
`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims-worktree-pendulum/2026-11-08T03-56-49-487Z_01a1b94d-3dcf-774a-9e85-2056cc4cedd9.jsonl`.

Working tree: `/Users/firstblood/Documents/Code.nosync/Manims-worktree-pendulum`,
branch `feat/pendulum-animation`. All new files live under `pendulum/`.

## Authorization and scope

Execute the pendulum animation brief
(`/Users/firstblood/.omp/agent/sessions/-Documents-Code.nosync-Manims/2026-10-28T05-42-13-561Z_01a18107-c939-70eb-944d-8d5e899108f1/local/pendulum-animation-brief-20261108.md`)
in this worktree. The user's later corrections in the session archive supersede
the brief's wording:

- Damping is normalised as `k/(m l) = 0.8`, from the page equation
  `m l theta_ddot = -m g sin theta - k theta_dot`; the brief's `k/(m l^2)` is
  void.
- The upright equilibrium is a passive saddle, not an attractor, so the film
  uses an explicit tangential control force `u` plus a separate disturbance
  force `d`; their physical torques are `l*u` and `l*d`. With `u = d = 0` the
  system reduces exactly to the page equation.
- Fixed pivot, rigid massless rod, point mass, `theta` measured from the
  downward vertical, per `slides.md` and `figures/danbai.svg`.
- The initial velocity points **downward** (`omega0 = -7.2 rad/s`).
- On-scene labels are `l`, `theta`, and `mg`; standalone `m` and `k` labels
  are omitted. The angle arc and `mg` label remain, along with formula labels
  for angular velocity, tangential resultant, and friction.
- The initial velocity points **downward** (`omega0 = -7.2 rad/s`).
- The opening hold is 3 s, the controlled balance is 2 s, and the closing hold
  remains 2 s; the 0.2 s pulse is played at 0.25x.
- Velocity, resultant/friction, gravity, control, and disturbance arrows use
  fixed scales `0.16`, `0.08`, `0.04`, `0.192`, and `0.48`, with 0.07-unit
  maximum arrowheads. The 6.0-unit frame height contains their full extents.

Out of scope and not done: Slidev integration, edits to the course repository,
shared helpers, the main repository Git index, commits and pushes.

## Model and phases

`m=1`, `l=1.5`, `g=9.81`, `k=1.2`; `m l theta_ddot = -m g sin(theta) - k omega + u + d`.

| Phase | Model time | Law |
|---|---|---|
| Passive launch | `0` → event-computed capture (~`1.011017 s`) | `u=0`, `d=0`; `theta0=40°`, `omega0=-7.2 rad/s`; captured at `theta=-pi+0.2` |
| Controlled balance | capture → capture + `2 s` | `u = m g sin(theta) + k omega - m l (16 e + 8 omega)`, `e = wrap(theta - pi)`; release remains near upright, not snapped |
| Disturbance pulse | release → release + `0.2 s` | `u=0`, `d = 0.5 sin^2(pi*elapsed/0.2)` |
| Passive tail | pulse end → pulse end + `26 s` | `u=0`, `d=0`; endpoint is computed by the trajectory/calculator |

Trajectory is integrated offline with `solve_ivp` (`DOP853`, `rtol=2e-11`,
`atol=2e-13`, `max_step=0.01`) into four dense segments; the animation only
samples them.

The playback mapping uses nominal continuous video/model times. Encoded frames
are sampled on the output frame grid, so their timestamps are quantized to frame
intervals; phase-boundary times below describe the nominal mapping.

## What was repaired this round

The delivered source did not import. Repairs, all inside `pendulum/`:

1. `MODEL.passive.duration` → `MODEL.passive_duration` (attribute error).
2. The passive `solve_ivp` call was missing its `t_span`, `y0` and
   `dense_output=True`; restored to `(pulse_end, end_time)` starting from the
   pulse solution's final state.
3. The balance control law used `balance_kd * e` instead of
   `balance_kd * omega`, producing the undamped second-order oscillator
   `e_ddot = -24 e` instead of the intended critically damped system; corrected.
4. Missing `Line` import and missing `PendulumTrajectory.controller_enabled_at`.
5. The theta indicator appeared filled because `set_opacity()` also changed
   fill opacity. Setting `fill_opacity=0` and applying opacity to the stroke
   left the indicator as an open, unfilled arc.
6. The on-scene label layout is pared back to `l`, `theta`, and `mg`; there
   are no separate `m` or `k` labels. Formula labels identify angular velocity,
   tangential resultant `F_t`, and friction `-k theta_dot`; short labels fade
   while their shafts continue to track exact nonzero vector lengths.
7. The scene played the clock linearly, so the 0.2 s disturbance pulse was
   too brief on screen; playback uses `model_time_rate_func`, which maps video
   progress to model time through the inverse of `video_time`.
8. The duplicated purple resultant arrow was removed; the green arrow is the
   resultant and the friction arrow is drawn on an inward-offset layer so the
   partial force and the resultant stay distinguishable.

## Implementation files (under `pendulum/` only)

- `pendulum.py` — model, input laws, DOP853 dense trajectory, `PendulumScene`.
- `test_pendulum.py` — 16 behavioural contract tests (16 passed).
- `pendulum_design_calc.py`, `revised_design_result.json` — reproducible
  design calculator for the 2 s balance and revised trajectory.
- `README.md`, `DESIGN.md` — model, phases, visual contract, commands.
- `SESSION_PROGRESS.md`, `decisions.tsv` — this log.

- `pytest test_pendulum.py -v` — **17 passed in ~1.5 s**. Contracts cover
  the corrected page RHS, event-computed capture, closed-form balance, release
  tolerances, pulse window, passive-tail decay, terminal state, signed linear
  arrow lengths with whole-arrow envelopes down to `1e-6`, label set
  (`l`, `theta`, `mg` only), frame containment at enlarged view height 6.4,
  one clock with no per-frame integration, video/model-time mapping, and the
  independent physical-torque reference integration.
- `/opt/miniconda3/bin/python pendulum_design_calc.py` exited 0; terminal state:
  `theta = 0.00014101273928619193 rad`, `omega = 7.324834299572504e-06 rad/s`.
- Final render with
  `/opt/miniconda3/bin/python -m manim render pendulum.py PendulumScene --media_dir ./media/vector-revision-final`
  completed. MP4: 1440×1080, H.264 High yuv420p, 30 fps, 1045 frames,
  SHA-256 `25855772bdc6ecf235ce14434fb5c484e4e5bee24e7a6c6f7ade6a4f54ed51ae`.
  Chromium element playback was not observable in the headless environment;
  GUI pixel playback is unavailable because the workstation screen was locked,
  and no end-to-end browser observation exists for this render.
- Hashes: `pendulum.py`
  `0a52085d0eb3f6cf37a045c165e384728fa84c6afca4331d28b04640143ba7fb`
  (22750 bytes); `test_pendulum.py`
  `f21f2226308fde58497d3b9031f00a34b4aadb923c8101691ab40a44968c9767`
  (18308 bytes); `pendulum_design_calc.py`
  `da6e069bdc9f8602e518a3573fa2f75fd03651c036d17e21c112c92cddd69d9a`
  (5601 bytes); `revised_design_result.json`
  `94dc424ed6c2f811dbbedac46a653de0ca125bc678b09f03bc42fbc0152e8a99`
  (582 bytes); final MP4 `25855772bdc6ecf235ce14434fb5c484e4e5bee24e7a6c6f7ade6a4f54ed51ae`
  (757188 bytes).
- Frame timeline: uniform 30 fps (deltas 0.033333/0.033334), strictly
  monotonic, 1045 frames.
- No closing-hold measurement was made for this render.
- Eight keyframes in `media/vector-revision-final/keyframes/` at nominal
  phase-boundary sample times (`t=0.00, 2.90, 3.50, 5.80, 6.40, 8.50,
  13.00, 34.70` s); all hashes recorded in
  `media/vector-revision-final/verification.json`.
- Code review (`media/vector-revision-final/code_review.md`):
  PASS on complete arrow geometry including whole-arrow envelopes, tip extent,
  exact endpoints for signed lengths down to `1e-6`, timing, labels
  (`l`, `theta`, `mg` only), and tangential-resultant scope. Visual review
  (`media/vector-revision-final/vision_review_pendulum.md`):
  PASS on eight sampled final keyframes; continuous timing and GUI playback
  are not inferred from those samples. Final mathematical sign-off is PASS
  after correcting force units, normalized-rate wording, historical
  second-order oscillator explanation, and velocity-arrow scale/cutoff
  descriptions.
## Open items

- GUI pixel playback could not be confirmed in this session because the
  workstation screen was locked; no end-to-end browser observation exists for
  this render.
- Slidev integration stays with the main coordinator, as the brief requires.
