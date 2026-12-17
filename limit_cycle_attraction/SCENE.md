# Van der Pol limit-cycle attraction

This animation presents one mathematical idea: seven selected trajectories from representative geometric interior and exterior regions approach the same Van der Pol closed orbit. This is not a claim about every phase-space state (the origin is an equilibrium). The trajectories do not converge to the same state point; their long-time motion approaches the same cycle geometry. The neutral periodic-orbit comparison is a separate knowledge point and is deliberately excluded.

## Model and numerical construction

The scene models

\[
\dot{x}=v,\qquad \dot{v}=-(x^2-1)v-x.
\]

It integrates seven representative initial states with SciPy DOP853 over \(0\le t\le40\), using 4001 samples. Seven launches are staggered across scene time 0–14; each marker holds at its initial state for one second, then follows its numerical solution at unit model-time speed. The final hold makes the scene 41 seconds long. The gold orbit is the last complete cycle of the \((3,0)\) solution. Sixteen sparse symmetric gray-blue streamlines from the Van der Pol field are shown initially; 48 additional fixed streamlines appear at scene time 30, for a total of 64 (fourfold density). Traveling cosine brightness crests and smooth endpoint fades style the lines; only coordinate axes have arrowheads.

This numerical visualization is not an analytic proof of limit-cycle existence, uniqueness, or attraction. See the topic guide for mathematical assumptions and Liénard-theorem context.

## Checks

Run the independent numerical verification:

```sh
python3 -B limit_cycle_attraction/verify_limit_cycle_attraction.py
```

Run the real-scene phase-plane contract test:

```sh
python3 -B -m unittest limit_cycle_attraction.test_limit_cycle_attraction
```

The 13 scene contract tests construct the real scene with playback suppressed and assert exactly one `Axes`, seven distinct live `Dot`s, zero state arrows (the axes retain their arrowheads), and 64 sparse symmetric background streamlines after the density increase at scene time 30. They exercise the real delayed-marker updater before and after launch, check that the 0–14-second schedule and one-second stationary hold are respected, confirm that history stays hidden during the hold, verify that the gold cycle uses the last complete cycle of `(3,0)`, and check that fixed streamline geometry is unchanged while the traveling brightness crest moves smoothly.

## Scene and delivery state

Source: `limit_cycle_attraction.py`, class `LimitCycleAttraction`. Output: silent 1440×1080 (4:3), 30 fps, 41 seconds.

The rendered MP4 was copied to `Nonlinear_course/slidev/Lecture1/figures/limit_cycle_attraction.mp4`, at the reference `Nonlinear_course/slidev/Lecture1/slides.md:1152`. Destination metadata: silent H.264, 1440×1080, 30 fps, 41 seconds, 3,068,064 bytes. Destination SHA-256 is `9b6cc0434cea73eeb22d9497be041c3518e17aff1643346743c434f79c507b9c`, matching the source render. The deck was not built and browser playback was not verified.
