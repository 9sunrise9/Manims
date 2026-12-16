# lyapunov_stability — Lyapunov stability of the undamped Duffing equilibrium

Closed conservative orbits that stay inside every epsilon-neighbourhood, drawn against the shared frozen streamline layer.

## Files

- `lyapunov_stability_animation.py` — the scene (`LyapunovStabilityAnimation`); imports `utils.py` for the palette and `_shared/` for the flow layer.
- `lyapunov_stability_animation.mp4` — checked-in delivery copy (1440x1080, 30 fps, 810 frames).
- `PROGRESS.md`（§ stability_definition/lyapunov_stability/SESSION_PROGRESS.md） — development record.

## Render

`LYAPUNOV_SMOKE` is a non-empty switch: any value other than the empty string selects the 854x480 / 15 fps draft.

```bash
cd stability_definition/lyapunov_stability
# preview
LYAPUNOV_SMOKE=1 PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  lyapunov_stability_animation.py LyapunovStabilityAnimation
# delivery (1440x1080, 30 fps)
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  lyapunov_stability_animation.py LyapunovStabilityAnimation
```

Output: `media/videos/lyapunov_stability_animation/<tag>/LyapunovStabilityAnimation.mp4`.
The module does not pin the frame size, so a passing `-r`/`--fps` still wins over the switch.
The delivery render takes about five minutes; the preview about three.

## Verification

There is no dedicated test module; the flow-field geometry is covered by `stability_definition/_shared/test_stability_flow_field.py`.

```bash
cd stability_definition/lyapunov_stability
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import lyapunov_stability_animation'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 lyapunov_stability_animation.mp4
```