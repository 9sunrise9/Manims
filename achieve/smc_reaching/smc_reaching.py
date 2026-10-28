from manim import *
import numpy as np


def rk4_simulate(f, x0, h=0.01, steps=600):
    xs = [np.array(x0, dtype=float)]
    for _ in range(steps):
        x = xs[-1]
        k1=f(x); k2=f(x+0.5*h*k1); k3=f(x+0.5*h*k2); k4=f(x+h*k3)
        xs.append(x+(h/6)*(k1+2*k2+2*k3+k4))
    return np.array(xs)


class ReachingLaws(Scene):
    def construct(self):
        title = Text("三种趋近律比较", font_size=36).to_edge(UP)
        self.play(Write(title))

        k = 2.0; alpha = 0.5; s0 = 2.0; h = 0.01; steps = 600
        t_arr = np.arange(steps+1)*h

        # Constant rate: ds/dt = -k*sign(s)
        s_const = [s0]
        for i in range(steps):
            s = s_const[-1]
            ds = -k * np.sign(s) if abs(s) > 1e-6 else 0.0
            s_const.append(max(s + h*ds, 0.0) if s > 0 else min(s+h*ds, 0.0))
        s_const = np.array(s_const)

        # Exponential: ds/dt = -k*s
        s_exp = s0 * np.exp(-k * t_arr)

        # Power rate: ds/dt = -k*|s|^alpha * sign(s)
        s_pow = [s0]
        for i in range(steps):
            s = s_pow[-1]
            ds = -k * (abs(s)**alpha) * np.sign(s) if abs(s) > 1e-8 else 0.0
            s_pow.append(s + h*ds)
        s_pow = np.array(s_pow)

        ax = Axes(x_range=[0,6,1], y_range=[-0.2,2.2,0.5],
                  x_length=10, y_length=5,
                  axis_config={"include_tip": True}).shift(DOWN*0.5)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.7), MathTex("s(t)").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        configs = [
            (s_const, BLUE, "等速趋近 ṡ=−ks·sgn"),
            (s_exp, GREEN, "指数趋近 ṡ=−ks"),
            (s_pow, RED, "幂次趋近 ṡ=−k|s|^α·sgn"),
        ]

        for s_arr, col, lbl in configs:
            pts = [ax.c2p(t, s) for t,s in zip(t_arr, s_arr) if t<=6 and 0<=s<=2.1]
            p = VMobject(color=col, stroke_width=3)
            p.set_points_smoothly(pts)
            text = Text(lbl, font_size=20, color=col).next_to(p.get_start(), UR, buff=0.1)
            self.play(Create(p), Write(text), run_time=1.2)

        # Mark finite reaching time for constant rate
        t_reach = s0 / k
        reach_line = DashedLine(ax.c2p(t_reach, -0.1), ax.c2p(t_reach, 2.2), color=BLUE)
        reach_label = MathTex(r"t^*=\frac{s_0}{k}", color=BLUE, font_size=26)
        reach_label.next_to(ax.c2p(t_reach, 2.1), UP, buff=0.1)
        self.play(Create(reach_line), Write(reach_label))
        self.wait(2)


class SMCWithDisturbance(Scene):
    def construct(self):
        title = Text("滑模控制对扰动的鲁棒性", font_size=36).to_edge(UP)
        self.play(Write(title))

        def make_smc(gain):
            def f(state):
                x1, x2, t_var = state[0], state[1], state[2]
                s = x1 + x2
                d = 0.5 * np.sin(3*t_var)
                u = -gain * np.sign(s) - (x1 + x2)
                return np.array([x2, d + u, 1.0])
            return f

        h, steps = 0.01, 600
        t_arr = np.arange(steps+1)*h

        traj_good = rk4_simulate(make_smc(1.0), [2.0, 0.5, 0.0], h=h, steps=steps)
        traj_bad = rk4_simulate(make_smc(0.3), [2.0, 0.5, 0.0], h=h, steps=steps)

        s_good = traj_good[:,0] + traj_good[:,1]
        s_bad = traj_bad[:,0] + traj_bad[:,1]

        ax_l = Axes(x_range=[0,6,1], y_range=[-3,3,1], x_length=6, y_length=4,
                    axis_config={"include_tip": True}).shift(LEFT*3.5+DOWN*0.5)
        ax_r = Axes(x_range=[0,6,1], y_range=[-3,3,1], x_length=6, y_length=4,
                    axis_config={"include_tip": True}).shift(RIGHT*2.5+DOWN*0.5)

        lbl_l = Text("增益足够 (k=1.0)", font_size=22, color=GREEN).next_to(ax_l, UP, buff=0.1)
        lbl_r = Text("增益不足 (k=0.3)", font_size=22, color=RED).next_to(ax_r, UP, buff=0.1)
        self.play(Create(ax_l), Create(ax_r), Write(lbl_l), Write(lbl_r))

        # Left: s(t) converges
        pts_lg = [ax_l.c2p(t,s) for t,s in zip(t_arr,s_good) if t<=6 and abs(s)<=2.9]
        pg = VMobject(color=GREEN, stroke_width=3)
        pg.set_points_smoothly(pts_lg)

        # Right: s(t) does not converge
        pts_rb = [ax_r.c2p(t,s) for t,s in zip(t_arr,s_bad) if t<=6 and abs(s)<=2.9]
        pb = VMobject(color=RED, stroke_width=3)
        pb.set_points_smoothly(pts_rb)

        s_zero_l = DashedLine(ax_l.c2p(0,0), ax_l.c2p(6,0), color=WHITE)
        s_zero_r = DashedLine(ax_r.c2p(0,0), ax_r.c2p(6,0), color=WHITE)

        self.play(Create(s_zero_l), Create(s_zero_r))
        self.play(Create(pg), Create(pb), run_time=2)

        note_l = Text("s→0 有限时间收敛", font_size=20, color=GREEN).next_to(ax_l, DOWN, buff=0.15)
        note_r = Text("s 不收敛（增益不足）", font_size=20, color=RED).next_to(ax_r, DOWN, buff=0.15)
        self.play(Write(note_l), Write(note_r))
        self.wait(2)
