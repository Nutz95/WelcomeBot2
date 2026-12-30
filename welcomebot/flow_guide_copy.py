"""Guide-pick screen copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowGuideCopy:
    """Eyebrow, title, and hints shown while choosing a guide."""

    eyebrow: str
    title: str
    hints: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "hints", list(self.hints))
