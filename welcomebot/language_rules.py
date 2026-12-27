"""Editable list of visitor-facing language rules."""

from dataclasses import dataclass

from welcomebot.language_rule import LanguageRule


@dataclass(frozen=True)
class LanguageRules:
    """Banned forms loaded from config/language.yaml."""

    avoid: list[LanguageRule]

    def __post_init__(self) -> None:
        object.__setattr__(self, "avoid", list(self.avoid))
