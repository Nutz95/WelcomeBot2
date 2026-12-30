"""Startup keeps retrying the LLM until the salon can open."""

import asyncio
import json
import time
from dataclasses import replace

from tests.fakes.fake_llm_client import FakeLlmClient
from tests.fakes.fake_llm_health import FakeLlmHealth
from tests.wire_test_dialogue import build_test_session, wire_test_dialogue
from welcomebot.flow_loader import load_flow
from welcomebot.flow_settings import FlowSettings
from welcomebot.kiosk_boot import boot_kiosk
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.llm_health_snapshot import LlmHealthSnapshot
from welcomebot.llm_lamp import LlmLamp
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.prompt_book import PromptBook
from welcomebot.repo_paths import config_path
from welcomebot.stand_catalog_text import stands_for_prompt
from welcomebot.stand_profiler import StandProfiler
from welcomebot.stands_loader import load_stands


def test_boot_retries_until_the_server_answers() -> None:
    asyncio.run(_boot_after_two_misses())


def test_boot_stops_when_the_strategy_is_not_json() -> None:
    asyncio.run(_boot_stops_on_bad_strategy())


async def _boot_after_two_misses() -> None:
    flow, dialogue, profiler, client = _boot_parts(
        FakeLlmClient(['{"briefing":"stands prets"}'], load_faults=2),
        FakeLlmHealth(
            LlmHealthSnapshot(lamp=LlmLamp.off, server_up=False, detail="Serveur injoignable")
        ),
    )
    task = asyncio.create_task(boot_kiosk(client, profiler, dialogue, flow.timing.setup_retry_sec))
    await _wait_for_phase(dialogue, "preparing", "Nouvelle tentative")
    waiting = json.loads((await dialogue.snapshot()).to_json())
    assert waiting["phase"] == "preparing"
    assert waiting["hints"] == [flow.setup.retry_hint]
    await asyncio.wait_for(task, timeout=2)
    opened = json.loads((await dialogue.snapshot()).to_json())
    assert opened["phase"] == "guide"
    assert client.load_calls == 3
    assert len(client.calls) == 1


async def _boot_stops_on_bad_strategy() -> None:
    flow, dialogue, profiler, client = _boot_parts(
        FakeLlmClient(["{}"]),
        FakeLlmHealth(LlmHealthSnapshot(lamp=LlmLamp.ok, server_up=True, detail="Connecté")),
    )
    await asyncio.wait_for(
        boot_kiosk(client, profiler, dialogue, flow.timing.setup_retry_sec),
        timeout=2,
    )
    stopped = json.loads((await dialogue.snapshot()).to_json())
    assert stopped["phase"] == "preparing"
    assert stopped["hints"] == [flow.setup.error_hint]
    assert client.load_calls == 1
    assert len(client.calls) == 1


def _boot_parts(
    client: FakeLlmClient,
    health: FakeLlmHealth,
) -> tuple[FlowSettings, KioskDialogue, StandProfiler, FakeLlmClient]:
    loaded = load_flow(config_path("flow.yaml"))
    flow = replace(loaded, timing=replace(loaded.timing, setup_retry_sec=0.05))
    stands = load_stands(config_path("stands.yaml"))
    session = build_test_session(
        flow,
        rng_seed=2,
        stand_indexes={stand.index for stand in stands},
    )
    session.begin_setup()
    dialogue = wire_test_dialogue(session, flow, client, health)
    profiler = StandProfiler(
        client,
        load_llm_runtime(config_path("llm/runtime.yaml")),
        PromptBook(config_path("prompts")),
        config_path("llm/profile_schema.json").read_text(encoding="utf-8"),
        stands_for_prompt(stands),
    )
    return flow, dialogue, profiler, client


async def _wait_for_phase(dialogue: KioskDialogue, phase: str, hint_part: str) -> None:
    deadline = time.monotonic() + 1.5
    while time.monotonic() < deadline:
        shown = json.loads((await dialogue.snapshot()).to_json())
        hints = shown["hints"]
        if shown["phase"] == phase and hints and hint_part in hints[0]:
            return
        await asyncio.sleep(0.01)
    raise AssertionError("setup retry screen did not appear")
