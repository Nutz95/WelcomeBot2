"""Kiosk screen orientation, including both portrait rotation senses."""

from enum import Enum


class DisplayOrientation(str, Enum):
    """HDMI layout. portrait is accepted as an alias of portrait_cw."""

    landscape = "landscape"
    portrait_cw = "portrait_cw"
    portrait_ccw = "portrait_ccw"
