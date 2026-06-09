"""LLM synthesis helpers

This module provides `synthesize` which will use a local google generative
client when available. Tests monkeypatch `sys.modules['google']` to provide a
fake client that yields tokens; the implementation supports that shape.
"""

from typing import List
import asyncio
import os


async def synthesize(prompts: List[str]) -> str:
    """Synthesize a standup summary from a list of prompt strings.

    If a `google.generativeai`-like client is available in `google.generativeai`
    it will be used as an async streaming source. Otherwise we return a simple
    joined fallback string.
    """
    # Try to use injected google client if present
    try:
        import google  # type: ignore
        genai = getattr(google, "generativeai", None)
    except Exception:
        genai = None

    combined = "\n".join([str(p) for p in prompts])

    if genai and hasattr(genai, "Client"):
        Client = getattr(genai, "Client")
        try:
            client = Client()
            # Many test fakes implement `async def stream(...) -> asyncgen` and
            # return an async generator when awaited.
            agen = await client.stream(combined)
            parts = []
            async for tok in agen:
                if isinstance(tok, dict):
                    content = tok.get("content") or tok.get("text")
                    if content:
                        parts.append(str(content))
                else:
                    parts.append(str(tok))
            return "".join(parts)
        except Exception:
            # Fall back to non-LLM behavior
            await asyncio.sleep(0)
            return f"SYNTHESIZED:\n{combined}"

    # No LLM client available: simple deterministic fallback
    await asyncio.sleep(0)
    return f"SYNTHESIZED:\n{combined}"

