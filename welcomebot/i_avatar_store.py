"""Raster avatars used by native chip and guide painters."""

from typing import Protocol

import pygame


class IAvatarStore(Protocol):
    """Load a square avatar surface for a static asset path."""

    def surface(self, asset: str, size: int) -> pygame.Surface:
        """Return a square avatar, or a fallback disc when the asset is missing."""
