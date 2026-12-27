"""Health checks read the loaded model and survive bad probe text."""

import asyncio

from tests.fakes.fake_llm_catalog import FakeLlmCatalog
from tests.fakes.fake_llm_client import FakeLlmClient
from welcomebot.flow_loader import load_flow
from welcomebot.llm_health import LlmHealth
from welcomebot.llm_lamp import LlmLamp
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.model_load_state import ModelLoadState
from welcomebot.repo_paths import config_path


def _health(replies: list[str]) -> LlmHealth:
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    flow = load_flow(config_path("flow.yaml"))
    catalog = FakeLlmCatalog(
        ModelLoadState(found=True, loaded=True, context_tokens=64000)
    )
    return LlmHealth(
        FakeLlmClient(replies),
        catalog,
        runtime,
        flow,
        "guide",
        "system",
        "user",
        "{}",
    )


def test_health_ok_when_model_loaded_and_probe_answers_json() -> None:
    health = _health(['{"ok": true}'])
    asyncio.run(health.refresh())
    snap = health.snapshot()
    assert snap.lamp == LlmLamp.ok
    assert snap.server_up
    assert "64000" in snap.detail


def test_health_survives_garbage_probe_text() -> None:
    health = _health(["{garbage}"])
    asyncio.run(health.refresh())
    snap = health.snapshot()
    assert snap.lamp == LlmLamp.warn
    assert snap.server_up
    asyncio.run(health.refresh())
    assert health.snapshot().server_up
