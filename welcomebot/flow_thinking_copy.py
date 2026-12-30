"""Thinking-screen copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowThinkingCopy:
    """Title and rotating hints while the model answers."""

    title: str
    hints: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "hints", list(self.hints))
