"""One native kiosk frame: layout, visit, pose, and preview."""

from dataclasses import dataclass

from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.display_layout import DisplayLayout
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.paint_stamp import PaintStamp
from welcomebot.session_snapshot import SessionSnapshot


@dataclass(frozen=True)
class KioskPaintInput:
    """Typed arguments for one KioskPainter.draw call."""

    layout: DisplayLayout
    snapshot: SessionSnapshot
    pose: GestureSnapshot | None
    hold: ChoiceHoldStep
    angle_deg: float
    aim_zone: int
    preview_jpeg: bytes | None
    now_ms: int
    stamp: PaintStamp
