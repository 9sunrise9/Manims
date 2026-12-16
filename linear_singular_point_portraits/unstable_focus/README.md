# unstable_focus — linear unstable-focus portrait

Outward clockwise spiral of a linear unstable focus (`A = [[-1,2],[-4,3]]`, eigenvalues 1 ± 2i) from seven unit-circle seeds.

## Files

- `unstable_focus.py` — the scene (`UnstableFocus`); imports `utils.py` for the palette.
- `unstable_focus.mp4` — checked-in delivery copy (1440x1440, 30 fps, 450 frames).
- `PROGRESS.md`（§ linear_singular_point_portraits/unstable_focus/ACCEPTANCE.md） — acceptance notes for this portrait.
- `ffprobe.txt`, `last_frame.png` — recorded probe and closing still.

## Render

The module pins 1440x1440 at 30 fps, so quality flags are ignored; never pass `-ql`/`-qh`/`-r`.

```bash
cd linear_singular_point_portraits/unstable_focus
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  unstable_focus.py UnstableFocus
```

Output: `media/videos/unstable_focus/1440p30/UnstableFocus.mp4`.

## Verification

There is no test module. Check that the module imports and the delivered film matches its spec:

```bash
cd linear_singular_point_portraits/unstable_focus
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import unstable_focus'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 unstable_focus.mp4
```