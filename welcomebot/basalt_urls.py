"""Basalt URL helpers from WELCOMEBOT_LLM_BASE_URL."""

from welcomebot.llm_urls import llm_root_url


def basalt_health_url(base_url: str) -> str:
    """Health endpoint that reports loaded weights and context."""
    return llm_root_url(base_url) + "/health"
