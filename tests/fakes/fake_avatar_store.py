"""Tiny avatar surfaces for native painter tests."""

import pygame


class FakeAvatarStore:
    """Return a solid square instead of loading a static file."""

    def surface(self, asset: str, size: int) -> pygame.Surface:
        """Build a green square of the requested size."""
        _ = asset
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        image.fill((20, 160, 80))
        return image
