from manim import *
import numpy as np


class GainMarginDemo(Scene):
    def construct(self):
        title = Text("增益裕度与BIBO稳定性", font_size=36).to_edge(UP)
        self.play(Write(title))

        ax = Axes(x_range=[0,10,2], y_range=[-3,3,1], x_length=10, y_length=5,
                  axis_config={"include_tip": True}).shift(DOWN*0.3)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.7), MathTex("y(t)").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        t_arr = np.linspace(0, 10, 400)

        configs = [
            (0.5, "K=0.5（稳定）", GREEN),
            (1.0, "K=1.0（临界）", YELLOW),
            (2.0, "K=2.0（不稳定）", RED),
        ]
        for K, lbl, col in configs:
            if K < 1.0:
                y = (1 - np.exp(-K*t_arr)) * np.sign(1)
            elif K == 1.0:
                y = np.cos(t_arr)
            else:
                y = np.exp((K-1)*t_arr) * 0.3
            pts = [ax.c2p(t, np.clip(yv, -2.8, 2.8)) for t, yv in zip(t_arr, y)]
            p = VMobject(color=col, stroke_width=3)
            p.set_points_smoothly(pts)
            text = Text(lbl, font_size=20, color=col).next_to(p.get_end(), RIGHT, buff=0.1)
            self.play(Create(p), Write(text), run_time=1.5)
        self.wait(2)


class SmallGainTheorem(Scene):
    def construct(self):
        title = Text("小增益定理", font_size=36).to_edge(UP)
        self.play(Write(title))

        # Block diagram
        g1_box = Rectangle(width=2, height=1, color=BLUE).shift(LEFT*2 + UP*0.5)
        g2_box = Rectangle(width=2, height=1, color=RED).shift(RIGHT*2 + UP*0.5)
        g1_label = MathTex(r"G_1,\ \gamma_1", font_size=28).move_to(g1_box)
        g2_label = MathTex(r"G_2,\ \gamma_2", font_size=28).move_to(g2_box)

        arr1 = Arrow(g1_box.get_right(), g2_box.get_left(), color=WHITE)
        arr2 = Arrow(g2_box.get_bottom(), g2_box.get_bottom()+DOWN*0.6, color=WHITE)
        line_fb = Line(g2_box.get_bottom()+DOWN*0.6, g1_box.get_bottom()+DOWN*0.6, color=WHITE)
        arr_fb = Arrow(g1_box.get_bottom()+DOWN*0.6, g1_box.get_bottom(), color=WHITE)

        self.play(Create(g1_box), Create(g2_box), Write(g1_label), Write(g2_label))
        self.play(Create(arr1), Create(arr2), Create(line_fb), Create(arr_fb))

        cond_stable = MathTex(r"\gamma_1 \cdot \gamma_2 < 1 \Rightarrow \text{stable}",
                              color=GREEN, font_size=32).shift(DOWN * 1.5)
        cond_unstable = MathTex(r"\gamma_1 \cdot \gamma_2 \geq 1 \Rightarrow \text{possibly unstable}",
                                color=RED, font_size=32).shift(DOWN * 2.5)
        self.play(Write(cond_stable))
        self.wait(0.5)
        self.play(Write(cond_unstable))

        # Animate ball bouncing
        ball = Dot(color=YELLOW, radius=0.15).move_to(g1_box.get_right())
        self.play(FadeIn(ball))
        amp = ValueTracker(1.0)

        for i in range(5):
            a = 1.0 * (0.5**i)
            self.play(ball.animate.move_to(g2_box.get_left() + RIGHT*(a*0.3)), run_time=0.4)
            self.play(ball.animate.move_to(g2_box.get_right()), run_time=0.3)
            self.play(ball.animate.move_to(g1_box.get_left()), run_time=0.3)
            self.play(ball.animate.scale(max(0.3, 1-i*0.15)), run_time=0.2)
        self.wait(2)


class ISSDefinition(Scene):
    def construct(self):
        title = Text("输入状态稳定性（ISS）定义", font_size=36).to_edge(UP)
        self.play(Write(title))

        # System: x' = -x + u
        h, steps = 0.02, 500
        t_arr = np.arange(steps+1)*h
        traj = [2.0]
        for i in range(steps):
            x = traj[-1]; t = t_arr[i]
            u = 1.5 * np.sin(2*t)
            traj.append(x + h*(-x + u))
        traj = np.array(traj)
        u_arr = np.array([1.5*np.sin(2*t) for t in t_arr])

        ax = Axes(x_range=[0,10,2], y_range=[-3,3,1], x_length=10, y_length=5,
                  axis_config={"include_tip": True}).shift(DOWN*0.3)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.7), MathTex("").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        pts_x = [ax.c2p(t, x) for t, x in zip(t_arr, traj) if t<=10]
        pts_u = [ax.c2p(t, u) for t, u in zip(t_arr, u_arr) if t<=10]
        pts_bound = [ax.c2p(t, 2*np.exp(-t)+1.5) for t in t_arr if t<=10]

        path_x = VMobject(color=YELLOW, stroke_width=3)
        path_x.set_points_smoothly(pts_x)
        path_u = VMobject(color=BLUE, stroke_width=2)
        path_u.set_points_smoothly(pts_u)
        path_bound = VMobject(color=RED, stroke_width=2)
        path_bound.set_points_smoothly(pts_bound)

        self.play(Create(path_u), run_time=1)
        self.play(Create(path_x), run_time=2)
        self.play(Create(path_bound), run_time=1)

        legend = VGroup(
            Text("状态 x(t)", font_size=22, color=YELLOW),
            Text("输入 u(t)", font_size=22, color=BLUE),
            MathTex(r"\beta(|x_0|,t)+\gamma(\|u\|_\infty)", color=RED, font_size=22),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT).to_corner(UR).shift(DOWN)
        self.play(Write(legend))

        iss_def = MathTex(r"|x(t)| \leq \beta(|x_0|,t) + \gamma(\sup_\tau|u(\tau)|)",
                          font_size=26, color=WHITE).to_edge(DOWN, buff=0.4)
        self.play(Write(iss_def))
        self.wait(2)


