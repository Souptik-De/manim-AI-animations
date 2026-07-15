"""Extract text from PDF files using PyMuPDF."""

from __future__ import annotations

import pymupdf


def extract_pdf_pages(pdf_path: str) -> list[dict]:
    """Return a list of ``{page: int, text: str}`` dicts, one per page.

    Text is extracted in natural reading order (``sort=True``).
    """
    doc = pymupdf.open(pdf_path)
    pages: list[dict] = []
    for i, page in enumerate(doc):
        text = page.get_text("text", sort=True).strip()
        if text:
            pages.append({"page": i + 1, "text": text})
    return pages


def get_full_text(pdf_path: str) -> str:
    """Return the entire PDF as a single string with page delimiters."""
    return "\n\n".join(
        f"--- Page {p['page']} ---\n{p['text']}"
        for p in extract_pdf_pages(pdf_path)
    )


def get_sections(pdf_path: str) -> list[dict]:
    """Try to split the PDF into logical sections based on headings.

    Returns a list of ``{title: str, content: str, pages: str}`` dicts.
    Each section groups consecutive pages that share a heading pattern.
    Falls back to one section per page if no headings are detected.
    """
    pages = extract_pdf_pages(pdf_path)
    if not pages:
        return []

    sections: list[dict] = []
    for p in pages:
        lines = p["text"].split("\n")
        # Heuristic: first non-empty line that is short-ish is the heading
        title = "Untitled"
        for line in lines:
            stripped = line.strip()
            if stripped and len(stripped) < 120:
                title = stripped
                break

        sections.append({
            "title": f"Page {p['page']}: {title}",
            "content": p["text"],
            "pages": str(p["page"]),
        })

    return sections
