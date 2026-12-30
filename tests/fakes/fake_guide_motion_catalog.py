"""Motion catalog stand-in that always returns a still pose."""

from welcomebot.guide_badge_pose import GuideBadgePose


class FakeGuideMotionCatalog:
    """Keep painter tests independent from the shipped guide folders."""

    def pose(self, motion: str, phase: float) -> GuideBadgePose:
        """Return an unscaled upright pose."""
        return GuideBadgePose(0, 0.0, 1.0, 1.0)
