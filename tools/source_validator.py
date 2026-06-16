"""
tools/source_validator.py — Source Quality Validator
======================================================
Scores sources for authority, freshness, and relevance.
Used by the research pipeline to rank and cite sources correctly.
"""

from datetime import datetime, timezone
from urllib.parse import urlparse


# ── Authority registry ─────────────────────────────────────────────────────────

AUTHORITY_REGISTRY: dict[str, int] = {
    # AI Labs & Research
    "openai.com": 10, "anthropic.com": 10, "deepmind.com": 10,
    "mistral.ai": 9,  "meta.ai": 9,        "google.com": 9,
    "arxiv.org": 9,   "papers.nips.cc": 9, "iclr.cc": 9,

    # AI Developer Ecosystem
    "huggingface.co": 9, "langchain.com": 8, "crewai.com": 8,
    "llamaindex.ai": 8,  "ollama.com": 8,    "groq.com": 8,
    "together.ai": 7,    "replicate.com": 7, "exa.ai": 8,

    # Automation & Integration
    "n8n.io": 8, "zapier.com": 7, "make.com": 7,

    # Developer Platforms
    "github.com": 7, "docs.python.org": 8, "pypi.org": 7,

    # Tech Media
    "techcrunch.com": 7, "venturebeat.com": 7, "wired.com": 7,
    "theverge.com": 6,   "zdnet.com": 6,

    # General
    "medium.com": 4, "substack.com": 5, "reddit.com": 3,
}

AUTHORITY_LABELS = {
    10: "Elite",
    9:  "Very High",
    8:  "High",
    7:  "Good",
    6:  "Moderate",
    5:  "Average",
    4:  "Below Average",
    3:  "Low",
    2:  "Very Low",
    1:  "Minimal",
}

SOURCE_TYPE_MAP = {
    ("arxiv.org", "papers.", "proceedings.", "iclr.", "nips."): "Research Paper",
    ("docs.", "/docs/", "/documentation/", "api.", "reference."): "Official Documentation",
    ("github.com", "gitlab.com"): "Open Source Repository",
    ("techcrunch", "venturebeat", "wired", "verge", "zdnet"): "Tech News",
    ("medium.com", "substack.com", "dev.to"): "Community Blog",
}


def validate_source(url: str, published_date: str | None = None) -> dict:
    """
    Returns a structured quality report for a given URL.

    Fields returned:
        url, domain, authority_score, authority_label, source_type,
        freshness_score, overall_quality, citation_priority
    """
    domain = _extract_domain(url)
    authority = _get_authority(domain, url)
    source_type = _get_source_type(domain, url)
    freshness = _score_freshness(published_date)
    overall = round((authority * 0.6) + (freshness * 0.4), 1)

    return {
        "url": url,
        "domain": domain,
        "authority_score": authority,
        "authority_label": AUTHORITY_LABELS.get(authority, "Unknown"),
        "source_type": source_type,
        "freshness_score": freshness,
        "overall_quality": overall,
        "citation_priority": "🔴 High" if overall >= 7 else "🟡 Medium" if overall >= 5 else "⚪ Low",
    }


def rank_sources(sources: list[dict]) -> list[dict]:
    """
    Sort a list of validated source dicts by overall_quality (desc).
    Input list items must have been produced by validate_source().
    """
    return sorted(sources, key=lambda x: x.get("overall_quality", 0), reverse=True)


def format_source_report(sources: list[str], published_dates: list[str | None] | None = None) -> str:
    """
    Validate and format a ranked source table as a markdown string.
    """
    dates = published_dates or [None] * len(sources)
    validated = [validate_source(u, d) for u, d in zip(sources, dates)]
    ranked = rank_sources(validated)

    lines = ["## Source Quality Report", ""]
    lines.append(f"{'#':>3}  {'Priority':8}  {'Auth':>4}  {'Fresh':>5}  {'Type':25}  URL")
    lines.append("─" * 100)

    for i, s in enumerate(ranked, 1):
        row = (
            f"{i:>3}  {s['citation_priority']:8}  "
            f"{s['authority_score']:>4}  {s['freshness_score']:>5.1f}  "
            f"{s['source_type']:25}  {s['url']}"
        )
        lines.append(row)

    lines.append("")
    return "\n".join(lines)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _extract_domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower().replace("www.", "")
    except Exception:
        return url


def _get_authority(domain: str, url: str) -> int:
    # Exact domain match
    if domain in AUTHORITY_REGISTRY:
        return AUTHORITY_REGISTRY[domain]
    # Partial domain match (e.g., subdomain.openai.com)
    for registered, score in AUTHORITY_REGISTRY.items():
        if registered in domain:
            return score
    return 5  # default


def _get_source_type(domain: str, url: str) -> str:
    combined = (domain + url).lower()
    for patterns, label in SOURCE_TYPE_MAP.items():
        if any(p in combined for p in patterns):
            return label
    return "Blog / Article"


def _score_freshness(published_date: str | None) -> float:
    """Score 1-10 based on how recent the content is."""
    if not published_date:
        return 5.0  # unknown date → neutral score

    try:
        dt = datetime.fromisoformat(published_date.rstrip("Z"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - dt).days

        if age_days <= 7:   return 10.0
        if age_days <= 30:  return 9.0
        if age_days <= 90:  return 7.5
        if age_days <= 180: return 6.0
        if age_days <= 365: return 4.5
        return 2.0
    except Exception:
        return 5.0
