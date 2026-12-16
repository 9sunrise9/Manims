# Autonomous coordinate linearization in 3D

This standalone Manim scene shows four exact solutions of a nonlinear autonomous system in physical coordinates, carries the coordinate grid and the complete solution curves through a globally invertible chart homotopy, then advances the same four solutions in linear coordinates. It has no feedback controller and draws no vector field or streamline.

**This pass shows the two endpoint systems.** The frame carries the coordinate grid, the three labelled physical axes with arrowheads, the four complete curves and their four moving markers, plus one fixed-in-frame equation panel: the physical system during the x run and the design system from the end of the chart morph onwards. No panel is shown while the intermediate chart is on screen, because the drawn dynamics during the morph is neither endpoint system.

Under the change of coordinates **all four** orbits become exact straight rays, because the linear system is `z_dot = -z`. Every one of them is curved in the physical chart, because `Phi` is nonlinear.

## Model

For `x = (x1, x2, x3)^T`, define

$$
\Phi(x)=\begin{bmatrix}
x_1\\
x_2+x_1^2\\
x_3+2x_1(x_2+x_1^2)
\end{bmatrix},\qquad
\Phi^{-1}(z)=\begin{bmatrix}
z_1\\
z_2-z_1^2\\
z_3-2z_1z_2
\end{bmatrix}.
$$

The linear system in `z = Phi(x)` is `z_dot = A z` with

$$
A=-I.
$$

The corresponding autonomous physical-coordinate system is

$$
\begin{aligned}
\dot x_1 &= -x_1,\\
\dot x_2 &= -x_2 + x_1^2,\\
\dot x_3 &= -x_3 + 2x_1(x_2+x_1^2).
\end{aligned}
$$

It obeys `D Phi(x) f(x) = A Phi(x)` exactly. The implementation provides scalar and batched forms of `Phi`, `Phi^{-1}`, `D Phi`, `f`, the homotopy, its inverse and Jacobian, and the displayed geometry mapping helpers in `model.py`.

## Chart homotopy

The same physical source point `x` is carried through

$$
H_s(x)=\begin{bmatrix}
x_1\\
x_2+s x_1^2\\
x_3+2s x_1(x_2+x_1^2)+\lambda(s)x_2^2
\end{bmatrix},\qquad
\lambda(s)=6.4s^2(1-s)^2,\qquad 0\leq s\leq1.
$$

Thus `H_0(x) = x` and `H_1(x) = Phi(x)`. For `q = H_s(x)`, set `a = q_1`, `b = q_2 - s a^2`, `p = q_2 + (1-s) a^2`; then the exact global inverse is

$$
H_s^{-1}(q)=\begin{bmatrix}a\\b\\q_3-2sap-\lambda(s)b^2\end{bmatrix}.
$$

The coordinate grid, all three physical axes, every point on all four complete trajectories, and all four moving markers use this same `H_s`. During the morph the model time is frozen; the scene does not interpret chart motion as additional physical velocity.

## Four exact rays and their initial amplitudes

The scene draws **four** exact trajectories of the same linear system `z_dot = -z`, all of them carried through the *same* chart homotopy `H_s`. Their initial design **directions** are

$$
v_0=(1,-1,1),\quad v_1=(-1,1,1),\quad v_2=(2,0,-2),\quad v_3=(1,1,-1),
$$

and each carries its **own** positive amplitude `k = (1.05, 1.12, 0.99, 1.14)`, so `z(0) = k_j v_j`. No two share a direction, so all four design orbits are genuinely distinct rays through the origin.

The first two and the last directions are three vertices of the regular tetrahedron. The third is deliberately **not** the fourth tetrahedral vertex `(-1,-1,-1)`: that vertex projects nearly end-on in the delivered three-quarter view. The replacement `(2,0,-2)` avoids that projection and remains separated from the other rays; its physical trajectory is recomputed exactly through `Phi^{-1}`, not assumed to preserve the previous curvature. Every direction has a non-zero `z1`, so every physical orbit has a genuinely parabolic projection in `x`.

