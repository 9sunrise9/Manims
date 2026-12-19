# chaos_lorenz

Two Lorenz live-trail scenes with no on-screen explanatory text.

## Files

- `lorenz_chaos.py` — the wide scene (`LorenzChaos`, 1200x800@30) with x/y/z axis labels; imports `utils.py` for the shared page colour.
- `LorenzChaos.mp4` — checked-in delivery copy of the wide scene.
- `lorenz_half_column.py` — the reconstructed half-column scene (`LorenzHalfColumn`, 1116x1020@30) with no labels; imports `utils.py` for the shared page colour and reuses the sibling scene's trail/axis colour literals.
- `lorenz_chaos-half-column.mp4` — checked-in delivery copy of the half-column scene.
- `PROGRESS.md`（§ chaos_lorenz/研制总结.md）— development notes.

## Half-column reconstruction

The half-column film is a reconstruction of the current Lorenz model in this
repository. Its view follows the lecture figure (`hudie.png`: phi = 60°,
theta = -60°, frame centre [-0.03443915, -0.01893328, 0.10941638], frame height
9.88) and its initial conditions are (1, 2, 3) and (1.5, 2, 3).
It is **not** a reproduction of the historical Manim 0.20.1 source: that
source is not recoverable from this repository or its history.

## Render

Both modules pin their pixel size and frame rate at module level, so quality
flags are ignored; never pass `-ql`/`-qh`/`-r`.

```bash
# Wide scene (--only matches name or directory substrings):
python3 -B tools/render_takes.py --only chaos_lorenz
# Half-column only:
python3 -B tools/render_takes.py --only lorenz_half_column
```

Outputs (under the default `--out-dir /tmp/render-takes`):

- `chaos_lorenz`: `/tmp/render-takes/chaos_lorenz/videos/lorenz_chaos/800p30/LorenzChaos.mp4`
  (1200x800, 30 fps, 810 frames, 27.000000 s)
- `lorenz_half_column`:
  `/tmp/render-takes/lorenz_half_column/videos/lorenz_half_column/1020p30/LorenzHalfColumn.mp4`
  (1116x1020, 30 fps, 810 frames, 27.000000 s)

## Delivery specs

| File | Resolution | FPS | Frames | Duration | Codec |
| --- | --- | --- | --- | --- | --- |
| `LorenzChaos.mp4` | 1200x800 | 30/1 | 810 | 27.000000 s | H.264/yuv420p, no audio |
| `lorenz_chaos-half-column.mp4` | 1116x1020 | 30/1 | 810 | 27.000000 s | H.264/yuv420p, no audio |

## Verification

There is no test module. Check the renders directly:

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 chaos_lorenz/lorenz_chaos-half-column.mp4
ffmpeg -v error -xerror -i chaos_lorenz/lorenz_chaos-half-column.mp4 -f null -
```

## History

This run re-rendered the wide delivery from the current source: the previous `LorenzChaos.mp4` was 1280x720 (SHA-256 `c2a7bfa197c0f499db08f54ac7885b23f18c5b5821e5eb4c16240074a5d47bd3`, 616566 B) and predated the source's 1200x800 pin; the current delivery is 1200x800, SHA-256 `a49d63cf2c2859b59be60936ee94bd58d2021d24595d05059794346d30a89fc7`, 774837 B.
