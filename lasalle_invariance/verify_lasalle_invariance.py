"""Focused numeric contract checks for the LaSalle pendulum preview."""

import numpy as np
from scipy.integrate import solve_ivp

from lasalle_invariance import C_LEVEL, INITIAL, T_END, energy, field


def main():
    assert np.isclose(energy(*INITIAL), 1.0, rtol=0.0, atol=1e-14)
    f0 = field(0.0, np.asarray(INITIAL))
    assert np.allclose(f0, [0.0, -1.0], atol=1e-14)
    grad_v0 = np.array([np.sin(INITIAL[0]), INITIAL[1]])
    vdot0 = float(np.dot(grad_v0, f0))
    assert abs(vdot0) < 1e-14

    times = np.linspace(0.0, T_END, 5001)
    sol = solve_ivp(field, (0.0, T_END), INITIAL, method="DOP853", t_eval=times,
                    rtol=1e-12, atol=1e-14)
    assert sol.success
    theta, omega = sol.y
    values = 0.5 * omega**2 + 1.0 - np.cos(theta)
    assert np.max(values) <= 1.0 + 2e-11
    assert np.min(values) >= -1e-12
    theta_max = np.arccos(1.0 - C_LEVEL)
    omega_max = np.sqrt(2.0 * C_LEVEL)
    assert np.max(np.abs(theta)) <= theta_max + 1e-10
    assert np.max(np.abs(omega)) <= omega_max + 1e-10
    assert np.all(np.diff(values) <= 2e-8)
    assert np.max(np.abs(omega[1:20])) > 1e-3  # immediate departure from E
    final_state_norm = float(np.linalg.norm(sol.y[:, -1]))
    assert final_state_norm >= 0.20  # leaves a clear visible gap from the equilibrium
    assert final_state_norm < np.linalg.norm(sol.y[:, 0])

    print(f"PASS: f(0)={f0.tolist()}, V(0)={values[0]:.12g}, "
          f"V({T_END:g})={values[-1]:.12g}, max|theta|={np.max(np.abs(theta)):.12g}, "
          f"max|omega|={np.max(np.abs(omega)):.12g}, "
          f"state_norm({T_END:g})={final_state_norm:.12g}")


if __name__ == "__main__":
    main()
