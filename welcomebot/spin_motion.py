"""Continuous spin used by the dice guide."""

from welcomebot.guide_badge_pose import GuideBadgePose
from welcomebot.motion_params import MotionParams

_FULL_TURN = 360.0


class SpinMotion:
    """Rotate the badge at a constant speed."""

    def __init__(self, params: MotionParams) -> None:
        self._speed = params.spin_deg_per_sec

    def pose(self, phase: float) -> GuideBadgePose:
        """Spin without bobbing."""
        return GuideBadgePose(0, (phase * self._speed) % _FULL_TURN, 1.0, 1.0)
