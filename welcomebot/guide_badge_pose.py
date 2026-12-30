"""One animation sample for the guide badge."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GuideBadgePose:
    """Vertical bob, rotation, and squash for one guide frame."""

    bob: int
    angle: float
    scale_x: float
    scale_y: float
