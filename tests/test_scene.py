"""Tests — minimal Manim scene to verify the environment."""

from manim import *


class TestScene(Scene):
    """Renders a circle and text to prove Manim + FFmpeg + LaTeX work."""

    def construct(self):
        # Background colour
        self.camera.background_color = ManimColor("#1a1a2e")

        # Animated circle
        circle = Circle(radius=2, color=BLUE, fill_opacity=0.25)
        circle.set_stroke(BLUE_B, width=4)

        label = Text(
            "Manim Works!",
            font_size=40,
            color=WHITE,
        )
        label.next_to(circle, DOWN, buff=0.5)

        self.play(Create(circle), run_time=1.5)
        self.play(Write(label), run_time=1)
        self.play(
            circle.animate.set_fill(BLUE, opacity=0.6),
            run_time=0.8,
        )
        self.wait(1)
