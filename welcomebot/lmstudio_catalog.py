"""Read LM Studio's native model list for one configured id."""

from welcomebot.lmstudio_client import LmStudioClient
from welcomebot.model_load_parser import parse_model_load
from welcomebot.model_load_state import ModelLoadState


class LmStudioCatalog:
    """Adapt the LM Studio model list to the shared load state."""

    def __init__(self, client: LmStudioClient) -> None:
        self._client = client

    async def read_state(self, model_id: str) -> ModelLoadState:
        """Fetch the native list and find model_id."""
        payload = await self._client.fetch_models()
        return parse_model_load(payload, model_id)
