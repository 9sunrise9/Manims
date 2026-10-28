from manim import *
import numpy as np


def rk4_simulate(f, x0, h=0.02, steps=400):
    xs = [np.array(x0, dtype=float)]
    for _ in range(steps):
        x = xs[-1]
        k1 = f(x); k2 = f(x+0.5*h*k1); k3 = f(x+0.5*h*k2); k4 = f(x+h*k3)
        xs.append(x + (h/6)*(k1+2*k2+2*k3+k4))
    return np.array(xs)


class LyapunovDefinition(Scene):
    def construct(self):
        title = Text("李雅普诺夫稳定性定义", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[0, 8, 2], y_range=[-3, 3, 1],
                    x_length=9, y_length=5,
                    axis_config={"include_tip": True})
        axes.shift(DOWN * 0.3)
        ax_labels = axes.get_axis_labels(MathTex("t").scale(0.7), MathTex("x").scale(0.7))
        self.play(Create(axes), Write(ax_labels))

        # epsilon band
        eps = 1.5
        delta = 0.8
        eps_band = axes.get_area(
            axes.plot(lambda t: eps, x_range=[0, 8], color=BLUE),
            bounded_graph=axes.plot(lambda t: -eps, x_range=[0, 8]),
            color=BLUE, opacity=0.15)
        delta_band = axes.get_area(
            axes.plot(lambda t: delta, x_range=[0, 0.01], color=GREEN),
            bounded_graph=axes.plot(lambda t: -delta, x_range=[0, 0.01]),
            color=GREEN, opacity=0.3)

        eps_line_top = axes.plot(lambda t: eps, x_range=[0, 8], color=BLUE, stroke_width=2,
                                  )
        eps_line_bot = axes.plot(lambda t: -eps, x_range=[0, 8], color=BLUE, stroke_width=2,
                                  )
        eps_label = MathTex(r"\varepsilon", color=BLUE).scale(0.8)
        eps_label.next_to(axes.c2p(0, eps), LEFT, buff=0.1)
        delta_label = MathTex(r"\delta", color=GREEN).scale(0.8)
        delta_label.next_to(axes.c2p(0, delta), LEFT, buff=0.3)

        self.play(Create(eps_line_top), Create(eps_line_bot), Write(eps_label))

        # Schematic sample: x(t) = 0.6 * exp(-0.3*t) * cos(t)
        # (strictly inside delta=0.8 at t=0; not a stability proof, schematic only)
        t_vals = np.linspace(0, 8, 300)
        x_vals = 0.6 * np.exp(-0.3*t_vals) * np.cos(t_vals)
        pts = [axes.c2p(t, x) for t, x in zip(t_vals, x_vals)]
        traj_path = VMobject(color=YELLOW, stroke_width=3)
        traj_path.set_points_smoothly(pts)
        sample_lbl = Text("示意轨迹（schematic，非证明）", font_size=20, color=YELLOW)
        sample_lbl.next_to(axes.c2p(0, 0.6), UR, buff=0.35)
        self.play(Write(delta_label))
        self.play(Create(traj_path), Write(sample_lbl), run_time=2)

        defn = MathTex(r"\forall\varepsilon>0\ \exists\delta>0:\ |x_0|<\delta"
                       r"\Rightarrow |x(t)|<\varepsilon\ \forall t\ge0",
                       font_size=22).next_to(axes, DOWN, buff=0.3)
        self.play(Write(defn))
        self.wait(2)


class LyapunovLevelSets(Scene):
    def construct(self):
        title = Text("李雅普诺夫函数等值面", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[-3, 3, 1], y_range=[-3, 3, 1],
                    x_length=6.5, y_length=6.5,
                    axis_config={"include_tip": True})
        ax_labels = axes.get_axis_labels(MathTex("x_1").scale(0.7), MathTex("x_2").scale(0.7))
        self.play(Create(axes), Write(ax_labels))

        # Level curves V = x1^2 + x2^2 = c
        level_colors = [BLUE_E, BLUE_C, TEAL_C, GREEN_C, YELLOW_C]
        for c, col in zip([0.25, 0.5, 1.0, 2.0, 3.5], level_colors):
            r = np.sqrt(c)
            if r < 2.8:
                circle = Circle(radius=axes.x_length / 6 * r, color=col, stroke_width=2)
                circle.move_to(axes.c2p(0, 0))
                lbl = MathTex(f"V={c}", color=col).scale(0.55)
                lbl.next_to(axes.c2p(r*0.7, r*0.7), UR, buff=0.05)
                self.play(Create(circle), Write(lbl), run_time=0.5)

        # Trajectory spiraling inward
        def f(x): return np.array([-x[0], -x[1]])
        traj = rk4_simulate(f, [2.5, 1.0], h=0.05, steps=80)
        pts = [axes.c2p(p[0], p[1]) for p in traj]
        traj_path = VMobject(color=RED, stroke_width=3)
        traj_path.set_points_smoothly(pts)
        dot = Dot(color=RED, radius=0.1).move_to(pts[0])
        self.play(FadeIn(dot))
        self.play(MoveAlongPath(dot, traj_path), Create(traj_path), run_time=3)

        note = MathTex(r"\dot{V} = \nabla V \cdot f = -2(x_1^2+x_2^2) < 0", font_size=28)
        note.next_to(axes, RIGHT, buff=0.4).shift(DOWN)
        self.play(Write(note))
        self.wait(2)


