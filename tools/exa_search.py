"""
tools/exa_search.py — Exa.ai Semantic Search Tool
==================================================
Wraps the Exa API for AI-native semantic search.
Falls back to a detailed simulation when EXA_API_KEY is not configured.

Usage (standalone):
    from tools.exa_search import exa_search
    results = exa_search("latest breakthroughs in AI agent memory systems")
"""

import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

EXA_API_KEY  = os.getenv("EXA_API_KEY", "")
EXA_BASE_URL = "https://api.exa.ai"

# ── Main entry point ───────────────────────────────────────────────────────────

def exa_search(
    query: str,
    num_results: int = 10,
    search_type: str = "neural",          # "neural" | "keyword" | "auto"
    include_domains: list[str] | None = None,
    exclude_domains: list[str] | None = None,
    start_published_date: str | None = None,  # "2024-01-01"
    use_autoprompt: bool = True,
) -> str:
    """
    Search the web via Exa's AI-native semantic engine.

    Returns a formatted string of search results ready for an LLM to consume.
    """
    if not EXA_API_KEY:
        return _simulated_search(query, num_results)

    try:
        return _live_search(
            query=query,
            num_results=num_results,
            search_type=search_type,
            include_domains=include_domains,
            exclude_domains=exclude_domains,
            start_published_date=start_published_date,
            use_autoprompt=use_autoprompt,
        )
    except Exception as exc:
        return f"⚠️  Exa search failed ({exc}). Falling back to simulation.\n\n" + _simulated_search(query, num_results)


# ── Live Exa API ───────────────────────────────────────────────────────────────