The four amplitudes are fitted **individually** against the actual `Phi^{-1}`, the actual `H_s` and the delivered camera. A single common amplitude either clumps the four starts near the frame centre or pushes one of them out of the frame, because the four directions project very differently. Each value is the largest amplitude whose complete orbit, its opening marker and the intermediate `H_s` bulge all stay inside the frame; the marker centres at `s = 0` sit `545`, `535`, `676` and `545` px from the frame centre, in the outer frame band rather than around the origin.

At the delivered amplitudes the four physical starts `Phi^{-1}(k_j v_j)` are `(1.05,-2.15,3.26)`, `(-1.12,-0.13,3.63)`, `(1.98,-3.92,-1.98)` and `(1.14,-0.16,-3.74)`; the quadratic term of `Phi_inv` is clearly visible, so every physical orbit is genuinely curved, and all four opening markers stay fully inside the frame at every chart value.
Writing `r = e^{-t}`, every orbit is the exact closed form

$$
z_j(t) = k\, v_j\, r,
$$

and the physical states are `x_j(t) = Phi^{-1}(z_j(t))`. Nothing is integrated numerically. Each complete path is sampled at 1,201 equally spaced model times on `[0, 6]`.

At **unit** amplitude the four physical starts `Phi^{-1}(v_j)` are `(1,-2,3)`, `(-1,0,3)`, `(2,-4,-2)` and `(1,0,-3)`.


The amplitudes always scale the **design** state: the physical start is computed as `Phi_inv(k v_j)`, never by scaling `x` directly.

**All four design orbits are straight rays.** Because `z_dot = -z` has every direction as an eigendirection, each `z_j(t)` lies exactly on the ray through `k v_j`. Because `Phi` is nonlinear, each physical orbit `x_j(t)` is a genuine curve. The animation shows that contrast: four curved `x` orbits become four straight `z` rays.

## Composition and layout

The background is a **three-face coordinate grid**, not a volumetric net. It is the corner at `(C, C, C)` with `C = GRID_PLANE_OFFSET = -1.2`: a floor at `x3 = C` plus two rear walls at `x1 = C` and `x2 = C`. No plane at a positive coordinate value is drawn, so exactly the three faces that face the camera appear, and the frame reads as a grid with a floor and two walls instead of a flat sheet of crossing lines.

The plane offset, the lattice step and the line extents are **decoupled**. Every face carries the same one-dimensional source lattice of `GRID_LEVELS = 52` values spaced `GRID_STEP = 1.2` apart, spanning the source range `[-42.0, 19.2]`, and every face line runs that whole span along its own axis. The source range is asymmetric on purpose: `H_s` throws the far negative half of the grid deep behind the camera and the positive half far off to the side as the chart bends, so both ends of the range are needed for the *projected* grid to reach the raster border at every chart value. Source points outside the viewport are simply clipped by the border; the grid is never shrunk to keep them in. The corner lines shared by two faces are emitted once, so the grid is `6 * 52 - 3 = 309` source polylines, each sampled at 1,201 points (the long bent segments need fine sampling: the worst in-frame chord error of the drawn polyline is 0.6 px). Because the *source* lattice is exactly uniform, the opening grid is visibly evenly spaced in width, height and depth. It is **static** for the whole `x` run and is transported by `H_s` only during the chart morph, exactly like the axes and the orbits. The *drawn* grid is not uniform at intermediate chart values, because `H_s` is a genuine nonlinear chart.

The camera is fixed at `phi = 60 degrees`, `theta = 30 degrees`, with a zero frame centre, and points at the chart origin, which therefore projects exactly onto the frame centre for the whole homotopy. This is a true three-quarter view looking into the room corner: on screen the `x1` axis runs up and to the left, the `x2` axis to the right and the `x3` axis straight down the frame centre, so all three coordinate directions are distinct (pairwise screen-line angles `57`, `49` and `74` degrees). The earlier shot used `theta = 0`, which projected `x1` and `x3` onto the *same* vertical screen line and made the scene read as two-dimensional. The viewing direction is also well away from every initial ray direction: each of the four rays keeps at least 88% of its length on screen, so none is seen end-on. The projection uses a very large focal distance (`1e9`), so a straight design ray projects to a straight image segment at every depth instead of being bent by perspective.

