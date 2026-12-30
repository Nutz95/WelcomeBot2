"""Finish-screen copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowFinishCopy:
    """Advice screen labels and the map caption."""

    eyebrow: str
    title: str
    reading_hint: str
    ready_hint: str
    map_label: str
