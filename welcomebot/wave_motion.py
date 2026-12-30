"""Sine-driven badge motion built from YAML amplitudes."""

from welcomebot.guide_badge_pose import GuideBadgePose
from welcomebot.guide_wave import guide_wave
from welcomebot.motion_params import MotionParams


class WaveMotion:
    """Apply bob, swing, hop, and scale from one parameter set."""

    def __init__(self, params: MotionParams) -> None:
        self._params = params

    def pose(self, phase: float) -> GuideBadgePose:
        """Sample the looping pose for this instant."""
        wave = guide_wave(phase, self._params.wave_hz)
        half = 0.5 + 0.5 * wave
        hop = abs(wave) if self._params.hop else wave
        angle_wave = half if self._params.swing else wave
        return GuideBadgePose(
            int(self._params.bob * hop),
            self._params.angle_base + self._params.angle_span * angle_wave,
            1.0 + self._params.scale_x * half,
            1.0 + self._params.scale_y * half,
        )
