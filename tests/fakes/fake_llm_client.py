"""In-memory completer that replays scripted assistant texts."""

from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_response_error import LlmResponseError


class FakeLlmClient:
    """Return queued replies and record the user prompt of each call."""

    def __init__(
        self,
        replies: list[str],
        finishes: list[str] | None = None,
        faults: list[BaseException] | None = None,
        *,
        load_faults: int = 0,
    ) -> None:
        self._replies = list(replies)
        self._finishes = list(finishes or [])
        self._faults = list(faults or [])
        self._load_faults = load_faults
        self.load_calls = 0
        self.calls: list[str] = []
        self.max_tokens: list[int] = []
        self.timeouts: list[float] = []

    async def complete(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str = "",
        timeout_sec: float = 0,
    ) -> LlmCompletion:
        """Pop the next scripted reply, or raise a queued fault first."""
        self.calls.append(user)
        self.max_tokens.append(max_tokens)
        self.timeouts.append(timeout_sec)
        if self._faults:
            raise self._faults.pop(0)
        if not self._replies:
            raise LlmResponseError("no scripted reply")
        _ = (system, schema_text, schema_name, reasoning_effort)
        finish = self._finishes.pop(0) if self._finishes else "stop"
        return LlmCompletion(content=self._replies.pop(0), finish_reason=finish)

    def busy(self) -> bool:
        """Never busy: tests drive complete() directly."""
        return False

    async def ensure_loaded(self) -> None:
        """Raise while startup faults remain, then succeed."""
        self.load_calls += 1
        if self._load_faults > 0:
            self._load_faults -= 1
            raise LlmResponseError("llm server is down")

    async def aclose(self) -> None:
        """No HTTP client to close."""
        return
