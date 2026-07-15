"""Render Manim scenes and export in various formats."""

from __future__ import annotations

import os
import subprocess
import tempfile
import uuid


MEDIA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "media")
MEDIA_DIR = os.path.normpath(MEDIA_DIR)


def _find_output(media_dir: str, run_id: str, ext: str = ".mp4") -> str | None:
    """Walk the media tree to find the rendered output file."""
    for root, _, files in os.walk(media_dir):
        for fn in files:
            if fn.endswith(ext) and run_id[:4] in root:
                return os.path.join(root, fn)
    return None


def render_scene(
    code: str,
    quality: str = "l",
    scene_name: str = "MergeSortScene",
) -> tuple[str | None, str]:
    """Write *code* to a temp file, invoke ``manim``, return ``(video_path, status)``.

    Parameters
    ----------
    code:
        Full Python source defining a Manim Scene class.
    quality:
        Manim quality flag — ``"l"`` (480p), ``"m"`` (720p), ``"h"`` (1080p).
    scene_name:
        Name of the Scene class to render.
    """
    run_id = str(uuid.uuid4())[:8]
    scene_dir = os.path.join(tempfile.gettempdir(), "manim_mergesort")
    os.makedirs(scene_dir, exist_ok=True)
    scene_file = os.path.join(scene_dir, f"scene_{run_id}.py")

    with open(scene_file, "w", encoding="utf-8") as f:
        f.write(code)

    result = subprocess.run(
        [
            "manim",
            f"-q{quality}",
            scene_file,
            scene_name,
            "--media_dir",
            MEDIA_DIR,
        ],
        capture_output=True,
        text=True,
        timeout=180,
        cwd=scene_dir,
    )

    if result.returncode == 0:
        video = _find_output(MEDIA_DIR, run_id)
        if video:
            return video, "Success"
        return None, "Render succeeded but output file not found."

    return None, result.stderr[-2000:]


def render_slides(
    code: str,
    scene_name: str = "MergeSortSlides",
) -> tuple[str | None, str]:
    """Render a manim-slides presentation.

    Returns ``(slides_dir, status)`` where *slides_dir* is the path
    containing the rendered slide assets.
    """
    run_id = str(uuid.uuid4())[:8]
    scene_dir = os.path.join(tempfile.gettempdir(), "manim_mergesort")
    os.makedirs(scene_dir, exist_ok=True)
    scene_file = os.path.join(scene_dir, f"slides_{run_id}.py")

    with open(scene_file, "w", encoding="utf-8") as f:
        f.write(code)

    result = subprocess.run(
        [
            "manim-slides",
            "render",
            scene_file,
            scene_name,
            "--media_dir",
            MEDIA_DIR,
        ],
        capture_output=True,
        text=True,
        timeout=300,
        cwd=scene_dir,
    )

    if result.returncode == 0:
        return MEDIA_DIR, "Slides rendered successfully."

    return None, result.stderr[-2000:]


def export_html(scene_name: str = "MergeSortSlides") -> tuple[str | None, str]:
    """Export rendered slides as a self-contained HTML file (RevealJS).

    Must be called after ``render_slides`` has succeeded.
    """
    output_path = os.path.join(MEDIA_DIR, f"{scene_name}.html")

    result = subprocess.run(
        [
            "manim-slides",
            "convert",
            scene_name,
            output_path,
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )

    if result.returncode == 0 and os.path.exists(output_path):
        return output_path, "HTML export successful."

    return None, result.stderr[-2000:]
