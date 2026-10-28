from manim import *
import numpy as np


def rk4_simulate(f, x0, h=0.02, steps=500):
    xs = [np.array(x0, dtype=float)]
    for _ in range(steps):
        x = xs[-1]
        k1=f(x); k2=f(x+0.5*h*k1); k3=f(x+0.5*h*k2); k4=f(x+h*k3)
        xs.append(x+(h/6)*(k1+2*k2+2*k3+k4))
    return np.array(xs)


class FeedbackLinStep(Scene):
    def construct(self):
        title = Text("反馈线性化逐步推导", font_size=36).to_edge(UP)
        self.play(Write(title))

        # Step 1: nonlinear system
        s1 = VGroup(
            Text("步骤1：原始非线性系统", font_size=26, color=BLUE),
            MathTex(r"\dot{x}_1 = x_2", font_size=30),
            MathTex(r"\dot{x}_2 = -\sin(x_1) + u", font_size=30),
        ).arrange(DOWN, buff=0.3).to_edge(LEFT).shift(UP)
        self.play(Write(s1))
        self.wait(0.5)

        # Step 2: cancellation
        s2 = VGroup(
            Text("步骤2：选择 u = sin(x₁) + v", font_size=26, color=YELLOW),
            MathTex(r"\dot{x}_1 = x_2,\quad \dot{x}_2 = v", font_size=30, color=YELLOW),
            Text("→ 变为线性双积分器！", font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.3).next_to(s1, DOWN, buff=0.5)
        self.play(Write(s2))
        self.wait(0.5)

        # Step 3: stabilization
        s3 = VGroup(
            Text("步骤3：线性状态反馈 v = −x₁−2x₂", font_size=26, color=GREEN),
            MathTex(r"\ddot{x}_1 + 2\dot{x}_1 + x_1 = 0", font_size=30, color=GREEN),
        ).arrange(DOWN, buff=0.3).next_to(s2, DOWN, buff=0.5)
        self.play(Write(s3))
        self.wait(1)

        # Simulate and compare
        def f_nl(x): return np.array([x[1], -np.sin(x[0]) + (-x[0]-2*x[1]+np.sin(x[0]))])
        def f_lin(x): return np.array([x[1], -x[0]-2*x[1]])

        ax = Axes(x_range=[0,8,2], y_range=[-2,3,1], x_length=6, y_length=3.5,
                  axis_config={"include_tip": True}).to_edge(RIGHT).shift(DOWN*0.5)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.6), MathTex("x_1").scale(0.6))
        self.play(Create(ax), Write(ax_labels))

        for f_sys, col, lbl in [(f_nl, YELLOW, "非线性"), (f_lin, GREEN, "线性化")]:
            traj = rk4_simulate(f_sys, [2.5, 0.0])
            t_arr = np.arange(len(traj))*0.02
            pts = [ax.c2p(t, x[0]) for t,x in zip(t_arr, traj) if t<=8 and abs(x[0])<=2.8]
            p = VMobject(color=col, stroke_width=3)
            p.set_points_smoothly(pts)
            text = Text(lbl, font_size=20, color=col).next_to(p.get_end(), RIGHT, buff=0.1)
            self.play(Create(p), Write(text), run_time=1.5)
        self.wait(2)


class IOLinearization(Scene):
    def construct(self):
        title = Text("输入输出线性化", font_size=36).to_edge(UP)
        self.play(Write(title))

        steps = VGroup(
            MathTex(r"\dot{x}_1=x_2,\ \dot{x}_2=-x_1^3+u,\ y=x_1", font_size=28),
            MathTex(r"\dot{y}=x_2,\quad \ddot{y}=-x_1^3+u", font_size=28),
            MathTex(r"u = x_1^3 + v \Rightarrow \ddot{y}=v", font_size=28, color=YELLOW),
            MathTex(r"v = -2\dot{y} - y \Rightarrow y\to 0", font_size=28, color=GREEN),
        ).arrange(DOWN, buff=0.35).to_edge(LEFT).shift(UP*0.5)
        for s in steps:
            self.play(Write(s), run_time=0.7)
        self.wait(0.5)

        def f_io(x):
            u = x[0]**3 + (-2*x[1] - x[0])
            return np.array([x[1], -x[0]**3 + u])

        traj = rk4_simulate(f_io, [2.0, 0.0], h=0.02, steps=400)
        t_arr = np.arange(len(traj))*0.02

        ax_t = Axes(x_range=[0,8,2], y_range=[-2.5,2.5,1], x_length=5.5, y_length=3.5,
                    axis_config={"include_tip": True}).to_edge(RIGHT).shift(DOWN*0.5)
        ax_labels = ax_t.get_axis_labels(MathTex("t").scale(0.6), MathTex("y").scale(0.6))
        self.play(Create(ax_t), Write(ax_labels))

        pts = [ax_t.c2p(t, x[0]) for t,x in zip(t_arr, traj) if t<=8 and abs(x[0])<=2.4]
        path = VMobject(color=YELLOW, stroke_width=3)
        path.set_points_smoothly(pts)
        self.play(Create(path), run_time=2)

        conv_lbl = Text("y(t)→0（指数收敛）", font_size=22, color=GREEN)
        conv_lbl.next_to(ax_t, DOWN, buff=0.2)
        self.play(Write(conv_lbl))
        self.wait(2)


