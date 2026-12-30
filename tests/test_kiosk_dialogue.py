"""The kiosk asks the model, then shows the parsed step and finish pins."""

import asyncio
import json
import time
from dataclasses import replace

from tests.fakes.fake_llm_client import FakeLlmClient
from tests.fakes.fake_llm_health import FakeLlmHealth
from tests.wire_test_dialogue import build_test_session, wire_test_dialogue
from welcomebot.flow_loader import load_flow
from welcomebot.flow_settings import FlowSettings
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.llm_health_snapshot import LlmHealthSnapshot
from welcomebot.llm_lamp import LlmLamp
from welcomebot.repo_paths import config_path
from welcomebot.stands_loader import load_stands


def test_choice_runs_the_model_and_publishes_the_question() -> None:
    asyncio.run(_ask_one_question())


def test_finish_publishes_advice_and_map_pins() -> None:
    asyncio.run(_finish_with_pins())


def test_thinking_stays_up_for_the_minimum_read_time() -> None:
    asyncio.run(_hold_thinking_for_minimum())


def test_banned_word_is_rewritten_before_the_question_is_shown() -> None:
    asyncio.run(_rewrite_banned_word())


async def _ask_one_question() -> None:
    dialogue, flow, client = _dialogue([
        '{"kind":"ask","prompt":"Tu aimes quoi ?","choices":['
        '{"id":"feu","label":"Le feu"},'
        '{"id":"code","label":"Le code"},'
        '{"id":"route","label":"La route"}'
        '],"stand_indexes":[]}'
    ])
    waiting = json.loads((await dialogue.choose(1)).to_json())
    assert waiting["phase"] == "thinking"
    assert waiting["lamp"] == "busy"
    await dialogue.wait_for_model()
    shown = json.loads((await dialogue.snapshot()).to_json())
    assert shown["phase"] == "ask"
    assert shown["title"] == "Tu aimes quoi ?"
    assert shown["choices"][-1]["label"] == flow.choices.reset.label
    assert shown["choices"][-1]["kind"] == "reset"
    assert "guide" in client.calls[0]


async def _finish_with_pins() -> None:
    dialogue, flow, _client = _dialogue([
        '{"kind":"finish","prompt":"Va voir la cuisine.","choices":[],"stand_indexes":[0]}'
    ])
    await dialogue.choose(1)
    await dialogue.wait_for_model()
    shown = json.loads((await dialogue.snapshot()).to_json())
    stands = load_stands(config_path("stands.yaml"))
    assert shown["phase"] == "finish"
    assert shown["advice"] == "Va voir la cuisine."
    assert shown["timeout_kind"] == "reading"
    assert shown["stand_pins"][0]["index"] == stands[0].index
    assert shown["stand_pins"][0]["title"] == stands[0].title
    assert shown["choices"][-1]["label"] == "On recommence"
    assert shown["choices"][-1]["zone"] == flow.choices.slots


async def _rewrite_banned_word() -> None:
    dirty = (
        '{"kind":"ask","prompt":"Tu explores des worlds ?","choices":['
        '{"id":"feu","label":"Le feu"},'
        '{"id":"code","label":"Le code"},'
        '{"id":"route","label":"La route"}'
        '],"stand_indexes":[]}'
    )
    clean = (
        '{"kind":"ask","prompt":"Tu explores des mondes ?","choices":['
        '{"id":"feu","label":"Le feu"},'
        '{"id":"code","label":"Le code"},'
        '{"id":"route","label":"La route"}'
        '],"stand_indexes":[]}'
    )
    dialogue, _flow, client = _dialogue([dirty, clean])
    await dialogue.choose(1)
    await dialogue.wait_for_model()
    shown = json.loads((await dialogue.snapshot()).to_json())
    assert shown["phase"] == "ask"
    assert shown["title"] == "Tu explores des mondes ?"
    assert len(client.calls) == 2
    assert "worlds" in client.calls[1]


async def _hold_thinking_for_minimum() -> None:
    dialogue, _flow, _client = _dialogue(
        [
            '{"kind":"ask","prompt":"Tu aimes quoi ?","choices":['
            '{"id":"feu","label":"Le feu"},'
            '{"id":"code","label":"Le code"},'
            '{"id":"route","label":"La route"}'
            '],"stand_indexes":[]}'
        ],
        thinking_min_sec=0.25,
    )
    started = time.monotonic()
    waiting = json.loads((await dialogue.choose(1)).to_json())
    assert waiting["phase"] == "thinking"
    await dialogue.wait_for_model()
    assert time.monotonic() - started >= 0.25
    shown = json.loads((await dialogue.snapshot()).to_json())
    assert shown["phase"] == "ask"


def _dialogue(
    replies: list[str],
    thinking_min_sec: float = 0,
) -> tuple[KioskDialogue, FlowSettings, FakeLlmClient]:
    loaded = load_flow(config_path("flow.yaml"))
    flow = replace(loaded, timing=replace(loaded.timing, thinking_min_sec=thinking_min_sec))
    stands = load_stands(config_path("stands.yaml"))
    session = build_test_session(
        flow,
        rng_seed=2,
        stand_indexes={stand.index for stand in stands},
    )
    session.start(time.monotonic())
    client = FakeLlmClient(replies)
    dialogue = wire_test_dialogue(session, flow, client, FakeLlmHealth(_healthy()))
    return dialogue, flow, client


def _healthy() -> LlmHealthSnapshot:
    return LlmHealthSnapshot(
        lamp=LlmLamp.ok,
        server_up=True,
        detail="Connecté",
    )