"""JSON summary of one simulated student visit."""

from dataclasses import dataclass
import json


@dataclass(frozen=True)
class JourneyReport:
    """Elapsed time, advice, history, and recommended stands."""

    base_url: str
    elapsed_sec: float
    advice: str
    history: list[str]
    stands: list[str]
    steps: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "history", list(self.history))
        object.__setattr__(self, "stands", list(self.stands))
        object.__setattr__(self, "steps", list(self.steps))

    def to_json(self) -> str:
        """Encode the visit summary."""
        return json.dumps(
            {
                "base_url": self.base_url,
                "elapsed_sec": self.elapsed_sec,
                "advice": self.advice,
                "history": self.history,
                "stands": self.stands,
                "steps": self.steps,
            },
            ensure_ascii=False,
            indent=2,
        )
