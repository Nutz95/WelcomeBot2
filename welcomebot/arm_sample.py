"""Live arm angle used by the native gauge."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ArmSample:
    """Angle in degrees and whether the right arm is visible."""

    angle_deg: float
    visible: bool
