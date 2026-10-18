# Validation record — global stability

## Final artifact — 2026-10-18

- Path: `stability_defin atone/global_stability/videos/global_stability/1080p30/GlobalStability.mp4`
- H.264, 1440×1080, 30/1 fps, 28.000 s, 378,793 bytes
- SHA-256: `d48295a01e59c6e25ac2eb630ebf47d48ca48adeffae36faae05826f6ba962f1`

## Verification evidence

- Tests: `python3 -m pytest 'stability_defin atone/_shared/test_global_duffing.py' 'stability_defin atone/_shared/test_stability_flow_field.py' -q` → 88 passed, 11 skipped in 518.24 s.
- Compilation: `python3 -m py_compile 'stability_defin atone/global_stability/global_stability.py' 'stability_defin atone/global_asymptotic_stability/global_asymptotic_stability.py' 'stability_defin atone/_shared/test_global_duffing.py' 'stability_defin atone/_shared/test_stability_flow_field.py'` exited 0.
- Full decode: `ffmpeg -v error -xerror -i 'stability_defin atone/global_stability/videos/global_stability/1080p30/GlobalStability.mp4' -f null -` exited 0.
- Decoded frames reviewed at 0.5, 15, and 27.5 s: the ε–δ statement is legible and does not overlap axes, start rings, or orbits. The scene begins directly in detail; no overview, zoom, or δ-neighborhood circle is shown. The field is sparse.
- Sol mathematical/video sign-off: PASS for this exact artifact and SHA-256.

The ε–δ statement is Lyapunov stability language. The global bound is supported separately by the conservative energy estimate `B10⊂K={H≤7550}⊂B130`.