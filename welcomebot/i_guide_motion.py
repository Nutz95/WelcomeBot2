"""One looping guide-badge animation."""

from typing import Protocol

from welcomebot.guide_badge_pose import GuideBadgePose


class IGuideMotion(Protocol):
    """Sample the bob, tilt, or squash at a phase in seconds."""

    def pose(self, phase: float) -> GuideBadgePose:
        """Return the pose for this instant."""
