"""One pose bone between two COCO landmark indexes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BoneLink:
    """Start and end landmark indexes."""

    start: int
    end: int
