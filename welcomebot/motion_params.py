"""Named parameters for one guide-badge motion."""

from dataclasses import dataclass

DEFAULT_WAVE_HZ = 4.2


@dataclass(frozen=True)
class MotionParams:
    """CSS key and the amplitudes that drive one looping badge motion."""

    css: str
    wave_hz: float = DEFAULT_WAVE_HZ
    bob: float = 0.0
    hop: bool = False
    swing: bool = False
    angle_base: float = 0.0
    angle_span: float = 0.0
    scale_x: float = 0.0
    scale_y: float = 0.0
    spin_deg_per_sec: float = 0.0
