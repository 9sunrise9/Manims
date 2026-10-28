# LaSalle invariance: graphics-only companion

This topic directory contains the standalone Manim scene `LaSalleInvariance` and its verification script. The animation is a graphics-only companion: it has no titles, labels, formulas, letters, numbers, annotations, captions, or voiceover.

## Model represented

The scene uses the internally consistent state-space pendulum model with `m=l=g=1`, `k=0.4`:

- `theta_dot=omega`
- `omega_dot=-sin(theta)-0.4 omega`
- `V=0.5 omega^2 + 1 - cos(theta)` and `Vdot=-0.4 omega^2`
- Initial state `(pi/2,0)` and fixed sublevel `Omega_C={V<=1.5}`, restricted to the central well.

The fixed horizontal segment depicts `E={omega=0}` inside the fixed compact invariant region. Static nested energy contours are references, not paths of motion. Conceptual flow-map markers begin at distinct points of `E` and are each integrated under the true vector field: off-center markers leave the segment in opposite vertical directions while the central equilibrium remains stationary and visually distinct. Before this separate geometric inspection begins, the physical initial-state marker and path display are hidden; they reappear at the original initial state after the conceptual markers disappear, then the actual physical trajectory starts.

The physical solution is numerically integrated from `(pi/2,0)`, initially moves downward, crosses `E` repeatedly as it loses energy, and approaches the origin without finite-time capture. Its final position remains measurably separated from the equilibrium marker. The boundary and reference contours remain fixed throughout.

The source slide's displayed scalar second-order equation contains a transcription inconsistency; this scene follows its mutually consistent state equation, energy, and energy derivative instead.

## Numerical integration and rendering

Both the conceptual flow-map states and physical trajectory use SciPy `solve_ivp(method="DOP853", rtol=1e-11, atol=1e-13)`. The conceptual points are separately integrated over the brief flow-map phase; the physical path uses a dense set of reference samples on `[0,9]` and is animated over 18 seconds before the final hold.

```bash
python lasalle_invariance/verify_lasalle_invariance.py
manim -ql --disable_caching --media_dir lasalle_invariance/media lasalle_invariance/lasalle_invariance.py LaSalleInvariance -o lasalle_invariance_preview.mp4
```

Render output and working media stay within this topic directory. No course-tree copy is part of this workflow.
