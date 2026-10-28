from __future__ import annotations

import numpy as np
from manim import *
from scipy.integrate import solve_ivp


T_END = 9.0
C_LEVEL = 1.5
THETA_MAX = np.arccos(1.0 - C_LEVEL)
INITIAL = (np.pi / 2, 0.0)
CONCEPTUAL_INITIALS = np.array([[-1.0, 0.0], [-0.5, 0.0], [0.0, 0.0], [0.5, 0.0], [1.0, 0.0]])

def boundary_omega_squared(theta: np.ndarray) -> np.ndarray:
    return 2.0 * (C_LEVEL - (1.0 - np.cos(theta)))




def field(_t: float, state: np.ndarray) -> np.ndarray:
    theta, omega = state
    return np.array([omega, -np.sin(theta) - 0.4 * omega])


def energy(theta: float, omega: float) -> float:
    return 0.5 * omega * omega + 1.0 - np.cos(theta)


def integrate_reference(samples: int = 1001):
    times = np.linspace(0.0, T_END, samples)
    result = solve_ivp(
        field,
        (0.0, T_END),
        INITIAL,
        method="DOP853",
        t_eval=times,
        rtol=1e-11,
        atol=1e-13,
    )
    if not result.success:
        raise RuntimeError(result.message)
    return times, result.y


class LaSalleInvariance(Scene):
    """Graphics-only LaSalle illustration for the damped pendulum."""

    def construct(self):
        axes = Axes(
            x_range=[-2.35, 2.35, 1], y_range=[-1.9, 1.9, 1],
            x_length=8.3, y_length=6.0,
            axis_config={"color": "#55585C", "stroke_width": 1.5, "include_tip": False},
            tips=False,
        ).shift(DOWN * 0.2 + LEFT * 0.4)
        axes.x_axis.set_z_index(1)
        axes.y_axis.set_z_index(1)

        theta = np.linspace(-THETA_MAX, THETA_MAX, 500)
        omega_edge = np.sqrt(np.maximum(0.0, boundary_omega_squared(theta)))
        upper = VMobject(color="#A36C2F", stroke_width=3).set_points_as_corners(
            [axes.c2p(x, y) for x, y in zip(theta, omega_edge)]
        ).set_z_index(2)
        lower = VMobject(color="#A36C2F", stroke_width=3).set_points_as_corners(
            [axes.c2p(x, -y) for x, y in zip(theta[::-1], omega_edge[::-1])]
        ).set_z_index(2)

        # Static reference energy contours, distinct from the evolving solution.
        contours = VGroup()
        for level in (0.25, 0.5, 0.75, 1.0):
            extent = np.arccos(1.0 - level)
            contour_theta = np.linspace(-extent, extent, 240)
            contour_omega = np.sqrt(np.maximum(0.0, 2.0 * (level - (1.0 - np.cos(contour_theta)))))
            contour = VMobject(color="#9A9DA2", stroke_width=1.25, stroke_opacity=0.7)
            contour.set_points_as_corners(
                [axes.c2p(x, y) for x, y in zip(contour_theta, contour_omega)]
                + [axes.c2p(x, -y) for x, y in zip(contour_theta[::-1], contour_omega[::-1])]
            ).close_path()
            contours.add(contour.set_z_index(1))

        e_line = Line(axes.c2p(-THETA_MAX, 0), axes.c2p(THETA_MAX, 0),
                      color="#236B75", stroke_width=3.5).set_z_index(3)
        equilibrium = Star(n=4, outer_radius=0.09, inner_radius=0.038,
                           color="#62D9E8", fill_opacity=1, stroke_color="#F4FFFF",
                           stroke_width=2.5).move_to(axes.c2p(0, 0)).set_z_index(9)
        initial = Dot(axes.c2p(*INITIAL), radius=0.085, color="#D14D3F").set_z_index(8)

        # Each conceptual marker is advected by its own true pendulum solution.
        conceptual_times = np.linspace(0.0, 1.15, 80)
        concept_solutions = []
        for state in CONCEPTUAL_INITIALS:
            result = solve_ivp(field, (0.0, conceptual_times[-1]), state,
                               method="DOP853", t_eval=conceptual_times, rtol=1e-11, atol=1e-13)
            if not result.success:
                raise RuntimeError(result.message)
            concept_solutions.append(result.y)
        flow_clock = ValueTracker(0.0)
        conceptual_dots = VGroup()
        for idx, solution in enumerate(concept_solutions):
            # The equilibrium star itself represents the stationary center state.
            if idx == 2:
                continue
            marker = Dot(radius=0.065, color="#7E57A5")
            marker.set_stroke("#29232F", width=1.4)
            def follow(mob, _dt=0, data=solution):
                t = float(np.clip(flow_clock.get_value(), conceptual_times[0], conceptual_times[-1]))
                pos = [np.interp(t, conceptual_times, data[i]) for i in range(2)]
                mob.move_to(axes.c2p(*pos))
            marker.add_updater(follow)
            conceptual_dots.add(marker.set_z_index(7))

        times, states = integrate_reference()
        tracker = ValueTracker(0.0)
        path = VMobject(color="#285EA8", stroke_width=3.3).set_z_index(5)
        dot = Dot(axes.c2p(*INITIAL), color="#D14D3F", radius=0.075).set_z_index(8)

        def state_at(t):
            return np.array([np.interp(t, times, states[i]) for i in range(2)])

        def current_state():
            return state_at(float(np.clip(tracker.get_value(), 0.0, T_END)))

        def update_dot(mob, _dt=0):
            mob.move_to(axes.c2p(*current_state()))

        def update_path(mob, _dt=0):
            t = float(np.clip(tracker.get_value(), 0.0, T_END))
            state = current_state()
            n = int(np.searchsorted(times, t, side="right"))
            pts = [axes.c2p(states[0, i], states[1, i]) for i in range(max(1, n))]
            current = axes.c2p(*state)
            if np.linalg.norm(pts[-1] - current) > 1e-8:
                pts.append(current)
            if len(pts) == 1:
                pts.append(pts[0] + RIGHT * 1e-5)
            mob.set_points_as_corners(pts)

        dot.add_updater(update_dot)
        path.add_updater(update_path)
        self.add(axes, contours, upper, lower, e_line, equilibrium, initial, path, dot)
        self.wait(0.6)

        # The flow-map test is a separate geometric inspection, not the physical orbit.
        # Hide every physical-trajectory marker while the conceptual states are advected.
        self.remove(initial, path, dot)

        self.add(conceptual_dots, flow_clock)
        self.play(flow_clock.animate.set_value(conceptual_times[-1]), run_time=2.4, rate_func=linear)
        for marker in conceptual_dots:
            marker.clear_updaters()
        self.play(FadeOut(conceptual_dots), run_time=0.45)
        self.remove(flow_clock)

        self.add(initial, path, dot)
        self.play(tracker.animate.set_value(T_END), run_time=18.0, rate_func=linear)
        self.wait(1.5)
        dot.clear_updaters()
        path.clear_updaters()
        self.wait(0.1)