During the chart morph the camera **zooms in uniformly**, from zoom `1.0` at `s = 0` to zoom `1.15` at `s = 1` (the zoom is `1 + 0.15 s`). This is a single isotropic factor centred on the frame origin: it changes the framing of the shot, not the geometry of the chart. It is not an anisotropic deformation — the chart is still carried by the same `H_s`, the model clock is still frozen during the morph, and the four straight design rays stay straight. The zoom is set before anything is projected, so the grid, the axes, the arrowheads, the curves, the markers and the label anchors all use the same zoom and nothing is scaled twice. The gain is deliberately modest because the per-orbit amplitudes already carry the four starts into the outer frame band; the bound is set by the **intermediate** chart, where the `lambda(s)` bulge makes the drawn orbits widest near `s = 1/2`. At `0.15` the four complete orbits and their markers keep at least `59` px of frame margin at every sampled chart value.

The display calibration `SCENE_SCALE` is a **single uniform positive scale** (`1.45`) about the chart origin, fixed for the whole animation. Space is not anisotropically stretched; camera orientation and the centred uniform zoom, not space warping, are what frame the four rays on screen.

The three physical axes are the chart images of the source segments `x1 in [-6.0, 6.0]`, `x2 in [-6.0, 6.0]`, `x3 in [-6.0, 6.0]`. Every span is symmetric about the origin, so each axis is drawn with an equal positive and negative arm and the origin stays exactly at the frame centre. Each axis is sampled at 801 points, so the visible part of its image stays smooth. The spans reach beyond the viewport, so the visible shaft is clipped in raster space to a frame inset of `24` px and the drawn axes cross the frame near its edges. Each axis carries a **filled, camera-facing triangular arrowhead** at the **positive end of the actually drawn, clipped shaft**: the apex is the last point of the clipped run and the direction is the tangent of the last drawn samples. No shaft projects past the arrow tip; the clipped run keeps increasing-coordinate ordering and stays connected to the origin, and because clip sampling is interpolated, the head slides smoothly along its axis as the frame-edge boundary moves instead of jumping. The head is transported by the same `H_s`-driven clip as the shaft itself.

The axis labels are `x_1`, `x_2`, `x_3` at every chart value. They are never swapped for `z`-labels. Each label is typeset at font size 42 and is anchored **immediately behind the arrowhead of its own axis**: the anchor walks back along the axis's raster tangent from the clipped positive tip by the arrow length (44 px), the clearance gap (8 px), a per-axis extra gap (0, 0, 50 px) and the half-extent of the glyph box along the tangent, then steps sideways along the axis's own screen perpendicular by a constant (34, 30, -30 px). Because the tip, the tangent and the offsets are all functions of the clipped run, each label rides its own axis continuously through the morph with no frame-edge jump. The inset and offsets are chosen by hand so the glyph boxes stay inside the raster frame and never overlap one another or an arrowhead at any sampled chart value, without a collision search or a per-frame clamp. The extra x3 back gap keeps the x3 glyph clear of the x1 glyph while both heads briefly share the top frame edge. Each label carries a small opaque white backing plate with 2 px of padding, painted above the axes and the trajectories and below the state markers.

The x2 axis is **the same physical axis before and after the morph**, and that is correct. `Phi` fixes the `x2` axis pointwise: `Phi(0, b, 0) = (0, b, 0)`, so the image of the physical `x2` axis is exactly the same straight line in both charts. The homotopy bends the *interior* of that axis, `H_s(0, b, 0) = (0, b, lambda(s) b^2)`, and `lambda(s)` vanishes at both `s = 0` and `s = 1`, so the two endpoints of the axis stay fixed and only the middle bows. The camera's uniform zoom changes the *visible length* of the axis, never its set or its direction. No axis difference is forced anywhere in the implementation.

