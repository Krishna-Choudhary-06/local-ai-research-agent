"""
main.py — AI Intelligence Research Agent v2
============================================
Full pipeline:
  Exa Search → AI Intelligence Agent → Source Validation
  → Trend Detection → Opportunity Detection
  → Markdown Report → SQLite Logging → Telegram

Usage:
  python main.py                      # interactive prompt
  python main.py --topic "CrewAI"     # CLI arg
  python main.py --topic "n8n" --depth deep
  python main.py --history            # print research history
  python main.py --search "CrewAI"    # search past reports
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# ── Bootstrap ──────────────────────────────────────────────────────────────────
load_dotenv()

from crewai import Crew
from database.db      import init_db, log_research_start, log_research_complete, log_research_failed, \
                             print_history, search_by_topic, was_researched_recently
from agents.researcher import research_agent
from tasks.research_task import create_research_task
from tools.report_writer  import write_report
from integrations.telegram import send_digest

# ── Config ─────────────────────────────────────────────────────────────────────
MODEL_NAME  = os.getenv("MODEL_NAME",  "ollama/qwen2.5:3b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
AUTO_TELEGRAM = os.getenv("AUTO_TELEGRAM", "false").lower() == "true"


def _parse_args():
    parser = argparse.ArgumentParser(
        description="AI Intelligence Research Agent v2",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--topic",   help="Research topic")
    parser.add_argument("--depth",   choices=["quick", "standard", "deep"], default="standard")
    parser.add_argument("--history", action="store_true", help="Print research history and exit")
    parser.add_argument("--search",  help="Search past reports by keyword")
    return parser.parse_args()


def _banner():
    print("\n" + "=" * 60)
    print("  AI Intelligence Research Agent  v2.0")
    print("=" * 60)
    print(f"  Model   : {MODEL_NAME}")
    print(f"  Ollama  : {OLLAMA_HOST}")
    print("=" * 60 + "\n")


def run_research(
    topic: str,
    depth: str = "standard",
    send_telegram: bool = False,
    force: bool = False,
) -> dict:
    """
    Execute the full research pipeline for a given topic.

    Returns a dict:
        success      bool
        report_path  str
        word_count   int
        sources      list[str]
        content      str        (full report text)
        cached       bool       (True if returned from recent cache)
        error        str        (only present on failure)
    """

    # ── Duplicate detection ────────────────────────────────────────────────────
    if not force:
        recent = was_researched_recently(topic, within_hours=6)
        if recent:
            print(f"\n  Found recent report for '{topic}' ({recent['created_at'][:16]})")
            print(f"   Report: {recent['report_path']}")
            report_path = recent["report_path"] or ""
            content = ""
            if report_path:
                try:
                    from pathlib import Path
                    content = Path(report_path).read_text(encoding="utf-8")
                except Exception:
                    pass
            return {
                "success": True,
                "cached": True,
                "report_path": report_path,
                "word_count": recent.get("word_count", 0),
                "sources": [],
                "content": content,
            }

    # ── Start logging ──────────────────────────────────────────────────────────
    row_id = log_research_start(topic, depth=depth, model=MODEL_NAME)
    print(f"\n[*] Research #{row_id} | Topic: {topic} | Depth: {depth.upper()}")
    print("-" * 60)

    try:
        # ── Build task ─────────────────────────────────────────────────────────
        task = create_research_task(research_agent, topic, depth=depth)

        # ── Run crew ───────────────────────────────────────────────────────────
        crew = Crew(
            agents=[research_agent],
            tasks=[task],
            verbose=True,
        )
        result = crew.kickoff()

        # ── Write report ───────────────────────────────────────────────────────
        meta = write_report(
            topic=topic,
            content=result,
            depth=depth,
            model=MODEL_NAME,
        )

        # ── Update SQLite ──────────────────────────────────────────────────────
        log_research_complete(
            row_id=row_id,
            report_path=meta["path"],
            word_count=meta["word_count"],
            sources_used=len(meta["sources"]),
        )

        print(f"\n{'='*60}")
        print(f"  [OK] Research complete!")
        print(f"  Report   : {meta['path']}")
        print(f"  Words    : {meta['word_count']:,}")
        print(f"  Sources  : {len(meta['sources'])}")
        print(f"{'='*60}\n")

        # ── Telegram ───────────────────────────────────────────────────────────
        if AUTO_TELEGRAM or send_telegram:
            send_digest(topic, str(result), meta["path"])

        return {
            "success": True,
            "cached": False,
            "report_path": meta["path"],
            "word_count": meta["word_count"],
            "sources": meta["sources"],
            "content": str(result),
        }

    except Exception as exc:
        log_research_failed(row_id, error=str(exc))
        print(f"\n  Research failed: {exc}")
        return {
            "success": False,
            "cached": False,
            "error": str(exc),
            "report_path": "",
            "word_count": 0,
            "sources": [],
            "content": "",
        }


# ── Entry point ────────────────────────────────────────────────────────────────

def main():
    _banner()
    init_db()

    args = _parse_args()

    # History mode
    if args.history:
        print_history()
        return

    # Search mode
    if args.search:
        results = search_by_topic(args.search)
        if results:
            print(f"\n[SEARCH] Found {len(results)} report(s) matching '{args.search}':\n")
            for r in results:
                print(f"  [{r['id']:>3}] {r['created_at'][:10]}  {r['status']:8}  {r['topic']}")
                if r["report_path"]:
                    print(f"        -> {r['report_path']}")
            print()
        else:
            print(f"\n[SEARCH] No reports found for '{args.search}'.\n")
        return

    # Research mode
    topic = args.topic
    if not topic:
        topic = input("Enter research topic: ").strip()
    if not topic:
        print("[ERROR] No topic provided. Exiting.")
        sys.exit(1)

    # Ask about Telegram here (CLI only — API uses send_telegram param)
    telegram = False
    if not AUTO_TELEGRAM:
        try:
            ans = input("Send Telegram digest? [y/N] ").strip().lower()
            telegram = ans == "y"
        except EOFError:
            pass

    run_research(topic, depth=args.depth, send_telegram=telegram, force=True)


if __name__ == "__main__":
    main()
