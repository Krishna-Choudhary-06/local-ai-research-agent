"""
integrations/telegram.py — Telegram Digest Integration
========================================================
Sends research reports to a Telegram chat as a formatted digest.

Configuration (.env):
    TELEGRAM_BOT_TOKEN=<your bot token from @BotFather>
    TELEGRAM_CHAT_ID=<your chat or channel ID>
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "")
BASE_URL  = f"https://api.telegram.org/bot{BOT_TOKEN}"

MAX_MESSAGE_LENGTH = 4096   # Telegram hard limit


def send_digest(topic: str, report_content: str, report_path: str = "") -> bool:
    """
    Send a condensed research digest to Telegram.
    Returns True on success, False on failure.
    """
    if not BOT_TOKEN or not CHAT_ID:
        print("⚠️  Telegram not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID missing)")
        return False

    digest = _build_digest(topic, report_content, report_path)
    return _send_message(digest)


def send_message(text: str) -> bool:
    """Send a raw text message to Telegram."""
    if not BOT_TOKEN or not CHAT_ID:
        print("⚠️  Telegram not configured.")
        return False
    return _send_message(text)


# ── Internal ───────────────────────────────────────────────────────────────────

def _build_digest(topic: str, content: str, path: str) -> str:
    """
    Extract the Executive Summary and Opportunities from the full report
    and build a concise Telegram-friendly digest.
    """
    from datetime import datetime
    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Try to extract Executive Summary
    exec_summary = _extract_section(content, "Executive Summary", max_chars=800)
    opportunities = _extract_section(content, "Opportunity", max_chars=600)

    parts = [
        f"🤖 *Research Intelligence Digest*",
        f"📌 *Topic:* {_escape(topic)}",
        f"🕐 {date}",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━",
        "",
    ]

    if exec_summary:
        parts += ["📋 *Executive Summary*", "", _escape(exec_summary), ""]

    if opportunities:
        parts += ["💡 *Key Opportunities*", "", _escape(opportunities), ""]

    if path:
        parts += ["", f"📄 Full report saved: `{_escape(path)}`"]

    return "\n".join(parts)


def _send_message(text: str) -> bool:
    """Send text to Telegram, chunking if necessary."""
    chunks = _chunk_message(text)
    success = True

    for chunk in chunks:
        try:
            resp = requests.post(
                f"{BASE_URL}/sendMessage",
                json={
                    "chat_id": CHAT_ID,
                    "text": chunk,
                    "parse_mode": "Markdown",
                    "disable_web_page_preview": True,
                },
                timeout=15,
            )
            data = resp.json()
            if not data.get("ok"):
                print(f"❌  Telegram error: {data.get('description', 'Unknown')}")
                success = False
        except Exception as exc:
            print(f"❌  Telegram request failed: {exc}")
            success = False

    if success:
        print("✅  Telegram digest sent.")
    return success


def _extract_section(content: str, section_name: str, max_chars: int = 500) -> str:
    """Extract text following a section heading."""
    import re
    pattern = rf"##?\s+[^#\n]*{re.escape(section_name)}[^\n]*\n(.*?)(?=\n##|\Z)"
    match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
    if match:
        text = match.group(1).strip()
        return text[:max_chars] + ("..." if len(text) > max_chars else "")
    return ""


def _chunk_message(text: str) -> list[str]:
    """Split message into Telegram-safe chunks."""
    if len(text) <= MAX_MESSAGE_LENGTH:
        return [text]
    chunks, current = [], ""
    for line in text.splitlines(keepends=True):
        if len(current) + len(line) > MAX_MESSAGE_LENGTH:
            chunks.append(current)
            current = line
        else:
            current += line
    if current:
        chunks.append(current)
    return chunks


def _escape(text: str) -> str:
    """Escape Markdown special characters for Telegram."""
    for ch in ["_", "*", "[", "]", "(", ")", "~", "`", ">", "#", "+", "-", "=", "|", "{", "}", ".", "!"]:
        text = text.replace(ch, f"\\{ch}")
    return text
