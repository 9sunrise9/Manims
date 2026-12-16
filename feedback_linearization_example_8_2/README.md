# feedback_linearization_example_8_2

Chart homotopy from the physical display of Example 8.2 to its design coordinates.

## Files

- `scene.py` — the scene (`Example82CoordinateWarp`); imports `utils.py` for the shared page colour.
- `verify.py` — independent numerical verification of the chart, its inverse and the axis images.
- `verify_out.txt` — recorded output of `verify.py`.
- `ffprobe.txt` — recorded stream probe of the delivered film.
- `example_82_coordinate_warp.mp4` — checked-in delivery copy (1920x1080, 30 fps, 801 frames).
- `final_frame.png`, `mid_warp.png`, `poster.png` — stills from the delivered film.

## Render

The module pins no resolution, so the delivery spec comes from the command line.

```bash
cd feedback_linearization_example_8_2
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  -r 1920,1080 --fps 30 scene.py Example82CoordinateWarp
```

Output: `media/videos/scene/1080p30/Example82CoordinateWarp.mp4`, 1920x1080, 30 fps, 801 frames.
There is no preview switch; `-ql` gives a quick 854x480 draft at 15 fps.

## Verification

```bash
cd feedback_linearization_example_8_2
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B verify.py    # numbers, chart, axes
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 example_82_coordinate_warp.mp4
```