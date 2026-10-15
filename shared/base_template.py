"""
Base Template for Nonlinear Control Theory Animations
====================================================

This module provides a standardized base class for creating consistent
nonlinear control theory animations with Manim.

Author: Course Development Team
Date: 2026-04-30
"""

from manim import *
import numpy as np
from typing import List, Tuple, Optional, Callable, Dict, Any


class NonlinearControlBase(Scene):
    """
    Base class for nonlinear control theory animations.
    
    Provides standardized structure, common utilities, and consistent styling
    for all nonlinear control animations in the course.
    """
    
    # Class-level configuration
    CONFIG = {
        "camera_class": ThreeDCamera,
        "background_color": WHITE,
        "text_color": BLACK,
        "math_color": BLUE,
        "theorem_color": RED,
        "example_color": GREEN,
        "animation_duration": 2.0,
        "fade_duration": 1.0,
    }
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.setup_colors()
        self.setup_fonts()
        self.setup_layout()
        
    def setup_colors(self):
        """Initialize consistent color scheme."""
        self.colors = {
            'background': WHITE,
            'text': BLACK,
            'math': BLUE,
            'theorem': RED,
            'example': GREEN,
            'system': PURPLE,
            'control': ORANGE,
            'stable': GREEN,
            'unstable': RED,
            'trajectory': BLUE,
            'phase_portrait': GRAY,
            'vector_field': LIGHT_GRAY,
        }
        
    def setup_fonts(self):
        """Initialize consistent font settings."""
        self.fonts = {
            'title': {"font_size": 48, "color": self.colors['text']},
            'subtitle': {"font_size": 36, "color": self.colors['text']},
            'heading': {"font_size": 32, "color": self.colors['text']},
            'body': {"font_size": 24, "color": self.colors['text']},
            'math': {"font_size": 28, "color": self.colors['math']},
            'theorem': {"font_size": 26, "color": self.colors['theorem']},
            'caption': {"font_size": 20, "color": self.colors['text']},
        }
        
    def setup_layout(self):
        """Initialize standard layout parameters."""
        self.layout = {
            'title_position': UP * 3.2,
            'subtitle_position': UP * 2.6,
            'content_top': UP * 2.0,
            'content_center': ORIGIN,
            'content_bottom': DOWN * 2.0,
            'equation_position': UP * 0.5,
            'figure_position': DOWN * 1.0,
            'margin': 0.5,
        }
        
    def create_title_slide(self, title: str, subtitle: str = "") -> VGroup:
        """
        Create a standardized title slide.
        
        Args:
            title: Main title text
            subtitle: Optional subtitle text
            
        Returns:
            VGroup containing title elements
        """
        title_text = Text(title, **self.fonts['title']).move_to(self.layout['title_position'])
        elements = VGroup(title_text)
        
        if subtitle:
            subtitle_text = Text(subtitle, **self.fonts['subtitle']).move_to(self.layout['subtitle_position'])
            elements.add(subtitle_text)
            
        return elements
        
    def create_theorem_box(self, theorem_title: str, theorem_text: str, 
                          position: np.ndarray = ORIGIN) -> VGroup:
        """
        Create a standardized theorem presentation box.
        
        Args:
            theorem_title: Name of the theorem
            theorem_text: Theorem statement
            position: Position for the theorem box
            
        Returns:
            VGroup containing theorem elements
        """
        # Create title
        title = Text(theorem_title, **self.fonts['theorem']).scale(0.9)
        
        # Create theorem text (using Tex for math support)
        content = Tex(theorem_text, **self.fonts['body']).scale(0.8)
        
        # Arrange vertically
        theorem_group = VGroup(title, content).arrange(DOWN, buff=0.3)
        
        # Add border box
        box = SurroundingRectangle(theorem_group, 
                                 color=self.colors['theorem'], 
                                 buff=0.3)
        
        theorem_box = VGroup(box, theorem_group).move_to(position)
        return theorem_box
        
    def create_equation_display(self, equation: str, label: str = "",
                               position: np.ndarray = None) -> VGroup:
        """
        Create a standardized equation display.
        
        Args:
            equation: LaTeX equation string
            label: Optional equation label
            position: Position for the equation
            
        Returns:
            VGroup containing equation elements
        """
        if position is None:
            position = self.layout['equation_position']
            
        eq = MathTex(equation, **self.fonts['math'])
        elements = VGroup(eq)
        
        if label:
            label_text = Text(f"({label})", **self.fonts['caption']).next_to(eq, RIGHT)
            elements.add(label_text)
            
        elements.move_to(position)
        return elements
        
    def create_phase_portrait_axes(self, x_range: List[float], y_range: List[float],
                                  x_label: str = "x_1", y_label: str = "x_2") -> Axes:
        """
        Create standardized axes for phase portraits.
        
        Args:
            x_range: [min, max, step] for x-axis
            y_range: [min, max, step] for y-axis
            x_label: Label for x-axis
            y_label: Label for y-axis
            
        Returns:
            Configured Axes object
        """
        axes = Axes(
            x_range=x_range,
            y_range=y_range,
            x_length=6,
            y_length=6,
            axis_config={
                "color": self.colors['text'],
                "stroke_width": 2,
            },
            tips=False,
        )
        
        # Add labels
        x_lab = axes.get_x_axis_label(x_label, direction=DOWN)
        y_lab = axes.get_y_axis_label(y_label, direction=LEFT)
        
        return VGroup(axes, x_lab, y_lab)
        
    def create_vector_field(self, axes: Axes, func: Callable, 
                           density: float = 0.8, scale: float = 0.3) -> VGroup:
        """
        Create a vector field visualization.
        
        Args:
            axes: Axes object for coordinate system
            func: Function (x, y) -> (dx, dy) defining the vector field
            density: Density of vectors (spacing factor)
            scale: Scale factor for vector lengths
            
        Returns:
            VGroup containing vector field
        """
        vectors = VGroup()
        
        x_min, x_max = axes.x_range[0], axes.x_range[1]
        y_min, y_max = axes.y_range[0], axes.y_range[1]
        
        # Create grid of points
        x_step = (x_max - x_min) / (10 * density)
        y_step = (y_max - y_min) / (10 * density)
        
        for x in np.arange(x_min, x_max, x_step):
            for y in np.arange(y_min, y_max, y_step):
                try:
                    dx, dy = func(x, y)
                    magnitude = np.sqrt(dx**2 + dy**2)
                    
                    if magnitude > 1e-6:  # Avoid division by zero
                        # Normalize and scale
                        dx_norm = dx / magnitude * scale
                        dy_norm = dy / magnitude * scale
                        
                        start_point = axes.coords_to_point(x, y)
                        end_point = axes.coords_to_point(x + dx_norm, y + dy_norm)
                        
                        vector = Arrow(start_point, end_point, 
                                     buff=0, 
                                     stroke_width=2,
                                     color=self.colors['vector_field'],
                                     max_tip_length_to_length_ratio=0.15)
                        vectors.add(vector)
                        
                except:  # Handle any mathematical errors
                    continue
                    
        return vectors
        
    def create_trajectory(self, axes: Axes, initial_condition: Tuple[float, float],
                         system_func: Callable, duration: float = 10.0, 
                         dt: float = 0.01) -> ParametricFunction:
        """
        Create a trajectory visualization using numerical integration.
        
        Args:
            axes: Axes object for coordinate system
            initial_condition: (x0, y0) starting point
            system_func: Function (x, y) -> (dx, dy) for system dynamics
            duration: Time duration for trajectory
            dt: Integration time step
            
        Returns:
            ParametricFunction representing the trajectory
        """
        def rk4_step(x, y, dt):
            """Fourth-order Runge-Kutta integration step."""
            k1_x, k1_y = system_func(x, y)
            k2_x, k2_y = system_func(x + 0.5*dt*k1_x, y + 0.5*dt*k1_y)
            k3_x, k3_y = system_func(x + 0.5*dt*k2_x, y + 0.5*dt*k2_y)
            k4_x, k4_y = system_func(x + dt*k3_x, y + dt*k3_y)
            
            dx = dt * (k1_x + 2*k2_x + 2*k3_x + k4_x) / 6
            dy = dt * (k1_y + 2*k2_y + 2*k3_y + k4_y) / 6
            
            return x + dx, y + dy
            
        # Generate trajectory points
        x, y = initial_condition
        points = [(x, y)]
        
        for _ in range(int(duration / dt)):
            try:
                x, y = rk4_step(x, y, dt)
                points.append((x, y))
            except:
                break
                
        # Convert to parametric function
        def trajectory_func(t):
            idx = min(int(t / dt), len(points) - 1)
            x, y = points[idx]
            return axes.coords_to_point(x, y, 0)
            
        trajectory = ParametricFunction(
            trajectory_func,
            t_range=[0, len(points) * dt, dt],
            color=self.colors['trajectory'],
            stroke_width=3
        )
        
        return trajectory
        
    def create_stability_region(self, axes: Axes, center: Tuple[float, float],
                              radius: float, stable: bool = True) -> Circle:
        """
        Create a stability region visualization.
        
        Args:
            axes: Axes object for coordinate system
            center: (x, y) center of stability region
            radius: Radius of the region
            stable: True for stable region, False for unstable
            
        Returns:
            Circle representing the stability region
        """
        color = self.colors['stable'] if stable else self.colors['unstable']
        center_point = axes.coords_to_point(*center, 0)
        
        # Convert radius to screen coordinates
        radius_screen = axes.coords_to_point(radius, 0, 0)[0] - axes.coords_to_point(0, 0, 0)[0]
        
        region = Circle(
            radius=abs(radius_screen),
            color=color,
            fill_opacity=0.2,
            stroke_width=2
        ).move_to(center_point)
        
        return region
        
    def animate_step_by_step(self, elements: List, 
                           descriptions: List[str] = None) -> None:
        """
        Animate elements with step-by-step revelation.
        
        Args:
            elements: List of Manim objects to animate
            descriptions: Optional list of descriptions for each step
        """
        if descriptions is None:
            descriptions = [f"Step {i+1}" for i in range(len(elements))]
            
        for i, (element, desc) in enumerate(zip(elements, descriptions)):
            # Add description if provided
            if desc and i > 0:  # Skip description for first step
                desc_text = Text(desc, **self.fonts['caption']).to_edge(DOWN)
                self.play(Write(desc_text), run_time=0.5)
                self.wait(0.5)
                
            # Animate the element
            self.play(Write(element) if hasattr(element, 'write') 
                     else Create(element), 
                     run_time=self.CONFIG['animation_duration'])
            self.wait(0.5)
            
    def fade_out_all_except(self, keep_objects: List = None) -> None:
        """
        Fade out all objects except specified ones.
        
        Args:
            keep_objects: List of objects to keep on screen
        """
        if keep_objects is None:
            keep_objects = []
            
        all_objects = self.mobjects.copy()
        fade_objects = [obj for obj in all_objects if obj not in keep_objects]
        
        if fade_objects:
            self.play(*[FadeOut(obj) for obj in fade_objects], 
                     run_time=self.CONFIG['fade_duration'])
            
    def create_section_transition(self, section_title: str) -> None:
        """
        Create a standardized section transition.
        
        Args:
            section_title: Title of the new section
        """
        # Fade out current content
        self.fade_out_all_except()
        
        # Create and animate section title
        title = Text(section_title, **self.fonts['heading']).move_to(ORIGIN)
        
        self.play(Write(title), run_time=1.0)
        self.wait(1.0)
        self.play(FadeOut(title), run_time=0.5)
        
    def construct(self):
        """
        Main construction method - to be overridden by subclasses.
        
        This base implementation provides a template structure.
        """
        # Title slide
        title_slide = self.create_title_slide("Nonlinear Control Template", 
                                            "Base Class Demonstration")
        self.play(Write(title_slide))
        self.wait(2)
        
        # Transition
        self.create_section_transition("Content Section")
        
        # Content placeholder
        content = Text("Override construct() method in subclass", 
                      **self.fonts['body'])
        self.play(Write(content))
        self.wait(2)
        
        # End
        self.fade_out_all_except()


