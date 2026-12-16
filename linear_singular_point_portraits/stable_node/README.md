# stable_node — linear stable-node portrait

Orbits of a linear stable node (`A = [[-4,-1],[-2,-5]]`, eigenvalues -3 and -6) from 24 initial states, source to sink.

## Files

- `stable_node.py` — the scene (`StableNode`); imports `utils.py` for the page colour, palette and grid clipping.
- `stable_node.mp4` — checked-in delivery copy (1440x1440, 30 fps, 450 frames).
- `PROGRESS.md`（§ linear_singular_point_portraits/stable_node/ACCEPTANCE.md） — acceptance notes for this portrait.
- `ffprobe.txt`, `last_frame.png` — recorded probe and closing still.

## Render

The module pins the 7.8-unit square frame but leaves the pixel size to the command line.

```bash
cd linear_singular_point_portraits/stable_node
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  -r 1440,1440 --fps 30 stable_node.py StableNode
```

Output: `media/videos/stable_node/1440p30/StableNode.mp4`.
A quick draft is `-r 720,720 --fps 15` (no module pin overrides it).

## Verification

There is no test module. Check that the module imports and the delivered film matches its spec:

```bash
cd linear_singular_point_portraits/stable_node
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import stable_node'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 stable_node.mp4
```