# Pendulum scene — corrected model, visual contract and verification

## Model

The lecture page this scene replaces (`slides.md`, section `0.2 例:线性化`) states

```text
m l theta_ddot = -m g sin(theta) - k theta_dot
```

with `m` the bob mass, `l` the (massless, rigid) rod length, `theta` the angle
from the downward vertical, `k` the viscous damping coefficient and `g` gravity.
Dividing by `m l` gives the normalised damping `k/(m l) = 0.8`; an earlier brief
wrote `k/(m l^2)`, which is void.

The scene integrates

```text
m l theta_ddot = -m g sin(theta) - k theta_dot + u + d
```

with `m=1`, `l=1.5`, `g=9.81`, `k=1.2`. `u` and `d` are tangential forces;
their physical torques are `l*u` and `l*d`. With `u = d = 0` the equation
reduces exactly to the page equation, so the "two equilibria" narrative stays self-consistent.

The upright equilibrium `theta = pi` is an **unstable saddle** of the passive
system. It is held in the animation only by the control force; the scene never
presents it as a passive attractor. The bottom `theta = 0` is the passive
attractor and the final resting state.

## Phases (model time)

| # | Phase | Model time | Law |
|---|---|---|---|
| 1 | Passive launch | `0` → `1.0110171436007687` (event-computed) | `u=0`, `d=0`; `theta0 = 40°`, `omega0 = -7.2 rad/s` (downward); captured at `theta = -pi + 0.2` |
| 2 | Controlled balance | capture → capture + `2.0 s` | `u = m g sin(theta) + k omega - m l (16 e + 8 omega)`, `e = wrap(theta - pi)`, `d = 0` |
| 3 | Disturbance pulse | release → release + `0.2 s` | `u = 0`, `d = 0.5 sin^2(pi*elapsed/0.2)` |
| 4 | Passive tail | pulse end → pulse end + `26 s` | `u = 0`, `d = 0` |

Substituting the control law into the page equation cancels gravity and the
viscous term exactly and leaves the closed loop

```text
theta_ddot = -16 e - 8 omega
```

whose characteristic polynomial `s^2 + 8 s + 16` has the double root `s = -4`;
the balance is critically damped. At the 2 s release, the actual state is
approximately `theta = -pi + 5.1e-5 rad`, `omega = -2.1e-4 rad/s`; it is not
snapped to the equilibrium.

The terminal state is approximately `theta = 1.4101e-4 rad` and
`omega = 7.32e-6 rad/s`: the pendulum comes to rest at the bottom equilibrium
`theta = 0`, with the small non-zero residual that the damped solution actually
has. It is not snapped or faded.

`pendulum_design_calc.py` reproduces the design independently and writes
`revised_design_result.json`.

## Offline trajectory

Four dense segments are integrated with `scipy.integrate.solve_ivp`
(`DOP853`, `rtol = 2e-11`, `atol = 2e-13`, `max_step = 0.01`) and stored with
`dense_output=True`. The animation samples those solutions; the frame updater
never integrates (the contract test patches `solve_ivp` to raise and drives the
updater through eight phase-boundary times).

## Playback

A single `ValueTracker` holds model time. Video plays model time at 1:1 except
the 0.2 s disturbance window, which is stretched fourfold
(`SLOWMO_FACTOR = 0.25`) so the pulse is visible.

`video_time(model)` maps nominal model seconds to nominal video seconds, and
`model_time_at_video_time(video)` is its inverse. Encoded frame timestamps lie
on the output frame grid, so sampled visual times are quantized to frame
intervals. `model_time_rate_func(progress)` returns model time divided by
`END_TIME`; the tracker value is
`model_time_rate_func(progress) * END_TIME`. With the current 2 s balance,
`MOTION_VIDEO_S` and `TOTAL_S` are derived from the event-computed phase times,
the 3 s opening hold, and the 2 s closing hold.

## Visual contract

Display geometry is deliberately separate from physics: pivot `(0,0)`, locus
circle radius `DISPLAY_LENGTH = 2.3`, rod stroke width `5.0`, bob radius
`0.105`, pivot cue radius `0.095`, vertical reference length `2.1`. The view
height is `6.4` scene units to contain the enlarged vectors and labels.

| Element | Encoding |
|---|---|
| Angular velocity arrow (blue) | `bob + 0.16 * omega * tangent(theta)`; length is `0.16 * abs(omega)` scene units, signed direction follows `omega`; no text label |
| Tangential resultant arrow (green) | `bob + 0.104 * F_t * tangent(theta)` with `F_t = -m g sin(theta) - k omega + u + d`, the summed tangential forces in the lecture equation; radial constraint force is excluded; annotated `F_t` |
| Gravity arrow (red) | straight down from the bob, length `0.052 * m * g`; annotated `mg` |
| Friction arrow (orange) | `bob + 0.104 * (-k omega) * tangent(theta)`; annotated `-k theta` and anchored next to the moving mass |
| Disturbance arrow (chocolate) | `bob + 0.624 * d * tangent(theta)` |
| Arrowheads | bounded by `min(0.07, 0.25 * abs(length))`; shaft lengths remain linear in each signed value with fixed per-kind scales; different arrow colors are separate force components and are not scaled for graphical vector addition |
| Disturbance marker | expanding warm ring on the bob, only while `d != 0` |
| Pivot cue | blue while the controller holds the top, grey afterwards |
| Theta indicator | thin open arc of radius `0.30` from the downward vertical to the rod, with a small `theta` label on it; it fades out for `abs(theta) < 0.15 rad` where the angle is degenerate |

On-screen variable labels are `l`, `theta`, and `mg`; the arrow annotations are
`-k theta` on the damping arrow and `F_t` on the tangential resultant. Standalone
`m`, `k` and `g` labels are omitted, and there is no velocity-derivative label
and no control-force arrow. Arrow annotations hide while their arrows are
shorter than `ARROW_LABEL_MIN_LENGTH = 0.18`; arrow lengths themselves remain
proportional to their values.

## Provenance

`media/final/` and `media/preview/` are historical outputs of the superseded
pumped/force-arrow design. They are **not** evidence for this source revision.
The current evidence is `media/vector-revision-final/` (final MP4, keyframes,
`verification.json`). `media/vector-revision-preview/` is a historical render
from the previous force scales and frame height, not current evidence.
