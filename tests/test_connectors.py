import os
import sys
import json
import sqlite3
import subprocess
import tempfile
import pytest

from app.connectors import git_log, ide_db, fallback


def test_git_log(monkeypatch):
    class DummyCompleted:
        def __init__(self, stdout, returncode=0):
            self.stdout = stdout
            self.returncode = returncode

    def fake_run(cmd, cwd=None, capture_output=False, text=False, check=False):
        return DummyCompleted(stdout="abc123 Commit message 1\ndef456 Commit message 2\n")

    monkeypatch.setattr(subprocess, "run", fake_run)

    # Expect a list of commit lines to be returned (async)
    commits = __import__("asyncio").run(git_log.get_git_commits("/tmp/repo"))
    assert isinstance(commits, list)
    assert any("Commit message" in c for c in commits)


def test_ide_db(tmp_path):
    db_file = tmp_path / "state.vscdb"
    conn = sqlite3.connect(str(db_file))
    cur = conn.cursor()
    cur.execute("CREATE TABLE cursorDiskKV(key TEXT PRIMARY KEY, value TEXT)")
    
    # Insert valid user message with bubbleId:* key pattern
    user_message = json.dumps({"sender": "user", "text": "How to handle database connections in FastAPI"})
    cur.execute("INSERT INTO cursorDiskKV(key, value) VALUES(?, ?)", ("bubbleId:test-composer:test-bubble", user_message))
    
    # Insert another user message
    user_message_2 = json.dumps({"sender": "user", "text": "Explain async/await in Python"})
    cur.execute("INSERT INTO cursorDiskKV(key, value) VALUES(?, ?)", ("bubbleId:another:bubble-2", user_message_2))
    
    # Insert UI configuration key that should be filtered out
    ui_config = json.dumps({"layout": "split", "visible": True})
    cur.execute("INSERT INTO cursorDiskKV(key, value) VALUES(?, ?)", ("workbench.layout.config", ui_config))
    
    # Insert a non-user message that should be filtered out
    assistant_message = json.dumps({"sender": "assistant", "text": "Here is the answer..."})
    cur.execute("INSERT INTO cursorDiskKV(key, value) VALUES(?, ?)", ("bubbleId:test:response", assistant_message))
    
    conn.commit()
    conn.close()

    # Expect extracted prompts list containing only user messages (async)
    prompts = __import__("asyncio").run(ide_db.extract_cursor_prompts(str(db_file)))
    assert isinstance(prompts, list)
    assert len(prompts) == 2, f"Expected 2 user prompts, got {len(prompts)}: {prompts}"
    assert "How to handle database connections in FastAPI" in prompts
    assert "Explain async/await in Python" in prompts
    # Verify UI config is not included
    assert not any("layout" in p or "split" in p for p in prompts)


def test_clipboard_fallback(monkeypatch):
    async def fake_clip():
        return ["copied text 1", "copied text 2"]

    monkeypatch.setattr(fallback, "get_clipboard_history", fake_clip)
    history = __import__("asyncio").run(fallback.get_clipboard_history())
    assert isinstance(history, list)
    assert "copied text 1" in history
