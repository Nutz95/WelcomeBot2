"""Thread-safe camera phase and live generation text."""

import threading

from generation_view import GenerationView

_LIVE_MAX = 900


class GenerationBoard:
    """Shared status between the NPU chat path and the display loop."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._phase = "demarrage"
        self._live = ""
        self._detail = ""

    def set_phase(self, phase: str, detail: str = "") -> None:
        """Replace the phase label and optional detail line."""
        with self._lock:
            self._phase = phase
            self._detail = detail

    def begin_turn(self) -> None:
        """Clear live text at the start of one generation."""
        with self._lock:
            self._phase = "generation"
            self._live = ""
            self._detail = ""

    def append_fragment(self, fragment: str) -> None:
        """Append one reply-callback piece without tokenizing."""
        if fragment == "":
            return
        with self._lock:
            self._live = (self._live + fragment)[-_LIVE_MAX:]

    def finish_turn(self) -> None:
        """Mark the last generation as complete."""
        with self._lock:
            self._phase = "pret"
            self._detail = "derniere reponse prete"

    def fail_turn(self, detail: str) -> None:
        """Show a generation or load error on the screen."""
        with self._lock:
            self._phase = "erreur"
            self._detail = detail[:180]

    def snapshot(self) -> GenerationView:
        """Copy the current phase and live text for the display thread."""
        with self._lock:
            return GenerationView(self._phase, self._live, self._detail)
