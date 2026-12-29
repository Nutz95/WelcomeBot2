"""One OpenAI chat turn extracted from a WelcomeBot request."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChatTurn:
    """System prompt, user prompt, and schema text for one chat."""

    system: str
    user: str
    schema_text: str
