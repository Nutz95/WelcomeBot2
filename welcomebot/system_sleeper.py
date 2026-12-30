"""Real thread sleep for reconnect delays."""

import time


class SystemSleeper:
    """Block the caller with `time.sleep`."""

    def sleep(self, seconds: float) -> None:
        """Wait `seconds` before the next reconnect."""
        time.sleep(seconds)
