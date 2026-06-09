"""Webhook dispatchers using httpx AsyncClient"""

from typing import Any, Dict, Optional
import httpx
import sys


async def send_webhook(url: str, payload: Dict[str, Any], timeout: Optional[float] = 10.0) -> bool:
    """Post `payload` as JSON to `url` using an async HTTP client.

    Returns True on success, False on failure. Errors are printed to stderr.
    """
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
        return True
    except httpx.HTTPStatusError as e:
        print(f"Webhook HTTP error: {e.response.status_code} when posting to {url}", file=sys.stderr)
        return False
    except httpx.RequestError as e:
        print(f"Webhook request error: {e} when posting to {url}", file=sys.stderr)
        return False


async def dispatch_standup(text: str, slack_url: Optional[str] = None, discord_url: Optional[str] = None) -> bool:
    """Format the text and send to configured webhook URLs.

    Returns True if all configured dispatches succeeded, False otherwise.
    """
    overall = True
    if slack_url:
        ok = await send_webhook(slack_url, {"text": text})
        overall = overall and ok
    if discord_url:
        ok = await send_webhook(discord_url, {"content": text})
        overall = overall and ok
    return overall

