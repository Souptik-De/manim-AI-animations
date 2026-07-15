"""Hardcoded, tested Manim templates for merge sort visualizations.

These serve as both few-shot examples for the LLM and as reliable fallbacks
when LLM-generated code fails to render.
"""

# ---------------------------------------------------------------------------
# Step-by-step animation
# ---------------------------------------------------------------------------

ANIMATION_TEMPLATE = '''from manim import *


class MergeSortScene(Scene):
    def construct(self):
        self.camera.background_color = ManimColor("#1a1a2e")

        # Title
        title = Text("Merge Sort", font_size=48, color=BLUE_B)
        self.play(Write(title), run_time=1)
        self.play(title.animate.scale(0.6).to_edge(UP), run_time=0.5)

        # Original array
        values = [38, 27, 43, 3, 9, 82, 10]
        arr = self._make_arr(values)
        arr.move_to(UP * 1.5)
        self.play(FadeIn(arr), run_time=0.8)
        self.wait(0.3)

        # Step 1: Divide
        lbl1 = Text("Step 1: Divide", font_size=28, color=YELLOW)
        lbl1.move_to(UP * 0.5)
        self.play(Write(lbl1), run_time=0.5)

        left = self._make_arr(values[:4], BLUE)
        right = self._make_arr(values[4:], TEAL)
        left.move_to(LEFT * 2.5 + DOWN * 0.3)
        right.move_to(RIGHT * 2.5 + DOWN * 0.3)
        self.play(FadeIn(left), FadeIn(right), run_time=0.8)
        self.wait(0.3)
        self.play(FadeOut(lbl1), run_time=0.3)

        # Step 2: Sort each half
        lbl2 = Text("Step 2: Sort Each Half", font_size=28, color=ORANGE)
        lbl2.move_to(DOWN * 0.8)
        self.play(Write(lbl2), run_time=0.5)

        left_sorted = self._make_arr(sorted(values[:4]), BLUE)
        right_sorted = self._make_arr(sorted(values[4:]), TEAL)
        left_sorted.move_to(LEFT * 2.5 + DOWN * 1.8)
        right_sorted.move_to(RIGHT * 2.5 + DOWN * 1.8)
        self.play(FadeIn(left_sorted), FadeIn(right_sorted), run_time=0.8)
        self.wait(0.3)
        self.play(FadeOut(lbl2), run_time=0.3)

        # Step 3: Merge
        lbl3 = Text("Step 3: Merge", font_size=28, color=GREEN_B)
        lbl3.move_to(DOWN * 2.5)
        self.play(Write(lbl3), run_time=0.5)

        merged = self._make_arr(sorted(values), GREEN)
        merged.move_to(DOWN * 3.2)
        self.play(FadeIn(merged), run_time=1)
        self.wait(0.3)

        done = Text("Sorted!", font_size=36, color=GREEN_B)
        done.next_to(merged, DOWN, buff=0.3)
        self.play(Write(done), run_time=0.5)
        self.wait(1)

    def _make_arr(self, vals, color=BLUE_B):
        g = VGroup()
        for v in vals:
            r = Rectangle(
                width=0.7, height=0.7, color=color,
                fill_opacity=0.25, stroke_width=2,
            )
            t = Text(str(v), font_size=20, color=WHITE)
            g.add(VGroup(r, t))
        g.arrange(RIGHT, buff=0.1)
        return g
'''

# ---------------------------------------------------------------------------
# Multi-slide presentation
# ---------------------------------------------------------------------------

