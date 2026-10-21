"""Independent numerical checks for the Van der Pol attraction animation."""
import numpy as np
from scipy.integrate import solve_ivp

INITIALS = ((0.25, 0.0), (-1.0, -0.5), (3.0, 0.0), (-3.0, 0.0),
            (0.0, 3.0), (0.0, -3.0), (-3.0, 3.0))
T_END = 40.0
RTOL = 1e-11
ATOL = 1e-13
TIMES = np.linspace(0.0, T_END, 40001)
CYCLE_TOLERANCE = 0.035


def rhs(_time: float, state: np.ndarray) -> tuple[float, float]:
    x, v = state
    return v, -(x * x - 1.0) * v - x


def integrate(initial: tuple[float, float]) -> np.ndarray:
    result = solve_ivp(rhs, (0.0, T_END), initial, method="DOP853", t_eval=TIMES,
                       rtol=RTOL, atol=ATOL)
    assert result.success, result.message
    assert result.y.shape == (2, len(TIMES))
    return result.y.T


def final_cycle(path: np.ndarray) -> np.ndarray:
    maxima = np.flatnonzero((path[1:-1, 0] > path[:-2, 0]) &
                            (path[1:-1, 0] >= path[2:, 0])) + 1
    assert maxima.size >= 2, "trajectory must contain a complete final cycle"
    cycle = path[maxima[-2]:maxima[-1] + 1]
    assert len(cycle) > 100
    assert np.isfinite(cycle).all()
    return cycle


def symmetric_hausdorff(left: np.ndarray, right: np.ndarray) -> float:
    distances = np.linalg.norm(left[:, None, :] - right[None, :, :], axis=2)
    return float(max(distances.min(axis=1).max(), distances.min(axis=0).max()))


def point_in_polygon(point: np.ndarray, polygon: np.ndarray) -> bool:
    x, y = point
    inside = False
    previous = polygon[-1]
    for current in polygon:
        x0, y0 = previous
        x1, y1 = current
        if (y0 > y) != (y1 > y):
            crossing_x = (x1 - x0) * (y - y0) / (y1 - y0) + x0
            if x < crossing_x:
                inside = not inside
        previous = current
    return inside


def main() -> None:
    assert INITIALS == ((0.25, 0.0), (-1.0, -0.5), (3.0, 0.0), (-3.0, 0.0),
                        (0.0, 3.0), (0.0, -3.0), (-3.0, 3.0))
    assert len(INITIALS) == 7
    paths = [integrate(initial) for initial in INITIALS]
    reference_initial = (3.0, 0.0)
    reference_path = next(path for initial, path in zip(INITIALS, paths)
                          if initial == reference_initial)
    cycle = final_cycle(reference_path)
    assert np.linalg.norm(cycle[0] - cycle[-1]) < 0.01, "identified cycle must close"
    assert np.ptp(cycle[:, 0]) > 4.0 and np.ptp(cycle[:, 1]) > 4.0
    relations = [point_in_polygon(np.asarray(initial), cycle) for initial in INITIALS]
    assert relations == [True, True, False, False, False, False, False], (
        "the two selected interior starts and five exterior starts must remain represented"
    )
    new_seed = np.asarray(INITIALS[-1])
    assert not relations[-1], "new upper-left seed must be outside the reference cycle"
    assert -4.5 < new_seed[0] < 4.5 and -3.5 < new_seed[1] < 3.5, (
        "new upper-left seed must remain on screen"
    )

    cycle_paths = [final_cycle(path) for path in paths]
    index_26 = int(round(26.0 / T_END * (len(TIMES) - 1)))
    distances_26 = []
    for initial, path, final_orbit, inside in zip(INITIALS, paths, cycle_paths, relations):
        separation = symmetric_hausdorff(final_orbit, cycle)
        assert separation < CYCLE_TOLERANCE, (initial, separation, CYCLE_TOLERANCE)
        distance_26 = float(np.min(np.linalg.norm(cycle - path[index_26], axis=1)))
        distances_26.append(distance_26)
        print(f"PASS final cycle for {initial}: symmetric Hausdorff={separation:.6g} < {CYCLE_TOLERANCE}")
        print(f"  t=26 distance to reference geometry={distance_26:.6g}; initial is {'inside' if inside else 'outside'}")
    assert max(distances_26) < 0.12, f"t=26 phase split is too early: {max(distances_26)}"
    print("PASS seven representative initial states include two interior and five exterior regions")
    print("Numerical evidence only; this is not an analytic proof and does not claim all phase-space states converge.")



if __name__ == "__main__":
    main()
