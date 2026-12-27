"""Keep dialogue text in real French and away from banned forms."""

import re
import unicodedata

from welcomebot.language_rule import LanguageRule
from welcomebot.language_rules import LanguageRules
from welcomebot.parsed_step import ParsedStep
from welcomebot.tu_agreement import find_tu_misses


class LanguageGuard:
    """Prompt text plus a scan of the question and the choice labels."""

    def __init__(self, rules: LanguageRules) -> None:
        self._rules = rules
        self._patterns = [_pattern(rule) for rule in rules.avoid]

    def prompt_text(self) -> str:
        """Build the system-prompt guardrail from the editable word list."""
        lines = [
            "Langue : tu écris uniquement en français réel, avec des mots qui existent.",
            "Tu n'inventes aucun verbe ni aucun nom. Tu n'utilises pas d'anglais s'il existe un mot français.",
            "Tu évites les mots vagues. Tu nommes la chose, l'activité ou l'idée.",
            "Accords : chaque verbe s'accorde avec son sujet. Avec « tu », le présent prend un s : tu décores, tu aimes, tu joues, tu construis, tu choisis.",
            "N'écris jamais « tu décore », « tu aime » ou « tu joue ». Relis chaque phrase avant de répondre.",
            "Les adjectifs s'accordent aussi : une maison décorée, des objets rangés.",
            "Mots et tournures interdits, avec la forme à préférer :",
        ]
        for rule in self._rules.avoid:
            lines.append(f"- {rule.banned} → {rule.prefer}")
        return "\n".join(lines)

    def hits_in(self, step: ParsedStep) -> list[str]:
        """Return the banned forms found in the prompt or the choice labels."""
        chunks = [step.prompt]
        chunks.extend(choice.label for choice in step.choices)
        text = " ".join(chunks)
        folded = _fold(text)
        hits: list[str] = []
        for rule, pattern in zip(self._rules.avoid, self._patterns, strict=True):
            if pattern.search(folded) and rule.banned not in hits:
                hits.append(rule.banned)
        hits.extend(find_tu_misses(text))
        return hits


def _pattern(rule: LanguageRule) -> re.Pattern[str]:
    banned = re.escape(_fold(rule.banned))
    if " " in rule.banned.strip():
        return re.compile(banned)
    return re.compile(rf"\b{banned}\b")


def _fold(text: str) -> str:
    lowered = text.casefold()
    decomposed = unicodedata.normalize("NFD", lowered)
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
