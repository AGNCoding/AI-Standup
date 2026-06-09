"""IDE DB (Cursor / VS Code) connector - placeholder

Extracts user prompts and recent activity from local IDE databases.
"""

from typing import List, Optional
import sqlite3
import json
import os
import time
import asyncio
import sys


def _dedupe_preserve_order(items: List[str]) -> List[str]:
    seen = set()
    out = []
    for it in items:
        if it not in seen:
            seen.add(it)
            out.append(it)
    return out


def _extract_cursor_prompts_sync(db_path: str) -> List[str]:
    """Extract prompts from a Cursor/VS Code sqlite DB file.

    Queries only the 'cursorDiskKV' table for keys matching 'bubbleId:%'
    pattern (which contain individual user chat bubbles). Parses JSON and
    extracts only messages sent by the user. Returns deduplicated prompts.
    If the DB or table is missing, returns an empty list instead of raising.
    """
    if not os.path.exists(db_path):
        return []

    try:
        # Open read-only to avoid locking active IDE DBs
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()

        # Check for cursorDiskKV table
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", ("cursorDiskKV",))
        if not cur.fetchone():
            conn.close()
            return []

        # Query only keys matching 'bubbleId:%' pattern which contain user chat bubbles
        cur.execute(
            "SELECT value FROM cursorDiskKV WHERE key LIKE 'bubbleId:%'"
        )
        rows = cur.fetchall()
        conn.close()

        prompts = []
        for row in rows:
            if not row or not row[0]:
                continue
            try:
                # Parse JSON and extract user messages
                data = json.loads(row[0])
                # Check if message was sent by user
                if data.get("sender") == "user" or data.get("role") == "user":
                    prompt_text = data.get("text")
                    if prompt_text:
                        prompts.append(prompt_text)
            except (json.JSONDecodeError, AttributeError):
                # Skip rows that are not valid JSON or don't have expected structure
                continue

        return _dedupe_preserve_order(prompts)
    except Exception:
        return []


async def extract_cursor_prompts(db_path: str) -> List[str]:
    """Async wrapper to extract prompts from a DB path using a thread."""
    return await asyncio.to_thread(_extract_cursor_prompts_sync, db_path)


async def query_local_ide_databases() -> List[str]:
    """Scan common locations for `state.vscdb`-style files and extract prompts.

    This is a best-effort local scanner; it returns a deduplicated list of
    recent prompts found across discovered DBs.
    """
    candidates: List[str] = []
    home = os.path.expanduser("~")
    # Detect platform and add common locations
    platform = sys.platform
    if platform.startswith("win"):
        appdata = os.environ.get("APPDATA") or os.path.expandvars(r"%APPDATA%")
        if appdata:
            candidates.append(os.path.join(appdata, "Code", "User", "globalStorage", "state.vscdb"))
            candidates.append(os.path.join(appdata, "Cursor", "User", "globalStorage", "state.vscdb"))
            candidates.append(os.path.join(appdata, "Windsurf", "User", "globalStorage", "state.vscdb"))
    else:
        # Unix-like
        candidates.append(os.path.join(home, ".config", "Code", "User", "globalStorage", "state.vscdb"))
        candidates.append(os.path.join(home, ".cursor", "state.vscdb"))

    all_prompts: List[str] = []
    # Run extraction in parallel using asyncio.gather
    tasks = []
    for c in candidates:
        if os.path.exists(c):
            tasks.append(extract_cursor_prompts(c))

    if tasks:
        results = await asyncio.gather(*tasks)
        for r in results:
            all_prompts.extend(r)

    return _dedupe_preserve_order(all_prompts)
