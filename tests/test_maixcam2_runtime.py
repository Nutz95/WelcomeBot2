"""MaixCAM2 overlay knobs and prompt folder."""

import pytest

from welcomebot.llm_runtime_env import apply_runtime_env
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.llm_settings import LlmSettings
from welcomebot.repo_paths import prompts_dir, repo_root


def test_maixcam2_backend_is_accepted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WELCOMEBOT_LLM_BACKEND", "maixcam2")
    monkeypatch.setenv("WELCOMEBOT_LLM_BASE_URL", "http://127.0.0.1:8001/v1")
    monkeypatch.setenv("WELCOMEBOT_LLM_MODEL", "qwen2.5-1.5b-ctx4096")
    settings = LlmSettings.from_env()
    assert settings.backend == "maixcam2"
    assert settings.model == "qwen2.5-1.5b-ctx4096"


def test_runtime_env_lowers_camera_budgets(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WELCOMEBOT_LLM_CONTEXT_TOKENS", "4095")
    monkeypatch.setenv("WELCOMEBOT_LLM_CHAT_MAX_TOKENS", "280")
    monkeypatch.setenv("WELCOMEBOT_LLM_REQUEST_TIMEOUT_SEC", "480")
    runtime = apply_runtime_env(load_llm_runtime(repo_root() / "config" / "llm" / "runtime.yaml"))
    assert runtime.context_tokens == 4095
    assert runtime.chat_max_tokens == 280
    assert runtime.request_timeout_sec == 480


def test_prompts_dir_reads_the_camera_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WELCOMEBOT_PROMPTS_DIR", "config/prompts_maixcam2")
    folder = prompts_dir()
    assert folder == repo_root() / "config" / "prompts_maixcam2"
    assert (folder / "system.md").is_file()


def test_compact_system_prompt_omits_the_full_schema() -> None:
    text = (repo_root() / "config" / "prompts_maixcam2" / "system.md").read_text(encoding="utf-8")
    assert "{{stands}}" in text
    assert "{{stand_briefing}}" in text
    assert "{{response_schema}}" not in text