def _live_search(
    query: str,
    num_results: int,
    search_type: str,
    include_domains: list[str] | None,
    exclude_domains: list[str] | None,
    start_published_date: str | None,
    use_autoprompt: bool,
) -> str:
    headers = {
        "x-api-key": EXA_API_KEY,
        "Content-Type": "application/json",
    }

    payload: dict = {
        "query": query,
        "numResults": num_results,
        "type": search_type,
        "useAutoprompt": use_autoprompt,
        "contents": {
            "text": {"maxCharacters": 1500},
            "highlights": {"numSentences": 3, "highlightsPerUrl": 2},
        },
    }

    if include_domains:
        payload["includeDomains"] = include_domains
    if exclude_domains:
        payload["excludeDomains"] = exclude_domains
    if start_published_date:
        payload["startPublishedDate"] = start_published_date

    resp = requests.post(
        f"{EXA_BASE_URL}/search",
        headers=headers,
        json=payload,
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()

    return _format_results(query, data.get("results", []), source="Exa.ai Live")


# ── Result formatter ───────────────────────────────────────────────────────────

def _format_results(query: str, results: list[dict], source: str = "Exa.ai") -> str:
    if not results:
        return f"No results found for: {query}"

    lines = [
        f"# Exa Search Results",
        f"**Query:** {query}",
        f"**Source:** {source}",
        f"**Results:** {len(results)}",
        f"**Retrieved:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "---",
        "",
    ]

    for i, r in enumerate(results, 1):
        title     = r.get("title", "Untitled")
        url       = r.get("url", "")
        published = r.get("publishedDate", "Unknown date")[:10] if r.get("publishedDate") else "Unknown"
        author    = r.get("author", "")
        score     = r.get("score", 0)
        text      = r.get("text", "")[:800].strip()
        highlights = r.get("highlights", [])

        lines.append(f"## [{i}] {title}")
        lines.append(f"**URL:** {url}")
        lines.append(f"**Published:** {published}" + (f" | **Author:** {author}" if author else ""))
        if score:
            lines.append(f"**Relevance Score:** {score:.3f}")
        lines.append("")

        if highlights:
            lines.append("**Key Highlights:**")
            for h in highlights[:2]:
                lines.append(f"> {h}")
            lines.append("")

        if text:
            lines.append("**Excerpt:**")
            lines.append(text)
            lines.append("")

        lines.append("---")
        lines.append("")

    return "\n".join(lines)


# ── Simulation (no API key) ────────────────────────────────────────────────────

def _simulated_search(query: str, num_results: int = 5) -> str:
    """
    Returns a realistic-looking simulated Exa result set.
    Replace with real results once EXA_API_KEY is configured.
    """
    today = datetime.now().strftime("%Y-%m-%d")

    simulated = [
        {
            "title": f"State of {query}: 2025 Comprehensive Analysis",
            "url": f"https://research.example.com/{query.lower().replace(' ', '-')}-2025",
            "publishedDate": today,
            "author": "AI Research Team",
            "score": 0.98,
            "text": (
                f"This comprehensive analysis covers the latest developments in {query}. "
                "The field has seen significant acceleration in adoption, with enterprise use cases "
                "becoming increasingly viable. Key players include established tech giants and "
                "emerging startups focused on specialized vertical applications. "
                "The convergence of improved model capabilities and reduced inference costs is "
                "driving unprecedented growth in production deployments."
            ),
            "highlights": [
                f"The {query} ecosystem has matured significantly, with over 60% YoY growth in enterprise adoption.",
                "Open-source alternatives are closing the gap with proprietary solutions, democratizing access.",
            ],
        },
        {
            "title": f"Emerging Trends and Opportunities in {query}",
            "url": f"https://techblog.example.com/trends-{query.lower().replace(' ', '-')}",
            "publishedDate": today,
            "author": "Industry Analyst",
            "score": 0.95,
            "text": (
                f"An exploration of where {query} is heading in the next 12-18 months. "
                "Trend 1: Increased specialization with domain-specific fine-tuning. "
                "Trend 2: Edge deployment becoming practical for latency-sensitive workloads. "
                "Trend 3: Multi-modal capabilities moving from experimental to production-ready. "
                "The market opportunity is estimated at $47B by 2027, with compounding growth expected."
            ),
            "highlights": [
                "Vertical-specific applications are outperforming general-purpose approaches by 3-5x on domain benchmarks.",
                "Early movers in the agentic workflow space are seeing 40% efficiency gains in knowledge work.",
            ],
        },
        {
            "title": f"Technical Deep Dive: Building Production Systems with {query}",
            "url": f"https://engineering.example.com/production-{query.lower().replace(' ', '-')}",
            "publishedDate": today,
            "author": "Principal Engineer",
            "score": 0.92,
            "text": (
                f"A practitioner's guide to building robust production systems using {query}. "
                "Covers architecture patterns, failure modes, observability strategies, and cost optimization. "
                "Key insight: most production failures come from inadequate context management and "
                "poor error handling, not from model quality. Best practices include structured outputs, "
                "retry logic with exponential backoff, and comprehensive logging pipelines."
            ),
            "highlights": [
                "Structured output validation reduces downstream errors by over 70% in production systems.",
                "Observability tooling is the most underinvested area in current AI system deployments.",
            ],
        },
        {
            "title": f"Competitive Landscape: {query} Tools & Frameworks 2025",
            "url": f"https://compare.example.com/{query.lower().replace(' ', '-')}-comparison",
            "publishedDate": today,
            "author": "Research Analyst",
            "score": 0.89,
            "text": (
                f"A detailed comparison of the leading tools and frameworks in the {query} space. "
                "Evaluation criteria include: ease of integration, performance, scalability, community support, "
                "and total cost of ownership. The landscape is consolidating around a few dominant players "
                "while niche specialists carve out defensible positions in vertical markets."
            ),
            "highlights": [
                "Open-source adoption is 2.3x faster than proprietary equivalents in developer tooling categories.",
                "Community health metrics (GitHub stars, PR velocity) strongly predict long-term viability.",
            ],
        },
        {
            "title": f"AI Opportunities & Business Cases: {query} in 2025",
            "url": f"https://ventures.example.com/opportunities-{query.lower().replace(' ', '-')}",
            "publishedDate": today,
            "author": "VC & Startup Analyst",
            "score": 0.87,
            "text": (
                f"An opportunity analysis for founders, builders, and investors in the {query} space. "
                "Identifies three primary opportunity zones: infrastructure tooling, vertical applications, "
                "and workflow automation. The highest ROI segment currently is AI-assisted knowledge work "
                "where labor costs are high and tasks are highly repetitive. First-mover advantages are "
                "diminishing quickly — execution speed and distribution matter most."
            ),
            "highlights": [
                "The AI infrastructure layer is saturating; vertical application opportunities are expanding.",
                "Solo founders with strong distribution can compete effectively against well-funded teams.",
            ],
        },
    ]

    notice = (
        f"⚠️  **SIMULATION MODE** — Add `EXA_API_KEY` to `.env` for live Exa.ai results.\n\n"
    )

    return notice + _format_results(query, simulated[:num_results], source="Exa.ai Simulation")


# ── Source Authority Scorer ────────────────────────────────────────────────────

HIGH_AUTHORITY_DOMAINS = {
    "openai.com": 10, "anthropic.com": 10, "deepmind.com": 10,
    "arxiv.org": 9, "huggingface.co": 9, "langchain.com": 8,
    "crewai.com": 8, "n8n.io": 8, "ollama.com": 8,
    "github.com": 7, "docs.python.org": 8,
}

def score_source(url: str) -> dict:
    """Score a source URL for authority, freshness signal, and type."""
    from urllib.parse import urlparse
    domain = urlparse(url).netloc.lower().replace("www.", "")
    authority = HIGH_AUTHORITY_DOMAINS.get(domain, 5)

    source_type = "Blog / Article"
    if "arxiv.org" in domain or "paper" in url:
        source_type = "Research Paper"
    elif "docs." in domain or "/docs/" in url:
        source_type = "Official Documentation"
    elif "github.com" in domain:
        source_type = "Open Source Repository"
    elif any(x in domain for x in ["techcrunch", "venturebeat", "wired"]):
        source_type = "Tech News"

    return {
        "url": url,
        "domain": domain,
        "authority_score": authority,
        "source_type": source_type,
        "citation_weight": "High" if authority >= 8 else "Medium" if authority >= 6 else "Low",
    }
