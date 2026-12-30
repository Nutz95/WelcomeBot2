"""Blit the camera JPEG or the silhouette, matching the flow preview mode."""

import io
from dataclasses import replace

import pygame

from welcomebot.display_palette import DOCK
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.i_pose_overlay import IPoseOverlay
from welcomebot.preview_mode import PreviewMode
from welcomebot import pygame_ink
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect

_PREVIEW_RADIUS = 10


class PreviewPainter:
    """Camera preview with a wire overlay, or a filled person in silhouette mode."""

    def __init__(self, preview_mode: PreviewMode, overlay: IPoseOverlay) -> None:
        self._preview_mode = preview_mode
        self._overlay_painter = overlay
        self._cached_jpeg: bytes | None = None
        self._cached_surface: pygame.Surface | None = None
        self._scaled_key = ""
        self._scaled_surface: pygame.Surface | None = None

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        jpeg: bytes | None,
        pose: GestureSnapshot | None,
        color: RgbColor,
    ) -> None:
        """Fill the preview slot for the configured camera or silhouette mode."""
        pygame_ink.fill_rect(surface, rect, DOCK, _PREVIEW_RADIUS)
        if self._preview_mode != PreviewMode.camera:
            self._paint_overlay(surface, rect, pose, color)
            return
        frame = self._decode(jpeg)
        if frame is None:
            self._paint_overlay(surface, rect, pose, color)
            return
        video = self._fitted_rect(frame, rect)
        fitted = self._scaled(frame, video.width, video.height)
        pygame_ink.blit(surface, fitted, ScreenPoint(video.x, video.y))
        self._paint_overlay(surface, video, self._pose_on_frame(pose, frame), color)

    def _paint_overlay(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: RgbColor,
    ) -> None:
        previous = surface.get_clip()
        surface.set_clip(pygame.Rect(rect.x, rect.y, rect.width, rect.height))
        self._overlay_painter.draw(surface, rect, pose, color)
        surface.set_clip(previous)

    def _pose_on_frame(
        self,
        pose: GestureSnapshot | None,
        frame: pygame.Surface,
    ) -> GestureSnapshot | None:
        if pose is None:
            return None
        if pose.frame_width > 0 and pose.frame_height > 0:
            return pose
        return replace(
            pose,
            frame_width=frame.get_width(),
            frame_height=frame.get_height(),
        )

    def _decode(self, jpeg: bytes | None) -> pygame.Surface | None:
        if jpeg is None:
            return None
        if jpeg is self._cached_jpeg and self._cached_surface is not None:
            return self._cached_surface
        try:
            loaded = pygame.image.load(io.BytesIO(jpeg))
        except pygame.error:
            return None
        self._cached_jpeg = jpeg
        try:
            self._cached_surface = loaded.convert()
        except pygame.error:
            self._cached_surface = loaded
        self._scaled_key = ""
        self._scaled_surface = None
        return self._cached_surface

    def _scaled(self, frame: pygame.Surface, width: int, height: int) -> pygame.Surface:
        key = f"{width}x{height}"
        cached = self._scaled_surface
        if cached is not None and self._scaled_key == key:
            return cached
        scaled = pygame.transform.scale(frame, (width, height))
        self._scaled_key = key
        self._scaled_surface = scaled
        return scaled

    def _fitted_rect(self, frame: pygame.Surface, rect: ScreenRect) -> ScreenRect:
        src_w, src_h = frame.get_size()
        scale = min(rect.width / max(1, src_w), rect.height / max(1, src_h))
        width = max(1, int(src_w * scale))
        height = max(1, int(src_h * scale))
        return ScreenRect(
            rect.x + (rect.width - width) // 2,
            rect.y + (rect.height - height) // 2,
            width,
            height,
        )
