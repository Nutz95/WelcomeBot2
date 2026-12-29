"""Optional WELCOMEBOT_LLM_* overrides for context, budgets, and timeouts."""

from dataclasses import replace
import os

from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.reasoning_effort import checked_effort


def apply_runtime_env(runtime: LlmRuntimeExpectations) -> LlmRuntimeExpectations:
    """Apply overlay budgets, timeouts, and reasoning efforts when they are set."""
    updated = replace(
        runtime,
        reasoning_effort=_effort_env(
            "WELCOMEBOT_LLM_REASONING_EFFORT",
            runtime.reasoning_effort,
        ),
        profile_reasoning_effort=_effort_env(
            "WELCOMEBOT_LLM_PROFILE_REASONING_EFFORT",
            runtime.profile_reasoning_effort,
        ),
        context_tokens=_int_env("WELCOMEBOT_LLM_CONTEXT_TOKENS", runtime.context_tokens),
        chat_max_tokens=_int_env("WELCOMEBOT_LLM_CHAT_MAX_TOKENS", runtime.chat_max_tokens),
        profile_max_tokens=_int_env(
            "WELCOMEBOT_LLM_PROFILE_MAX_TOKENS",
            runtime.profile_max_tokens,
        ),
        profile_token_step=_int_env(
            "WELCOMEBOT_LLM_PROFILE_TOKEN_STEP",
            runtime.profile_token_step,
        ),
        profile_token_cap=_int_env("WELCOMEBOT_LLM_PROFILE_TOKEN_CAP", runtime.profile_token_cap),
        request_timeout_sec=_float_env(
            "WELCOMEBOT_LLM_REQUEST_TIMEOUT_SEC",
            runtime.request_timeout_sec,
        ),
        profile_request_timeout_sec=_float_env(
            "WELCOMEBOT_LLM_PROFILE_REQUEST_TIMEOUT_SEC",
            runtime.profile_request_timeout_sec,
        ),
        connect_timeout_sec=_float_env(
            "WELCOMEBOT_LLM_CONNECT_TIMEOUT_SEC",
            runtime.connect_timeout_sec,
        ),
    )
    if updated.context_tokens < 1024:
        raise ValueError("context_tokens is too small")
    if updated.profile_token_step < 1 or updated.profile_token_cap < updated.profile_max_tokens:
        raise ValueError("profile token budget is inconsistent")
    return updated


def _effort_env(name: str, fallback: str) -> str:
    raw = os.environ.get(name, "").strip().lower()
    if raw == "":
        return fallback
    return checked_effort(raw, name)


def _int_env(name: str, fallback: int) -> int:
    raw = os.environ.get(name, "").strip()
    if raw == "":
        return fallback
    return int(raw)


def _float_env(name: str, fallback: float) -> float:
    raw = os.environ.get(name, "").strip()
    if raw == "":
        return fallback
    return float(raw)
