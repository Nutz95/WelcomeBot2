"""Looping guide-badge poses keyed by persona motion id."""

import math

from welcomebot.guide_badge_pose import GuideBadgePose


def guide_badge_pose(motion: str, phase: float) -> GuideBadgePose:
    """Return the bob, tilt, or squash for one motion at the given phase."""
    kind = "naine" if motion == "nain" else motion
    wave = math.sin(phase * 4.2)
    if kind == "de":
        return GuideBadgePose(0, (phase * 150.0) % 360.0, 1.0, 1.0)
    if kind == "naine":
        return GuideBadgePose(0, -8.0 + 22.0 * (0.5 + 0.5 * wave), 1.0, 1.0)
    if kind == "poke":
        return GuideBadgePose(int(-8 * abs(wave)), 0.0, 1.0, 1.0)
    if kind == "craft":
        return GuideBadgePose(0, 8.0 * wave, 1.0, 1.0)
    if kind == "boss":
        return GuideBadgePose(int(3 * wave), -4.0 + 10.0 * (0.5 + 0.5 * wave), 1.0, 1.0)
    if kind == "choixpeau":
        return GuideBadgePose(int(-9 * abs(wave)), 3.0 * wave, 1.0, 1.0)
    if kind == "storm":
        return GuideBadgePose(0, 4.0 * wave, 1.0, 1.0)
    if kind == "eponge":
        squish = 0.5 + 0.5 * wave
        return GuideBadgePose(0, 0.0, 1.0 + 0.08 * squish, 1.0 - 0.10 * squish)
    if kind == "cape":
        return GuideBadgePose(0, -6.0 + 14.0 * (0.5 + 0.5 * wave), 1.0, 1.0)
    if kind == "armure":
        pulse = 1.0 + 0.04 * (0.5 + 0.5 * wave)
        return GuideBadgePose(0, 0.0, pulse, pulse)
    if kind == "barbare":
        return GuideBadgePose(int(-12 * abs(wave)), 0.0, 1.0, 1.0)
    if kind == "sims":
        return GuideBadgePose(int(-7 * abs(wave)), 4.0 * wave, 1.0, 1.0)
    return GuideBadgePose(int(5 * wave), 6.0 * wave, 1.0, 1.0)
