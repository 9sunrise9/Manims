# Development record — autonomous_coordinate_linearization_3d

## Session

- Parent session ID: `01a166da-ebf7-76b8-8228-c28354cddab5` (main/orchestrating session, supplied by the parent agent).
- This child agent is `LargerEquationText`; it executed the change below in the same
  parent session. The IDs above and below are the parent's — the child did not run
  a separate top-level session.
- Date: 2026-10-25.

## User request

Enlarge the two endpoint equation panels, align both fully inside the top-right
corner of the raster, then render the final HD video, refresh the preview, the
README delivery metadata and the development record, and open the video.

The parent relayed an additional requirement: write the development record
including the session ID, and add the approved scene-specific preference to the
root `ANIMATION_STYLE_GUIDE.md`.

## What changed

Only two files were edited in the scene directory: `scene.py` and `README.md`,
plus the new `DEV_NOTES.md` and one appended bullet in the root
`ANIMATION_STYLE_GUIDE.md`. No geometry, camera, trajectory, grid, axis, arrowhead
or marker code was touched.

### Equation panel font size

`scene.py` constant `EQUATION_PANEL_FONT_SIZE`: **34 → 48**.

### Panel anchoring

The old anchor was a hard-coded raster *centre* of the plate,
`EQUATION_PANEL_ANCHOR_PX = (1500.0, 120.0)`. With the larger font the x panel
(`\dot x_3 = -x_3 + 2x_1(x_2+x_1^2)`) is much wider, so a guessed centre near
the right border risked clipping the longest row.

The anchor is now a **margin from the frame borders**, and it is computed from
the plate's own measured raster bounding box:

- new constant `EQUATION_PANEL_MARGIN_PX = 24.0` (raster pixels, to the right
  and top borders);
- `place_system_panel(panel, margin_px=None)` measures
  `panel.plate.width`/`panel.plate.height` in scene units, converts them to
  raster pixels with `frame_scale()`, and puts the plate centre at
  `(PIXEL_WIDTH - margin - width/2, margin + height/2)`.

Both the x panel and the z panel are placed with the **same** top-right margin
anchor, so they are aligned identically in the corner and neither can be
clipped by the right frame edge, whatever its width. The plate and the glyph
are moved to the same target, so the plate always sits exactly behind its
glyph.

`EQUATION_PANEL_ANCHOR_PX` and its docstring were removed; nothing else
referenced them.

### User permission for occlusion

The user explicitly allowed the opaque white plate of the enlarged panel to
cover a curve or a coordinate axis that runs behind it. This permission is
scoped to this scene and to these two panels. It is not applied anywhere else,
and it does not change the drawn geometry: a covered curve or axis is still
drawn, it is simply painted over in the corner region.

### Mathematics unchanged

The two TeX strings `X_SYSTEM_TEX` and `Z_SYSTEM_TEX` were not touched. They
still state exactly the implemented model: the physical system
`\dot x_1=-x_1`, `\dot x_2=-x_2+x_1^2`, `\dot x_3=-x_3+2x_1(x_2+x_1^2)` and the
design system `z_dot = -z`. The phase behaviour is unchanged: the x system is
visible during the x run (0–8 s) and fades out over the last 0.4 s; **no panel
is shown during the 8–14 s chart morph**; the z system fades in over 14–14.4 s
and stays to the end.

## Render

Command, run in `autonomous_coordinate_linearization_3d/`:

```sh
manim --config_file ./manim.cfg -r 1800,1200 --fps 30 scene.py AutonomousCoordinateLinearization3D
```

Final output: `media/videos/AutonomousCoordinateLinearization3D.mp4`

- H.264, 1800×1200 (3:2), 30 fps, 744 frames, 24.800 s, 5,287,131 bytes.
- SHA-256: `9216c6f42f128e95ed3d6f3e969928f5fc195376ebff6dbd76967189a890b694`

Preview regenerated from the final MP4 with
`ffmpeg -i <final> -vf "fps=15,scale=900:600" -frames:v 372`:
`media/videos/autonomous_coordinate_linearization_3d_preview.mp4`, 900×600,
15 fps, 372 frames, 24.800 s.
SHA-256: `876540808ea2dca21c7303c74a682e3980622a887812174e0ad2344cfe9bc17b`

## Verification actually performed

- Focused test module: `python3 -m unittest autonomous_coordinate_linearization_3d.test_autonomous_coordinate_linearization_3d`
  → **28 tests, OK**.
- `ffprobe` on the final MP4: dimensions, frame rate, frame count, duration and
  byte size as quoted above; `shasum -a 256` on both the final and the preview.
- Two frames extracted from the **final** MP4 and inspected visually:
  `t = 2 s` (x panel visible) and `t = 18 s` (z panel visible). In both frames
  the complete bracketed system is legible, the right edge of the longest row
  (`\dot x_3 = -x_3 + 2x_1(x_2+x_1^2)`) is inside the frame, and both panels
  sit in the same top-right corner. The x panel in the `t = 2 s` frame does
  cover a short piece of the x3 axis and the grid behind it, which is the
  occlusion the user permitted.
- The final MP4 was opened in the system player.

Not performed: an independent visual-agent review of the new frames, a
full-length continuous-motion proof, and Slidev integration (not requested).
