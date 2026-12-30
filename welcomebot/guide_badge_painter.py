"""Draw the chosen guide with the same looping motions as the web kiosk."""

import pygame

from welcomebot.guide_badge_motion import guide_badge_pose
from welcomebot.i_avatar_store import IAvatarStore


class GuideBadgePainter:
    """Bob, tilt, hop, or spin the guide avatar."""

    def __init__(self, avatars: IAvatarStore) -> None:
        self._avatars = avatars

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
        pose = guide_badge_pose(motion, now_ms / 1000.0)
        posed = pygame.transform.rotozoom(image, pose.angle, 1.0)
        if pose.scale_x != 1.0 or pose.scale_y != 1.0:
            posed = pygame.transform.smoothscale(
                posed,
                (
                    max(1, int(posed.get_width() * pose.scale_x)),
                    max(1, int(posed.get_height() * pose.scale_y)),
                ),
            )
        surface.blit(
            posed,
            (
                x + (size - posed.get_width()) // 2,
                y + pose.bob + (size - posed.get_height()) // 2,
            ),
        )
