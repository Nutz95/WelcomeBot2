"""GPU open failure falls back to the software presenter."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from tests.fakes.fake_frame_presenter import FakeFramePresenter
from welcomebot.fallback_frame_presenter import FallbackFramePresenter


def test_gpu_open_failure_uses_software() -> None:
    pygame.init()
    gpu = FakeFramePresenter(fail_open=True)
    software = FakeFramePresenter()
    presenter = FallbackFramePresenter(gpu, software)
    frame = presenter.open(False, "landscape")
    assert gpu.opened is False
    assert gpu.closed is True
    assert software.opened is True
    assert frame.logical_width == 1280
    presenter.close()
    assert software.closed is True
    pygame.quit()


def test_gpu_open_success_keeps_the_accelerated_presenter() -> None:
    pygame.init()
    gpu = FakeFramePresenter()
    software = FakeFramePresenter()
    presenter = FallbackFramePresenter(gpu, software)
    presenter.open(False, "landscape")
    assert gpu.opened is True
    assert software.opened is False
    presenter.close()
    assert gpu.closed is True
    pygame.quit()
