from manim import *

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils as film_utils

config.pixel_width = 1920
config.pixel_height = 800
config.frame_width = 28.8
config.frame_height = 12.0
config.background_color = WHITE


THETA0 = np.array([3.0, 2.0])
ETA = 0.2
STEPS = 12

SURFACE_COLOR = "#1D4ED8"
GRID_COLOR = "#3B6FB6"
CONTOUR_COLOR = "#5F7183"
GRADIENT_COLOR = "#D97706"
UPDATE_COLOR = film_utils.MAGENTA
DOT_RADIUS = 0.20
TRACK_WIDTH = 4.5

# Slight camera-facing lift keeps the 3D loss overlays visually attached to the surface;
# fixed-frame projected overlays guarantee they stay visible through the translucent solid.
CAMERA_LIFT = np.array([0.14, -0.20, 0.10])
FRAME_OVERLAY_STROKE = 3.2




def loss(x, y):
    return 0.5 * (x**2 + 3.0 * y**2)


def grad(x, y):
    return np.array([x, 3.0 * y])


def perpendicular_offset(theta):
    g = grad(*theta)
    norm = np.linalg.norm(g)
    if norm == 0:
        return np.zeros(2)
    return 0.24 * np.array([-g[1], g[0]]) / norm



def descent_sequence(theta0=THETA0, eta=ETA, steps=STEPS):
    points = np.empty((steps + 1, 2), dtype=float)
    points[0] = theta0
    for i in range(steps):
        points[i + 1] = points[i] - eta * grad(points[i][0], points[i][1])
    return points


SEQUENCE = descent_sequence()
assert np.allclose(SEQUENCE[0], [3.0, 2.0])
assert np.allclose(SEQUENCE[1], [2.4, 0.8])
assert np.allclose(SEQUENCE[2], [1.92, 0.32])
assert np.allclose(SEQUENCE[3], [1.536, 0.128])
assert np.allclose(SEQUENCE[12], [3.0 * (0.8**12), 2.0 * (0.4**12)], atol=1e-12)


