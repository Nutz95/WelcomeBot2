"""One atomic camera preview read: JPEG bytes plus generation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PreviewSample:
    """Latest JPEG and the generation that produced it."""

    jpeg: bytes | None
    generation: int
