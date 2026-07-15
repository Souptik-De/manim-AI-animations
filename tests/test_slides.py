"""Tests — minimal manim-slides slide deck to verify slide rendering."""

from manim import *
from manim_slides import Slide


class TestSlides(Slide):
    """Two-slide deck: title → content, proving manim-slides works."""

    def construct(self):
        self.camera.background_color = ManimColor("#1a1a2e")

        # ── Slide 1: Title ──────────────────────────────────────
        title = Text("Slide 1: Hello", font_size=52, color=BLUE_B)
        subtitle = Text(
            "manim-slides is working",
            font_size=28,
            color=GREY_B,
        )
        subtitle.next_to(title, DOWN, buff=0.4)

        self.play(Write(title), run_time=1)
        self.play(FadeIn(subtitle, shift=UP * 0.3), run_time=0.8)
        self.next_slide()

        # ── Slide 2: Content ────────────────────────────────────
        self.play(FadeOut(title), FadeOut(subtitle))

        content = Text("Slide 2: It works! ✓", font_size=48, color=GREEN)
        self.play(Write(content), run_time=1)
        self.next_slide()
