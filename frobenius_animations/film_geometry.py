"""Shared orthographic view, equal model units, and fixed-frame typesetting."""
import numpy as np
from manim import (
    DEGREES, LEFT, UP, Line, MathTex, Polygon, VGroup, WHITE, config,
)
from math_cases import case_a_X, case_b_X, case_b_Y

INK = '#23313C'
AXIS = '#73818A'
BLUE = '#2468B2'
GREEN = '#15825C'
ORANGE = '#C76A12'
RED = '#B83B39'
PLANE = '#879EAF'
UNIT = 2.10
VECTOR_SCALE = 0.58
ORIGIN = np.zeros(3)


class View:
    def __init__(self, scene, screen_origin=(-4.35, -1.05)):
        self.scene = scene
        scene.camera.background_color = WHITE
        scene.set_camera_orientation(phi=66*DEGREES, theta=-55*DEGREES, focal_distance=1e6)
        self.rotation = scene.camera.generate_rotation_matrix()
        self.offset = self.rotation.T @ np.array([*screen_origin, 0.0])

    def world(self, p):
        return self.offset + UNIT * np.asarray(p)

    def dot(self, p, color=INK, radius=0.066):
        from manim import Dot
        # Circle faces the fixed camera while its center follows the 3D point.
        return Dot(radius=radius, color=color).apply_matrix(self.rotation.T).move_to(self.world(p))

    def arrow(self, p, vector, color, scale=VECTOR_SCALE, width=4.5):
        base = self.world(p)
        tip = self.world(np.asarray(p) + scale*np.asarray(vector))
        direction = tip - base
        direction /= np.linalg.norm(direction)
        side = np.cross(self.rotation[2], direction)
        side /= np.linalg.norm(side)
        length = min(0.16, np.linalg.norm(tip-base)*0.30)
        neck = tip - length*direction
        return VGroup(Line(base, neck, color=color, stroke_width=width), Polygon(
            tip, neck + 0.36*length*side, neck - 0.36*length*side,
            fill_color=color, fill_opacity=1, stroke_width=0))

    def patch(self, p, basis, radius=0.42, color=PLANE, opacity=0.17):
        first, second = basis
        corners = [self.world(p + radius*(s*first + t*second))
                   for s, t in ((-1,-1), (1,-1), (1,1), (-1,1))]
        return Polygon(*corners, color=color, stroke_width=2,
                       fill_color=color, fill_opacity=opacity)

    def distribution(self, case, p, **style):
        # Y/e^x in A equals Y in B. Only the patch basis uses this rescaling.
        first = case_a_X(p) if case == 'A' else case_b_X(p)
        return self.patch(np.asarray(p), (first, case_b_Y(p)), **style)

    def axes(self, extent=1.65):
        objects = VGroup()
        for name, axis in zip('xyz', np.eye(3)):
            objects.add(self.arrow(-0.53*axis, (extent+0.53)*axis, AXIS, scale=1, width=2.1))
            label = MathTex(name, font_size=33, color=INK).apply_matrix(self.rotation.T)
            label.move_to(self.world((extent+0.13)*axis))
            objects.add(label)
        return objects


def panel(scene, *rows, anchor=(-config.frame_width / 2 + 0.30, config.frame_height / 2 - 0.30),
          width=7.2, font_size=36):
    """Fixed top-left math-only card, in the style of build_equation_panel.

    Each row is a (tex, color) pair (a bare tex string means color INK). The
    block is pinned so its upper-left corner sits at `anchor`, in frame units
    from the screen's lower-left corner; there is no title row and no prose.
    """
    lines = []
    for row in rows:
        expression, color = row if isinstance(row, tuple) else (row, INK)
        label = MathTex(expression, color=color, font_size=font_size)
        if label.width > width:
            label.scale_to_fit_width(width)
        lines.append(label)
    block = VGroup(*lines).arrange(-UP, aligned_edge=LEFT, buff=0.18)
    block.shift(np.array([*anchor, 0.0]) - block.get_corner(UP + LEFT))
    scene.add_fixed_in_frame_mobjects(block)
    return block
