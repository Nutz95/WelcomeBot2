"""Compositor commands used to keep HDMI in a known transform."""

from typing import Protocol


class IWlrRandr(Protocol):
    """Read the compositor layout and set one output transform."""

    def report(self) -> str:
        """Return `wlr-randr` stdout, or empty when the tool cannot run."""

    def set_transform(self, output: str, transform: str) -> None:
        """Ask the compositor to apply a transform to one output."""
