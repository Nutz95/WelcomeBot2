"""Question screen copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowAskCopy:
    """Eyebrow and hints shown with each model question."""

    eyebrow: str
    hints: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "hints", list(self.hints))