SLIDES_TEMPLATE = '''from manim import *
from manim_slides import Slide


class MergeSortSlides(Slide):
    def construct(self):
        self.camera.background_color = ManimColor("#1a1a2e")

        # ── Slide 1: Title ──
        title = Text("Merge Sort", font_size=52, color=BLUE_B)
        sub = Text("A Divide-and-Conquer Algorithm", font_size=26, color=GREY_B)
        sub.next_to(title, DOWN, buff=0.4)
        self.play(Write(title), run_time=1)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.8)
        self.next_slide()

        # ── Slide 2: Overview ──
        self.play(FadeOut(title), FadeOut(sub))
        h2 = Text("How Merge Sort Works", font_size=38, color=BLUE_B)
        h2.to_edge(UP, buff=0.5)
        bullets = VGroup(
            Text("1. Divide the array into two halves", font_size=22, color=WHITE),
            Text("2. Recursively sort each half", font_size=22, color=WHITE),
            Text("3. Merge the two sorted halves", font_size=22, color=WHITE),
        )
        bullets.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        bullets.next_to(h2, DOWN, buff=0.6)
        self.play(Write(h2), run_time=0.8)
        for b in bullets:
            self.play(FadeIn(b, shift=RIGHT * 0.3), run_time=0.5)
        self.next_slide()

        # ── Slide 3: Divide Step ──
        self.play(FadeOut(h2), FadeOut(bullets))
        h3 = Text("Step 1: Divide", font_size=38, color=YELLOW)
        h3.to_edge(UP, buff=0.5)
        self.play(Write(h3), run_time=0.6)

        orig = self._arr([38, 27, 43, 3, 9, 82, 10])
        orig.move_to(UP * 1)
        self.play(FadeIn(orig), run_time=0.6)

        left = self._arr([38, 27, 43], BLUE)
        right = self._arr([3, 9, 82, 10], TEAL)
        left.move_to(LEFT * 2.5 + DOWN * 0.5)
        right.move_to(RIGHT * 2.5 + DOWN * 0.5)

        arrow_l = Arrow(
            orig.get_bottom(), left.get_top(), color=GREY_B, buff=0.15,
        )
        arrow_r = Arrow(
            orig.get_bottom(), right.get_top(), color=GREY_B, buff=0.15,
        )
        self.play(Create(arrow_l), Create(arrow_r), run_time=0.5)
        self.play(FadeIn(left), FadeIn(right), run_time=0.6)

        split_note = Text(
            "Keep dividing until single elements remain",
            font_size=20, color=GREY_B,
        )
        split_note.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(split_note), run_time=0.4)
        self.next_slide()

        # ── Slide 4: Merge Step ──
        self.play(
            FadeOut(h3), FadeOut(orig), FadeOut(left), FadeOut(right),
            FadeOut(arrow_l), FadeOut(arrow_r), FadeOut(split_note),
        )
        h4 = Text("Step 2: Sort & Merge", font_size=38, color=GREEN_B)
        h4.to_edge(UP, buff=0.5)
        self.play(Write(h4), run_time=0.6)

        left_s = self._arr([27, 38, 43], BLUE)
        right_s = self._arr([3, 9, 10, 82], TEAL)
        left_s.move_to(LEFT * 2.5 + UP * 0.8)
        right_s.move_to(RIGHT * 2.5 + UP * 0.8)
        self.play(FadeIn(left_s), FadeIn(right_s), run_time=0.6)

        merged = self._arr([3, 9, 10, 27, 38, 43, 82], GREEN)
        merged.move_to(DOWN * 0.8)

        m_arrow_l = Arrow(
            left_s.get_bottom(), merged.get_top() + LEFT * 0.5,
            color=GREEN_B, buff=0.15,
        )
        m_arrow_r = Arrow(
            right_s.get_bottom(), merged.get_top() + RIGHT * 0.5,
            color=GREEN_B, buff=0.15,
        )
        self.play(Create(m_arrow_l), Create(m_arrow_r), run_time=0.5)
        self.play(FadeIn(merged), run_time=0.8)

        done = Text("Sorted!", font_size=32, color=GREEN_B)
        done.next_to(merged, DOWN, buff=0.3)
        self.play(Write(done), run_time=0.5)
        self.next_slide()

        # ── Slide 5: Complexity ──
        self.play(
            FadeOut(h4), FadeOut(left_s), FadeOut(right_s),
            FadeOut(merged), FadeOut(m_arrow_l), FadeOut(m_arrow_r),
            FadeOut(done),
        )
        h5 = Text("Complexity Analysis", font_size=38, color=BLUE_B)
        h5.to_edge(UP, buff=0.5)
        self.play(Write(h5), run_time=0.6)

        rows = VGroup(
            Text("Best Case:      O(n log n)", font_size=24, color=GREEN),
            Text("Average Case:   O(n log n)", font_size=24, color=YELLOW),
            Text("Worst Case:     O(n log n)", font_size=24, color=RED_B),
            Text("Space:          O(n)", font_size=24, color=GREY_B),
        )
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        rows.move_to(ORIGIN)
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.3), run_time=0.4)

        note = Text("Stable sort — preserves order of equal elements",
                     font_size=20, color=GREY_B)
        note.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(note), run_time=0.4)
        self.next_slide()

    def _arr(self, vals, color=BLUE_B):
        g = VGroup()
        for v in vals:
            r = Rectangle(
                width=0.7, height=0.7, color=color,
                fill_opacity=0.25, stroke_width=2,
            )
            t = Text(str(v), font_size=20, color=WHITE)
            g.add(VGroup(r, t))
        g.arrange(RIGHT, buff=0.1)
        return g
'''

# ---------------------------------------------------------------------------
# Bar-chart visualisation
# ---------------------------------------------------------------------------

