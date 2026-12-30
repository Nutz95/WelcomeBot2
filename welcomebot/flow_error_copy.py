"""Model-error screen copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowErrorCopy:
    """Title and hint when the guide cannot answer."""

    title: str
    hint: str