class ZeroDynamics(Scene):
    def construct(self):
        title = Text("零动态与最小相位系统", font_size=36).to_edge(UP)
        self.play(Write(title))

        explain = VGroup(
            MathTex(r"\dot{x}_1=x_2,\ \dot{x}_2=-x_1+x_2^2+u,\ y=x_1", font_size=26),
            Text("强制 y≡0 → u = x₁−x₂² → 零动态: ẋ₂=x₂²", font_size=24, color=YELLOW),
        ).arrange(DOWN, buff=0.3).to_edge(UP).shift(DOWN*1.2)
        self.play(Write(explain))
        self.wait(0.5)

        ax = Axes(x_range=[0,5,1], y_range=[-3,10,2], x_length=5.5, y_length=4.5,
                  axis_config={"include_tip": True}).shift(DOWN*0.8+LEFT*2)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.6), MathTex("x_2").scale(0.6))
        self.play(Create(ax), Write(ax_labels))

        # Zero dynamics: x2' = x2^2, x2(0)=-0.5  → stable (x2→0)
        # x2(0)=0.5 → unstable (x2→∞ in finite time)
        t_arr = np.linspace(0, 4.5, 300)

        def zero_dyn_stable(t): return -0.5/(1+0.5*t)  # x2(0)=-0.5: converges
        def zero_dyn_unstable(t):  # x2(0)=0.5: blows up at t=2
            denom = 1 - 0.5*t
            return 0.5/denom if denom > 0.1 else None

        pts_s = [ax.c2p(t, zero_dyn_stable(t)) for t in t_arr if abs(zero_dyn_stable(t)) <= 9]
        path_s = VMobject(color=GREEN, stroke_width=3)
        path_s.set_points_smoothly(pts_s)

        pts_u = []
        for t in t_arr:
            v = zero_dyn_unstable(t)
            if v is not None and v <= 9:
                pts_u.append(ax.c2p(t, v))
        path_u = VMobject(color=RED, stroke_width=3)
        if len(pts_u) > 2:
            path_u.set_points_smoothly(pts_u)

        lbl_s = Text("最小相位 x₂(0)<0", font_size=20, color=GREEN).next_to(ax, RIGHT).shift(UP)
        lbl_u = Text("非最小相位 x₂(0)>0", font_size=20, color=RED).next_to(ax, RIGHT)

        self.play(Create(path_s), Write(lbl_s), run_time=1.5)
        self.play(Create(path_u), Write(lbl_u), run_time=1.5)

        y_zero = Text("y(t)≡0 保持", font_size=22, color=YELLOW).next_to(ax, DOWN, buff=0.2)
        self.play(Write(y_zero))
        self.wait(2)


class OutputTracking(Scene):
    def construct(self):
        title = Text("基于反馈线性化的输出跟踪", font_size=36).to_edge(UP)
        self.play(Write(title))

        # System: y'' = -y^3 + u
        # Controller: u = y^3 - 2(y'-yd') - (y-yd) + yd''
        h, steps = 0.02, 500
        t_arr = np.arange(steps+1)*h
        traj = np.zeros((steps+1, 3))  # [y, ydot, yd]
        traj[0] = [0.5, 0.0, 0.0]

        for i in range(steps):
            y, ydot, _ = traj[i]
            t = t_arr[i]
            yd = np.sin(t); yddot = np.cos(t); yddd = -np.sin(t)
            e = y - yd; edot = ydot - yddot
            v = -2*edot - e + yddd
            u = y**3 + v
            yddot_sys = -y**3 + u
            traj[i+1] = [y + h*ydot, ydot + h*yddot_sys, yd + h*yddot]

        ax = Axes(x_range=[0,10,2], y_range=[-2,2,1], x_length=8, y_length=4,
                  axis_config={"include_tip": True}).shift(DOWN*0.5)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.7), MathTex("y").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        pts_ref = [ax.c2p(t, np.sin(t)) for t in t_arr if t<=10]
        pts_out = [ax.c2p(t, x[0]) for t,x in zip(t_arr, traj) if t<=10 and abs(x[0])<=1.9]

        path_ref = VMobject(color=BLUE, stroke_width=2)
        path_ref.set_points_smoothly(pts_ref)
        path_out = VMobject(color=YELLOW, stroke_width=3)
        path_out.set_points_smoothly(pts_out)

        lbl_ref = Text("参考 y_d=sin(t)", font_size=22, color=BLUE).to_corner(UR).shift(DOWN)
        lbl_out = Text("输出 y(t)", font_size=22, color=YELLOW).next_to(lbl_ref, DOWN, buff=0.2)
        self.play(Create(path_ref), Write(lbl_ref), run_time=1)
        self.play(Create(path_out), Write(lbl_out), run_time=2)
        self.wait(2)
