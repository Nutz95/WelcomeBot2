"""LLM lamp detail strings."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LlmLampCopy:
    """Status sentences shown next to the LLM lamp."""

    checking: str
    down: str
    not_loaded: str
    bad_json: str
    model_list: str
    context: str
    connected: str
