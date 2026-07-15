"""Gradio web interface for the Merge Sort Manim visualiser.

Features:
- Upload a PDF or use the default ``Merge Sort.pdf``
- Browse extracted sections and pick which to animate
- Free-text prompt input (overrides PDF content)
- Animation style selector (slides is the default)
- Live code editor to tweak generated Manim code before rendering
- "Use Built-in Template" for a reliable, tested animation
- Export options: MP4 video, HTML slides (RevealJS)
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import gradio as gr

from .groq_client import extract_content, generate_manim_code
from .pdf_reader import get_full_text, get_sections
from .renderer import export_html, render_scene, render_slides
from .templates import get_scene_name, get_template

DEFAULT_PDF = str(Path(__file__).resolve().parent.parent.parent / "Merge Sort.pdf")

STYLES = [
    ("Multi-slide presentation (default)", "slides"),
    ("Step-by-step animation", "animation"),
    ("Bar-chart visualisation", "bar-chart"),
    ("Recursion tree", "recursion-tree"),
]

# ── Helper callbacks ────────────────────────────────────────────────────────


def load_pdf(pdf_file):
    """Extract sections from uploaded PDF (or default)."""
    path = pdf_file.name if pdf_file else DEFAULT_PDF
    if not os.path.exists(path):
        return gr.update(choices=[], value=None), "", "❌ PDF not found", {}

    sections = get_sections(path)
    titles = [s["title"] for s in sections]
    full_text = get_full_text(path)
    section_map = {s["title"]: s["content"] for s in sections}

    return (
        gr.update(choices=titles, value=titles),
        full_text,
        f"✅ Loaded {len(sections)} sections from PDF",
        section_map,
    )


def use_template_cb(style_label: str):
    """Load the hardcoded, tested template directly into the code editor."""
    style = dict(STYLES).get(style_label, "slides")
    template = get_template(style)
    return template, f"✅ Built-in {style} template loaded — click Render."


def generate_code_cb(
    pdf_text: str,
    selected_sections: list[str],
    section_map: dict,
    free_prompt: str,
    style_label: str,
    progress=gr.Progress(),
):
    """Generate Manim code from the selected content or free-text prompt."""
    style = dict(STYLES).get(style_label, "slides")

    # Determine the content to send to Groq
    if free_prompt and free_prompt.strip():
        content_for_llm = free_prompt.strip()
    elif selected_sections and section_map:
        content_for_llm = "\n\n".join(
            section_map.get(s, "") for s in selected_sections if section_map.get(s)
        )
    elif pdf_text:
        content_for_llm = pdf_text
    else:
        return "", "❌ No content — upload a PDF or enter a prompt."

    # For short prompts, skip the extraction step
    if len(content_for_llm) < 300:
        structured = content_for_llm
    else:
        progress(0.2, desc="Extracting structured content via Groq…")
        try:
            structured = extract_content(content_for_llm)
        except Exception as exc:
            return "", f"❌ Groq extraction failed: {exc}"

    progress(0.5, desc=f"Generating Manim code ({style})…")
    try:
        code = generate_manim_code(structured, style=style)
    except Exception as exc:
        # Fall back to template on failure
        template = get_template(style)
        return template, (
            f"⚠ LLM generation failed ({exc}). "
            "Loaded built-in template instead — click Render."
        )

    return code, "✅ Code generated — review in the editor below, then click Render."


def render_cb(code: str, style_label: str, progress=gr.Progress()):
    """Render the Manim code with up to 3 self-healing retries."""
    if not code or not code.strip():
        return None, "", "❌ No code to render."

    style = dict(STYLES).get(style_label, "slides")
    is_slides = style == "slides"
    scene_name = get_scene_name(style)

    error = None
    current_code = code

    for attempt in range(3):
        progress(
            (attempt + 1) / 4,
            desc=f"Rendering attempt {attempt + 1}/3…",
        )

        if is_slides:
            result_path, status = render_slides(current_code, scene_name=scene_name)
        else:
            result_path, status = render_scene(
                current_code, scene_name=scene_name,
            )

        if result_path:
            video_path = result_path if not is_slides else None
            # For slides, find a video in the media dir
            if is_slides:
                for root, _, files in os.walk(result_path):
                    for fn in files:
                        if fn.endswith(".mp4"):
                            video_path = os.path.join(root, fn)
                            break
                    if video_path:
                        break

            return video_path, current_code, f"✅ {status}"

        error = status

        # Self-heal: ask Groq to fix the code
        if attempt < 2:
            progress(
                (attempt + 1.5) / 4,
                desc=f"Self-healing (attempt {attempt + 2}/3)…",
            )
            time.sleep(1)  # rate-limit delay
            try:
                current_code = generate_manim_code(
                    code, style=style, error_context=error,
                )
            except Exception:
                pass

    # All retries failed — try the built-in template as last resort
    progress(0.9, desc="Trying built-in template as fallback…")
    template = get_template(style)
    if is_slides:
        result_path, status = render_slides(template, scene_name=scene_name)
    else:
        result_path, status = render_scene(template, scene_name=scene_name)

    if result_path:
        video_path = result_path if not is_slides else None
        if is_slides:
            for root, _, files in os.walk(result_path):
                for fn in files:
                    if fn.endswith(".mp4"):
                        video_path = os.path.join(root, fn)
                        break
                if video_path:
                    break
        return video_path, template, (
            "⚠ LLM code failed — rendered built-in template instead.\n"
            f"Original error: {error[:500] if error else 'unknown'}"
        )

    return None, current_code, f"❌ Failed after 3 attempts.\n{error}"


def export_cb(style_label: str, progress=gr.Progress()):
    """Export slides as HTML (RevealJS)."""
    style = dict(STYLES).get(style_label, "slides")
    if style != "slides":
        return None, "⚠ HTML export is only available for the multi-slide style."

    progress(0.5, desc="Exporting to HTML…")
    html_path, status = export_html()
    if html_path:
        return html_path, f"✅ {status}"
    return None, f"❌ {status}"


# ── Gradio UI ───────────────────────────────────────────────────────────────


def build_ui() -> gr.Blocks:
    """Construct the Gradio Blocks interface."""
    theme = gr.themes.Soft(
        primary_hue="indigo",
        secondary_hue="slate",
        font=("Inter", "system-ui", "sans-serif"),
    )

    with gr.Blocks(
        title="🎬 Merge Sort Manim Demo",
        theme=theme,
        css="""
        .gradio-container { max-width: 1200px !important; }
        #header { text-align: center; margin-bottom: 0.5em; }
        #code-editor textarea { font-family: 'Consolas', 'Monaco', monospace !important;
                                font-size: 13px !important; }
        """,
    ) as demo:
        # Hidden state for section map
        section_map_state = gr.State({})

        # ── Header ──────────────────────────────────────────────
        gr.Markdown(
            """
            # 🎬 Merge Sort → Manim Visualiser
            Upload a PDF (or use the built-in *Merge Sort.pdf*), pick sections,
            choose an animation style, and hit **Generate → Render**.
            You can also use a **built-in template** for a guaranteed working result.
            """,
            elem_id="header",
        )

        with gr.Tabs():
            # ─────────────────────────────────────────────────────
            #  TAB 1 — INPUT
            # ─────────────────────────────────────────────────────
            with gr.Tab("📄 Input", id="tab-input"):
                with gr.Row(equal_height=False):
                    with gr.Column(scale=1):
                        pdf_input = gr.File(
                            label="Upload PDF (optional — defaults to Merge Sort.pdf)",
                            file_types=[".pdf"],
                            elem_id="pdf-upload",
                        )
                        load_btn = gr.Button(
                            "📥 Load / Reload PDF",
                            variant="secondary",
                            elem_id="btn-load",
                        )
                        style_dropdown = gr.Dropdown(
                            choices=[s[0] for s in STYLES],
                            value=STYLES[0][0],
                            label="Animation Style",
                            elem_id="style-select",
                        )
                        section_picker = gr.CheckboxGroup(
                            choices=[],
                            label="PDF Sections (select which to animate)",
                            elem_id="section-picker",
                        )

                    with gr.Column(scale=2):
                        free_prompt = gr.Textbox(
                            label="Free-text Prompt (overrides PDF if filled)",
                            placeholder=(
                                "e.g. 'Animate merge sort on [5,2,8,1,9] "
                                "showing each recursive split and merge step'"
                            ),
                            lines=4,
                            elem_id="free-prompt",
                        )
                        pdf_text_display = gr.Textbox(
                            label="Extracted PDF Text (read-only preview)",
                            lines=12,
                            interactive=False,
                            elem_id="pdf-preview",
                        )
                        status_input = gr.Textbox(
                            label="Status",
                            interactive=False,
                            elem_id="status-input",
                        )

            # ─────────────────────────────────────────────────────
            #  TAB 2 — GENERATE & EDIT
            # ─────────────────────────────────────────────────────
            with gr.Tab("🧠 Generate & Edit", id="tab-generate"):
                with gr.Row():
                    template_btn = gr.Button(
                        "📋 Use Built-in Template",
                        variant="secondary",
                        elem_id="btn-template",
                    )
                    gen_btn = gr.Button(
                        "🧠 Generate with AI",
                        variant="primary",
                        elem_id="btn-generate",
                    )
                    render_btn = gr.Button(
                        "▶ Render Animation",
                        variant="primary",
                        elem_id="btn-render",
                    )

                status_gen = gr.Textbox(
                    label="Status",
                    interactive=False,
                    elem_id="status-gen",
                )

                code_editor = gr.Textbox(
                    label="Manim Code (editable — modify before rendering)",
                    lines=30,
                    max_lines=60,
                    interactive=True,
                    elem_id="code-editor",
                    placeholder="Click 'Use Built-in Template' or 'Generate with AI' to populate this editor…",
                )

            # ─────────────────────────────────────────────────────
            #  TAB 3 — OUTPUT
            # ─────────────────────────────────────────────────────
            with gr.Tab("🎥 Output", id="tab-output"):
                with gr.Row():
                    video_out = gr.Video(
                        label="Rendered Animation",
                        elem_id="video-output",
                    )
                with gr.Row():
                    export_btn = gr.Button(
                        "📦 Export as HTML (RevealJS)",
                        variant="secondary",
                        elem_id="btn-export",
                    )
                    export_file = gr.File(
                        label="Exported File",
                        elem_id="export-file",
                    )
                status_out = gr.Textbox(
                    label="Status",
                    interactive=False,
                    elem_id="status-out",
                )

        # ── Wiring ──────────────────────────────────────────────

        load_btn.click(
            fn=load_pdf,
            inputs=[pdf_input],
            outputs=[section_picker, pdf_text_display, status_input, section_map_state],
        )

        template_btn.click(
            fn=use_template_cb,
            inputs=[style_dropdown],
            outputs=[code_editor, status_gen],
        )

        gen_btn.click(
            fn=generate_code_cb,
            inputs=[
                pdf_text_display,
                section_picker,
                section_map_state,
                free_prompt,
                style_dropdown,
            ],
            outputs=[code_editor, status_gen],
        )

        render_btn.click(
            fn=render_cb,
            inputs=[code_editor, style_dropdown],
            outputs=[video_out, code_editor, status_out],
        )

        export_btn.click(
            fn=export_cb,
            inputs=[style_dropdown],
            outputs=[export_file, status_out],
        )

    return demo


# ── Entry point ─────────────────────────────────────────────────────────────


def main():
    """Launch the Gradio application."""
    demo = build_ui()
    demo.launch(server_name="0.0.0.0", server_port=7860)


if __name__ == "__main__":
    main()
