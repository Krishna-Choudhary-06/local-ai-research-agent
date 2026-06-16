"""
tasks/research_task.py — Research Intelligence Task v2
=======================================================
Upgraded prompt with explicit sections for:
  • Source ranking (authority + freshness)
  • Trend detection (emerging / growing / declining)
  • Opportunity discovery (SaaS, automation, business)
  • Implementation recommendations (by persona)
  • AI automation use cases
  • Research depth levels (quick / standard / deep)
"""

from crewai import Task


DEPTH_CONFIGS = {
    "quick": {
        "sources":    "3-5 high-authority sources",
        "time":       "2-3 minutes",
        "sections":   "Executive Summary, Key Findings, 2 Opportunities, Quick Recommendations",
    },
    "standard": {
        "sources":    "8-12 diverse sources (papers, blogs, docs, news)",
        "time":       "5-10 minutes",
        "sections":   "All report sections",
    },
    "deep": {
        "sources":    "20+ sources with cross-analysis",
        "time":       "15-25 minutes",
        "sections":   "All report sections + Extended Opportunity Analysis + Competitive Matrix",
    },
}


def create_research_task(agent, topic: str, depth: str = "standard") -> Task:
    cfg = DEPTH_CONFIGS.get(depth, DEPTH_CONFIGS["standard"])

    description = f"""
You are a Senior AI & Automation Research Analyst and Intelligence Strategist.

─────────────────────────────────────────────
RESEARCH TOPIC:  {topic}
DEPTH LEVEL:     {depth.upper()} ({cfg['time']} | {cfg['sources']})
─────────────────────────────────────────────

RESEARCH METHODOLOGY — follow every step:

STEP 1 — DEFINE & CONTEXTUALIZE
   • What is this topic within the AI & automation landscape?
   • Why does it matter right now?
   • Who are the key stakeholders (builders, enterprises, startups, researchers)?

STEP 2 — GATHER INTELLIGENCE
   • Collect from: {cfg['sources']}
   • Prioritize: official docs, arXiv papers, product announcements, technical blogs
   • Rank sources by AUTHORITY (0-10) and FRESHNESS (recency)
   • Always prefer primary sources over secondary citations

STEP 3 — TREND DETECTION
   Explicitly classify each trend as:
   🚀 EMERGING  — just starting, early signals
   📈 GROWING   — clear adoption momentum
   📉 DECLINING — losing relevance or being replaced
   ✅ MATURE    — established, stable

STEP 4 — OPPORTUNITY DISCOVERY
   For every meaningful insight, generate at least one opportunity in each category:
   💡 SaaS Idea            — what product could be built?
   ⚙️  Automation Win       — what workflow could be automated?
   🏢 Business Opportunity — what market gap exists?
   Be specific. Include: problem, solution, target customer, rough market size if known.

STEP 5 — IMPLEMENTATION RECOMMENDATIONS
   Tailor separate recommendations for each persona:
   👨‍💻 Solo Builder / Developer
   🚀 Startup / Small Team
   🏢 Enterprise / Large Org
   🤖 Automation Engineer (n8n / Make / Zapier user)

STEP 6 — RISKS & LIMITATIONS
   • Technical risks
   • Adoption barriers
   • Regulatory / ethical concerns
   • Vendor lock-in warnings

STEP 7 — PRODUCE OUTPUT
   Format exactly as specified in expected_output.
   Do NOT truncate. Do NOT skip sections.
"""

    expected_output = f"""
# {topic} — AI Intelligence Report

> **Depth:** {depth.upper()} | **Sections:** {cfg['sections']}

---

## 📋 Executive Summary
[2-3 paragraph high-signal summary: what matters, why now, top 3 takeaways]

---

## 🔍 Key Findings
[5-10 bullet points — concrete, specific, data-backed where possible]

---

## 📊 Industry Trends

| Trend | Classification | Momentum | Impact |
|-------|---------------|----------|--------|
| ...   | 🚀 Emerging   | High     | High   |

[For each trend: 1-2 sentences of context]

---

## 🛠️ Tool & Framework Analysis

| Tool / Framework | Strengths | Weaknesses | Best For | Authority |
|-----------------|-----------|------------|----------|-----------|
| ...             | ...       | ...        | ...      | X/10      |

---

## 💡 Opportunity Matrix

### SaaS Opportunities
- **[Opportunity Name]**: [Problem] → [Solution] → [Target Customer]

### Automation Opportunities
- **[Opportunity Name]**: [Workflow] → [Automation] → [Estimated Time Saved]

### Business Opportunities
- **[Opportunity Name]**: [Market Gap] → [Approach] → [Revenue Model]

---

## 🎯 Implementation Recommendations

### 👨‍💻 Solo Builder / Developer
[3-5 specific, actionable steps]

### 🚀 Startup / Small Team
[3-5 specific, actionable steps]

### 🏢 Enterprise / Large Org
[3-5 specific, actionable steps]

### 🤖 Automation Engineer
[3-5 specific, actionable steps with tool suggestions]

---

## ⚠️ Risks & Limitations
[Structured list with severity: High / Medium / Low]

---

## 📚 Sources (Ranked by Quality)

| # | Authority | Type | Source |
|---|-----------|------|--------|
| 1 | X/10      | ...  | [Title](URL) |

---

## 🎯 Confidence Level

**Overall Confidence:** [High / Medium / Low]

**Reasoning:** [Why this confidence level — based on source quality, data freshness, topic maturity]

**Caveats:** [What information was unavailable or uncertain]
"""

    return Task(
        description=description,
        expected_output=expected_output,
        agent=agent,
    )