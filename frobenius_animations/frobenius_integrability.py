"""Manim entry point for the 55 s Frobenius film."""
from pathlib import Path
import sys

import numpy as np
from manim import Create, FadeIn, Line, Polygon, ThreeDScene, VGroup, VMobject, linear

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import utils as film_utils

# Export params live in export.py.
film_utils.apply_scene_export(Path(__file__), "FrobeniusIntegrability")
from film_geometry import BLUE, GREEN, INK, ORANGE, ORIGIN, PLANE, RED, View, panel
from math_cases import (
    candidate_surface_I, candidate_surface_II, candidate_tangent_vectors,
    path_a_x_first, path_a_y_first, path_b_x_first, path_b_y_first, surface_a,
)


def sheet(view, surface, lower=-0.55, upper=1.15):
    # Sample the bilinear graph on both sides of its saddle point.
    grid = np.linspace(lower,upper,12)
    triangles = VGroup()
    for u,U in zip(grid,grid[1:]):
        for v,V in zip(grid,grid[1:]):
            corners = [view.world(surface(x,y)) for x,y in ((u,v),(U,v),(U,V),(u,V))]
            for i,j,k in ((0,1,2),(0,2,3)):
                triangles.add(Polygon(corners[i],corners[j],corners[k],fill_color=PLANE,
                                      fill_opacity=0.18,stroke_width=0))
    return triangles


def rulings(view, surface, lower, upper):
    grid = VGroup()
    for t in np.linspace(lower,upper,11):
        grid.add(Line(view.world(surface(lower,t)),view.world(surface(upper,t)),
                      color=BLUE,stroke_width=2.2),
                 Line(view.world(surface(t,lower)),view.world(surface(t,upper)),
                      color=GREEN,stroke_width=2.2))
    return grid


