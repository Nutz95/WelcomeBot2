"""Chip counts and reserved choice tokens."""

from dataclasses import dataclass

from welcomebot.choice_token import ChoiceToken


@dataclass(frozen=True)
class FlowChoices:
    """How many chips the gauge offers, including the reset slot."""

    slots: int
    guides_offered: int
    max_label_chars: int
    reset: ChoiceToken
    retry: ChoiceToken
