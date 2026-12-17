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

The group runs green (`68 passed, 11 skipped`). `test_stability_flow_field.py` alone reports `63 passed, 11 skipped`: the twenty scene-layer expectations of the removed local-asymptotic flow layer (`flow_field_group`, `screen_rhs`, `scene_may_draw`) were deleted with their fixtures. The spiral streamline contract (`SpiralFieldTests`) was rewritten against the direct E model's surviving right-hand side, `lyapunov_asymptotic_local.rhs`, so open-spiral coverage is kept; the conservative Duffing scene field keeps its coverage unchanged.

`test_global_duffing.py` also runs green (`5 passed`): its one stale case, `test_damped_far_orbits_lose_energy_and_end_visibly_nonzero`, asserted the removed 2-D damped Duffing view (`INITIALS`, `MODEL_DURATION`, `VIEW_X`, `AXES_LENGTH`, `R_ORIGIN`) while the scene is now the `CASES`/`x_of_tau` model with no equivalent, so it was deleted; the five remaining model/contour/trajectory contracts are unchanged.
