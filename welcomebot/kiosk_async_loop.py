"""Background asyncio loop owned by the native kiosk composition root."""

import asyncio
import threading
from collections.abc import Coroutine


class KioskAsyncLoop:
    """Run visitor boot, health, and session ticks on one daemon thread."""

    def __init__(self) -> None:
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ready = threading.Event()

    def start(self) -> None:
        """Start the background event loop."""
        if self._thread is not None:
            return
        self._ready.clear()
        self._thread = threading.Thread(target=self._run, name="kiosk-async", daemon=True)
        self._thread.start()
        self._ready.wait(timeout=2.0)

    def spawn(self, coro: Coroutine[None, None, None]) -> None:
        """Schedule a coroutine on the background loop."""
        loop = self._require()
        loop.call_soon_threadsafe(self._create_task, loop, coro)

    def run(self, coro: Coroutine[None, None, None]) -> None:
        """Run a coroutine on the background loop and wait for it."""
        future = asyncio.run_coroutine_threadsafe(coro, self._require())
        future.result(timeout=3.0)

    def stop(self) -> None:
        """Cancel pending tasks and stop the background loop."""
        loop = self._loop
        thread = self._thread
        if loop is None or thread is None:
            return
        loop.call_soon_threadsafe(self._cancel_and_stop, loop)
        thread.join(timeout=3.0)
        self._thread = None
        self._loop = None

    def _run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        self._ready.set()
        try:
            loop.run_forever()
        finally:
            loop.close()

    def _create_task(
        self,
        loop: asyncio.AbstractEventLoop,
        coro: Coroutine[None, None, None],
    ) -> None:
        loop.create_task(coro)

    def _cancel_and_stop(self, loop: asyncio.AbstractEventLoop) -> None:
        for task in asyncio.all_tasks(loop):
            task.cancel()
        loop.stop()

    def _require(self) -> asyncio.AbstractEventLoop:
        loop = self._loop
        if loop is None:
            raise RuntimeError("kiosk async loop is not running")
        return loop
