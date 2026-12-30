"""Arm-angle sectors for the left-facing choice gauge."""

from welcomebot.sector_span import SectorSpan

HORIZON_LIMIT_DEG = 90.0
VALID_HALF_DEG = 60.0
PARK_ANGLE_DEG = -75.0


def zone_for_angle(angle_deg: float, count: int) -> int:
    """Return the 1-based zone, or 0 when the arm sits in a rest cap."""
    if count < 2:
        return 0
    if angle_deg > VALID_HALF_DEG or angle_deg < -VALID_HALF_DEG:
        return 0
    span = (VALID_HALF_DEG * 2) / count
    from_top = VALID_HALF_DEG - angle_deg
    index = int(from_top / span)
    if index >= count:
        index = count - 1
    if index < 0:
        index = 0
    return index + 1


def sector_mid_angle(zone: int, count: int) -> float:
    """Mid-sector angle for a 1-based zone."""
    span = (VALID_HALF_DEG * 2) / count
    return VALID_HALF_DEG - (zone - 0.5) * span


def sector_edges(zone: int, count: int) -> SectorSpan:
    """Upper and lower edges of a 1-based zone."""
    span = (VALID_HALF_DEG * 2) / count
    start = VALID_HALF_DEG - (zone - 1) * span
    return SectorSpan(start=start, end=start - span)
