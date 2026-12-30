"""Map a physical mouse or touch point back into the logical surface."""

from welcomebot.display_frame import DisplayFrame
from welcomebot.mapped_point import MappedPoint


def map_pointer(frame: DisplayFrame, physical_x: int, physical_y: int) -> MappedPoint:
    """Undo the software rotation applied when presenting the logical surface."""
    if frame.rotate_deg == 0:
        return MappedPoint(physical_x, physical_y)
    if frame.rotate_deg == -90:
        return MappedPoint(physical_y, frame.physical_width - 1 - physical_x)
    if frame.rotate_deg == 90:
        return MappedPoint(frame.physical_height - 1 - physical_y, physical_x)
    return MappedPoint(physical_x, physical_y)
