"""Groq LLM client for PDF content extraction and Manim code generation."""

from __future__ import annotations

import os
import re
import time

from dotenv import load_dotenv
from groq import Groq

from .templates import get_template

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

# Max chars to send as context (avoids token-limit errors)
_MAX_PDF_CHARS = 6000
_MAX_CONTENT_CHARS = 3000

# Minimum delay between consecutive Groq API calls (seconds)
_API_DELAY = 1.5

# Track last call time for rate-limit protection
_last_call: float = 0.0


def _rate_limit() -> None:
    """Sleep if needed to respect rate limits."""
    global _last_call
    now = time.time()
    elapsed = now - _last_call
    if elapsed < _API_DELAY:
        time.sleep(_API_DELAY - elapsed)
    _last_call = time.time()


# ---------------------------------------------------------------------------
# System prompts
# ---------------------------------------------------------------------------

EXTRACT_SYSTEM = """\
You are an expert at reading educational material about algorithms.
Given raw text extracted from a PDF, produce a structured summary with:
1. **Overview** — one-paragraph description of the algorithm.
2. **Steps** — numbered list of the key steps (divide, conquer, merge, etc.).
3. **Pseudocode** — clean pseudocode.
4. **Complexity** — time and space complexity with brief justification.
5. **Example Walkthrough** — a concrete example (e.g. sorting [38, 27, 43, 3, 9, 82, 10]).

Output Markdown. Be thorough but concise. Keep output under 1500 words.
"""

_MANIM_RULES = """\
CRITICAL RULES — violating these WILL cause runtime errors:
1. First line: from manim import *
2. Class name: MergeSortScene(Scene)
3. First line of construct(): self.camera.background_color = ManimColor("#1a1a2e")
4. Positioning — use ONLY: move_to(), next_to(), shift(), to_edge(), to_corner(), align_to()
5. Grouping — use VGroup() and .arrange(direction, buff=N) for layouts
6. Text — use Text("...", font_size=N, color=X) for ALL text, NEVER Tex()
7. Rectangles — use Rectangle(width=W, height=H, color=C, fill_opacity=F)
8. Animations — use ONLY: Create, Write, FadeIn, FadeOut, Transform, ReplacementTransform, GrowFromEdge, GrowFromCenter, Indicate, LaggedStart
9. Helper methods — define with def _name(self, ...) and call with self._name(...)
10. Keep total animation under 25 seconds

FORBIDDEN — these do NOT exist and WILL crash:
- .move()          → use .move_to()
- .set_text()      → create a new Text() instead
- .add_title()     → use Text() + .to_edge(UP)
- .set_position()  → use .move_to()
- Tex()            → use Text()
- .play(mob)       → use self.play(Create(mob)) or self.play(FadeIn(mob))
"""

MANIM_SYSTEM = f"""\
You write Manim Community Edition (v0.18+) Python code to visualize merge sort.
Output ONLY valid Python code — no markdown fences, no explanations.

{_MANIM_RULES}

STRUCTURE your animation as:
1. Title → shrink to top edge
2. Show original array as rectangles with numbers inside
3. Divide step — split into halves, show with arrows
4. Sort each half — show sorted sub-arrays
5. Merge — combine into final sorted array
6. "Sorted!" label at the end
"""

_SLIDES_RULES = """\
CRITICAL RULES — violating these WILL cause runtime errors:
1. First line: from manim import *
2. Second line: from manim_slides import Slide
3. Class: MergeSortSlides(Slide)  — inherits Slide, NOT Scene
4. First line of construct(): self.camera.background_color = ManimColor("#1a1a2e")
5. Use self.next_slide() to create slide breaks
6. Positioning — ONLY: move_to(), next_to(), shift(), to_edge(), align_to()
7. Text — use Text("...", font_size=N, color=X) ALWAYS, NEVER Tex()
8. Grouping — VGroup().arrange(direction, buff=N)
9. FadeOut ALL mobjects before creating new slide content
10. Keep each slide under 5 seconds of animation

FORBIDDEN — these do NOT exist:
- .move()          → use .move_to()
- .set_text()      → create new Text()
- .add_title()     → use Text() + .to_edge(UP)
- Tex()            → use Text()
"""

SLIDES_SYSTEM = f"""\
You write Manim Slides (manim-slides) Python code.
Output ONLY valid Python code — no markdown fences, no explanations.

{_SLIDES_RULES}

STRUCTURE your presentation as 5 slides:
  Slide 1: Title + subtitle
  Slide 2: Overview — how merge sort works (bullet points)
  Slide 3: Divide step — show array splitting with arrows
  Slide 4: Merge step — show sorted halves merging back
  Slide 5: Complexity analysis — O(n log n) time, O(n) space
"""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def extract_content(pdf_text: str) -> str:
    """Summarise raw PDF text into structured merge-sort content."""
    # Truncate to avoid token limits
    truncated = pdf_text[:_MAX_PDF_CHARS]
    if len(pdf_text) > _MAX_PDF_CHARS:
        truncated += "\n\n[... truncated for brevity ...]"

    _rate_limit()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": EXTRACT_SYSTEM},
            {"role": "user", "content": truncated},
        ],
        temperature=0.3,
        max_tokens=2048,
    )
    return resp.choices[0].message.content


def generate_manim_code(
    content: str,
    style: str = "slides",
    error_context: str | None = None,
) -> str:
    """Generate Manim code for the given content.

    Parameters
    ----------
    content:
        The structured algorithm content or free-text prompt.
    style:
        One of ``"animation"``, ``"bar-chart"``, ``"recursion-tree"``, ``"slides"``.
    error_context:
        Stderr from a previous failed render (for self-healing retries).
    """
    is_slides = style == "slides"
    system = SLIDES_SYSTEM if is_slides else MANIM_SYSTEM

    # Append the reference template so the LLM has a working example
    template = get_template(style)
    system += f"\n\nREFERENCE IMPLEMENTATION (follow the same API patterns):\n```\n{template}\n```"

    style_hint = {
        "animation": "Create a step-by-step merge sort animation.",
        "bar-chart": "Visualise the array as a bar chart and animate the sort.",
        "recursion-tree": "Draw the recursion tree showing splits and merges.",
        "slides": "Create a 5-slide presentation mirroring the source material.",
    }.get(style, "")

    # Truncate content
    truncated_content = content[:_MAX_CONTENT_CHARS]

    prompt = f"{style_hint}\n\nContent:\n{truncated_content}"
    if error_context:
        # Only keep the last 800 chars of the error
        short_err = error_context[-800:]
        prompt += (
            f"\n\n⚠ The previous code CRASHED with this error:\n{short_err}\n"
            "Fix the code. Do NOT use .move() — use .move_to() instead."
        )

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]

    _rate_limit()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=4096,
    )

    code = resp.choices[0].message.content

    # Strip markdown fences if the model added them
    code = re.sub(r"^```(?:python)?\s*\n", "", code)
    code = re.sub(r"\n```\s*$", "", code)

    return code
