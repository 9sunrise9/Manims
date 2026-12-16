# saddle — linear saddle portrait

Hyperbolic orbits of a linear saddle (`A = [[-2,-3],[-6,-5]]`, eigenvalues -8 and 1), with the drawn separatrices.

## Files

- `saddle.py` — the scene (`SaddlePortrait`); imports `utils.py` for the pane frame, palette and grid clipping.
- `saddle.mp4` — checked-in delivery copy (1440x1440, 30 fps, 450 frames).
- `assets/` — SVG assets the scene loads (`SVGMobject`).
- `PROGRESS.md`（§ linear_singular_point_portraits/saddle/ACCEPTANCE.md） — acceptance notes for this portrait.
- `ffprobe.txt`, `last_frame.png` — recorded probe and closing still.

## Render

The module pins 1440x1440 at 30 fps, so quality flags are ignored; never pass `-ql`/`-qh`/`-r`.

```bash
cd linear_singular_point_portraits/saddle
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  saddle.py SaddlePortrait
```

Output: `media/videos/saddle/1440p30/SaddlePortrait.mp4`.

## Verification

No test module. The scene ships an eigenstructure check:

```bash
cd linear_singular_point_portraits/saddle
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import saddle; saddle.verify_eigenstructure()'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 saddle.mp4
```