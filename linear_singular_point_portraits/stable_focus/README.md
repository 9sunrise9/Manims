# stable_focus — linear stable-focus portrait

Inward spiral of a linear stable focus (`A = [[1,-2],[4,-3]]`, eigenvalues -1 ± 2i) from seven unit-circle seeds.

## Files

- `stable_focus.py` — the scene (`StableFocus`); imports `utils.py` for the pane frame, palette and grid clipping.
- `stable_focus.mp4` — checked-in delivery copy (1440x1440, 30 fps, 450 frames).
- `PROGRESS.md`（§ linear_singular_point_portraits/stable_focus/ACCEPTANCE.md） — acceptance notes for this portrait, including the TeX shim recipe.
- `ffprobe.txt`, `last_frame.png` — recorded probe and closing still.

## Render

The module pins 1440x1440 at 30 fps, so quality flags are ignored; never pass `-ql`/`-qh`/`-r`.

The scene typesets `MathTex` through a pdflatex/.pdf template. Manim renders that with `dvisvgm`, which this machine's Ghostscript 10.08 build cannot feed PDFs into, so put a `dvisvgm` wrapper on `PATH` that forwards PDFs to `pdftocairo -svg`:

```bash
mkdir -p /tmp/texshim
cat > /tmp/texshim/dvisvgm <<'EOF'
#!/bin/bash
is_pdf=0; out=""; page="1"; input=""
for a in "$@"; do
  case "$a" in
    --pdf) is_pdf=1 ;;
    --output=*) out="${a#--output=}" ;;
    --page=*) page="${a#--page=}" ;;
    -*) ;;
    *) input="$a" ;;
  esac
done
if [ "$is_pdf" = 1 ]; then exec pdftocairo -svg -f "$page" -l "$page" "$input" "$out"; fi
exec /Library/TeX/texbin/dvisvgm "$@"
EOF
chmod +x /tmp/texshim/dvisvgm
```

```bash
cd linear_singular_point_portraits/stable_focus
PATH=/tmp/texshim:$PATH PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -m manim render \
  --renderer cairo --format mp4 --disable_caching --media_dir ./media \
  stable_focus.py StableFocus
```

Output: `media/videos/stable_focus/1440p30/StableFocus.mp4`.

## Verification

There is no test module. Check that the module imports and the delivered film matches its spec:

```bash
cd linear_singular_point_portraits/stable_focus
PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python3 -B -c 'import stable_focus'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=nw=1 stable_focus.mp4
```