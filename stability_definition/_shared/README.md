# stability_definition/_shared

Helper-only subfolder for the `stability_definition` scenes. It holds no scene, no film and no README-per-scene contract.

## Contents

- `stability_flow_field.py` — shared flow-field helpers (`streamlines`, `seed_bases`).
- `mapped_flow_field.py` — mapped flow-field layer; imports `stability_flow_field` by flat module name.
- `duffing_global.py` — conservative Duffing helpers (`energy`, `energy_contour`, `integrate`, `rhs`).
- `test_stability_flow_field.py`, `test_global_duffing.py` — pytest modules for the helpers and their scene integration.

## Import contract

This folder is not a package. Scenes and tests insert `stability_definition/_shared` on `sys.path` (for example `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared"))`) and then `import stability_flow_field` / `from duffing_global import ...`. `mapped_flow_field.py` relies on the same flat module name, so use the `sys.path` insertion rather than package-qualified imports.

## Tests

Covered by `tools/test_all.py` under the `stability_definition/_shared` group:

```bash
python3 -B tools/test_all.py --dir stability_definition/_shared
```

Known pre-existing failures (present at commit `45ca5f5`, unchanged by structure cleanup): the group reports `4 failed, 63 passed, 11 skipped, 23 errors`. The failures/errors are legacy expectations in `test_stability_flow_field.py` and `test_global_duffing.py` that reference removed scene attributes (`flow_field_group`, `screen_rhs`, `scene_may_draw`, `INITIALS`), plus the orbit-return path check.
