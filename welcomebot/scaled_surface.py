"""Load one raster file and reuse a stretched copy for a target size."""

from pathlib import Path

import pygame


class ScaledSurface:
    """Keep a converted source image and the last scaled copy."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._source: pygame.Surface | None = None
        self._scaled_key = ""
        self._scaled: pygame.Surface | None = None

    def scaled(self, width: int, height: int) -> pygame.Surface:
        """Return the source stretched to the requested size."""
        key = f"{width}x{height}"
        if self._scaled is not None and self._scaled_key == key:
            return self._scaled
        source = self._load()
        self._scaled = pygame.transform.scale(source, (width, height))
        self._scaled_key = key
        return self._scaled

    def _load(self) -> pygame.Surface:
        if self._source is not None:
            return self._source
        if not self._path.is_file():
            raise FileNotFoundError(f"missing raster: {self._path.name}")
        loaded = pygame.image.load(str(self._path))
        try:
            self._source = loaded.convert()
        except pygame.error:
            self._source = loaded
        return self._source
