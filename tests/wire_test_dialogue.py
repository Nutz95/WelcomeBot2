"""Shared kiosk dialogue wiring for unit tests."""

import random

from tests.fakes.fake_llm_client import FakeLlmClient
from welcomebot.dialogue_session import DialogueSession
from welcomebot.flow_settings import FlowSettings
from welcomebot.guide_draw import GuideDraw
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.language_guard import LanguageGuard
from welcomebot.language_loader import load_language_rules
from welcomebot.llm_health_source import LlmHealthSource
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.persona_pair import PersonaPair
from welcomebot.prompt_book import PromptBook
from welcomebot.prompt_profile import PromptProfile
from welcomebot.repo_paths import config_path
from welcomebot.stand_catalog_text import stands_by_index, stands_for_prompt
from welcomebot.stands_loader import load_stands

TEST_PERSONAS = [
    PersonaPair(id="a", alias="Guide A", avatar_label="A", avatar_asset="a.svg", voice="voix a", motion="a"),
    PersonaPair(id="b", alias="Guide B", avatar_label="B", avatar_asset="b.svg", voice="voix b", motion="b"),
    PersonaPair(id="c", alias="Guide C", avatar_label="C", avatar_asset="c.svg", voice="voix c", motion="c"),
]


def build_test_session(flow: FlowSettings, *, rng_seed: int, stand_indexes: set[int]) -> DialogueSession:
    """Build a dialogue session with the shared test guides."""
    return DialogueSession(flow, GuideDraw(TEST_PERSONAS, random.Random(rng_seed)), stand_indexes)


def wire_test_dialogue(
    session: DialogueSession,
    flow: FlowSettings,
    client: FakeLlmClient,
    health: LlmHealthSource,
) -> KioskDialogue:
    """Attach prompts, stands, and the supplied fakes to one dialogue."""
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    stands = load_stands(config_path("stands.yaml"))
    return KioskDialogue(
        session=session,
        flow=flow,
        runtime=runtime,
        prompts=PromptBook(config_path("prompts")),
        schema_text=config_path("llm/response_schema.json").read_text(encoding="utf-8"),
        stands_text=stands_for_prompt(stands),
        stands_by_index=stands_by_index(stands),
        client=client,
        health=health,
        language=LanguageGuard(load_language_rules(config_path("language.yaml"))),
        profile=PromptProfile.standard(),
    )
