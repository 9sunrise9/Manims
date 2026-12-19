"""Manim entry point for the 50 s involutivity film."""
from pathlib import Path
import sys

from manim import Line, ThreeDScene, VGroup, VMobject

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import utils as film_utils

# Export params live in export.py.
film_utils.apply_scene_export(Path(__file__), "FrobeniusInvolutivity")
from film_geometry import BLUE, GREEN, INK, ORANGE, ORIGIN, RED, View, panel
from math_cases import (
    case_a_X, case_a_Y, case_a_bracket, case_b_X, case_b_Y, case_b_bracket,
    flow_segment, four_step_endpoints,
)

EPS = 0.8


class FrobeniusInvolutivity(ThreeDScene):
    def construct(self):
        view = View(self)
        for case in ('A', 'B'):
            self.clear()
            is_a = case == 'A'
            X, Y, bracket = ((case_a_X, case_a_Y, case_a_bracket) if is_a else
                             (case_b_X, case_b_Y, case_b_bracket))
            color = ORANGE if is_a else RED
            mark = rf'{case}:\quad '
            indent = rf'\phantom{{{case}:}}\quad '
            header = (
                (mark + ('X=(1,0,y)' if is_a else 'X=(1,0,0)'), BLUE),
                (indent + ('Y=e^x(0,1,x)' if is_a else 'Y=(0,1,x)'), GREEN),
                (indent + (r'[X,Y]=Y\in D' if is_a else r'[X,Y]=e_z\notin D'),
                 ORANGE if is_a else RED),
            )
            axes = view.axes()
            marker = view.dot(ORIGIN)
            plane = view.distribution(case, ORIGIN)
            neighbors = VGroup(*(view.distribution(case, p, radius=0.21, opacity=0.11)
                               for p in ((0.7,-0.28,0.52), (-0.25,0.94,0.64), (0.48,1.24,-0.12))))
            self.add(axes, neighbors, plane, marker)
            title = panel(self, *header,
                          (r'D_p=\mathrm{span}\{X(p),Y(p)\},\quad D_0=\{v_z=0\}', INK))
            self.wait(4)

            self.remove(title)
            title = panel(self, *header,
                          (r'[X,Y]=DY\,X-DX\,Y=' +
                           (r'e^x(0,0,1)=Y' if is_a else r'(0,0,1)=e_z'), INK))
            field = VGroup()
            for p in (ORIGIN, (0.7,-0.28,0.52), (-0.25,0.94,0.64), (0.48,1.24,-0.12)):
                field.add(view.arrow(p,X(p),BLUE),view.arrow(p,Y(p),GREEN,width=7))
            analytic = view.arrow(ORIGIN, bracket(ORIGIN), color, width=3.2)
            self.add(field)
            self.wait(2)
            self.add(analytic)
            self.wait(3)

            self.remove(title, field, analytic, neighbors)
            reference = view.distribution(case,ORIGIN,radius=0.56,opacity=0.07)
            self.add(reference)
            points = four_step_endpoints(case, EPS)
            for step, (symbol, leg_color) in enumerate(zip(('X','Y','-X','-Y'), (BLUE,GREEN,BLUE,GREEN))):
                title = panel(self, *header,
                              (rf'{step+1}.\quad {symbol}:\ 0\leq t\leq\varepsilon,'
                               r'\quad \varepsilon=0.8', leg_color))
                start = points[step]
                trace = VMobject(color=leg_color, stroke_width=5)
                def advance(group, alpha):
                    p = flow_segment(case, step, start, EPS*alpha)
                    trace.set_points_as_corners([view.world(start),view.world(p)])
                    marker.move_to(view.world(p))
                    plane.become(view.distribution(case,p))
                live = VGroup(plane,trace,marker)
                film_utils.play_linear_update(self, live, advance, duration=2.5)
                self.remove(live,title)
                self.add(trace,plane,marker)

            self.remove(plane)
            raw = view.arrow(ORIGIN, points[-1], color, scale=1)
            self.add(view.distribution(case,ORIGIN),raw,marker)
            if is_a:
                title = panel(self, *header,
                              (r'p_4=\Delta_\varepsilon=(0,\ \varepsilon(e^\varepsilon-1),\ 0)\in D_0',
                               color))
                self.wait(1)
                self.remove(title,raw)
                for eps in (0.8,0.4,0.2):
                    vector = four_step_endpoints(case,eps)[-1]/eps**2
                    arrow = view.arrow(ORIGIN,vector,color)
                    title = panel(self, *header,
                                  (rf'\varepsilon={eps:.1f}:\quad '
                                   r'\Delta_\varepsilon/\varepsilon^2=\frac{e^\varepsilon-1}{\varepsilon}\,e_y',
                                   color))
                    self.add(arrow)
                    self.wait(0.8)
                    self.remove(title,arrow)
                title = panel(self, *header,
                              (r'\lim_{\varepsilon\to0}\Delta_\varepsilon/\varepsilon^2=Y(0)=[X,Y](0)',
                               color))
                self.add(view.arrow(ORIGIN,Y(ORIGIN),GREEN,width=9),analytic)
                self.wait(1.6)
            else:
                title = panel(self, *header,
                              (r'p_4=\Delta_\varepsilon=(0,0,\varepsilon^2)\ \Rightarrow\ '
                               r'\Delta_\varepsilon/\varepsilon^2=e_z\notin D_0', RED))
                self.wait(2)
                self.clear()
                for key, offset, ink in (('A',-4.95,ORANGE),('B',1.55,RED)):
                    side = View(self,(offset,-1.35))
                    self.add(side.axes(1.35),side.distribution(key,ORIGIN))
                    pts = four_step_endpoints(key,EPS)
                    for k in range(4):
                        self.add(Line(side.world(pts[k]),side.world(pts[k+1]),
                                      color=(BLUE,GREEN)[k%2],stroke_width=3))
                    self.add(side.arrow(ORIGIN,pts[-1],ink,scale=1),side.dot(pts[-1],ink))
                    panel(self, (rf'{key}:\quad ' +
                                 (r'[X,Y](0)=e_y\in D_0' if key == 'A'
                                  else r'[X,Y](0)=e_z\notin D_0'), ink),
                          anchor=(offset - 1.15, 3.80), width=5.6)
                thm = panel(self, (r'\mathrm{Frobenius}:\ [X,Y]\in D\ \ \forall\,X,Y\in\Gamma(D)'
                                   r'\iff\text{integral leaves}', INK), width=10.5)
                thm.move_to([0.0, -3.55, 0.0])
                self.wait(3)