class PassivityDemo(Scene):
    def construct(self):
        title = Text("无源性与能量函数", font_size=36).to_edge(UP)
        self.play(Write(title))

        # Left: V(x) = 0.5*x^2
        ax_v = Axes(x_range=[-2.5,2.5,1], y_range=[0,3,1], x_length=5, y_length=4,
                    axis_config={"include_tip": True}).shift(LEFT*3.5+DOWN*0.5)
        v_label = Text("V(x) = ½x²", font_size=22, color=BLUE).next_to(ax_v, UP, buff=0.1)
        v_curve = ax_v.plot(lambda x: 0.5*x**2, x_range=[-2.3,2.3], color=BLUE)
        self.play(Create(ax_v), Write(v_label), Create(v_curve))

        # Right: time plot V(t) for system x' = -x^3 + u, u=sin(t)
        h, steps = 0.02, 400
        t_arr = np.arange(steps+1)*h
        x_arr = [1.5]
        for i in range(steps):
            x = x_arr[-1]; u = np.sin(t_arr[i])
            x_arr.append(x + h*(-x**3 + u))
        x_arr = np.array(x_arr)
        V_arr = 0.5*x_arr**2
        supply_arr = np.array([np.sin(t_arr[i])*x_arr[i] for i in range(steps+1)])

        ax_t = Axes(x_range=[0,8,2], y_range=[-1.5,2,0.5], x_length=6, y_length=4,
                    axis_config={"include_tip": True}).shift(RIGHT*2.5+DOWN*0.5)
        t_label = Text("能量 V(t) 与供给率 u·y", font_size=20).next_to(ax_t, UP, buff=0.1)
        self.play(Create(ax_t), Write(t_label))

        pts_V = [ax_t.c2p(t,v) for t,v in zip(t_arr,V_arr) if t<=8 and 0<=v<=1.9]
        pts_s = [ax_t.c2p(t,s) for t,s in zip(t_arr,supply_arr) if t<=8 and abs(s)<=1.9]
        path_V = VMobject(color=BLUE, stroke_width=3)
        path_V.set_points_smoothly(pts_V)
        path_s = VMobject(color=GREEN, stroke_width=2)
        path_s.set_points_smoothly(pts_s)

        self.play(Create(path_V), Create(path_s), run_time=2)
        legend = VGroup(
            Text("V(t) 存储能量", font_size=20, color=BLUE),
            Text("u·y 供给率", font_size=20, color=GREEN),
        ).arrange(DOWN, aligned_edge=LEFT).to_corner(UR).shift(DOWN)
        self.play(Write(legend))
        self.wait(2)


class LyapunovISS(Scene):
    def construct(self):
        title = Text("ISS 李雅普诺夫函数", font_size=36).to_edge(UP)
        self.play(Write(title))

        explain = VGroup(
            MathTex(r"\dot{x} = -x^3 + xu^2,\quad V=x^2", font_size=30),
            MathTex(r"\dot{V} = -2x^4 + 2x^2 u^2 \leq -x^4\quad (x^2 \geq 2u^2)",
                    font_size=28, color=YELLOW),
        ).arrange(DOWN, buff=0.4).to_edge(UP).shift(DOWN*1.2)
        self.play(Write(explain))
        self.wait(1)

        # Phase portrait showing ultimate bound
        u_max = 1.0
        ax = Axes(x_range=[-3,3,1], y_range=[-1,4,1], x_length=8, y_length=4.5,
                  axis_config={"include_tip": True}).shift(DOWN*1.2)
        ax_labels = ax.get_axis_labels(MathTex("x").scale(0.7), MathTex("V").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        v_curve = ax.plot(lambda x: x**2, x_range=[-2.8,2.8], color=BLUE)
        bound_line = ax.plot(lambda x: 2*u_max**2, x_range=[-2.8,2.8],
                             color=RED)
        bound_lbl = MathTex(r"V = 2u_{max}^2", color=RED, font_size=26)
        bound_lbl.next_to(ax.c2p(2, 2*u_max**2), UR, buff=0.1)

        self.play(Create(v_curve), Create(bound_line), Write(bound_lbl))

        # Shade region V > 2u^2 where V_dot <= -x^4
        region = ax.get_area(v_curve, bounded_graph=bound_line,
                             x_range=[-2.8, 2.8], color=GREEN, opacity=0.2)
        self.play(FadeIn(region))

        note = MathTex(r"\text{Green region:}\ \dot{V}\leq -x^4<0\ (\text{ISS guaranteed})",
                       color=GREEN, font_size=26).to_edge(DOWN, buff=0.4)
        self.play(Write(note))
        self.wait(2)
