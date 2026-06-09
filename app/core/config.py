"""Configuration settings helper

Simple loader that reads webhook URLs and potential LLM API keys from
environment variables. Kept intentionally light-weight for tests.
"""
from typing import Optional
import os


class Settings:
    def __init__(self) -> None:
        self.slack_webhook: Optional[str] = os.environ.get("SLACK_WEBHOOK")
        self.discord_webhook: Optional[str] = os.environ.get("DISCORD_WEBHOOK")
        self.gemini_api_key: Optional[str] = os.environ.get("GEMINI_API_KEY")
        self.litellm_api_key: Optional[str] = os.environ.get("LITELLM_API_KEY")


def load_settings() -> Settings:
    return Settings()
