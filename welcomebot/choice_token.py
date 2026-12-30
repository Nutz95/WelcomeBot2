"""Stable id and label for a reserved flow chip."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChoiceToken:
    """Reset or retry chip identity loaded from flow YAML."""

    id: str
    label: str
