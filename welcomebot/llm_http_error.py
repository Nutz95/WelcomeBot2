"""Map httpx failures onto WelcomeBot LLM errors."""

import httpx

from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_timeout import LlmTimeout


def as_llm_error(error: httpx.HTTPError) -> LlmTimeout | LlmResponseError:
    """Keep timeouts distinct from HTTP and transport failures."""
    if isinstance(error, httpx.TimeoutException):
        return LlmTimeout(type(error).__name__)
    if isinstance(error, httpx.HTTPStatusError):
        return LlmResponseError(f"HTTP {error.response.status_code}")
    return LlmResponseError(type(error).__name__)
