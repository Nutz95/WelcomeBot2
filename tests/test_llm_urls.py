"""Shared root URL and backend-specific endpoints."""

from welcomebot.basalt_urls import basalt_health_url
from welcomebot.llm_urls import chat_completions_url, llm_root_url, native_models_url


def test_root_strips_v1() -> None:
    assert llm_root_url("http://127.0.0.1:8080/v1") == "http://127.0.0.1:8080"


def test_chat_and_health_share_the_same_root() -> None:
    base = "http://127.0.0.1:8080/v1"
    assert chat_completions_url(base) == "http://127.0.0.1:8080/v1/chat/completions"
    assert basalt_health_url(base) == "http://127.0.0.1:8080/health"
    assert native_models_url(base) == "http://127.0.0.1:8080/api/v0/models"
