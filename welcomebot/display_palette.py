"""Shared colors for the native kiosk, matching the web theme."""

from welcomebot.llm_lamp import LlmLamp
from welcomebot.rgb_color import RgbColor

BG = RgbColor(15, 42, 36)
BG_DEEP = RgbColor(6, 22, 17)
DOCK = RgbColor(12, 34, 28)
WAIT_VEIL = RgbColor(15, 42, 36, 230)
WAIT_PILL = RgbColor(48, 58, 28, 235)
CHIP = RgbColor(18, 48, 40)
CHIP_ACTIVE = RgbColor(28, 68, 56)
CHIP_DIGIT = RgbColor(22, 53, 44)
MAP = RgbColor(20, 48, 40)
TIMEOUT_TRACK = RgbColor(40, 60, 54)
INK = RgbColor(244, 247, 245)
WHITE = RgbColor(255, 255, 255)
MUTED = RgbColor(183, 207, 198)
ACCENT = RgbColor(232, 245, 107)
BUDDY_EYE = RgbColor(22, 48, 40)
SILHOUETTE_SHADOW = RgbColor(4, 17, 13)
GAUGE_HUB = RgbColor(27, 27, 27)
GAUGE_RIM = RgbColor(12, 36, 28)
ZONE_COLORS = {
    1: RgbColor(232, 245, 107),
    2: RgbColor(94, 224, 192),
    3: RgbColor(126, 182, 255),
    4: RgbColor(255, 155, 115),
}
REST = RgbColor(125, 145, 136)
NEEDLE = RgbColor(225, 6, 0)
TIMEOUT_OK = RgbColor(61, 220, 151)
TIMEOUT_WARN = RgbColor(255, 176, 72)
TIMEOUT_ALERT = RgbColor(232, 72, 72)
LAMP = {
    LlmLamp.off: RgbColor(142, 163, 154),
    LlmLamp.ok: RgbColor(61, 220, 151),
    LlmLamp.busy: RgbColor(232, 245, 107),
    LlmLamp.warn: RgbColor(255, 155, 115),
}
