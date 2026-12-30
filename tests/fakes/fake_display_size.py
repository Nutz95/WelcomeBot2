"""Fixed display size for presenter tests."""

from welcomebot.screen_size import ScreenSize


class FakeDisplaySize:
    """Always report the configured desktop size."""

    def __init__(self, width: int, height: int) -> None:
        self._size = ScreenSize(width, height)

    def current(self) -> ScreenSize:
        """Return the configured size."""
        return self._size
