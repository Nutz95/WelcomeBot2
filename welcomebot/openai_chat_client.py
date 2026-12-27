"""OpenAI-compatible structured chat shared by every WelcomeBot backend."""

import json

import httpx

from welcomebot.completion_reader import read_completion
from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_headers import llm_headers
from welcomebot.llm_http_error import as_llm_error
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_urls import chat_completions_url
from welcomebot.openai_chat_json import openai_chat_json


class OpenAiChatClient:
    """Post json_schema chats and keep the shared HTTP client alive."""

    def __init__(
        self,
        settings: LlmSettings,
        runtime: LlmRuntimeExpectations,
        http: httpx.AsyncClient,
    ) -> None:
        self._settings = settings
        self._runtime = runtime
        self._http = http
        self._busy = 0
        self._schemas: dict[str, dict[str, str]] = {}

    async def complete(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str = "",
        timeout_sec: float,
    ) -> LlmCompletion:
        """Post one chat and return assistant content plus finish reason."""
        self._busy += 1
        try:
            return await self._post_chat(
                system=system,
                user=user,
                schema_text=schema_text,
                schema_name=schema_name,
                max_tokens=max_tokens,
                reasoning_effort=reasoning_effort or self._runtime.reasoning_effort,
                timeout_sec=timeout_sec,
            )
        except httpx.HTTPError as error:
            raise as_llm_error(error) from error
        finally:
            self._busy -= 1

    def busy(self) -> bool:
        """True while a chat request is still open."""
        return self._busy > 0

    async def aclose(self) -> None:
        """Close the shared HTTP client."""
        await self._http.aclose()

    async def _post_chat(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str,
        timeout_sec: float,
    ) -> LlmCompletion:
        response = await self._http.post(
            chat_completions_url(self._settings.base_url),
            headers=llm_headers(self._settings.api_key),
            content=openai_chat_json(
                model=self._settings.model,
                system=system,
                user=user,
                schema=self._schema(schema_text),
                schema_name=schema_name,
                max_tokens=max_tokens,
                temperature=self._runtime.temperature,
                reasoning_effort=reasoning_effort,
            ),
            timeout=httpx.Timeout(timeout_sec, connect=self._runtime.connect_timeout_sec),
        )
        response.raise_for_status()
        return read_completion(response.text)

    def _schema(self, schema_text: str) -> dict[str, str]:
        cached = self._schemas.get(schema_text)
        if cached is not None:
            return cached
        parsed = json.loads(schema_text)
        if not isinstance(parsed, dict):
            raise ValueError("response schema must be a JSON object")
        self._schemas[schema_text] = parsed
        return parsed
