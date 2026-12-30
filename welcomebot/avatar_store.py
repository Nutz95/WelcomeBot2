"""Load guide avatars once, with a colored fallback disc."""

from pathlib import Path

import pygame

from welcomebot.display_palette import ACCENT
from welcomebot import pygame_ink
from welcomebot.repo_paths import repo_root
from welcomebot.screen_point import ScreenPoint


class AvatarStore:
    """Raster cache keyed by the web asset path."""

    def __init__(self) -> None:
        self._cache: dict[str, pygame.Surface] = {}

    def surface(self, asset: str, size: int) -> pygame.Surface:
        """Return a square avatar, loading SVG/PNG from welcomebot/static."""
        key = f"{asset}:{size}"
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        loaded = self._load(asset, size)
        self._cache[key] = loaded
        return loaded

    def _load(self, asset: str, size: int) -> pygame.Surface:
        path = self._path(asset)
        image: pygame.Surface | None = None
        if path is not None and path.is_file():
            try:
                loaded = pygame.image.load(str(path))
                try:
                    image = loaded.convert_alpha()
                except pygame.error:
                    image = loaded
            except pygame.error:
                image = None
        if image is None:
            image = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame_ink.circle(image, ScreenPoint(size // 2, size // 2), size // 2, ACCENT)
            return image
        return pygame.transform.smoothscale(image, (size, size))

    def _path(self, asset: str) -> Path | None:
        trimmed = asset.strip()
        if trimmed == "":
            return None
        if trimmed.startswith("/static/"):
            return repo_root() / "welcomebot" / trimmed.lstrip("/")
        return repo_root() / "welcomebot" / "static" / "avatars" / Path(trimmed).name