## Line weights and style

The drawing follows the root `ANIMATION_STYLE_GUIDE.md`: white low-saturation background, a compact subject that fills the frame, and clearly bolder lines throughout, with the background grid kept at lower contrast than the foreground. The source `stroke_width` values are `GRID_WIDTH = 1.8` (grid, opacity `0.55`, pale `#C9D0D5`), `AXIS_WIDTH = 4.0` (`#44484D`), `PATH_WIDTHS = (8.0, 6.0, 6.0, 6.0)` with opacities `(0.95, 0.80, 0.80, 0.80)`, marker radii `(0.13, 0.11, 0.11, 0.11)`, axis arrowheads `44 x 48` px and axis labels at font size `52`. The grid keeps one equal source step of `1.2` in all three coordinates and is transported by the same `H_s` as everything else; the line weights do not re-space it, and no pixel re-spacing is applied after the warp.

## Endpoint system panels

One fixed-in-frame equation panel carries the endpoint systems, on an opaque white plate in the upper-right corner of the raster frame. The panel is anchored by a **margin of 24 px from the top and right frame borders**, computed from the plate's own measured raster bounding box, so the complete glyph and plate always stay inside the frame and the longest row is never clipped by the right edge. The physical and the design panel use the **same** top-right anchor, so the two are aligned identically in the corner. The panel is typeset at font size `48`; the user explicitly allowed the enlarged opaque plate to cover a curve or a coordinate axis that runs behind it in this scene.

During the x run the panel shows the physical system, exactly as implemented by `autonomous_rhs`:

