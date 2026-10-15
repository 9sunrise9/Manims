from manim import *
import numpy as np


def rk4_simulate(f, x0, h=0.01, steps=1000):
    xs = [np.array(x0, dtype=float)]
    for _ in range(steps):
        x = xs[-1]
        k1=f(x); k2=f(x+0.5*h*k1); k3=f(x+0.5*h*k2); k4=f(x+h*k3)
        xs.append(x+(h/6)*(k1+2*k2+2*k3+k4))
    return np.array(xs)


class BacksteppingDesign(Scene):
    def construct(self):
        title = Text("Backstepping 控制设计", font_size=36).to_edge(UP)
        self.play(Write(title))

        steps = VGroup(
            MathTex(r"\dot{x}_1=-x_1+x_2,\quad \dot{x}_2=u", font_size=28),
            MathTex(r"V_1=\tfrac{1}{2}x_1^2,\ \alpha_1=-2x_1", font_size=26, color=BLUE),
            MathTex(r"e_2=x_2-\alpha_1=x_2+2x_1", font_size=26, color=RED),
            MathTex(r"V_2=V_1+\tfrac{1}{2}e_2^2", font_size=26, color=BLUE),
            MathTex(r"u=-x_1-3e_2-\dot{\alpha}_1\frac{\partial\alpha_1}{\partial x_1}x_2", font_size=26, color=GREEN),
        ).arrange(DOWN, buff=0.32).to_edge(LEFT, buff=0.3).shift(UP*0.2)

        for s in steps:
            self.play(Write(s), run_time=0.6)

        # Simulate
        def f_bs(x):
            x1, x2 = x[0], x[1]
            alpha1 = -2*x1
            e2 = x2 - alpha1
            dalpha1_dx1 = -2.0
            u = -x1 - 3*e2 - dalpha1_dx1*x2
            return np.array([-x1+x2, u])

        traj = rk4_simulate(f_bs, [2.0, -1.0])
        t_arr = np.arange(len(traj))*0.01

        ax = Axes(x_range=[0,10,2], y_range=[-3,3,1], x_length=6, y_length=4,
                  axis_config={"include_tip": True}).to_edge(RIGHT).shift(DOWN*0.5)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.6), MathTex("x").scale(0.6))
        self.play(Create(ax), Write(ax_labels))

        for idx, col, lbl in [(0, BLUE, "x_1"), (1, RED, "x_2")]:
            pts = [ax.c2p(t, x[idx]) for t,x in zip(t_arr,traj) if t<=10 and abs(x[idx])<=2.9]
            p = VMobject(color=col, stroke_width=3)
            p.set_points_smoothly(pts)
            self.play(Create(p), run_time=1.5)
            lbl_m = MathTex(lbl, color=col, font_size=22).next_to(p.get_start(), UR, buff=0.1)
            self.add(lbl_m)

        conv = Text("x₁,x₂ → 0（渐近稳定）", font_size=22, color=GREEN)
        conv.next_to(ax, DOWN, buff=0.2)
        self.play(Write(conv))
        self.wait(2)


class BacksteppingWithDisturbance(Scene):
    def construct(self):
        title = Text("自适应 Backstepping 参数估计", font_size=36).to_edge(UP)
        self.play(Write(title))

        explain = VGroup(
            MathTex(r"\dot{x}_1=x_2,\quad \dot{x}_2=\theta x_1+u\quad (\theta\ \text{unknown})", font_size=28),
            MathTex(r"\dot{\hat{\theta}} = \gamma e_2 x_1,\quad \gamma=2", font_size=28, color=YELLOW),
        ).arrange(DOWN, buff=0.3).to_edge(UP).shift(DOWN*1.2)
        self.play(Write(explain))

        theta_true = 1.5
        gamma = 2.0

        def f_adaptive(x):
            x1, x2, theta_hat = x[0], x[1], x[2]
            alpha1 = -2*x1
            e2 = x2 - alpha1
            u = -x1 - 3*e2 + 2*x2 - theta_hat*x1
            dtheta_hat = gamma * e2 * x1
            return np.array([x2, theta_true*x1 + u, dtheta_hat])

        def f_noadapt(x):
            x1, x2 = x[0], x[1]
            alpha1 = -2*x1
            e2 = x2 - alpha1
            u = -x1 - 3*e2 + 2*x2
            return np.array([x2, theta_true*x1 + u])

        traj_a = rk4_simulate(f_adaptive, [1.5, 0.0, 0.0])
        traj_n = rk4_simulate(f_noadapt, [1.5, 0.0], steps=600)
        t_arr = np.arange(len(traj_a))*0.01

        ax = Axes(x_range=[0,10,2], y_range=[-3,4,1], x_length=10, y_length=4.5,
                  axis_config={"include_tip": True}).shift(DOWN*1.0)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.7), MathTex("").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        # x1 adaptive
        pts_a = [ax.c2p(t,x[0]) for t,x in zip(t_arr,traj_a) if t<=10 and abs(x[0])<=3.8]
        path_a = VMobject(color=GREEN, stroke_width=3)
        path_a.set_points_smoothly(pts_a)

        # x1 no-adapt
        t_n = np.arange(len(traj_n))*0.01
        pts_n = [ax.c2p(t,x[0]) for t,x in zip(t_n,traj_n) if t<=6 and abs(x[0])<=3.8]
        path_n = VMobject(color=RED, stroke_width=3)
        if len(pts_n)>2: path_n.set_points_smoothly(pts_n)

        # theta_hat
        pts_th = [ax.c2p(t,x[2]) for t,x in zip(t_arr,traj_a) if t<=10 and abs(x[2])<=3.8]
        path_th = VMobject(color=YELLOW, stroke_width=2)
        path_th.set_points_smoothly(pts_th)
        theta_line = ax.plot(lambda t: theta_true, x_range=[0,10], color=ORANGE,
                             stroke_width=2)

        self.play(Create(path_a), Create(path_n), run_time=2)
        self.play(Create(path_th), Create(theta_line), run_time=1.5)

        legend = VGroup(
            Text("自适应 x₁", font_size=20, color=GREEN),
            Text("无自适应 x₁", font_size=20, color=RED),
            Text("θ̂(t)", font_size=20, color=YELLOW),
            Text("θ=1.5", font_size=20, color=ORANGE),
        ).arrange(DOWN, buff=0.15, aligned_edge=LEFT).to_corner(UR).shift(DOWN*0.5)
        self.play(Write(legend))
        self.wait(2)
