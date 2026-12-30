"""Fullscreen and windowed presenters use the live display size."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from tests.fakes.fake_display_size import FakeDisplaySize
from welcomebot.software_frame_presenter import SoftwareFramePresenter


def test_windowed_software_presenter_opens_at_the_detected_size() -> None:
    pygame.init()
    presenter = SoftwareFramePresenter(FakeDisplaySize(1024, 600))
    frame = presenter.open(False, "landscape")
    assert frame.physical_width == 1024
    assert frame.physical_height == 600
    presenter.close()
