from manim import *
import numpy as np


def rk4_simulate(f, x0, h=0.02, steps=400):
    xs = [np.array(x0, dtype=float)]
    for _ in range(steps):
        x = xs[-1]
        k1=f(x); k2=f(x+0.5*h*k1); k3=f(x+0.5*h*k2); k4=f(x+h*k3)
        xs.append(x+(h/6)*(k1+2*k2+2*k3+k4))
    return np.array(xs)


class LieDerivativeGeom(Scene):
    def construct(self):
        title = Text("李导数的几何意义", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[-3,3,1], y_range=[-3,3,1],
                    x_length=6.5, y_length=6.5,
                    axis_config={"include_tip": True})
        ax_labels = axes.get_axis_labels(MathTex("x_1").scale(0.7), MathTex("x_2").scale(0.7))
        self.play(Create(axes), Write(ax_labels))

        # Level curves h = x1^2+x2^2
        for r, col in [(0.8,BLUE_E),(1.4,BLUE_C),(2.0,TEAL_C),(2.6,GREEN_C)]:
            circle = Circle(radius=axes.x_length/6*r, color=col, stroke_width=1.5)
            circle.move_to(axes.c2p(0,0))
            self.play(Create(circle), run_time=0.3)

        # Case 1: f(x)=[-x2, x1] rotation, L_f h = 0
        p0 = np.array([1.5, 0.0])
        dot = Dot(color=RED).move_to(axes.c2p(*p0))
        self.play(FadeIn(dot))

        grad_h = 2*p0  # grad(x1^2+x2^2) = [2x1, 2x2]
        f_val = np.array([-p0[1], p0[0]])  # rotation
        s = 0.5
        arr_grad = Arrow(axes.c2p(*p0), axes.c2p(*(p0+s*grad_h/np.linalg.norm(grad_h))),
                         color=YELLOW, buff=0)
        arr_f = Arrow(axes.c2p(*p0), axes.c2p(*(p0+s*f_val/np.linalg.norm(f_val))),
                      color=GREEN, buff=0)
        lbl_grad = MathTex(r"\nabla h", color=YELLOW, font_size=24).next_to(arr_grad.get_end(), UR, buff=0.05)
        lbl_f = MathTex(r"f", color=GREEN, font_size=24).next_to(arr_f.get_end(), UL, buff=0.05)
        self.play(Create(arr_grad), Create(arr_f), Write(lbl_grad), Write(lbl_f))

        result1 = MathTex(r"L_f h = \nabla h \cdot f = 0", color=YELLOW, font_size=28)
        result1.to_corner(UR).shift(DOWN)
        self.play(Write(result1))

        # Animate dot along circle
        def f_rot(x): return np.array([-x[1], x[0]])
        traj = rk4_simulate(f_rot, list(p0), h=0.02, steps=int(2*np.pi/0.02)+5)
        pts = [axes.c2p(p[0],p[1]) for p in traj]
        self.play(MoveAlongPath(dot, VMobject().set_points_smoothly(pts)), run_time=3)

        # Case 2: f(x)=[-x1,-x2] converging, L_f h < 0
        f_conv_val = np.array([-p0[0], -p0[1]])
        arr_f2 = Arrow(axes.c2p(*p0), axes.c2p(*(p0+s*f_conv_val/np.linalg.norm(f_conv_val))),
                       color=RED, buff=0)
        lbl_f2 = MathTex(r"f_2", color=RED, font_size=24).next_to(arr_f2.get_end(), DR, buff=0.05)
        result2 = MathTex(r"L_{f_2} h = -2(x_1^2+x_2^2) < 0", color=RED, font_size=26)
        result2.next_to(result1, DOWN, buff=0.3)
        self.play(Create(arr_f2), Write(lbl_f2), Write(result2))
        self.wait(2)


