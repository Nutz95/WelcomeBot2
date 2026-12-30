"""Choose logical size and software rotation for the current framebuffer."""

from welcomebot.display_frame import DisplayFrame
from welcomebot.display_orientation import DisplayOrientation
from welcomebot.parse_display_orientation import parse_display_orientation


def build_display_frame(
    physical_width: int,
    physical_height: int,
    orientation_raw: str,
) -> DisplayFrame:
    """Fit landscape or portrait content onto the live HDMI mode."""
    orientation = parse_display_orientation(orientation_raw)
    width = max(1, physical_width)
    height = max(1, physical_height)
    wants_portrait = orientation != DisplayOrientation.landscape
    already_portrait = height > width
    if wants_portrait and not already_portrait:
        rotate = -90 if orientation == DisplayOrientation.portrait_cw else 90
        return DisplayFrame(width, height, height, width, rotate, orientation)
    if (not wants_portrait) and already_portrait:
        return DisplayFrame(width, height, height, width, -90, orientation)
    return DisplayFrame(width, height, width, height, 0, orientation)