BAR_CHART_TEMPLATE = '''from manim import *


class MergeSortScene(Scene):
    def construct(self):
        self.camera.background_color = ManimColor("#1a1a2e")

        title = Text("Merge Sort — Bar Chart", font_size=40, color=BLUE_B)
        title.to_edge(UP)
        self.play(Write(title), run_time=0.8)

        values = [38, 27, 43, 3, 9, 82, 10]
        max_v = max(values)

        # Build unsorted bars
        bars = VGroup()
        labels = VGroup()
        for i, v in enumerate(values):
            bar = Rectangle(
                width=0.65, height=v / max_v * 3.0,
                color=BLUE, fill_opacity=0.55, stroke_width=1,
            )
            bar.move_to(LEFT * 3 + RIGHT * i * 0.95)
            bar.align_to(DOWN * 1.5, DOWN)
            lbl = Text(str(v), font_size=16, color=WHITE)
            lbl.next_to(bar, DOWN, buff=0.08)
            bars.add(bar)
            labels.add(lbl)

        self.play(
            LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1),
            run_time=1.2,
        )
        self.play(FadeIn(labels), run_time=0.4)
        self.wait(0.5)

        # Build sorted bars
        sorted_vals = sorted(values)
        new_bars = VGroup()
        new_labels = VGroup()
        for i, v in enumerate(sorted_vals):
            bar = Rectangle(
                width=0.65, height=v / max_v * 3.0,
                color=GREEN, fill_opacity=0.55, stroke_width=1,
            )
            bar.move_to(LEFT * 3 + RIGHT * i * 0.95)
            bar.align_to(DOWN * 1.5, DOWN)
            lbl = Text(str(v), font_size=16, color=WHITE)
            lbl.next_to(bar, DOWN, buff=0.08)
            new_bars.add(bar)
            new_labels.add(lbl)

        step = Text("After Merge Sort", font_size=28, color=GREEN_B)
        step.move_to(DOWN * 2.5)
        self.play(Write(step), run_time=0.5)
        self.play(
            Transform(bars, new_bars),
            Transform(labels, new_labels),
            run_time=2,
        )
        self.wait(1)
'''

# ---------------------------------------------------------------------------
# Recursion tree
# ---------------------------------------------------------------------------

TREE_TEMPLATE = '''from manim import *


class MergeSortScene(Scene):
    def construct(self):
        self.camera.background_color = ManimColor("#1a1a2e")

        title = Text("Merge Sort — Recursion Tree", font_size=40, color=BLUE_B)
        title.to_edge(UP)
        self.play(Write(title), run_time=0.8)

        # Level 0
        n0 = self._node("[38, 27, 43, 3, 9, 82, 10]")
        n0.move_to(UP * 2)
        self.play(FadeIn(n0), run_time=0.5)

        # Level 1
        n1a = self._node("[38, 27, 43]", BLUE)
        n1b = self._node("[3, 9, 82, 10]", TEAL)
        n1a.move_to(LEFT * 3 + UP * 0.5)
        n1b.move_to(RIGHT * 3 + UP * 0.5)
        e1a = Line(n0.get_bottom(), n1a.get_top(), color=GREY_B, buff=0.1)
        e1b = Line(n0.get_bottom(), n1b.get_top(), color=GREY_B, buff=0.1)
        self.play(Create(e1a), Create(e1b), run_time=0.4)
        self.play(FadeIn(n1a), FadeIn(n1b), run_time=0.5)

        # Level 2
        n2a = self._node("[38]", BLUE)
        n2b = self._node("[27, 43]", BLUE)
        n2c = self._node("[3, 9]", TEAL)
        n2d = self._node("[82, 10]", TEAL)
        n2a.move_to(LEFT * 4.5 + DOWN * 1)
        n2b.move_to(LEFT * 1.5 + DOWN * 1)
        n2c.move_to(RIGHT * 1.5 + DOWN * 1)
        n2d.move_to(RIGHT * 4.5 + DOWN * 1)
        edges2 = VGroup(
            Line(n1a.get_bottom(), n2a.get_top(), color=GREY_B, buff=0.1),
            Line(n1a.get_bottom(), n2b.get_top(), color=GREY_B, buff=0.1),
            Line(n1b.get_bottom(), n2c.get_top(), color=GREY_B, buff=0.1),
            Line(n1b.get_bottom(), n2d.get_top(), color=GREY_B, buff=0.1),
        )
        self.play(Create(edges2), run_time=0.5)
        self.play(
            FadeIn(n2a), FadeIn(n2b), FadeIn(n2c), FadeIn(n2d),
            run_time=0.5,
        )
        self.wait(0.5)

        # Merge result
        merge_lbl = Text("Merge back up:", font_size=22, color=GREEN_B)
        merge_lbl.move_to(DOWN * 2.2)
        result = self._node("[3, 9, 10, 27, 38, 43, 82]", GREEN)
        result.move_to(DOWN * 3)
        self.play(Write(merge_lbl), run_time=0.5)
        self.play(FadeIn(result), run_time=0.8)
        self.wait(1)

    def _node(self, text, color=WHITE):
        txt = Text(text, font_size=18, color=color)
        bg = SurroundingRectangle(
            txt, color=color, fill_opacity=0.15, buff=0.15,
        )
        return VGroup(bg, txt)
'''


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def get_template(style: str) -> str:
    """Return the hardcoded template for the given animation style."""
    templates = {
        "animation": ANIMATION_TEMPLATE,
        "bar-chart": BAR_CHART_TEMPLATE,
        "recursion-tree": TREE_TEMPLATE,
        "slides": SLIDES_TEMPLATE,
    }
    return templates.get(style, ANIMATION_TEMPLATE)


def get_scene_name(style: str) -> str:
    """Return the Manim class name for the given style."""
    return "MergeSortSlides" if style == "slides" else "MergeSortScene"
