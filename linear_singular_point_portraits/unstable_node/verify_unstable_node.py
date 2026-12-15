"""Contract checks for the unstable-node short (no rendering)."""
from __future__ import annotations

import numpy as np

import unstable_node as u


def main() -> None:
    orbits = u.compute_orbits()
    events = u.event_summary(orbits)

    assert u.VIDEO_STATIC == 0.5 and u.VIDEO_MOTION == 13.5
    assert u.VIDEO_FADE == 0.4 and u.VIDEO_HOLD == 1.0
    assert u.VIDEO_STATIC + u.VIDEO_MOTION + u.VIDEO_HOLD == 15.0
    assert u.AXIS_COLOR.to_hex() == "#333333"
    assert u.FIELD_COLOR.to_hex() == "#AAB7BD"
    assert u.ORBIT_COLOR.to_hex() == "#C026A7"
    assert u.GRID_COLOR.to_hex() == "#D9E0E2"

    assert len(orbits) == 24
    assert np.allclose(u.W_EIG, [3.0, 6.0], atol=1e-10)

    for orb in orbits:
        assert abs(u.radius(orb["t_start"], orb["c"]) - u.ORIGIN_STOP) < 1e-9
        assert abs(u.radius(orb["t_source"], orb["c"]) - u.SOURCE_R) < 1e-9
        z = u.state(orb["t_exit"], orb["c"])
        assert abs(max(abs(z[0]), abs(z[1])) - u.WINDOW) < 1e-9
        radii = np.hypot(orb["points"][:, 0], orb["points"][:, 1])
        assert np.all(np.diff(radii) >= -1e-9), "radius must grow along the orbit"

    arrows = [o for o in orbits if o["arrow"] is not None]
    assert len(arrows) == 24
    for orb in arrows:
        start, end, t_arrow = orb["arrow"]
        assert t_arrow < orb["t_exit"]
        direction = end - start
        push = u.A @ end
        assert float(push @ direction) > 0.0, "arrow must point along +t"

    at_open = sum(1 for o in orbits if o["t_source"] <= events["t_min"] + 1e-12)
    assert at_open == 2
    for orb in orbits:
        assert u.ORIGIN_STOP - 1e-12 <= u.radius(events["t_min"], orb["c"]) < u.SOURCE_R

    print("eigenvalues:", u.W_EIG)
    print("t_min = %.6f  (rounded %.2f)" % (events["t_min"], events["t_min"]))
    print("t_max = %.6f  (rounded %.2f)" % (events["t_max"], events["t_max"]))
    print("span  = %.6f" % (events["t_max"] - events["t_min"]))
    print("t_start_min = %.6f (r=2e-3)" % events["t_start_min"])
    print("phase dots at opening:", at_open)
    print("direction arrows:", len(arrows))
    print("all checks passed")


if __name__ == "__main__":
    main()
