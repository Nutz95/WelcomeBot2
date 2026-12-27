"""Scripted catalog for health checks."""

from welcomebot.model_load_state import ModelLoadState


class FakeLlmCatalog:
    """Return a canned load state, or raise a canned transport error."""

    def __init__(
        self,
        state: ModelLoadState,
        error: BaseException | None = None,
    ) -> None:
        self._state = state
        self._error = error

    async def read_state(self, model_id: str) -> ModelLoadState:
        """Ignore the id and return the scripted state."""
        _ = model_id
        if self._error is not None:
            raise self._error
        return self._state
