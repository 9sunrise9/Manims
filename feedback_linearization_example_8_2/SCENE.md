# feedback_linearization_example_8_2

Chart homotopy from the physical display of Example 8.2 to its design coordinates.

## Files

- `scene.py` — the scene (`Example82CoordinateWarp`); imports `utils.py` for the shared page colour.
- `verify_feedback_linearization_example_8_2.py` — independent numerical verification of the chart, its inverse and the axis images.
- `verify_out.txt` — recorded output of `verify_feedback_linearization_example_8_2.py`.
- `ffprobe.txt` — recorded stream probe of the delivered film.
- `example_82_coordinate_warp.mp4` — checked-in delivery copy (1920x1080, 30 fps, 801 frames).
- `final_frame.png`, `poster.png` — stills from the delivered film.

## Render

The module pins no resolution, so the delivery spec comes from the command line.

```bash
python3 -B tools/render_takes.py --only example_8_2
```

Output: `media/videos/scene/1080p30/Example82CoordinateWarp.mp4` (historical render path; not in repo), 1920x1080, 30 fps, 801 frames.
There is no preview switch; `-ql` gives a quick 854x480 draft at 15 fps.

## Verification

```bash
cd feedback_linearization_example_8_2
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B verify_feedback_linearization_example_8_2.py    # numbers, chart, axes
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 example_82_coordinate_warp.mp4
```