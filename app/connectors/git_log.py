"""Local git log connector (placeholder)

Functions here will discover and parse local git commits.
"""

from typing import List, Optional
import subprocess
import os
import asyncio


async def _run_subprocess(cmd: List[str], cwd: Optional[str] = None) -> str:
    """Run subprocess command in a thread and return stdout (text)."""
    def _run():
        try:
            result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
            return getattr(result, "stdout", "") or ""
        except Exception:
            return ""

    return await asyncio.to_thread(_run)


async def get_git_commits(repo_path: Optional[str]) -> List[str]:
    """Async wrapper to get git commit lines from a repository path."""
    repo = repo_path or os.getcwd()
    cmd = ["git", "log", "--all", "--pretty=format:%h %s"]
    out = await _run_subprocess(cmd, cwd=repo)
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    return lines


async def get_git_history(since_hours: int = 24, repo_path: Optional[str] = None) -> List[str]:
    """Return commits filtered by time and author for the current repo.

    Attempts to detect the local git user.email and filter by that author.
    Falls back to returning all commits if author detection fails.
    """
    repo = repo_path or os.getcwd()

    # attempt to read configured author email
    email = ""
    out = await _run_subprocess(["git", "config", "user.email"], cwd=repo)
    email = out.strip()

    cmd = ["git", "log", "--all", f"--since={since_hours} hours ago", "--oneline"]
    if email:
        cmd.extend(["--author", email])

    out = await _run_subprocess(cmd, cwd=repo)
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    return lines
