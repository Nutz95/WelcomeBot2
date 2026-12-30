"""Output layout used when the compositor cannot change HDMI."""


class NoopOutputLayout:
    """Leave the physical display untouched."""

    def apply(self) -> None:
        """Ignore the display transform."""
        return

    def restore(self) -> None:
        """Nothing to restore."""
        return
