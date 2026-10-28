from manim import *
import numpy as np


class MeanVarianceDemo(Scene):
    def construct(self):
        title = Text("均值与方差", weight=BOLD).scale(0.8)
        subtitle = Text("示例：标准正态分布 N(0,1)").scale(0.5)
        title_group = VGroup(title, subtitle).arrange(DOWN, aligned_edge=LEFT)
        title_group.to_edge(UP)

        formula = MathTex(r"\mu=\mathbb{E}[X],\quad \sigma^2=\mathrm{Var}(X)").scale(
            0.8
        )
        formula.next_to(title_group, DOWN, buff=0.2)

        self.play(FadeIn(title_group), Write(formula))

        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[0, 1, 0.2],
            x_length=8,
            y_length=3,
            axis_config={"include_tip": False},
        )
        axes.to_edge(DOWN)

        bins = np.array([-3, -2, -1, 0, 1, 2, 3])
        initial_values = [0] * (len(bins) - 1)
        bar_chart = BarChart(
            initial_values,
            bar_names=[
                f"{int(bins[i])}~{int(bins[i+1])}" for i in range(len(bins) - 1)
            ],
            y_range=[0, 24, 8],
            y_length=1.0,
            x_length=8,
        )
        bar_chart.next_to(axes, UP, buff=0.2)

        mean_label = Text("样本均值:").scale(0.5)
        var_label = Text("样本方差:").scale(0.5)
        mean_tracker = ValueTracker(0)
        var_tracker = ValueTracker(0)
        mean_value = DecimalNumber(0, num_decimal_places=3).scale(0.6)
        var_value = DecimalNumber(0, num_decimal_places=3).scale(0.6)
        mean_value.add_updater(
            lambda number: number.set_value(mean_tracker.get_value())
        )
        var_value.add_updater(
            lambda number: number.set_value(var_tracker.get_value())
        )
        stats = VGroup(
            VGroup(mean_label, mean_value).arrange(RIGHT, buff=0.3),
            VGroup(var_label, var_value).arrange(RIGHT, buff=0.3),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        stats.next_to(formula, RIGHT, buff=1)
        stats.to_edge(RIGHT, buff=0.5)

        self.play(Create(axes), FadeIn(bar_chart), FadeIn(stats))

        rng = np.random.default_rng(0)
        samples = rng.normal(0, 1, size=60)
        dots = VGroup()

        number_line = NumberLine(
            x_range=[-3, 3, 1], length=8, include_ticks=True, include_tip=False
        )
        number_line.next_to(bar_chart, UP, buff=0.2)
        self.play(Create(number_line))

        for i in range(12):
            x = float(np.clip(samples[i], -2.9, 2.9))
            dot = Dot(point=number_line.n2p(x), radius=0.04, color=YELLOW)
            dots.add(dot)
            self.play(FadeIn(dot), run_time=0.15)

        for k in [10, 20, 40, 60]:
            subset = samples[:k]
            hist, _ = np.histogram(subset, bins=bins)
            mean = float(np.mean(subset))
            var = float(np.var(subset))

            updated_chart = bar_chart.copy()
            updated_chart.change_bar_values(hist.tolist())
            self.play(
                ReplacementTransform(bar_chart, updated_chart),
                mean_tracker.animate.set_value(mean),
                var_tracker.animate.set_value(var),
                run_time=0.8,
            )
            bar_chart = updated_chart

        self.play(LaggedStartMap(FadeOut, dots, lag_ratio=0.05), run_time=0.6)
        self.wait(0.5)
