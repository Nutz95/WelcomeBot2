"""Wired LLM session and health loop for one backend."""

from dataclasses import dataclass

from welcomebot.llm_health import LlmHealth
from welcomebot.llm_session import LlmSession


@dataclass(frozen=True)
class LlmStack:
    """Client used by the dialogue, plus the health poller."""

    client: LlmSession
    health: LlmHealth
