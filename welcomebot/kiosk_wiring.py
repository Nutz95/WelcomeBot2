"""Composition root for the kiosk dialogue and the selected LLM backend."""

import random

from welcomebot.dialogue_session import DialogueSession
from welcomebot.flow_loader import load_flow
from welcomebot.guide_draw import GuideDraw
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.kiosk_resources import KioskResources
from welcomebot.language_guard import LanguageGuard
from welcomebot.language_loader import load_language_rules
from welcomebot.llm_runtime_env import apply_runtime_env
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_stack_factory import open_llm_stack
from welcomebot.guides_loader import load_guides
from welcomebot.prompt_book import PromptBook
from welcomebot.prompt_profile import load_prompt_profile
from welcomebot.repo_paths import config_path, guides_dir, prompts_dir
from welcomebot.stand_catalog_text import stands_by_index, stands_for_prompt
from welcomebot.step_json_parser import check_schema_contract
from welcomebot.stand_profiler import StandProfiler
from welcomebot.stands_loader import load_stands


def open_kiosk() -> KioskResources:
    """Wire files, the selected LLM backend, and one visitor session."""
    flow = load_flow(config_path("flow.yaml"))
    runtime = apply_runtime_env(load_llm_runtime(config_path("llm/runtime.yaml")))
    llm = LlmSettings.from_env()
    stands = load_stands(config_path("stands.yaml"))
    loaded = load_guides(guides_dir())
    personas = loaded.personas
    motions = loaded.motions
    prompts = PromptBook(prompts_dir())
    schema_text = config_path("llm/response_schema.json").read_text(encoding="utf-8")
    check_schema_contract(schema_text, max_choices=flow.choices.slots - 1)
    probe_schema = config_path("llm/probe_schema.json").read_text(encoding="utf-8")
    profile_schema = config_path("llm/profile_schema.json").read_text(encoding="utf-8")
    stack = open_llm_stack(
        llm,
        runtime,
        flow,
        prompts.render("probe_system.md", {}),
        prompts.render("probe_user.md", {}),
        probe_schema,
    )
    profile = load_prompt_profile()
    stands_text = stands_for_prompt(stands, profile.compact_stands)
    session = DialogueSession(
        flow,
        GuideDraw(personas, random.Random()),
        {stand.index for stand in stands},
    )
    session.begin_setup()
    dialogue = KioskDialogue(
        session=session,
        flow=flow,
        runtime=runtime,
        prompts=prompts,
        schema_text=schema_text,
        stands_text=stands_text,
        stands_by_index=stands_by_index(stands),
        client=stack.client,
        health=stack.health,
        language=LanguageGuard(load_language_rules(config_path("language.yaml"))),
        profile=profile,
    )
    profiler = StandProfiler(stack.client, runtime, prompts, profile_schema, stands_text)
    return KioskResources(
        dialogue=dialogue,
        health=stack.health,
        client=stack.client,
        profiler=profiler,
        flow=flow,
        motions=motions,
        stand_count=len(stands),
        persona_count=len(personas),
    )