class GradientDescentLossSurface3D(ThreeDScene):
    def construct(self):
        self.camera.background_color = WHITE
        surface_center = np.array([-7.6, -0.2, 0.0])
        plane_center = np.array([7.4, -0.1, 0.0])

        axes = ThreeDAxes(
            x_range=[-3.4, 3.4, 1.0],
            y_range=[-2.4, 2.4, 0.8],
            z_range=[0, 14, 2],
            x_length=10.2,
            y_length=7.4,
            z_length=6.0,
            axis_config={"color": GREY_D, "stroke_width": 1.6},
        ).move_to(surface_center)


        def surface_func(u, v):
            return axes.c2p(u, v, loss(u, v))

        domain_u = (-3.2, 3.2)
        domain_v = (-2.2, 2.2)

        surface = Surface(
            surface_func,
            u_range=domain_u,
            v_range=domain_v,
            resolution=(24, 16),
            fill_color=SURFACE_COLOR,
            checkerboard_colors=False,
            fill_opacity=0.8,
            stroke_color=SURFACE_COLOR,
            stroke_opacity=0.35,
            stroke_width=0.6,
        )

        grid = Surface(
            surface_func,
            u_range=domain_u,
            v_range=domain_v,
            resolution=(10, 7),
            checkerboard_colors=False,
            fill_opacity=0,
            stroke_color=GRID_COLOR,
            stroke_opacity=0.85,
            stroke_width=1.0,
        )


        plane = NumberPlane(
            x_range=[-5.0, 5.0, 1.0],
            y_range=[-3.2, 3.2, 0.8],
            x_length=11.0,
            y_length=9.0,
            background_line_style={
                "stroke_color": GREY_C,
                "stroke_opacity": 0.60,
                "stroke_width": 1.0,
            },
            faded_line_style={
                "stroke_color": GREY_C,
                "stroke_opacity": 0.28,
                "stroke_width": 0.8,
            },
            axis_config={"color": GREY_D, "stroke_width": 1.6},
        ).move_to(plane_center)


        contour_values = [0.5, 1.0, 2.0, 3.0, 4.5, 6.0, 8.0, 10.5]
        contours = VGroup()
        for value in contour_values:
            contour = ParametricFunction(
                lambda t, z=value: plane.c2p(
                    np.sqrt(2.0 * z) * np.cos(t), np.sqrt(2.0 * z / 3.0) * np.sin(t), 0
                ),
                t_range=[0, TAU, 0.01],
                color=CONTOUR_COLOR,
                stroke_opacity=1.0,
                stroke_width=1.8,
            )
            contours.add(contour)


        def surface_point_at(index):
            theta = SEQUENCE[index]
            return axes.c2p(theta[0], theta[1], loss(theta[0], theta[1]))

        def plane_point_at(index):
            theta = SEQUENCE[index]
            return plane.c2p(theta[0], theta[1], 0)

        def surface_overlay_at(index):
            return surface_point_at(index) + CAMERA_LIFT

        def project_to_frame(point):
            projected = self.camera.project_point(np.asarray(point, dtype=float))
            return np.array([projected[0], projected[1], 0.0])

        def surface_arrow_endpoints(origin_index, delta, param_offset=None):
            start = SEQUENCE[origin_index]
            if param_offset is not None:
                start = start + param_offset
            end = start + delta
            return (
                axes.c2p(start[0], start[1], loss(start[0], start[1])) + CAMERA_LIFT,
                axes.c2p(end[0], end[1], loss(end[0], end[1])) + CAMERA_LIFT,
            )

        def surface_vector(origin_index, delta, color, param_offset=None):
            start_3d, end_3d = surface_arrow_endpoints(origin_index, delta, param_offset)
            length = np.linalg.norm(end_3d - start_3d)
            head_height = min(0.42, max(0.18, 0.08 * length))
            head_radius = min(0.12, max(0.06, 0.025 * length))
            return Arrow3D(
                start=start_3d,
                end=end_3d,
                thickness=0.045,
                height=head_height,
                base_radius=head_radius,
                color=color,
            )

        def surface_arrow_overlay(origin_index, delta, color, param_offset=None):
            start_3d, end_3d = surface_arrow_endpoints(origin_index, delta, param_offset)
            return Arrow(
                start=project_to_frame(start_3d),
                end=project_to_frame(end_3d),
                buff=0,
                stroke_width=FRAME_OVERLAY_STROKE,
                color=color,
                max_tip_length_to_length_ratio=0.22,
            ).set_z_index(20)

        def surface_dot_overlay(index):
            return Dot(
                point=project_to_frame(surface_overlay_at(index)),
                radius=DOT_RADIUS,
                color=UPDATE_COLOR,
            ).set_z_index(21)

        def surface_track_overlay_line(index):
            return Line(
                project_to_frame(surface_overlay_at(index)),
                project_to_frame(surface_overlay_at(index + 1)),
                color=GRADIENT_COLOR,
                stroke_width=FRAME_OVERLAY_STROKE,
            ).set_z_index(19)

        def plane_vector(origin_index, delta, color, stroke_width, param_offset=None):
            start = SEQUENCE[origin_index]
            if param_offset is not None:
                start = start + param_offset
            end = start + delta
            return Arrow(
                start=plane.c2p(start[0], start[1], 0),
                end=plane.c2p(end[0], end[1], 0),
                buff=0,
                stroke_width=stroke_width,
                color=color,
                max_tip_length_to_length_ratio=0.22,
            )
        self.set_camera_orientation(phi=70 * DEGREES, theta=-55 * DEGREES, zoom=1.08)


        surface_point = Dot3D(point=surface_overlay_at(0), radius=DOT_RADIUS, color=UPDATE_COLOR)
        surface_point_overlay = surface_dot_overlay(0)
        plane_point = Dot(point=plane_point_at(0), radius=DOT_RADIUS, color=UPDATE_COLOR)
        plane_point.set_z_index(10)

        initial_grad = grad(*SEQUENCE[0])
        initial_step = -ETA * initial_grad
        scaled_grad = -0.30 * initial_grad
        initial_offset = perpendicular_offset(SEQUENCE[0])

        surface_grad_arrow = surface_vector(0, scaled_grad, GRADIENT_COLOR)
        surface_step_arrow = surface_vector(0, initial_step, UPDATE_COLOR, param_offset=initial_offset)
        surface_grad_overlay = surface_arrow_overlay(0, scaled_grad, GRADIENT_COLOR)
        surface_step_overlay = surface_arrow_overlay(
            0, initial_step, UPDATE_COLOR, param_offset=initial_offset
        )
        plane_grad_arrow = plane_vector(0, scaled_grad, GRADIENT_COLOR, TRACK_WIDTH)
        plane_step_arrow = plane_vector(0, initial_step, UPDATE_COLOR, TRACK_WIDTH, param_offset=initial_offset)
        plane_grad_arrow.set_z_index(6)
        plane_step_arrow.set_z_index(6)


        track_surface = VGroup()
        track_surface_overlay = VGroup()
        track_plane = VGroup()
        for i in range(STEPS):
            track_surface.add(
                Line(
                    surface_overlay_at(i),
                    surface_overlay_at(i + 1),
                    color=GRADIENT_COLOR,
                    stroke_width=TRACK_WIDTH,
                )
            )
            track_surface_overlay.add(surface_track_overlay_line(i))
            track_plane.add(
                Line(
                    plane_point_at(i),
                    plane_point_at(i + 1),
                    color=UPDATE_COLOR,
                    stroke_width=TRACK_WIDTH,
                )
            )
        track_plane.set_z_index(3)


        contours.set_z_index(2)
        self.add(axes, surface, grid, surface_point, surface_grad_arrow, surface_step_arrow)
        self.add_fixed_in_frame_mobjects(
            surface_point_overlay,
            surface_grad_overlay,
            surface_step_overlay,
            plane,
            contours,
            plane_point,
            plane_grad_arrow,
            plane_step_arrow,
        )


        self.play(
            Create(surface_grad_arrow),
            Create(surface_grad_overlay),
            Create(plane_grad_arrow),
            run_time=1.3,
        )
        self.play(
            Create(surface_step_arrow),
            Create(surface_step_overlay),
            Create(plane_step_arrow),
            run_time=1.3,
        )
        self.play(
            Transform(
                surface_point,
                Dot3D(point=surface_overlay_at(1), radius=DOT_RADIUS, color=UPDATE_COLOR),
            ),
            Transform(
                surface_point_overlay,
                surface_dot_overlay(1),
            ),
            Transform(
                plane_point,
                Dot(point=plane_point_at(1), radius=DOT_RADIUS, color=UPDATE_COLOR).set_z_index(10),
            ),
            run_time=1.4,
        )
        self.remove(
            surface_grad_arrow,
            surface_grad_overlay,
            plane_grad_arrow,
            surface_step_arrow,
            surface_step_overlay,
            plane_step_arrow,
        )


        for i in range(1, STEPS):
            step = -ETA * grad(*SEQUENCE[i])
            arrow_surface = surface_vector(i, step, UPDATE_COLOR)
            arrow_surface_overlay = surface_arrow_overlay(i, step, UPDATE_COLOR)
            arrow_plane = plane_vector(i, step, UPDATE_COLOR, TRACK_WIDTH)
            arrow_plane.set_z_index(6)
            next_surface_point = Dot3D(
                point=surface_overlay_at(i + 1), radius=DOT_RADIUS, color=UPDATE_COLOR
            )
            next_surface_point_overlay = surface_dot_overlay(i + 1)
            next_plane_point = Dot(
                point=plane_point_at(i + 1), radius=DOT_RADIUS, color=UPDATE_COLOR
            ).set_z_index(10)
            self.add_fixed_in_frame_mobjects(
                track_surface_overlay[i],
                track_plane[i],
                arrow_surface_overlay,
                arrow_plane,
            )
            self.play(
                Create(track_surface[i]),
                Create(track_surface_overlay[i]),
                Create(track_plane[i]),
                Create(arrow_surface),
                Create(arrow_surface_overlay),
                Create(arrow_plane),
                Transform(surface_point, next_surface_point),
                Transform(surface_point_overlay, next_surface_point_overlay),
                Transform(plane_point, next_plane_point),
                run_time=0.85,
            )
            self.remove(arrow_surface, arrow_surface_overlay, arrow_plane)


        final_index = STEPS
        final_display_delta = -2.2 * grad(*SEQUENCE[final_index])
        final_offset = perpendicular_offset(SEQUENCE[final_index])
        final_surface_grad_arrow = surface_vector(
            final_index, final_display_delta, GRADIENT_COLOR
        )
        final_surface_grad_overlay = surface_arrow_overlay(
            final_index, final_display_delta, GRADIENT_COLOR
        )
        final_surface_step_arrow = surface_vector(
            final_index, final_display_delta, UPDATE_COLOR, param_offset=final_offset
        )
        final_surface_step_overlay = surface_arrow_overlay(
            final_index, final_display_delta, UPDATE_COLOR, param_offset=final_offset
        )
        final_plane_grad_arrow = plane_vector(
            final_index, final_display_delta, GRADIENT_COLOR, TRACK_WIDTH
        )
        final_plane_step_arrow = plane_vector(
            final_index, final_display_delta, UPDATE_COLOR, TRACK_WIDTH, param_offset=final_offset
        )
        final_plane_grad_arrow.set_z_index(6)
        final_plane_step_arrow.set_z_index(6)
        self.add_fixed_in_frame_mobjects(
            final_surface_grad_overlay,
            final_surface_step_overlay,
            final_plane_grad_arrow,
            final_plane_step_arrow,
        )
        self.play(
            Create(final_surface_grad_arrow),
            Create(final_surface_grad_overlay),
            Create(final_surface_step_arrow),
            Create(final_surface_step_overlay),
            Create(final_plane_grad_arrow),
            Create(final_plane_step_arrow),
            run_time=0.4,
        )
        self.wait(0.35)
