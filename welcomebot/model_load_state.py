"""Whether the configured model is loaded and at which context."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelLoadState:
    """Result of reading whether the configured model is loaded."""

    found: bool
    loaded: bool
    context_tokens: int
