"""One camera generation result."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GeneratedReply:
    """Assistant text plus an OpenAI-style finish reason."""

    text: str
    finish_reason: str
