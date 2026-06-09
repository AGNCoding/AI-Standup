"""Fallback connectors (clipboard, shell history) - placeholder"""

from typing import List
import os
import subprocess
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


def _parse_shell_history_sync() -> List[str]:
    home = os.path.expanduser("~")
    candidates = [os.path.join(home, ".zsh_history"), os.path.join(home, ".bash_history")]
    results = []
    prefixes = ("claude", "ollama", "gpt", "ai-standup")
    for path in candidates:
        try:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        line = line.strip()
                        for p in prefixes:
                            if line.startswith(p):
                                results.append(line)
        except Exception:
            continue
    return _dedupe_preserve_order(results)


async def parse_shell_history() -> List[str]:
    return await asyncio.to_thread(_parse_shell_history_sync)


async def get_clipboard_history() -> List[str]:
    """Attempt to get the current clipboard text (best-effort) asynchronously.

    Supports macOS, Linux (xclip/xsel), and Windows via PowerShell.
    """
    platform = sys.platform

    def _try_cmd(cmd: List[str]) -> str:
        try:
            res = subprocess.run(cmd, capture_output=True, text=True)
            return (getattr(res, "stdout", "") or "").strip()
        except Exception:
            return ""

    if platform == "darwin":
        text = await asyncio.to_thread(_try_cmd, ["pbpaste"])
        if text:
            return [text]

    if platform.startswith("win"):
        # Use PowerShell Get-Clipboard
        text = await asyncio.to_thread(_try_cmd, ["powershell.exe", "-NoProfile", "-Command", "Get-Clipboard"])
        if text:
            return [text]

    # Linux: try xclip then xsel
    text = await asyncio.to_thread(_try_cmd, ["xclip", "-selection", "clipboard", "-o"])
    if text:
        return [text]

    text = await asyncio.to_thread(_try_cmd, ["xsel", "--clipboard", "--output"])
    if text:
        return [text]

    return []

