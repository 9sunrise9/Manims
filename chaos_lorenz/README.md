# chaos_lorenz

One Lorenz trajectory drawn as a live 3-D trail with no on-screen explanatory text.

## Files

- `lorenz_chaos.py` — the scene (`LorenzChaos`); imports `utils.py` for the shared page colour.
- `LorenzChaos.mp4` — checked-in delivery copy.
- `PROGRESS.md`（§ chaos_lorenz/研制总结.md）— development notes.

## Render

The module pins 1200x800 at 30 fps, so quality flags are ignored; never pass `-ql`/`-qh`/`-r`.

```bash
cd chaos_lorenz
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  lorenz_chaos.py LorenzChaos
```

Output: `media/videos/lorenz_chaos/800p30/LorenzChaos.mp4`, 1200x800, 30 fps, 810 frames.

`LorenzChaos.mp4` predates this source spec: it is 1280x720. Re-rendering from the current source gives 1200x800.

## Verification

There is no test module. Check the render directly:

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 media/videos/lorenz_chaos/800p30/LorenzChaos.mp4
```