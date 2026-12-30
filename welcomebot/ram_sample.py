"""Used and total RAM in megabytes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RamSample:
    """Host memory usage."""

    used_mb: float
    total_mb: float