$$
\left\{\begin{aligned}
\dot x_1 &= -x_1,\\
\dot x_2 &= -x_2 + x_1^2,\\
\dot x_3 &= -x_3 + 2x_1(x_2+x_1^2).
\end{aligned}\right.
$$

From the end of the chart morph onwards the panel shows the design system, exactly `z_dot = -z`:

$$
\left\{\begin{aligned}
\dot z_1 &= -z_1,\\
\dot z_2 &= -z_2,\\
\dot z_3 &= -z_3.
\end{aligned}\right.
$$

Both glyphs are typeset once, at font size `48`, with the same bold template as the axis labels; nothing is recompiled per frame. The physical system fades out over the last `0.4 s` of the x run and is fully gone when the morph starts; the design system fades in over the first `0.4 s` after the morph ends. **Neither panel is shown during the 8–14 s morph**, because the drawn dynamics there is the frozen-chart field, which is neither endpoint system; no intermediate system and no `Phi` relation is claimed on screen.

## Storyboard and timing
The output is **24.8 seconds**, 1800x1200 (3:2) at 30 fps, on a white background. The pale full-frame coordinate grid and darker axes remain visible; the complete magenta first ray and its solid magenta marker carry the visual focus, while the three muted secondary rays and markers read as supporting curves. The camera does not pan or rotate: the only camera motion is the uniform zoom-in that accompanies the chart morph, from zoom `1.0` to zoom `1.15`.

| Video time | Display |
| --- | --- |
| 0–7.6 s | Four complete curved physical `x`-orbits and their four moving markers, inside the static evenly spaced full-frame coordinate grid; the model time advances from 0 to 1.2 for all four together. The physical system panel is shown in the upper-right corner. |
| 7.6–8 s | The physical system panel fades out; it is gone before the morph starts. |
| 8–14 s | Freeze model time at 1.2 and morph `H_s` from the identity chart to `Phi`; map the coordinate grid, axes, complete paths and markers together, while the camera zooms uniformly from 1.0 to 1.15. **No system panel is shown.** |
| 14.0–14.4 s | Fade the four state markers out. The design system panel fades in over the same interval. |
| 14.4–14.8 s | Rewind the shared model clock to 0 while the markers are invisible, then fade them back in at their boundary starts. |
| 14.8–23.8 s | Hold `s = 1` and run the same four solutions from model time 0 to 1.35. All four images are exact straight rays `k v_j e^{-t}`; the complete paths remain displayed behind the moving markers. The design system panel stays on screen. |
| 23.8–24.8 s | Freeze all motion on the final view. |

During each motion phase, model time advances at 0.15 model-time units per video second. All four trajectories share one clock, so they advance together and freeze together. The coordinate morph has no model-time advance.

The marker fade and clock rewind at 14.0–14.8 s are an **explicit replay** of the same exact autonomous solution from its boundary start, not a teleport: the complete drawn paths are untouched and the markers are invisible while the rewind happens. Without the rewind the markers would already sit at `exp(-1.2) ~ 0.30` of their start radius and the z run would show almost no travel.

## Files and commands

- `__init__.py`: package exports for the model and mapped-geometry APIs.
- `model.py`: exact model, homotopy, the frozen-chart field, the four design directions and their four per-orbit amplitudes, and testable source/mapped geometry APIs.
- `scene.py`: `AutonomousCoordinateLinearization3D`, the standalone Manim scene, plus the frame, label and projection helpers used by the tests.
- `manim.cfg`: local 1800x1200, 30 fps settings, with generated media directed into `media/`.
- `test_autonomous_coordinate_linearization_3d.py`: the conjugation contract, the chart-homotopy contract, the exact-solution contracts (straight design rays, curved physical orbits, tetrahedral directions, inverse-image starts), the orthographic-projection contract, and the scene contracts (3:2 frame and camera, uniform display scale, four paths and four markers, frozen-clock morph, marker replay).

From the repository root, run the focused test module with:

```sh
python3 -m unittest autonomous_coordinate_linearization_3d.test_autonomous_coordinate_linearization_3d
```

Render with Manim Community from this directory:

```sh
manim --config_file ./manim.cfg scene.py AutonomousCoordinateLinearization3D
```

The configured output directory is `media/videos/`; the expected Manim movie path is `media/videos/AutonomousCoordinateLinearization3D.mp4` when rendered using the command above.

## Shared utilities

The page background colour is `utils.PAPER` from the repository-root `utils.py`. Every other render value comes from `manim.cfg` (1800x1200, 30 fps, `media/`); the remaining colours, the camera and the homotopy code are local to this directory.

## Delivery status

- Final output regenerated with the project config: `media/videos/AutonomousCoordinateLinearization3D.mp4`; H.264, 1800×1200 (3:2), 30 fps, 744 frames, 24.8 s, 5,287,131 bytes.
- Canonical delivery copy: `AutonomousCoordinateLinearization3D.mp4` in this directory (byte-identical to the render output).
- Final SHA-256: `9216c6f42f128e95ed3d6f3e969928f5fc195376ebff6dbd76967189a890b694`.
- Current preview: `media/videos/autonomous_coordinate_linearization_3d_preview.mp4`; 900×600, 15 fps, 372 frames, 24.8 s, regenerated from the final MP4 with `ffmpeg -vf "fps=15,scale=900:600"`.
- Preview SHA-256: `876540808ea2dca21c7303c74a682e3980622a887812174e0ad2344cfe9bc17b`.
- Verification: 28 focused tests passed. Two frames extracted from the **final** MP4 (t = 2 s and t = 18 s) were inspected: both bracketed systems are fully legible and inside the frame, the longest row is not clipped, and both panels share the same top-right anchor. The x panel does cover a short piece of the x3 axis and grid behind it, which the user explicitly permitted for this scene. The final MP4 was opened in the system player.
- Grid spacing is equal in physical source coordinates. Under the nonlinear map the drawn spacing changes; near the middle of the morph the grid temporarily forms dense striations. These remain behind the legible foreground trajectories and axes. No continuous visual-bound proof is claimed.
- The physical x₂ axis coincides at the two chart endpoints because `Phi(0,b,0)=(0,b,0)`; it bends temporarily through `H_s(0,b,0)=(0,b,lambda(s)b²)`.
- The development record for this pass, including the parent session ID, is in `PROGRESS.md`（§ autonomous_coordinate_linearization_3d/DEV_NOTES.md）.
- No Slidev integration or Git commit was performed.
