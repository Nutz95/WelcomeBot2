"""One process group watched in host metrics."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WatchedProcessGroup:
    """Display name and cmdline needles for one metrics bucket."""

    name: str
    needles: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "needles", list(self.needles))
