"""Draw the chosen guide with the looping motion loaded from its folder."""

import pygame

from welcomebot.i_avatar_store import IAvatarStore
from welcomebot.i_guide_motion_catalog import IGuideMotionCatalog
from welcomebot import pygame_ink
from welcomebot.screen_point import ScreenPoint


class GuideBadgePainter:
    """Bob, tilt, hop, or spin the guide avatar."""

    def __init__(self, avatars: IAvatarStore, motions: IGuideMotionCatalog) -> None:
        self._avatars = avatars
        self._motions = motions

    def draw(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        size: int,
        avatar: str,
        motion: str,
        now_ms: int,
    ) -> None:
        """Blit one animated guide portrait at the given top-left corner."""
        if avatar == "":
            return
        image = self._avatars.surface(avatar, size)
        pose = self._motions.pose(motion, now_ms / 1000.0)
        posed = pygame.transform.rotozoom(image, pose.angle, 1.0)
        if pose.scale_x != 1.0 or pose.scale_y != 1.0:
            posed = pygame.transform.smoothscale(
                posed,
                (
                    max(1, int(posed.get_width() * pose.scale_x)),
                    max(1, int(posed.get_height() * pose.scale_y)),
                ),
            )
        pygame_ink.blit(
            surface,
            posed,
            ScreenPoint(
                x + (size - posed.get_width()) // 2,
                y + pose.bob + (size - posed.get_height()) // 2,
            ),
        )
