"""Read a /health payload for Basalt or the MaixCAM2 camera server."""

import httpx

from welcomebot.health_parser import parse_health
from welcomebot.llm_headers import llm_headers
from welcomebot.llm_http_error import as_llm_error
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_urls import health_url
from welcomebot.model_load_state import ModelLoadState


class HealthCatalog:
    """Turn a shared /health JSON body into the load state."""

    def __init__(self, settings: LlmSettings, http: httpx.AsyncClient) -> None:
        self._settings = settings
        self._http = http

    async def read_state(self, model_id: str) -> ModelLoadState:
        """GET /health and map it onto found, loaded, and context."""
        try:
            response = await self._http.get(
                health_url(self._settings.base_url),
                headers=llm_headers(self._settings.api_key),
            )
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise as_llm_error(error) from error
        return parse_health(response.text, model_id)
