"""Preview painter follows camera versus silhouette and reuses a decoded JPEG."""

import io
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from welcomebot.display_palette import DOCK, REST
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.landmark_point import LandmarkPoint
from welcomebot.pose_head import head_radius
from welcomebot.pose_point_mapper import PosePointMapper
from welcomebot.preview_mode import PreviewMode
from welcomebot.preview_painter import PreviewPainter
from welcomebot.screen_rect import ScreenRect
from welcomebot.silhouette_painter import SilhouettePainter
from tests.pixel_color import pixel_matches
from welcomebot.wire_skeleton_painter import WireSkeletonPainter


def _jpeg() -> bytes:
    source = pygame.Surface((32, 24))
    source.fill((20, 80, 40))
    payload = io.BytesIO()
    pygame.image.save(source, payload, "frame.jpg")
    return payload.getvalue()


def test_camera_preview_draws_the_fitted_jpeg() -> None:
    pygame.init()
    pygame.display.set_mode((160, 120))
    painter = PreviewPainter(PreviewMode.camera, WireSkeletonPainter())
    canvas = pygame.Surface((160, 120))
    rect = ScreenRect(0, 0, 160, 120)
    jpeg = _jpeg()
    painter.draw(canvas, rect, jpeg, None, REST)
    first = canvas.get_at((80, 60))[:3]
    painter.draw(canvas, rect, jpeg, None, REST)
    second = canvas.get_at((80, 60))[:3]
    assert first[1] > first[0]
    assert second == first
    pygame.display.quit()
    pygame.quit()


def test_camera_preview_draws_one_large_head_circle() -> None:
    pygame.init()
    pygame.display.set_mode((160, 120))
    painter = PreviewPainter(PreviewMode.camera, WireSkeletonPainter())
    canvas = pygame.Surface((160, 120))
    rect = ScreenRect(0, 0, 160, 120)
    pose = GestureSnapshot(
        kind="pose",
        confidence=1.0,
        updated_at_monotonic=1.0,
        frame_width=32,
        frame_height=24,
        landmarks=[
            LandmarkPoint(16.0, 12.0, 0.0),
            LandmarkPoint(-1.0, -1.0, 0.0),
            LandmarkPoint(-1.0, -1.0, 0.0),
            LandmarkPoint(-1.0, -1.0, 0.0),
            LandmarkPoint(-1.0, -1.0, 0.0),
            LandmarkPoint(8.0, 16.0, 0.0),
            LandmarkPoint(24.0, 16.0, 0.0),
        ],
    )
    painter.draw(canvas, rect, _jpeg(), pose, REST)
    mapped = PosePointMapper().map(rect, pose)
    radius = head_radius(rect, mapped)
    bone = canvas.get_at((80, 80))
    rim = canvas.get_at((80, 60 + radius - 1))
    outside = canvas.get_at((80, 60 + radius + 2))
    assert pixel_matches(bone, REST)
    assert pixel_matches(rim, REST)
    assert not pixel_matches(outside, REST)
    pygame.display.quit()
    pygame.quit()


def test_silhouette_preview_ignores_the_jpeg() -> None:
    pygame.init()
    pygame.display.set_mode((160, 120))
    painter = PreviewPainter(PreviewMode.silhouette, SilhouettePainter())
    canvas = pygame.Surface((160, 120))
    rect = ScreenRect(0, 0, 160, 120)
    painter.draw(canvas, rect, _jpeg(), None, REST)
    pixel = canvas.get_at((8, 8))
    assert pixel_matches(pixel, DOCK)
    pygame.display.quit()
    pygame.quit()
