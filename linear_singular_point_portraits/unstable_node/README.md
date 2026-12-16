# unstable_node — linear unstable-node portrait

Orbits of a linear unstable node (`A = [[4,1],[2,5]]`, eigenvalues 3 and 6) from 24 initial states, revealed out of the visible source.

## Files

- `unstable_node.py` — the scene (`UnstableNode`); imports `utils.py` for the palette.
- `verify_unstable_node.py` — numerical verification of the eigenstructure, entry/exit events and palette.
- `unstable_node.mp4` — checked-in delivery copy (1440x1440, 30 fps, 450 frames).
- `PROGRESS.md`（§ linear_singular_point_portraits/unstable_node/ACCEPTANCE.md） — acceptance notes for this portrait.
- `ffprobe.txt`, `last_frame.png` — recorded probe and closing still.

## Render

The module pins the 6.8-unit square frame but leaves the pixel size to the command line.

```bash
cd linear_singular_point_portraits/unstable_node
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  -r 1440,1440 --fps 30 unstable_node.py UnstableNode
```

Output: `media/videos/unstable_node/1440p30/UnstableNode.mp4`.
A quick draft is `-r 720,720 --fps 15` (no module pin overrides it).

## Verification

```bash
cd linear_singular_point_portraits/unstable_node
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B verify_unstable_node.py
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 unstable_node.mp4
```