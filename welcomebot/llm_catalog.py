"""Port that reports whether the configured model is loaded."""

from typing import Protocol

from welcomebot.model_load_state import ModelLoadState


class LlmCatalog(Protocol):
    """Read the live load state of one model id."""

    async def read_state(self, model_id: str) -> ModelLoadState:
        """Return found, loaded, and context size for model_id."""
