"""Port for chat, startup load, and shutdown of one LLM backend."""

from typing import Protocol

from welcomebot.llm_completer import LlmCompleter


class LlmSession(LlmCompleter, Protocol):
    """Completions plus the process-level load and close hooks."""

    async def ensure_loaded(self) -> None:
        """Make the configured model ready. Once per process."""

    def busy(self) -> bool:
        """True while a chat request is still open."""

    async def aclose(self) -> None:
        """Release the HTTP client."""