class RelativeDegree(Scene):
    def construct(self):
        title = Text("相对阶的逐步计算", font_size=36).to_edge(UP)
        self.play(Write(title))

        system = VGroup(
            MathTex(r"\dot{x}_1 = x_2", font_size=32),
            MathTex(r"\dot{x}_2 = x_1^2 + u", font_size=32),
            MathTex(r"y = x_1", font_size=32),
        ).arrange(DOWN, buff=0.4).shift(LEFT*3 + UP*0.5)
        box = SurroundingRectangle(system, color=BLUE, buff=0.2)
        self.play(Write(system), Create(box))
        self.wait(1)

        steps = VGroup()
        step1 = VGroup(
            MathTex(r"\dot{y} = \dot{x}_1 = x_2", font_size=30, color=YELLOW),
            Text("→ 不含 u，继续求导", font_size=22, color=GRAY_A),
        ).arrange(DOWN, buff=0.15).shift(RIGHT*1.5 + UP*1.5)
        self.play(Write(step1))
        self.wait(0.8)

        step2 = VGroup(
            MathTex(r"\ddot{y} = \dot{x}_2 = x_1^2 + u", font_size=30, color=GREEN),
            Text("→ 含 u！相对阶 r = 2", font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).next_to(step1, DOWN, buff=0.5)
        self.play(Write(step2))

        box2 = SurroundingRectangle(step2[0], color=RED, buff=0.15)
        self.play(Create(box2))

        conclusion = Text("相对阶 r = 2（n=2，全状态线性化可行）",
                          font_size=24, color=RED)
        conclusion.to_edge(DOWN, buff=0.5)
        self.play(Write(conclusion))
        self.wait(2)


class CoordinateTransform(Scene):
    def construct(self):
        title = Text("坐标变换与精确线性化", font_size=36).to_edge(UP)
        self.play(Write(title))

        # Original system
        orig = VGroup(
            Text("原始系统", font_size=26, color=BLUE),
            MathTex(r"\dot{x}_1 = x_2", font_size=28),
            MathTex(r"\dot{x}_2 = x_1^2 + u", font_size=28),
            MathTex(r"y = x_1", font_size=28),
        ).arrange(DOWN, buff=0.3).shift(LEFT*3.5)
        box_orig = SurroundingRectangle(orig, color=BLUE, buff=0.2)
        self.play(Write(orig), Create(box_orig))
        self.wait(0.5)

        arrow = Arrow(LEFT*1.2, RIGHT*0.8, color=YELLOW).shift(DOWN*0.2)
        change = MathTex(r"z_1 = y = x_1\\ z_2 = \dot{y} = x_2", font_size=26, color=YELLOW)
        change.next_to(arrow, UP, buff=0.1)
        self.play(Create(arrow), Write(change))

        # Transformed system
        trans = VGroup(
            Text("线性化系统", font_size=26, color=GREEN),
            MathTex(r"\dot{z}_1 = z_2", font_size=28),
            MathTex(r"\dot{z}_2 = v", font_size=28),
            MathTex(r"u = -x_1^2 + v", font_size=28, color=RED),
        ).arrange(DOWN, buff=0.3).shift(RIGHT*3.5)
        box_trans = SurroundingRectangle(trans, color=GREEN, buff=0.2)
        self.play(Write(trans), Create(box_trans))

        # Phase portrait comparison
        def f_nl(x): return np.array([x[1], x[0]**2 - x[0] - 2*x[1]])
        def f_lin(x): return np.array([x[1], -x[0] - 2*x[1]])

        ax_nl = Axes(x_range=[-2,2,1], y_range=[-2,2,1], x_length=3, y_length=3,
                     axis_config={"include_tip": True}).shift(LEFT*3.5+DOWN*2.0)
        ax_ln = Axes(x_range=[-2,2,1], y_range=[-2,2,1], x_length=3, y_length=3,
                     axis_config={"include_tip": True}).shift(RIGHT*3.5+DOWN*2.0)
        self.play(Create(ax_nl), Create(ax_ln))

        for ic in [[1.5,0],[0,1.5],[-1.5,0]]:
            for f_sys, ax_ref, col in [(f_nl, ax_nl, BLUE), (f_lin, ax_ln, GREEN)]:
                traj = rk4_simulate(f_sys, ic, h=0.02, steps=200)
                pts = [ax_ref.c2p(p[0],p[1]) for p in traj
                       if abs(p[0])<=1.9 and abs(p[1])<=1.9]
                if len(pts)>2:
                    curve = VMobject(color=col, stroke_width=2)
                    curve.set_points_smoothly(pts)
                    self.add(curve)
        self.wait(2)


class DistributionInvolutivity(Scene):
    def construct(self):
        title = Text("对合分布与弗洛贝尼乌斯定理", font_size=32).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[-3,3,1], y_range=[-3,3,1],
                    x_length=7, y_length=7,
                    axis_config={"include_tip": True})
        self.play(Create(axes))

        # Case 1: involutive — f1=[1,0], f2=[0,1], bracket=0
        label1 = Text("Case 1: 对合分布 [f₁,f₂]=0", font_size=24, color=GREEN)
        label1.to_edge(LEFT).shift(DOWN)
        self.play(Write(label1))

        pts_grid = [(x, y) for x in np.arange(-2.5,3,1.2) for y in np.arange(-2.5,3,1.2)]
        for px, py in pts_grid[:12]:
            p = axes.c2p(px, py)
            a1 = Arrow(p, axes.c2p(px+0.4, py), color=GREEN, buff=0, stroke_width=2,
                       max_tip_length_to_length_ratio=0.3)
            a2 = Arrow(p, axes.c2p(px, py+0.4), color=BLUE, buff=0, stroke_width=2,
                       max_tip_length_to_length_ratio=0.3)
            self.add(a1, a2)
        self.wait(1)

        res1 = MathTex(r"[f_1, f_2] = 0", color=GREEN, font_size=28)
        res1.to_corner(UR).shift(DOWN*0.5)
        self.play(Write(res1))

        # Case 2: non-involutive
        label2 = Text("Case 2: 非对合分布", font_size=24, color=RED)
        label2.next_to(label1, DOWN, buff=0.3)
        self.play(Write(label2))

        # f1=[1,0], f2=[0,x1], bracket=[f1,f2]=[0,1] ≠ in span
        for px, py in pts_grid[12:24]:
            if abs(px) <= 2.5 and abs(py) <= 2.5:
                p = axes.c2p(px, py)
                a1 = Arrow(p, axes.c2p(px+0.4, py), color=ORANGE, buff=0, stroke_width=2,
                           max_tip_length_to_length_ratio=0.3)
                f2_x = np.array([0, px*0.4])
                norm = np.linalg.norm(f2_x)
                if norm > 0.05:
                    f2_x = f2_x / norm * 0.4
                a2 = Arrow(p, axes.c2p(px+f2_x[0], py+f2_x[1]),
                           color=RED, buff=0, stroke_width=2,
                           max_tip_length_to_length_ratio=0.3)
                self.add(a1, a2)

        bracket_arrow = Arrow(axes.c2p(1,1), axes.c2p(1,1.6), color=PURPLE,
                              buff=0, stroke_width=3)
        bracket_lbl = MathTex(r"[f_1,f_2]", color=PURPLE, font_size=22)
        bracket_lbl.next_to(bracket_arrow.get_end(), UR, buff=0.05)
        self.play(Create(bracket_arrow), Write(bracket_lbl))

        res2 = MathTex(r"[f_1, f_2] \notin \Delta", color=RED, font_size=28)
        res2.next_to(res1, DOWN, buff=0.3)
        self.play(Write(res2))
        self.wait(2)
