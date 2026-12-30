"""Parse WELCOMEBOT_DISPLAY_ORIENTATION into a known layout."""

from welcomebot.display_orientation import DisplayOrientation


def parse_display_orientation(raw: str) -> DisplayOrientation:
    """Return a layout. Unknown values fall back to portrait_cw."""
    value = raw.strip().lower()
    if value in {"portrait", "portrait_cw"}:
        return DisplayOrientation.portrait_cw
    if value == "portrait_ccw":
        return DisplayOrientation.portrait_ccw
    if value == "landscape":
        return DisplayOrientation.landscape
    return DisplayOrientation.portrait_cw
