"""
tools/report_writer.py — Intelligent Report Writer
====================================================
Handles writing research reports to disk with enriched metadata headers.
Also counts words and extracts source URLs for SQLite logging.
"""

import re
from pathlib import Path
from datetime import datetime


REPORTS_DIR = Path("reports")


def write_report(
    topic: str,
    content: str,
    depth: str = "standard",
    model: str = "",
) -> dict:
    """
    Save a research report to disk.

    Returns a metadata dict:
        path       — absolute path to the saved file
        word_count — approximate word count
        sources    — list of URLs found in the content
    """
    REPORTS_DIR.mkdir(exist_ok=True)

    safe_name  = _slugify(topic)
    date_stamp = datetime.now().strftime("%Y-%m-%d")
    filename   = f"{date_stamp}_{safe_name}.md"
    path       = REPORTS_DIR / filename

    # Build enriched file
    header = _build_header(topic, depth, model)
    full_content = header + "\n\n" + str(content)

    path.write_text(full_content, encoding="utf-8")

    word_count = len(full_content.split())
    sources    = _extract_urls(str(content))

    return {
        "path":       str(path),
        "word_count": word_count,
        "sources":    sources,
    }


def _build_header(topic: str, depth: str, model: str) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    model_line = f"**Model:** `{model}`  " if model else ""
    return (
        f"---\n"
        f"**Topic:** {topic}  \n"
        f"**Generated:** {now}  \n"
        f"**Depth:** {depth}  \n"
        f"{model_line}\n"
        f"---"
    )


def _slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:60]


def _extract_urls(text: str) -> list[str]:
    pattern = r"https?://[^\s\)\]\>\"']+"
    return list(dict.fromkeys(re.findall(pattern, text)))  # deduplicated, order-preserved
