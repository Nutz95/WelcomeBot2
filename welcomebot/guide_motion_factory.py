"""Build a motion object from the amplitudes named in a guide folder."""

from welcomebot.i_guide_motion import IGuideMotion
from welcomebot.motion_params import MotionParams
from welcomebot.spin_motion import SpinMotion
from welcomebot.wave_motion import WaveMotion


def build_guide_motion(params: MotionParams) -> IGuideMotion:
    """Return spin when a speed is set, otherwise the shared wave motion."""
    if params.spin_deg_per_sec != 0.0:
        return SpinMotion(params)
    return WaveMotion(params)
