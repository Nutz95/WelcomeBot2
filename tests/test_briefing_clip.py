"""Briefing clip keeps host text and trims a budgeted camera briefing."""

from welcomebot.briefing_clip import clip_briefing


def test_clip_briefing_keeps_host_text() -> None:
    text = "x" * 200
    assert clip_briefing(text, 0) == text


def test_clip_briefing_trims_camera_text() -> None:
    clipped = clip_briefing("mot " * 200, 400)
    assert len(clipped) <= 401
    assert clipped.endswith(".")
