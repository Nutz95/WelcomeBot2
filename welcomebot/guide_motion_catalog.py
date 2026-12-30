"""Dictionary of guide-badge motions keyed by CSS class."""

from welcomebot.guide_badge_pose import GuideBadgePose
from welcomebot.i_guide_motion import IGuideMotion


class GuideMotionCatalog:
    """Resolve a motion object from the CSS key published with the guide."""

    def __init__(self, motions: dict[str, IGuideMotion]) -> None:
        self._motions = dict(motions)

    def pose(self, motion: str, phase: float) -> GuideBadgePose:
        """Return the pose for this CSS key. Unknown keys fail loudly."""
        chosen = self._motions.get(motion)
        if chosen is None:
            raise ValueError(f"unknown guide motion {motion!r}")
        return chosen.pose(phase)
