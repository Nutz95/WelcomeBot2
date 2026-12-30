"""History panel copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowHistoryCopy:
    """Visitor history labels and the prompt placeholder."""

    empty: str
    label: str
    prompt_empty: str
