# center — linear centre portrait

Closed elliptical orbits of a linear centre (`A = [[0,-1],[4,0]]`, eigenvalues ±2i), drawn in the course palette.

## Files

- `center.py` — the scene (`CenterPortrait`); imports `utils.py` for the pane frame, page colour, palette and grid clipping.
- `center.mp4` — checked-in delivery copy (1440x1440, 30 fps, 450 frames).
- `PROGRESS.md`（§ linear_singular_point_portraits/center/ACCEPTANCE.md） — acceptance notes for this portrait.
- `ffprobe.txt`, `last_frame.png` — recorded probe and closing still.

## Render

The module pins the 6.9-unit square frame but leaves the pixel size to the command line.

```bash
cd linear_singular_point_portraits/center
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  -r 1440,1440 --fps 30 center.py CenterPortrait
```

Output: `media/videos/center/1440p30/CenterPortrait.mp4`.
A quick draft is `-r 720,720 --fps 15` (no module pin overrides it).

## Verification

There is no test module. Check that the module imports and the delivered film matches its spec:

```bash
cd linear_singular_point_portraits/center
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import center'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 center.mp4
```