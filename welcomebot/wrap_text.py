"""Break a string into lines that fit a pixel width."""

import pygame


def wrap_text(font: pygame.font.Font, text: str, width: int) -> list[str]:
    """Greedy wrap on spaces. A single long word stays on its own line."""
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if font.size(trial)[0] <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines
