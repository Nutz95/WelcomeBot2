"""LM Studio session: shared chat plus native load and unload."""

import json

import httpx

from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_headers import llm_headers
from welcomebot.llm_http_error import as_llm_error
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_urls import (
    model_load_url,
    model_unload_url,
    models_v1_url,
    native_models_url,
)
from welcomebot.model_load_parser import parse_model_load_plan
from welcomebot.model_load_plan import ModelLoadPlan
from welcomebot.openai_chat_client import OpenAiChatClient


class LmStudioClient(OpenAiChatClient):
    """Unload a mismatched model, then keep the configured one loaded."""

    def __init__(
        self,
        settings: LlmSettings,
        runtime: LlmRuntimeExpectations,
        http: httpx.AsyncClient,
    ) -> None:
        super().__init__(settings, runtime, http)
        self._aligned = False

    async def ensure_loaded(self) -> None:
        """Unload a wrong model and load the configured one. Once per process."""
        if self._aligned:
            return
        try:
            payload = await self._model_list()
            plan = parse_model_load_plan(
                payload,
                self._settings.model,
                self._runtime.context_tokens,
            )
            if plan.already_ready:
                kiosk_event(f"modele deja charge: {self._settings.model}")
            else:
                await self._swap_model(plan)
        except httpx.HTTPError as error:
            raise as_llm_error(error) from error
        self._aligned = True

    async def fetch_models(self) -> str:
        """GET the native model list."""
        try:
            response = await self._http.get(
                native_models_url(self._settings.base_url),
                headers=llm_headers(self._settings.api_key),
            )
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise as_llm_error(error) from error
        return response.text

    async def _model_list(self) -> str:
        try:
            return await self._get(models_v1_url(self._settings.base_url))
        except httpx.HTTPError:
            return await self._get(native_models_url(self._settings.base_url))

    async def _swap_model(self, plan: ModelLoadPlan) -> None:
        for instance_id in plan.unload_ids:
            await self._unload(instance_id)
        await self._send(
            model_load_url(self._settings.base_url),
            json.dumps(
                {
                    "model": self._settings.model,
                    "context_length": self._runtime.context_tokens,
                }
            ),
        )
        kiosk_event(
            f"modele charge: {self._settings.model} contexte {self._runtime.context_tokens}"
        )

    async def _unload(self, instance_id: str) -> None:
        await self._send(
            model_unload_url(self._settings.base_url),
            json.dumps({"instance_id": instance_id}),
        )
        kiosk_event(f"modele decharge: {instance_id}")

    async def _get(self, url: str) -> str:
        response = await self._http.get(url, headers=llm_headers(self._settings.api_key))
        response.raise_for_status()
        return response.text

    async def _send(self, url: str, body: str) -> None:
        response = await self._http.post(
            url,
            headers=llm_headers(self._settings.api_key),
            content=body,
        )
        response.raise_for_status()
