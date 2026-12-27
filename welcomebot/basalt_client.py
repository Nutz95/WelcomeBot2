"""Basalt session: shared chat, wait until serve has loaded the pack."""

import asyncio
import time

import httpx

from welcomebot.basalt_catalog import BasaltCatalog
from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.llm_settings import LlmSettings
from welcomebot.openai_chat_client import OpenAiChatClient


class BasaltClient(OpenAiChatClient):
    """The pack is loaded by basalt serve, not by this process."""

    def __init__(
        self,
        settings: LlmSettings,
        runtime: LlmRuntimeExpectations,
        http: httpx.AsyncClient,
        catalog: BasaltCatalog,
    ) -> None:
        super().__init__(settings, runtime, http)
        self._catalog = catalog
        self._aligned = False

    async def ensure_loaded(self) -> None:
        """Wait until Basalt reports the configured alias loaded. Once per process."""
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
                raise LlmResponseError("basalt model is not loaded")
            await asyncio.sleep(1)
