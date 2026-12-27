"""The language guard loads the editable list and catches banned visitor text."""

from welcomebot.language_guard import LanguageGuard
from welcomebot.language_loader import load_language_rules
from welcomebot.parsed_choice import ParsedChoice
from welcomebot.parsed_step import ParsedStep
from welcomebot.repo_paths import config_path
from welcomebot.step_kind import StepKind


def test_shipped_language_list_covers_the_live_examples() -> None:
    rules = load_language_rules(config_path("language.yaml"))
    banned = {rule.banned for rule in rules.avoid}
    assert "chiant" in banned
    assert "truc" in banned
    assert "worlds" in banned
    assert "dégomber" in banned


def test_guard_finds_english_vague_and_invented_words() -> None:
    guard = LanguageGuard(load_language_rules(config_path("language.yaml")))
    step = ParsedStep(
        kind=StepKind.ask,
        prompt="Tu aimes degomber des enigmes dans des worlds, c'est un truc chiant ?",
        choices=[ParsedChoice(id="oui", label="Oui")],
        stand_indexes=[],
    )
    hits = guard.hits_in(step)
    assert "worlds" in hits
    assert "truc" in hits
    assert "chiant" in hits
    assert "dégomber" in hits
    assert "français réel" in guard.prompt_text()
    assert "tu décores" in guard.prompt_text()


def test_guard_finds_missing_s_after_tu() -> None:
    guard = LanguageGuard(load_language_rules(config_path("language.yaml")))
    step = ParsedStep(
        kind=StepKind.ask,
        prompt="Quand tu décore ta maison, tu aime surtout poser des meubles ?",
        choices=[ParsedChoice(id="oui", label="Oui")],
        stand_indexes=[],
    )
    hits = guard.hits_in(step)
    assert "tu decore" in hits
    assert "tu aime" in hits
    clean = ParsedStep(
        kind=StepKind.ask,
        prompt="Quand tu décores ta maison, tu aimes surtout poser des meubles ?",
        choices=[ParsedChoice(id="oui", label="Oui")],
        stand_indexes=[],
    )
    assert guard.hits_in(clean) == []
