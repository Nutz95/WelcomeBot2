"""Prompt-shape knobs for the host or the compact camera overlay."""

from dataclasses import dataclass
import os

_COMPACT_BRIEFING_CHARS = 400
_COMPACT_FINISH_AFTER = 3


@dataclass(frozen=True)
class PromptProfile:
    """Stand line style, briefing clip, and optional forced finish turn."""

    compact_stands: bool
    briefing_max_chars: int
    finish_after_answers: int

    @staticmethod
    def standard() -> "PromptProfile":
        """Full stand lines, unclipped briefing, and no forced finish prompt."""
        return PromptProfile(
            compact_stands=False,
            briefing_max_chars=0,
            finish_after_answers=0,
        )


def load_prompt_profile() -> PromptProfile:
    """Read WELCOMEBOT_COMPACT_STANDS once at the composition root."""
    compact = os.environ.get("WELCOMEBOT_COMPACT_STANDS", "").strip() == "1"
    if not compact:
        return PromptProfile.standard()
    return PromptProfile(
        compact_stands=True,
        briefing_max_chars=_COMPACT_BRIEFING_CHARS,
        finish_after_answers=_COMPACT_FINISH_AFTER,
    )
