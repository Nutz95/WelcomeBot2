"""Look up a guide-badge motion by CSS key."""

from typing import Protocol

from welcomebot.guide_badge_pose import GuideBadgePose


class IGuideMotionCatalog(Protocol):
    """Motions loaded from the guide folders."""

    def pose(self, motion: str, phase: float) -> GuideBadgePose:
        """Return the pose for this CSS key."""
