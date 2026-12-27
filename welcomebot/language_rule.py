"""One banned visitor-facing form and the wording to use instead."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageRule:
    """A word or phrase the dialogue must not show, plus a French replacement."""

    banned: str
    prefer: str
