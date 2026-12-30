"""Wall-clock adapter for production stores."""

import time


class SystemClock:
    """Read `time.monotonic` for the live process."""

    def monotonic(self) -> float:
        """Return the process monotonic timestamp."""
        return time.monotonic()
