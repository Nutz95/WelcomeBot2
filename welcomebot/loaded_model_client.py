"""Wait until a remote OpenAI-compatible server has loaded the configured model."""

import asyncio
import time

import httpx

from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_catalog import LlmCatalog
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.llm_settings import LlmSettings
from welcomebot.openai_chat_client import OpenAiChatClient


class LoadedModelClient(OpenAiChatClient):
    """The pack is loaded by Basalt or the camera process, not by this host."""

    def __init__(
        self,
        settings: LlmSettings,
        runtime: LlmRuntimeExpectations,
        http: httpx.AsyncClient,
        catalog: LlmCatalog,
    ) -> None:
        super().__init__(settings, runtime, http)
        self._catalog = catalog
        self._aligned = False

    async def ensure_loaded(self) -> None:
        """Wait until /health reports the configured alias loaded. Once per process."""
        if self._aligned:
            return
        deadline = time.monotonic() + self._runtime.request_timeout_sec
        while True:
            state = await self._catalog.read_state(self._settings.model)
            if state.loaded and state.context_tokens >= self._runtime.context_tokens:
                kiosk_event(
                    f"modele deja charge: {self._settings.model} contexte {state.context_tokens}"
                )
                self._aligned = True
                return
            if time.monotonic() >= deadline:
                raise LlmResponseError(self._settings.backend + " model is not loaded")
            await asyncio.sleep(1)
