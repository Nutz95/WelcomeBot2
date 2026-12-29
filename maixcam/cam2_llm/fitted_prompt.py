"""System and user texts after the camera prefill budget."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FittedPrompt:
    """Prompt pair the MaixCAM2 prefill groups can accept."""

    system: str
    user: str
