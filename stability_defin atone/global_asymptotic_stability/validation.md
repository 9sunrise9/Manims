# Validation record — global asymptotic stability

## Final artifact — 2026-10-18

- Path: `stability_defin atone/global_asymptotic_stability/videos/global_asymptotic_stability/1080p30/GlobalAsymptoticStability.mp4`
- H.264, 1440×1080, 30/1 fps, 62.000 s, 1,052,409 bytes
- SHA-256: `7cc8c00d553970ff005ecb96d0957ecfd88626f6a5e01b9e77086444066dd751`

## Verification evidence

- Tests: `python3 -m pytest 'stability_defin atone/_shared/test_global_duffing.py' 'stability_defin atone/_shared/test_stability_flow_field.py' -q` → 88 passed, 11 skipped in 518.24 s.
- Compilation: `python3 -m py_compile 'stability_defin atone/global_stability/global_stability.py' 'stability_defin atone/global_asymptotic_stability/global_asymptotic_stability.py' 'stability_defin atone/_shared/test_global_duffing.py' 'stability_defin atone/_shared/test_stability_flow_field.py'` exited 0.
- Full decode: `ffmpeg -v error -xerror -i 'stability_defin atone/global_asymptotic_stability/videos/global_asymptotic_stability/1080p30/GlobalAsymptoticStability.mp4' -f null -` exited 0.
- Decoded frames reviewed by parent at 0.5, 30, and 61 s and by Sol at 0, 0.5, 10, 30, 59.5, 59.9667, 60, and 61 s: six distant starts/trails converge near the origin with no snap or fade; the field is sparse.
- Sol mathematical/video sign-off: PASS for this exact artifact and SHA-256.

The animation shows six true γ=1 Duffing trajectories from `(0,8)`, `(0,-9)`, `(2,8)`, `(-2,8)`, `(2,-8)`, and `(-2,-8)` over model time `[0,20]`, followed by a 2 s hold. Finite endpoints remain nonzero; visual overlap with the origin marker does not imply finite-time arrival.