class FrobeniusIntegrability(ThreeDScene):
    def paths(self,view,case):
        first = path_a_x_first if case=='A' else path_b_x_first
        second = path_a_y_first if case=='A' else path_b_y_first
        # Per leg the coordinate increment is one. At x=a, Y time in A is v/e^a.
        for dashed, legs in ((False,((lambda u:first(u,0), BLUE), (lambda v:first(1,v), GREEN))),
                             (True,((lambda v:second(0,v), GREEN), (lambda u:second(u,1), BLUE)))):
            dot = view.dot(ORIGIN)
            for location,color in legs:
                n = 12 if dashed else 1
                intervals = [(i/n,(i+(0.64 if dashed else 1))/n) for i in range(n)]
                parts = VGroup(*(VMobject(color=color,stroke_width=5) for _ in intervals))
                def move(group,alpha):
                    for stroke,(a,b) in zip(parts,intervals):
                        p = view.world(location(min(a,alpha)))
                        q = view.world(location(min(b,alpha)))
                        stroke.set_points_as_corners([p,q])
                        stroke.set_stroke(opacity=float(alpha>a))
                    dot.move_to(view.world(location(alpha)))
                live = VGroup(parts,dot)
                film_utils.play_linear_update(self, live, move, duration=2)
                self.remove(live)
                self.add(parts,dot)

    def construct(self):
        view = View(self)
        for case in ('A','B'):
            self.clear()
            is_a = case=='A'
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
            self.add(axes,view.distribution(case,ORIGIN),view.dot(ORIGIN),
                     view.arrow(ORIGIN,(0,1,0) if is_a else (0,0,1),color))
            title = panel(self, *header,
                          (r'D_p=\mathrm{span}\{X(p),Y(p)\}', INK))
            self.wait(4)
            self.clear()
            self.add(axes)
            title = panel(self, *header,
                          (r'\mathrm{I}:\ X\to Y,\qquad \mathrm{II}:\ Y\to X', INK),
                          (r'p_{\mathrm I}=(1,1,1),\quad p_{\mathrm{II}}=(1,1,1)' if is_a else
                           r'p_{\mathrm I}=(1,1,1),\quad p_{\mathrm{II}}=(1,1,0)', color))
            self.paths(view,case)
            if not is_a:
                gap = Line(view.world((1,1,0)),view.world((1,1,1)),color=RED,stroke_width=5)
                self.add(gap)
            self.wait(1)
            self.remove(title)
            if is_a:
                title = panel(self, *header,
                              (r'S(u,v)=(u,v,uv):\quad S_u=X(S),\quad S_v=e^{-u}Y(S)', INK),
                              (r'T_{S(u,v)}S=D_{S(u,v)}', color))
                grid = rulings(view,surface_a,-0.55,1.15)
                self.play(*(Create(line) for line in grid),run_time=3,rate_func=linear)
                self.play(FadeIn(sheet(view,surface_a)),run_time=1)
                start = surface_a(-0.4,0.1)
                patch = view.distribution('A',start,color=ORANGE,opacity=0.28,radius=0.30)
                dot = view.dot(start)
                def sweep(group,alpha):
                    p = surface_a(-0.4+1.25*alpha,0.1+0.75*alpha)
                    patch.become(view.distribution('A',p,color=ORANGE,opacity=0.28,radius=0.30))
                    dot.move_to(view.world(p))
                film_utils.play_linear_update(self, VGroup(patch,dot), sweep, duration=5)
                self.remove(title)
                panel(self, *header,
                      (r'z=f(x,y):\quad f_x=y,\quad f_y=x', INK),
                      (r'f(x,y)=xy+c', color))
                self.wait(4)
            else:
                for candidate, surface in (('I',candidate_surface_I),('II',candidate_surface_II)):
                    self.clear()
                    self.add(axes,sheet(view,surface,0,1.10))
                    tangent_index = 0 if candidate=='I' else 1
                    title = panel(self, *header,
                                  (r'S_{\mathrm I}=(u,v,uv):\quad S_u=(1,0,v)\notin D' if candidate == 'I'
                                   else r'S_{\mathrm{II}}=(u,v,0):\quad S_v=(0,1,0)\notin D', RED))
                    def pair(t):
                        p = surface(t,t)
                        basis = candidate_tangent_vectors(candidate,t,t)
                        return VGroup(view.patch(p,basis,radius=0.42,color=PLANE,opacity=0.34),
                                      view.distribution('B',p,radius=0.36,color=RED,opacity=0.18),
                                      view.arrow(p,basis[tangent_index],INK),
                                      view.dot(p))
                    cursor = pair(0)
                    film_utils.play_linear_update(self, cursor, lambda mob,a:mob.become(pair(0.8*a)),
                                                  duration=3)
                    self.wait(1.5)
                self.clear()
                left = View(self,(-4.75,-1.48))
                right = View(self,(2,-1.48))
                for side,key,p in ((left,'A',surface_a(.8,.8)),(right,'B',candidate_surface_II(.8,.8))):
                    surface = surface_a if key=='A' else candidate_surface_II
                    self.add(side.axes(1.25),sheet(side,surface,0,1),
                             side.distribution(key,p,radius=0.34,color=ORANGE if key=='A' else RED),side.dot(p))
                panel(self, (r'A:\quad f_x=y,\ \ f_y=x\ \Longrightarrow\ f=xy+c', ORANGE),
                      anchor=(-6.85, 3.80), width=6.4)
                panel(self, (r'B:\quad f_x=0,\ \ f_y=x\ \Longrightarrow\ \partial_y f_x=0\neq 1=\partial_x f_y',
                             RED), anchor=(0.10, 3.80), width=6.9)
                thm = panel(self, (r'\mathrm{Frobenius}:\quad D\ \text{integrable}\iff'
                                   r'[X,Y]\in D\ \ \forall\,X,Y\in\Gamma(D)', INK), width=11.0)
                thm.move_to([0.0, -3.55, 0.0])
                self.wait(5)
