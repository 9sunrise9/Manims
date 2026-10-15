from manim import *
import numpy as np


def rk4_simulate(f, x0, h=0.02, steps=500):
    xs = [np.array(x0, dtype=float)]
    for _ in range(steps):
        x = xs[-1]
        k1 = f(x); k2 = f(x + 0.5*h*k1); k3 = f(x + 0.5*h*k2); k4 = f(x + h*k3)
        xs.append(x + (h/6)*(k1 + 2*k2 + 2*k3 + k4))
    return np.array(xs)


class SpringMassPhase(Scene):
    def construct(self):
        title = Text("质量弹簧系统——相平面分析", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[-3.2, 3.2, 1], y_range=[-3.2, 3.2, 1],
                    x_length=6, y_length=6,
                    axis_config={"include_tip": True, "tip_width": 0.15, "tip_height": 0.15})
        axes.shift(LEFT * 0.5)
        labels = axes.get_axis_labels(MathTex("x_1").scale(0.7), MathTex("x_2").scale(0.7))
        self.play(Create(axes), Write(labels))

        def f(x): return np.array([x[1], -x[0]])

        # Draw level curves (circles)
        colors = [BLUE_E, BLUE_C, BLUE_A, TEAL_C, GREEN_C]
        for i, r in enumerate([0.6, 1.0, 1.5, 2.0, 2.5]):
            traj = rk4_simulate(f, [r, 0.0], h=0.02, steps=int(2*np.pi/0.02)+5)
            pts = [axes.c2p(p[0], p[1]) for p in traj if abs(p[0]) <= 3.0 and abs(p[1]) <= 3.0]
            if len(pts) > 2:
                curve = VMobject(color=colors[i], stroke_width=2)
                curve.set_points_smoothly(pts)
                self.play(Create(curve), run_time=0.5)

        label_v = MathTex(r"x_1^2 + x_2^2 = C", color=YELLOW).scale(0.7)
        label_v.next_to(axes, RIGHT, buff=0.3).shift(UP * 1.5)
        self.play(Write(label_v))
        self.wait(1)

        # Animated dot on r=1.5 circle
        dot = Dot(color=RED, radius=0.12)
        dot.move_to(axes.c2p(1.5, 0.0))
        self.play(FadeIn(dot))

        traj_dot = rk4_simulate(f, [1.5, 0.0], h=0.02, steps=int(2*np.pi/0.02))
        path_pts = [axes.c2p(p[0], p[1]) for p in traj_dot]
        self.play(MoveAlongPath(dot, VMobject().set_points_smoothly(path_pts)), run_time=3)
        self.wait(1)


class SingularPoints(Scene):
    def construct(self):
        title = Text("线性系统奇异点类型", font_size=36).to_edge(UP)
        self.play(Write(title))

        configs = [
            (lambda x: np.array([-x[0]-x[1], x[0]-x[1]]), "稳定焦点\nλ=−1±i", BLUE, [-2,2], [-2,2]),
            (lambda x: np.array([x[0]-x[1], x[0]+x[1]]), "不稳定焦点\nλ=1±i", RED, [-2,2], [-2,2]),
            (lambda x: np.array([-x[1], x[0]]), "中心\nλ=±i", GREEN, [-2,2], [-2,2]),
            (lambda x: np.array([x[0], -x[1]]), "鞍点\nλ=±1", ORANGE, [-2,2], [-2,2]),
        ]
        positions = [UL, UR, DL, DR]

        for (f, lbl, col, xr, yr), pos in zip(configs, positions):
            ax = Axes(x_range=[xr[0], xr[1], 1], y_range=[yr[0], yr[1], 1],
                      x_length=3.2, y_length=3.2,
                      axis_config={"include_tip": True, "tip_width": 0.12, "tip_height": 0.12})
            ax.move_to(pos * 2.5)

            def make_vf(func, ax_ref):
                def vf(p):
                    x1, x2 = ax_ref.p2c(p)
                    v = func(np.array([x1, x2])) * 0.2
                    return ax_ref.c2p(x1+v[0], x2+v[1]) - ax_ref.c2p(x1, x2)
                return vf

            field = ArrowVectorField(make_vf(f, ax),
                                     x_range=[xr[0], xr[1], 0.6],
                                     y_range=[yr[0], yr[1], 0.6],
                                     colors=[col])
            self.play(Create(ax), Create(field), run_time=0.4)

            # Draw trajectories
            ic_list = [[1.5, 0], [-1.5, 0], [0, 1.5], [0, -1.5]]
            for ic in ic_list:
                traj = rk4_simulate(f, ic, h=0.02, steps=300)
                pts = [ax.c2p(p[0], p[1]) for p in traj
                       if abs(p[0]) <= 1.9 and abs(p[1]) <= 1.9]
                if len(pts) > 2:
                    curve = VMobject(color=col, stroke_width=2)
                    curve.set_points_smoothly(pts)
                    self.play(Create(curve), run_time=0.3)

            text = Text(lbl, font_size=18, color=col).next_to(ax, DOWN, buff=0.1)
            self.play(Write(text), run_time=0.3)

        self.wait(2)