class AsymptoticStability(Scene):
    def construct(self):
        title = Text("稳定性类型比较", font_size=36).to_edge(UP)
        self.play(Write(title))

        t_vals = np.linspace(0, 5, 200)

        # Three systems
        systems = [
            (t_vals, 2*np.exp(-1.5*t_vals), "渐近稳定 ẋ=−1.5x", BLUE),
            (t_vals, np.ones_like(t_vals)*1.5, "李雅普诺夫稳定 ẋ=0", GREEN),
            (t_vals, np.minimum(2*np.exp(t_vals), 10), "不稳定 ẋ=x", RED),
        ]

        ax = Axes(x_range=[0, 5, 1], y_range=[-0.5, 5.5, 1],
                  x_length=9, y_length=5,
                  axis_config={"include_tip": True})
        ax.shift(DOWN * 0.5)
        ax_labels = ax.get_axis_labels(MathTex("t").scale(0.7), MathTex("x(t)").scale(0.7))
        self.play(Create(ax), Write(ax_labels))

        paths = []
        for t, x, lbl, col in systems:
            pts = [ax.c2p(ti, xi) for ti, xi in zip(t, x) if xi <= 5.2]
            p = VMobject(color=col, stroke_width=3)
            p.set_points_smoothly(pts)
            paths.append((p, lbl, col))

        # Labels fully inside the frame (curve endpoints sit at the right edge)
        texts = []
        for p, lbl, col in paths:
            text = Text(lbl, font_size=22, color=col)
            if col == RED:
                text.move_to(ax.c2p(1.8, 4.5))
            elif col == GREEN:
                text.move_to(ax.c2p(1.4, 2.0))
            else:
                text.move_to(ax.c2p(1.9, -0.28))
            texts.append(text)
        for (p, _lbl, _col), text in zip(paths, texts):
            self.play(Create(p), Write(text), run_time=1)

        self.wait(2)


class InvariantSetTheorem(Scene):
    def construct(self):
        title = Text("拉萨尔不变集定理", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[-3, 3, 1], y_range=[-3, 3, 1],
                    x_length=6.5, y_length=6.5,
                    axis_config={"include_tip": True})
        ax_labels = axes.get_axis_labels(MathTex("x_1").scale(0.7), MathTex("x_2").scale(0.7))
        self.play(Create(axes), Write(ax_labels))

        # System: x1'=x2, x2'=-x1-x2^3
        def f(x): return np.array([x[1], -x[0] - x[1]**3])

        # Vector field
        def vf(p):
            x1, x2 = axes.p2c(p)
            v = f(np.array([x1, x2])) * 0.15
            norm = np.linalg.norm(v)
            if norm > 0.3: v = v / norm * 0.3
            return axes.c2p(x1+v[0], x2+v[1]) - axes.c2p(x1, x2)

        field = ArrowVectorField(vf, x_range=[-3, 3, 0.7], y_range=[-3, 3, 0.7],
                                 colors=[GRAY_B])
        self.play(Create(field), run_time=1)

        # Show E = {x2 = 0}
        e_line = axes.plot(lambda x: 0, x_range=[-3, 3], color=YELLOW,
                           stroke_width=3)
        e_label = MathTex(r"E: \dot{V}=0 \Rightarrow x_2=0", color=YELLOW, font_size=26)
        e_label.next_to(axes, RIGHT, buff=0.2).shift(UP * 1.5)
        self.play(Create(e_line), Write(e_label))

        # Trajectories
        for ic, col in [([2.5, 0.5], BLUE), ([-2.0, 1.5], GREEN), ([1.0, -2.0], TEAL)]:
            traj = rk4_simulate(f, ic, h=0.02, steps=600)
            pts = [axes.c2p(p[0], p[1]) for p in traj
                   if abs(p[0]) <= 2.9 and abs(p[1]) <= 2.9]
            if len(pts) > 2:
                curve = VMobject(color=col, stroke_width=3)
                curve.set_points_smoothly(pts)
                self.play(Create(curve), run_time=1.5)

        m_label = MathTex(r"M = \{(0,0)\}", color=RED, font_size=26)
        m_label.next_to(axes, RIGHT, buff=0.2).shift(UP * 0.5)
        self.play(Write(m_label))
        self.wait(2)
