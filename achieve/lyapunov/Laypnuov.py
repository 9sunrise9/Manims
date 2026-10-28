from manim import *
from manim_slides import Slide
import numpy as np


class LyapunovGuidance2DSlide(Slide):
    """
    交互式幻灯片版本：李雅普诺夫稳定性分析
    - 按空格键或点击鼠标前进
    - 分为两页：第一页证明过程，第二页动画演示
    """

    def construct(self):
        # 参数设置
        k1 = 1.0
        k2 = 1.0
        alpha = 0.6

        # ==================== 第一页：稳定性证明 ====================
        title_page1 = Text("李雅普诺夫稳定性证明", weight=BOLD).scale(0.8)
        title_page1.to_edge(UP)
        self.play(FadeIn(title_page1))
        self.next_slide()  # 点击继续

        # 系统方程
        system_title = Text("系统方程：", color=BLUE).scale(0.6)
        system_title.shift(UP * 2)
        system_eq = MathTex(
            r"\dot{x}_1 = x_2, \quad \dot{x}_2 = -k_1 x_1 - k_2 x_2 - \alpha x_1^3",
        ).scale(0.7)
        system_eq.next_to(system_title, DOWN, buff=0.3)

        self.play(Write(system_title))
        self.play(Write(system_eq))
        self.next_slide()  # 点击显示Lyapunov函数

        # 选择Lyapunov函数
        lyap_title = Text("选择李雅普诺夫函数：", color=BLUE).scale(0.6)
        lyap_title.next_to(system_eq, DOWN, buff=0.5)
        lyap_func = MathTex(
            r"V(x_1, x_2) = x_1^2 + x_2^2",
        ).scale(0.7)
        lyap_func.next_to(lyap_title, DOWN, buff=0.3)

        self.play(Write(lyap_title))
        self.play(Write(lyap_func))
        self.next_slide()  # 点击显示V的性质

        # V的性质
        v_property = MathTex(
            r"V(0) = 0, \quad V(x) > 0 \text{ for } x \neq 0",
        ).scale(0.6)
        v_property.next_to(lyap_func, DOWN, buff=0.3)
        self.play(Write(v_property))
        self.next_slide()  # 点击计算导数

        # 计算V的导数
        vdot_title = Text("计算导数：", color=BLUE).scale(0.6)
        vdot_title.next_to(v_property, DOWN, buff=0.5)
        vdot_calc = MathTex(
            r"\dot{V} = 2x_1 \dot{x}_1 + 2x_2 \dot{x}_2",
        ).scale(0.65)
        vdot_calc.next_to(vdot_title, DOWN, buff=0.3)

        self.play(Write(vdot_title))
        self.play(Write(vdot_calc))
        self.next_slide()  # 点击代入系统方程

        # 代入系统方程
        vdot_sub = MathTex(
            r"= 2x_1 x_2 + 2x_2(-k_1 x_1 - k_2 x_2 - \alpha x_1^3)",
        ).scale(0.65)
        vdot_sub.next_to(vdot_calc, DOWN, buff=0.2)
        self.play(Write(vdot_sub))
        self.next_slide()  # 点击显示化简结果

        # 化简结果
        vdot_result = MathTex(
            r"= 2x_2[(1-k_1)x_1 - k_2 x_2 - \alpha x_1^3]",
        ).scale(0.65)
        vdot_result.next_to(vdot_sub, DOWN, buff=0.2)
        vdot_result2 = MathTex(
            r"= -2k_2 x_2^2 - 2\alpha x_1^3 x_2 \quad (k_1=1)",
        ).scale(0.65)
        vdot_result2.next_to(vdot_result, DOWN, buff=0.2)
        self.play(Write(vdot_result))
        self.play(Write(vdot_result2))
        self.next_slide()  # 点击显示结论

        # 结论
        conclusion = Text("结论：根据李雅普诺夫定理，原点渐近稳定", color=GREEN).scale(
            0.6
        )
        conclusion.next_to(vdot_result2, DOWN, buff=0.5)
        self.play(Write(conclusion))
        self.next_slide()  # 点击进入第二页

        # 清屏过渡到第二页
        self.play(*[FadeOut(mob) for mob in self.mobjects], run_time=1)

        # ==================== 第二页：相平面动画 ====================
        # 相平面坐标轴
        axes = Axes(
            x_range=[-4, 4, 1],
            y_range=[-4, 4, 1],
            x_length=7,
            y_length=7,
            axis_config={"include_tip": True, "tip_width": 0.16, "tip_height": 0.16},
        )
        axes.move_to(ORIGIN)

        x_label = axes.get_x_axis_label(MathTex(r"x_1").scale(0.75))
        y_label = axes.get_y_axis_label(MathTex(r"x_2").scale(0.75))

        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label))
        self.next_slide()  # 点击显示向量场

        # 向量场箭头（相平面流场）
        def vf(p):
            x1, x2 = axes.p2c(p)
            v = np.array([x2, -k1 * x1 - k2 * x2 - alpha * x1**3])
            # 适度缩放，避免边界箭头过长影响视觉
            s = 0.15
            v *= s
            return axes.c2p(x1 + v[0], x2 + v[1]) - axes.c2p(x1, x2)

        try:
            arrow_field = ArrowVectorField(
                vf,
                x_range=[-4, 4, 0.5],
                y_range=[-4, 4, 0.5],
                colors=[GRAY_B],
            )
        except Exception:
            # 兼容性降级：部分 Manim 版本使用 VectorField 名称
            arrow_field = VectorField(
                vf,
                x_range=[-4, 4, 0.5],
                y_range=[-4, 4, 0.5],
                colors=[GRAY_B],
            )

        arrow_field.set_opacity(0.7)
        self.play(FadeIn(arrow_field))
        self.next_slide()  # 点击显示Lyapunov等值线

        # 生成 Lyapunov 等值线（在相平面中显示“面”的等高线效果）
        level_values = [0.3, 0.8, 1.5, 2.5]

        def level_set_curve(c, sign=+1, samples=200):
            # x2^2 = 2(c - 0.5*k1*x1^2 - 0.25*alpha*x1^4)
            points = []
            xs = np.linspace(-2.8, 2.8, samples)
            for x in xs:
                val = 2 * (c - 0.5 * k1 * x**2 - 0.25 * alpha * x**4)
                if val >= 0:
                    y = sign * np.sqrt(val)
                    points.append(axes.c2p(x, y))
            mob = VMobject(stroke_color=BLUE_E, stroke_width=2)
            if len(points) >= 2:
                mob.set_points_smoothly(points)
            return mob

        level_sets = VGroup()
        for c in level_values:
            pos = level_set_curve(c, +1)
            neg = level_set_curve(c, -1)
            level_sets.add(pos, neg)
        self.play(LaggedStart(*[Create(ls) for ls in level_sets], lag_ratio=0.1))
        self.next_slide()  # 点击显示主轨迹

        # 数值仿真：RK4
        def f(x):
            x1, x2 = x
            return np.array([x2, -k1 * x1 - k2 * x2 - alpha * x1**3])

        def rk4_step(x, h):
            k_1 = f(x)
            k_2 = f(x + 0.5 * h * k_1)
            k_3 = f(x + 0.5 * h * k_2)
            k_4 = f(x + h * k_3)
            return x + (h / 6.0) * (k_1 + 2 * k_2 + 2 * k_3 + k_4)

        def simulate(x0, h=0.02, steps=400):
            xs = [np.array(x0, dtype=float)]
            Vs = []
            for _ in range(steps):
                x = rk4_step(xs[-1], h)
                xs.append(x)
                V = 0.5 * k1 * x[0] ** 2 + 0.25 * alpha * x[0] ** 4 + 0.5 * x[1] ** 2
                Vs.append(V)
            return np.array(xs), np.array(Vs)

        # 主轨迹（展示“烟花”回落到原点）
        x0_main = np.array([2.0, -1.5])
        traj_main, V_main = simulate(x0_main)
        path_main = VMobject(color=YELLOW, stroke_width=3)
        path_main.set_points_smoothly([axes.c2p(*p) for p in traj_main])

        # Lyapunov 面随时间的填充等值线（使用当前 V 值生成闭合填充曲线）
        # 颜色渐变：高能量偏暖，低能量偏冷
        def color_for(c):
            t = np.clip((c - c_min) / (c_max - c_min + 1e-6), 0, 1)
            return interpolate_color(RED, BLUE_E, t)

        def level_set_patch(c, samples=240):
            xs = np.linspace(-2.8, 2.8, samples)
            upper = []
            lower = []
            for x in xs:
                val = 2 * (c - 0.5 * k1 * x**2 - 0.25 * alpha * x**4)
                if val >= 0:
                    y = np.sqrt(val)
                    upper.append(axes.c2p(x, y))
                    lower.append(axes.c2p(x, -y))
            if len(upper) < 2:
                return VMobject().set_opacity(0)
            # 组合上、下边界形成闭合区域
            pts = upper + lower[::-1]
            col = color_for(c)
            patch = VMobject(
                fill_color=col,
                fill_opacity=0.25,
                stroke_color=col,
                stroke_width=2,
            )
            patch.set_points_as_corners(pts + [pts[0]])
            return patch

        c_max = float(np.max(V_main))
        c_min = float(max(0.05, np.min(V_main)))
        c_tracker = ValueTracker(c_max)
        filled_patch = always_redraw(lambda: level_set_patch(c_tracker.get_value()))
        self.play(FadeIn(filled_patch))

        dot_main = Dot(axes.c2p(*x0_main), color=YELLOW)
        self.play(FadeIn(dot_main))
        self.play(Create(path_main), run_time=1.0)
        # 同步主轨迹运动与 Lyapunov 面收缩
        self.play(
            MoveAlongPath(dot_main, path_main),
            c_tracker.animate.set_value(c_min),
            run_time=4.0,
            rate_func=linear,
        )
        self.next_slide()  # 点击显示多个轨迹

        # 多个初值的“烟花”收敛效果（短轨迹）
        rng = np.random.default_rng(1)
        sparks = VGroup()
        for _ in range(10):
            r = rng.uniform(1.5, 2.6)
            theta = rng.uniform(0, 2 * np.pi)
            x0 = np.array([r * np.cos(theta), r * np.sin(theta)])
            traj, _ = simulate(x0, steps=180)
            path = VMobject(color=ORANGE, stroke_width=2, stroke_opacity=0.7)
            pts = [axes.c2p(*p) for p in traj]
            path.set_points_smoothly(pts)
            dot = Dot(pts[0], color=ORANGE, radius=0.045)
            sparks.add(VGroup(path, dot))
        self.play(
            LaggedStart(*[FadeIn(s) for s in sparks], lag_ratio=0.05, run_time=0.8)
        )
        anims = []
        for s in sparks:
            path, dot = s
            anims.append(MoveAlongPath(dot, path))
        self.play(*anims, run_time=3.5, rate_func=linear)
        self.next_slide()  # 点击显示结论

        # 移除 V(t) 曲线以避免与文字重叠，突出相平面与 Lyapunov 面变化

        # 结论文字
        concl_text = Text("沿轨迹", color=WHITE).scale(0.5)
        concl_math = MathTex(
            r"\frac{dV}{dt} \leq 0",
            color=WHITE,
        ).scale(0.65)
        concl_text2 = Text("，能量下降，原点渐近稳定", color=WHITE).scale(0.5)
        concl = VGroup(concl_text, concl_math, concl_text2).arrange(RIGHT, buff=0.15)
        concl.to_edge(DOWN)
        self.play(Write(concl))
        self.next_slide()  # 演示结束