class InteractiveSlideBase(NonlinearControlBase):
    """
    Extended base class for interactive slide presentations.
    
    Provides additional utilities for creating step-by-step educational content
    with interactive elements and detailed explanations.
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.slide_number = 0
        self.slides_content = []
        
    def create_slide_header(self, slide_title: str, slide_num: int = None) -> VGroup:
        """
        Create a slide header with title and number.
        
        Args:
            slide_title: Title of the slide
            slide_num: Optional slide number (auto-incremented if None)
            
        Returns:
            VGroup containing header elements
        """
        if slide_num is None:
            self.slide_number += 1
            slide_num = self.slide_number
            
        title = Text(slide_title, **self.fonts['heading']).to_edge(UP, buff=0.5)
        number = Text(f"Slide {slide_num}", **self.fonts['caption']).to_corner(UR, buff=0.3)
        
        header_line = Line(LEFT * 7, RIGHT * 7, color=self.colors['text']).next_to(title, DOWN, buff=0.2)
        
        return VGroup(title, number, header_line)
        
    def create_bullet_points(self, points: List[str], position: np.ndarray = None) -> VGroup:
        """
        Create a list of bullet points.
        
        Args:
            points: List of bullet point texts
            position: Position for the bullet list
            
        Returns:
            VGroup containing all bullet points
        """
        if position is None:
            position = self.layout['content_center']
            
        bullets = VGroup()
        
        for i, point in enumerate(points):
            bullet = Text("•", **self.fonts['body']).scale(0.8)
            text = Text(point, **self.fonts['body']).scale(0.8)
            
            bullet_line = VGroup(bullet, text).arrange(RIGHT, buff=0.3)
            bullets.add(bullet_line)
            
        bullets.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(position)
        return bullets
        
    def next_slide(self, slide_title: str, content_creator: Callable = None) -> None:
        """
        Transition to next slide with optional content.
        
        Args:
            slide_title: Title of the new slide
            content_creator: Optional function that returns slide content
        """
        # Clear previous slide
        self.fade_out_all_except()
        
        # Create new slide header
        header = self.create_slide_header(slide_title)
        self.play(Write(header))
        
        # Add content if provided
        if content_creator:
            content = content_creator()
            self.play(Write(content) if hasattr(content, 'write') 
                     else Create(content))
            
        self.wait(1)