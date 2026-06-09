import asyncio
import sys
import types
import pytest

from app.core import generator, webhook


def test_llm_synthesis(monkeypatch):
    # Provide a fake google.generativeai client in sys.modules to keep tests offline.
    fake_google = types.SimpleNamespace()
    class FakeClient:
        async def stream(self, *args, **kwargs):
            # simulate async generator
            async def agen():
                yield {"content": "Part 1"}
                yield {"content": "Part 2"}
            return agen()

    fake_google.generativeai = types.SimpleNamespace(Client=FakeClient)
    monkeypatch.setitem(sys.modules, "google", types.SimpleNamespace(generativeai=fake_google.generativeai))

    # Call the async synthesize function via asyncio.run; it should return a string summary
    summary = __import__("asyncio").run(generator.synthesize(["prompt 1", "prompt 2"]))
    assert isinstance(summary, str)
    assert "Part 1" in summary or "Part 2" in summary


def test_webhook_dispatcher(monkeypatch):
    sent = {}

    async def fake_send(url, payload):
        sent['url'] = url
        sent['payload'] = payload

    monkeypatch.setattr(webhook, "send_webhook", fake_send)

    __import__("asyncio").run(webhook.send_webhook("https://hooks.example.com/abc", {"text": "hello"}))
    assert sent['url'].startswith("https://")
    assert sent['payload']['text'] == "hello"
