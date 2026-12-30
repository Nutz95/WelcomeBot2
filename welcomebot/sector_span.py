"""Upper and lower edges of one gauge sector, in degrees."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SectorSpan:
    """Start is the upper edge. Angles are positive upward."""

    start: float
    end: float