class LyapunovGuidance2DVideo(Scene):
    """
    视频版本：李雅普诺夫稳定性分析
    - 连续播放完整动画，不需要交互
    """

    def construct(self):
        # 参数设置
        k1 = 1.0
        k2 = 1.0
        alpha = 0.6

        # ==================== 第一页：稳定性证明 ====================
        title_page1 = Text("李雅普诺夫稳定性证明", weight=BOLD).scale(0.8)
        title_page1.to_edge(UP)
        self.play(FadeIn(title_page1))

        # 系统方程
        system_title = Text("系统方程：", color=BLUE).scale(0.6)
        system_title.shift(UP * 2)
        system_eq = MathTex(
            r"\dot{x}_1 = x_2, \quad \dot{x}_2 = -k_1 x_1 - k_2 x_2 - \alpha x_1^3",
        ).scale(0.7)
        system_eq.next_to(system_title, DOWN, buff=0.3)

        self.play(Write(system_title))
        self.play(Write(system_eq))
        self.wait(1.0)

        # 选择Lyapunov函数
        lyap_title = Text("选择李雅普诺夫函数：", color=BLUE).scale(0.6)
        lyap_title.next_to(system_eq, DOWN, buff=0.5)
        lyap_func = MathTex(
            r"V(x_1, x_2) = x_1^2 + x_2^2",
        ).scale(0.7)
        lyap_func.next_to(lyap_title, DOWN, buff=0.3)

        self.play(Write(lyap_title))
        self.play(Write(lyap_func))
        self.wait(1.0)

        # V的性质
        v_property = MathTex(
            r"V(0) = 0, \quad V(x) > 0 \text{ for } x \neq 0",
        ).scale(0.6)
        v_property.next_to(lyap_func, DOWN, buff=0.3)
        self.play(Write(v_property))
        self.wait(1.0)

        # 计算V的导数
        vdot_title = Text("计算导数：", color=BLUE).scale(0.6)
        vdot_title.next_to(v_property, DOWN, buff=0.5)
        vdot_calc = MathTex(
            r"\dot{V} = 2x_1 \dot{x}_1 + 2x_2 \dot{x}_2",
        ).scale(0.65)
        vdot_calc.next_to(vdot_title, DOWN, buff=0.3)

        self.play(Write(vdot_title))
        self.play(Write(vdot_calc))
        self.wait(1.0)

        # 代入系统方程
        vdot_sub = MathTex(
            r"= 2x_1 x_2 + 2x_2(-k_1 x_1 - k_2 x_2 - \alpha x_1^3)",
        ).scale(0.65)
        vdot_sub.next_to(vdot_calc, DOWN, buff=0.2)
        self.play(Write(vdot_sub))
        self.wait(1.0)

        # 化简结果
        vdot_result = MathTex(
            r"= 2x_2[(1-k_1)x_1 - k_2 x_2 - \alpha x_1^3]",
        ).scale(0.65)
        vdot_result.next_to(vdot_sub, DOWN, buff=0.2)
        self.play(Write(vdot_result))
        vdot_result2 = MathTex(
            r"= -2k_2 x_2^2 - 2\alpha x_1^3 x_2 \quad (k_1=1)",
        ).scale(0.65)
        vdot_result2.next_to(vdot_result, DOWN, buff=0.2)
        self.play(Write(vdot_result2))

        # 结论
        conclusion = Text("结论：根据李雅普诺夫定理，原点渐近稳定", color=GREEN).scale(
            0.6
        )
        conclusion.next_to(vdot_result, DOWN, buff=0.5)
        self.play(Write(conclusion))
        self.wait(2)

        # 清屏过渡到第二页
        self.play(*[FadeOut(mob) for mob in self.mobjects], run_time=1)

        # ==================== 第二页：相平面动画 ====================

        # 相平面坐标轴
        axes = Axes(
            x_range=[-4, 4, 1],
            y_range=[-4, 4, 1],
            x_length=7,
            y_length=7,
            axis_config={"include_tip": True, "tip_width": 0.16, "tip_height": 0.16},
        )
        axes.move_to(ORIGIN)

        x_label = axes.get_x_axis_label(MathTex(r"x_1").scale(0.75))
        y_label = axes.get_y_axis_label(MathTex(r"x_2").scale(0.75))

        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label))

        # 向量场箭头（相平面流场）
        def vf(p):
            x1, x2 = axes.p2c(p)
            v = np.array([x2, -k1 * x1 - k2 * x2 - alpha * x1**3])
            # 适度缩放，避免边界箭头过长影响视觉
            s = 0.15
            v *= s
            return axes.c2p(x1 + v[0], x2 + v[1]) - axes.c2p(x1, x2)

        try:
            arrow_field = ArrowVectorField(
                vf,
                x_range=[-4, 4, 0.5],
                y_range=[-4, 4, 0.5],
                colors=[GRAY_B],
            )
        except Exception:
            # 兼容性降级：部分 Manim 版本使用 VectorField 名称
            arrow_field = VectorField(
                vf,
                x_range=[-4, 4, 0.5],
                y_range=[-4, 4, 0.5],
                colors=[GRAY_B],
            )

        arrow_field.set_opacity(0.7)
        self.play(FadeIn(arrow_field))
        self.wait(1.0)

        # 生成 Lyapunov 等值线（在相平面中显示"面"的等高线效果）
        level_values = [1.0, 2.0, 4.0, 6.0]

        def level_set_curve(c, sign=+1, samples=200):
            # x1^2 + x2^2 = c (圆形等值线)
            if c <= 0:
                return VMobject()
            points = []
            theta = np.linspace(0, 2 * np.pi, samples)
            for t in theta:
                x = np.sqrt(c) * np.cos(t)
                y = np.sqrt(c) * np.sin(t)
                points.append(axes.c2p(x, y))
            mob = VMobject(stroke_color=BLUE_E, stroke_width=2)
            if len(points) >= 2:
                mob.set_points_smoothly(points)
            return mob

        level_sets = VGroup()
        for c in level_values:
            circle = level_set_curve(c)
            level_sets.add(circle)
        self.play(LaggedStart(*[Create(ls) for ls in level_sets], lag_ratio=0.1))
        self.wait(1.0)

        # 数值仿真：RK4
        def f(x):
            x1, x2 = x
            return np.array([x2, -k1 * x1 - k2 * x2 - alpha * x1**3])

        def rk4_step(x, h):
            k_1 = f(x)
            k_2 = f(x + 0.5 * h * k_1)
            k_3 = f(x + 0.5 * h * k_2)
            k_4 = f(x + h * k_3)
            return x + (h / 6.0) * (k_1 + 2 * k_2 + 2 * k_3 + k_4)

        def simulate(x0, h=0.02, steps=400):
            xs = [np.array(x0, dtype=float)]
            Vs = []
            for _ in range(steps):
                x = rk4_step(xs[-1], h)
                xs.append(x)
                V = x[0] ** 2 + x[1] ** 2
                Vs.append(V)
            return np.array(xs), np.array(Vs)

        # 主轨迹（展示"烟花"回落到原点）
        x0_main = np.array([2.0, -1.5])
        traj_main, V_main = simulate(x0_main)
        path_main = VMobject(color=YELLOW, stroke_width=3)
        path_main.set_points_smoothly([axes.c2p(*p) for p in traj_main])

        # Lyapunov 面随时间的填充等值线（使用当前 V 值生成闭合填充曲线）
        # 颜色渐变：高能量偏暖，低能量偏冷
        def color_for(c):
            t = np.clip((c - c_min) / (c_max - c_min + 1e-6), 0, 1)
            return interpolate_color(RED, BLUE_E, t)

        def level_set_patch(c, samples=240):
            # x1^2 + x2^2 = c (圆形)
            if c <= 0:
                return VMobject().set_opacity(0)
            points = []
            theta = np.linspace(0, 2 * np.pi, samples)
            for t in theta:
                x = np.sqrt(c) * np.cos(t)
                y = np.sqrt(c) * np.sin(t)
                points.append(axes.c2p(x, y))
            col = color_for(c)
            patch = VMobject(
                fill_color=col,
                fill_opacity=0.25,
                stroke_color=col,
                stroke_width=2,
            )
            patch.set_points_as_corners(points + [points[0]])
            return patch

        c_max = float(np.max(V_main))
        c_min = float(max(0.05, np.min(V_main)))
        c_tracker = ValueTracker(c_max)
        filled_patch = always_redraw(lambda: level_set_patch(c_tracker.get_value()))
        self.play(FadeIn(filled_patch))

        dot_main = Dot(axes.c2p(*x0_main), color=YELLOW)
        self.play(FadeIn(dot_main))
        self.play(Create(path_main), run_time=1.0)
        # 同步主轨迹运动与 Lyapunov 面收缩
        self.play(
            MoveAlongPath(dot_main, path_main),
            c_tracker.animate.set_value(c_min),
            run_time=4.0,
            rate_func=linear,
        )

        # 多个初值的"烟花"收敛效果（短轨迹）
        rng = np.random.default_rng(1)
        sparks = VGroup()
        for _ in range(10):
            r = rng.uniform(1.5, 2.6)
            theta = rng.uniform(0, 2 * np.pi)
            x0 = np.array([r * np.cos(theta), r * np.sin(theta)])
            traj, _ = simulate(x0, steps=180)
            path = VMobject(color=ORANGE, stroke_width=2, stroke_opacity=0.7)
            pts = [axes.c2p(*p) for p in traj]
            path.set_points_smoothly(pts)
            dot = Dot(pts[0], color=ORANGE, radius=0.045)
            sparks.add(VGroup(path, dot))
        self.play(
            LaggedStart(*[FadeIn(s) for s in sparks], lag_ratio=0.05, run_time=0.8)
        )
        anims = []
        for s in sparks:
            path, dot = s
            anims.append(MoveAlongPath(dot, path))
        self.play(*anims, run_time=3.5, rate_func=linear)

        # 结论文字
        concl_text = Text("沿轨迹", color=WHITE).scale(0.5)
        concl_math = MathTex(
            r"\frac{dV}{dt} \leq 0",
            color=WHITE,
        ).scale(0.65)
        concl_text2 = Text("，能量下降，原点渐近稳定", color=WHITE).scale(0.5)
        concl = VGroup(concl_text, concl_math, concl_text2).arrange(RIGHT, buff=0.15)
        concl.to_edge(DOWN)
        self.play(Write(concl))
        self.wait(2.0)
