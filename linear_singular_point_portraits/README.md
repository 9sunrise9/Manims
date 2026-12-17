# linear_singular_point_portraits

Container for the six 2-D linear singular-point portrait scenes. It holds only the child leaf directories below and this README.

| Child | Film | Take | Spec key |
|---|---|---|---|
| `center/` | `center.mp4` | `center` | `delivery/1:1@6.9` |
| `saddle/` | `saddle.mp4` | `saddle` | `delivery/1:1@6.9` |
| `stable_focus/` | `stable_focus.mp4` | `stable_focus` | `delivery/1:1@6.9` |
| `stable_node/` | `stable_node.mp4` | `stable_node` | `legacy/stable_node` |
| `unstable_focus/` | `unstable_focus.mp4` | `unstable_focus` | `legacy/unstable_focus` |
| `unstable_node/` | `unstable_node.mp4` | `unstable_node` | `legacy/unstable_node` |

Each child is a canonical leaf directory: scene module, `README.md`, delivered film, `final_frame.png` and `ffprobe.txt` (plus `assets/` with the eight SVG inputs in `saddle/`). `unstable_node/` also keeps its independent verifier `verify_unstable_node.py`.

## Shared helpers

Every child imports the repository-root `utils.py` for the pane frame, page colour, palette and grid clipping. There is no container-local helper module.

## Render

From the repository root:

```bash
python3 -B tools/render_takes.py --only <take>
```

For example `python3 -B tools/render_takes.py --only center`. Outputs go to `/tmp/render-takes/<take>` by default.

## Tests and checks

No child has a pytest module, so `tools/test_all.py --list` reports no group here. Check each delivered film against its registered spec:

```bash
python3 -B tools/check_delivery.py linear_singular_point_portraits/<child>/<film>.mp4 --spec <spec-key> --decode
```
