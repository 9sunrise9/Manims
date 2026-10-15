"""
Lorenz混沌系统动画
==================
Act 1: 展示Lorenz方程及参数 (~8s)
Act 2: 3D蝴蝶吸引子轨迹构建 + 相机旋转 (~20s)
Act 3: 两条初值相近的轨迹逐渐发散，展示蝴蝶效应 (~15s)

Lorenz系统: σ=10, R=28, B=8/3
IC1=(1,2,3), IC2=(1.0001,2.0001,3.0001)
"""

from manim import *
import numpy as np

# ── Color scheme (white background) ─────────────────────────────
BG     = WHITE
FG     = "#111111"
C_BLUE = "#1D4ED8"
C_RED  = "#DC2626"
C_GRAY = "#888888"

# ── Lorenz integration ───────────────────────────────────────────
def lorenz_deriv(s, sigma=10.0, R=28.0, B=8.0 / 3.0):
    x, y, z = s
    return np.array([sigma * (y - x), x * (R - z) - y, x * y - B * z])


def rk4_lorenz(ic, dt=0.005, steps=8000):
    traj = [np.array(ic, dtype=float)]
    for _ in range(steps):
        s = traj[-1]
        k1 = lorenz_deriv(s)
        k2 = lorenz_deriv(s + 0.5 * dt * k1)
        k3 = lorenz_deriv(s + 0.5 * dt * k2)
        k4 = lorenz_deriv(s + dt * k3)
        traj.append(s + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4))
    return np.array(traj)


class LorenzChaos(ThreeDScene):
    def construct(self):
        self.camera.background_color = BG

        # ── ACT 1: Equations ────────────────────────────────────
        title = Text("Lorenz 系统与混沌", font_size=40, color=FG).to_edge(UP, buff=0.5)
        eq1 = MathTex(r"\dot{x} = \sigma(y - x)", color=FG, font_size=36)
        eq2 = MathTex(r"\dot{y} = x(R - z) - y", color=FG, font_size=36)
        eq3 = MathTex(r"\dot{z} = xy - Bz",       color=FG, font_size=36)
        params = MathTex(
            r"\sigma=10,\quad R=28,\quad B=\tfrac{8}{3}",
            color=C_GRAY, font_size=30,
        )
        eqs = VGroup(eq1, eq2, eq3).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        eqs.next_to(title, DOWN, buff=0.5)
        params.next_to(eqs, DOWN, buff=0.4)

        self.play(Write(title), run_time=1.5)
        self.play(
            LaggedStart(Write(eq1), Write(eq2), Write(eq3), lag_ratio=0.4),
            run_time=2.5,
        )
        self.play(FadeIn(params), run_time=1)
        self.wait(1.5)
        self.play(FadeOut(VGroup(title, eqs, params)))

        # ── ACT 2: Butterfly attractor ───────────────────────────
        axes = ThreeDAxes(
            x_range=[-25, 25, 10],
            y_range=[-35, 35, 10],
            z_range=[0, 55, 10],
            x_length=5.5,
            y_length=5.5,
            z_length=4.5,
            axis_config={
                "color": C_GRAY,
                "stroke_width": 1.5,
                "include_tip": True,
            },
        )
        x_lbl = MathTex("x", color=FG, font_size=24).next_to(axes.x_axis, RIGHT)
        y_lbl = MathTex("y", color=FG, font_size=24).next_to(axes.y_axis, UP)
        z_lbl = MathTex("z", color=FG, font_size=24).next_to(axes.z_axis, OUT)

        self.move_camera(phi=70 * DEGREES, theta=-60 * DEGREES)
        self.play(Create(axes), Write(x_lbl), Write(y_lbl), Write(z_lbl), run_time=1.5)

        # Precompute full attractor trajectory
        traj_full = rk4_lorenz([1.0, 2.0, 3.0], dt=0.005, steps=8000)
        pts3d = [axes.c2p(p[0], p[1], p[2]) for p in traj_full[::3]]
        attractor = VMobject(stroke_width=1.2, stroke_color=C_BLUE)
        attractor.set_points_smoothly(pts3d)

        self.begin_ambient_camera_rotation(rate=0.08)
        self.play(Create(attractor, run_time=12, rate_func=linear))
        self.stop_ambient_camera_rotation()

        lbl_attr = Text("混沌吸引子 (Butterfly Attractor)", font_size=22, color=C_BLUE)
        lbl_attr.to_corner(UL)
        self.add_fixed_in_frame_mobjects(lbl_attr)
        self.play(FadeIn(lbl_attr))
        self.wait(2)
        self.play(FadeOut(lbl_attr))

        # ── ACT 3: Sensitive dependence ──────────────────────────
        self.play(attractor.animate.set_stroke(opacity=0.25), run_time=1)

        traj_a = rk4_lorenz([1.0,    2.0,    3.0   ], dt=0.005, steps=3000)
        traj_b = rk4_lorenz([1.0001, 2.0001, 3.0001], dt=0.005, steps=3000)

        step = 5  # downsample for smooth path
        pts_a = [axes.c2p(*p) for p in traj_a[::step]]
        pts_b = [axes.c2p(*p) for p in traj_b[::step]]

        path_mob_a = VMobject()
        path_mob_a.set_points_smoothly(pts_a)
        path_mob_b = VMobject()
        path_mob_b.set_points_smoothly(pts_b)

        dot_a = Dot3D(radius=0.08, color=C_RED)
        dot_b = Dot3D(radius=0.08, color=C_BLUE)
        dot_a.move_to(axes.c2p(*traj_a[0]))
        dot_b.move_to(axes.c2p(*traj_b[0]))

        self.add(dot_a, dot_b)

        ic_label = Text("两条轨迹初值仅相差 1×10⁻⁴", font_size=22, color=FG)
        ic_label.to_corner(UL)
        self.add_fixed_in_frame_mobjects(ic_label)
        self.play(FadeIn(ic_label))

        # Draw traces manually alongside MoveAlongPath
        trace_a = VMobject(stroke_color=C_RED,  stroke_width=2.5)
        trace_b = VMobject(stroke_color=C_BLUE, stroke_width=2.5)
        trace_a.set_points_smoothly(pts_a)
        trace_b.set_points_smoothly(pts_b)

        self.begin_ambient_camera_rotation(rate=0.05)
        self.play(
            MoveAlongPath(dot_a, path_mob_a),
            MoveAlongPath(dot_b, path_mob_b),
            Create(trace_a),
            Create(trace_b),
            run_time=10,
            rate_func=linear,
        )
        self.stop_ambient_camera_rotation()

        self.play(FadeOut(ic_label))
        diverge_txt = Text(
            "蝴蝶效应：初值的微小差异\n导致完全不同的行为",
            font_size=22, color=FG, line_spacing=1.3,
        )
        diverge_txt.to_corner(UL)
        self.add_fixed_in_frame_mobjects(diverge_txt)
        self.play(Write(diverge_txt), run_time=2)
        self.wait(3)
        self.play(FadeOut(diverge_txt))
        self.wait(1)
