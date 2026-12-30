"""Park reconnect sleeps until the test releases them."""

import threading


class FakeSleeper:
    """Record sleep requests and wait for the test to continue."""

    def __init__(self) -> None:
        self.seconds: list[float] = []
        self._go = threading.Event()
        self._seen = threading.Event()

    def sleep(self, seconds: float) -> None:
        """Remember the delay and block until `release`."""
        self.seconds.append(seconds)
        self._seen.set()
        self._go.wait(timeout=2.0)
        self._go.clear()
        self._seen.clear()

    def wait_for_sleep(self) -> bool:
        """Return True when a reconnect sleep has started."""
        return self._seen.wait(timeout=2.0)

    def release(self) -> None:
        """Let the parked reconnect continue."""
        self._go.set()