class SlidingModePlane(Scene):
    def construct(self):
        title = Text("滑模控制相平面", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[-3.5, 3.5, 1], y_range=[-3.5, 3.5, 1],
                    x_length=7, y_length=7,
                    axis_config={"include_tip": True, "tip_width": 0.15, "tip_height": 0.15})
        labels = axes.get_axis_labels(MathTex("x_1").scale(0.7), MathTex("x_2").scale(0.7))
        self.play(Create(axes), Write(labels))

        def f(x):
            s = x[0] + x[1]
            u = -10.0 * np.sign(s) if abs(s) > 1e-6 else 0.0
            return np.array([x[1], u])

        # Sliding surface s = x1 + x2 = 0
        surf = axes.plot(lambda x: -x, x_range=[-3, 3], color=RED, stroke_width=3,
                         )
        surf_label = MathTex("s = x_1 + x_2 = 0", color=RED).scale(0.7)
        surf_label.next_to(axes.c2p(1.5, -1.5), RIGHT, buff=0.1)
        self.play(Create(surf), Write(surf_label))

        # Vector field
        def vf(p):
            x1, x2 = axes.p2c(p)
            v = f(np.array([x1, x2])) * 0.12
            return axes.c2p(x1+v[0], x2+v[1]) - axes.c2p(x1, x2)

        field = ArrowVectorField(vf, x_range=[-3, 3, 0.6], y_range=[-3, 3, 0.6],
                                 colors=[GRAY_B])
        self.play(Create(field), run_time=1)

        # Trajectories
        init_conds = [[2.5, 0.5], [-2.5, -0.5], [0.5, 2.5]]
        traj_colors = [YELLOW, GREEN, BLUE]
        for ic, col in zip(init_conds, traj_colors):
            traj = rk4_simulate(f, ic, h=0.01, steps=600)
            pts = [axes.c2p(p[0], p[1]) for p in traj
                   if abs(p[0]) <= 3.3 and abs(p[1]) <= 3.3]
            if len(pts) > 2:
                curve = VMobject(color=col, stroke_width=3)
                curve.set_points_smoothly(pts)
                self.play(Create(curve), run_time=1.5)

        ann1 = Text("趋近段", font_size=22, color=YELLOW).move_to(axes.c2p(2.5, 1.5))
        ann2 = Text("滑动段", font_size=22, color=GREEN).move_to(axes.c2p(0.5, -0.5))
        self.play(Write(ann1), Write(ann2))
        self.wait(2)


class ChatteringDemo(Scene):
    def construct(self):
        title = Text("抖振现象与平滑近似对比", font_size=36).to_edge(UP)
        self.play(Write(title))

        # Simulate both systems
        def f_chattering(x):
            s = x[0] + x[1]
            u = -10.0 * np.sign(s) if abs(s) > 1e-6 else 0.0
            return np.array([x[1], u])

        def f_smooth(x):
            s = x[0] + x[1]
            u = -10.0 * s / (abs(s) + 0.1)
            return np.array([x[1], u])

        ic = [2.0, 0.0]
        h, steps = 0.005, 1200
        traj_c = rk4_simulate(f_chattering, ic, h=h, steps=steps)
        traj_s = rk4_simulate(f_smooth, ic, h=h, steps=steps)
        t_arr = np.arange(len(traj_c)) * h

        # Left axes: chattering control signal
        ax_l = Axes(x_range=[0, 6, 1], y_range=[-12, 12, 5],
                    x_length=5.5, y_length=3.5,
                    axis_config={"include_tip": True})
        ax_l.shift(LEFT * 3 + DOWN * 0.5)
        lbl_l = Text("符号函数控制 u(t)", font_size=20).next_to(ax_l, UP, buff=0.1)

        # Right axes: smooth approximation
        ax_r = Axes(x_range=[0, 6, 1], y_range=[-12, 12, 5],
                    x_length=5.5, y_length=3.5,
                    axis_config={"include_tip": True})
        ax_r.shift(RIGHT * 3 + DOWN * 0.5)
        lbl_r = Text("平滑近似 u(t)", font_size=20).next_to(ax_r, UP, buff=0.1)

        self.play(Create(ax_l), Create(ax_r), Write(lbl_l), Write(lbl_r))

        # Compute u values
        u_c = np.array([-10*np.sign(p[0]+p[1]) if abs(p[0]+p[1])>1e-6 else 0 for p in traj_c])
        u_s = np.array([-10*(p[0]+p[1])/(abs(p[0]+p[1])+0.1) for p in traj_s])

        mask = t_arr <= 6
        pts_c = [ax_l.c2p(t, np.clip(u, -11, 11)) for t, u in zip(t_arr[mask], u_c[mask])]
        pts_s = [ax_r.c2p(t, np.clip(u, -11, 11)) for t, u in zip(t_arr[mask], u_s[mask])]

        path_c = VMobject(color=RED, stroke_width=2)
        path_c.set_points_as_corners(pts_c[::3])
        path_s = VMobject(color=GREEN, stroke_width=2)
        path_s.set_points_smoothly(pts_s[::3])

        self.play(Create(path_c), Create(path_s), run_time=2)

        note_c = Text("高频抖振", font_size=20, color=RED).next_to(ax_l, DOWN, buff=0.15)
        note_s = Text("平滑无抖振", font_size=20, color=GREEN).next_to(ax_r, DOWN, buff=0.15)
        self.play(Write(note_c), Write(note_s))
        self.wait(2)
