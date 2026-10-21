# Lie bracket: exact four-step flow

Single-panel Manim scene, 1920×1080 at 30 fps, silent. Part A (0–14s) is preserved: constant fields `X=(1,0)`, `Y=(0,1)`, a unit-time closed square, and zero net displacement. Part B onward smoothly changes the orange field to the affine field `Y=(1,1+x)` and uses arrowed, labeled axes.

## Exact model and trajectories

The affine demonstration uses `t=0.75` and the exact signed flows:

- `+X`: `φ_s^X(x,y)=(x+s,y)`
- `+Y`: `φ_s^Y(x,y)=(x+s,y+(1+x)s+s²/2)`
- `−X`: `φ_{−s}^X(x,y)=(x−s,y)`
- `−Y`: `φ_{−s}^Y(x,y)=(x−s,y−(1+x)s+s²/2)`

Affine main-flow slots remain 2.5 seconds each: 1.5 seconds of linear motion followed by a one-second numeric endpoint result beside the arrived point. During movement, only the active `φ_{±s}` notation accompanies the moving point, alongside the existing `0→t` indicator; endpoint formulas do not appear early. On `+X`, `ΔY=(0,s)` tracks the purple probe-difference arrow and becomes `ΔY=t[X,Y]` at completion. The `+Y`, `−X`, and `−Y` endpoint coordinates likewise appear only after arrival.

The exact auxiliary `Y→X` route uses active flow notation during each leg, then labels completed `q₁` and `pYX` points. The comparison uses compact `XY` and `YX` tags at its endpoints and `Δp_{XY−YX}=(0,t²)` beside their connector, without a top formula block.

The main `+X,+Y,−X,−Y` vertices are `(0,0),(0.75,0),(1.5,1.59375),(0.75,1.59375),(0,0.5625)`. The half-time dot carries a local `t/2` marker and recomputes all four exact flows at `t/2=0.375`; the full-time residual path is marked `t` alongside that trial. After both residual arrows appear, `Δp(t/2)=¼Δp(t)` is placed beside them. The endpoint and purple residual are labeled locally by `p₄=(0,t²)` and `Δp(t)=(0,t²)`. The half-time path and comparison-only annotations fade before bracket-field generation, when the normalized limit resolves to the concise final `[X,Y]=(0,1)` beside the field. The final four-second hold retains this bracket label as the only new formula.

## Timeline and export

The 53-second timeline is Part A 0–14s (unchanged), affine field transition 14–18s, `+X` and interaction 18–24s, `+Y` and order comparison 24–32s, `−X,−Y` 32–40s, half-time and bracket derivation 40–49s, and static final hold 49–53s (1590 frames at 30 fps).

Render and export from this directory:

```bash
PYTHONDONTWRITEBYTECODE=1 manim --format mp4 --media_dir /tmp/lie_bracket_render \
  lie_bracket_four_step_motion.py LieBracketFourStepMotion
ffmpeg -y -v error -i /tmp/lie_bracket_render/videos/lie_bracket_four_step_motion/1080p30/LieBracketFourStepMotion.mp4 \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an lie_bracket_four_step_motion.mp4
ffmpeg -y -v error -i lie_bracket_four_step_motion.mp4 -vf 'select=eq(n\,1589)' -fps_mode passthrough -frames:v 1 lie_bracket_four_step_motion_final.png
PYTHONDONTWRITEBYTECODE=1 python3 -B verify_lie_bracket_four_step_motion.py
```

The verifier checks exact-flow endpoints and derivatives, the field-difference relation, normalized displacement versus bracket field, axis geometry and label bounds, timing constants, and rendered-media properties. Expected output is silent H.264, 1920×1080, yuv420p at 30 fps, 53 seconds, plus a cover PNG matching frame 1589. The final composition holds static for four seconds.
