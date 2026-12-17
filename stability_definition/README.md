# stability_definition

Container for the Lyapunov-stability scenes and the shared flow-field helpers. It holds only the child leaf directories and `_shared/` below, plus this README.

| Child | Film | Take | Spec key |
|---|---|---|---|
| `asymptotic_local/` | `lyapunov_asymptotic_local.mp4` | `asymptotic_local` | `delivery/4:3-standard` |
| `global_asymptotic_stability/` | `global_asymptotic_stability.mp4` | `global_asymptotic_stability` | `delivery/4:3-standard` |
| `global_stability/` | `global_stability.mp4` | `global_stability` | `delivery/4:3-wide` |
| `lyapunov_stability/` | `lyapunov_stability_animation.mp4` | `lyapunov_stability` | `delivery/4:3-wide` |
| `_shared/` | — (helpers and tests only) | — | — |

Each child scene directory is a canonical leaf directory: scene module, `README.md`, delivered film, `manim.cfg` where present, and tests. `_shared/` is the only helper-only subfolder; see `_shared/README.md`.

## Shared-helper contract

`_shared/` is not a package. Scenes and tests put `stability_definition/_shared` on `sys.path` (for example `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))`) and then `import stability_flow_field` / `from duffing_global import ...`. `mapped_flow_field.py` imports `stability_flow_field` by the same flat module name, so callers must use the `sys.path` insertion rather than package-qualified imports.

## Render

From the repository root:

```bash
python3 -B tools/render_takes.py --only <take>
```

Outputs go to `/tmp/render-takes/<take>` by default.

## Tests

```bash
python3 -B tools/test_all.py --dir stability_definition
```

This runs each scene test directory and the `stability_definition/_shared` group in separate pytest processes. See `_shared/README.md` for the known pre-existing failures in the shared group.
