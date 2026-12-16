# global_stability — global stability without attraction

Conservative Duffing orbits that stay bounded everywhere but never converge, with the frozen streamlines shared from `_shared/`.

## Files

- `global_stability.py` — the scene (`GlobalStability`); imports `utils.py` for the palette and `_shared/` for the flow layer.
- `global_stability.mp4` — canonical delivery copy (1440x1080, 30 fps, 1200 frames), byte-identical to the render output `videos/global_stability/1080p30/GlobalStability.mp4`.
- `videos/global_stability/1080p30/GlobalStability.mp4` — render output kept in place (1440x1080, 30 fps, 1200 frames).
- `PROGRESS.md`（§ stability_definition/global_stability/validation.md） — numerical and visual validation notes.
- `设计与数学验证.md` — design and maths notes.
- `images/` — stills referenced by the notes.

## Render

The module pins no resolution, so the delivery spec comes from the command line.

```bash
python3 -B tools/render_takes.py --only global_stability
```

Output: `media/videos/global_stability/1080p30/GlobalStability.mp4`.
There is no preview switch; `-ql` gives an 854x480 draft at 15 fps in about four minutes.

Expect roughly eight minutes at delivery size: the flow layer integrates its streamlines on the first frame.

## Verification

There is no dedicated test module; the shared flow fields are covered by `stability_definition/_shared/test_stability_flow_field.py` (see the repository README for its known failures).

```bash
cd stability_definition/global_stability
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import global_stability'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 videos/global_stability/1080p30/GlobalStability.mp4
```