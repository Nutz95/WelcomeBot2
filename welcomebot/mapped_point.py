"""A point after mapping a physical pointer into logical pixels."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MappedPoint:
    """Logical x/y used for chip hit tests."""

    x: int
    y: int
