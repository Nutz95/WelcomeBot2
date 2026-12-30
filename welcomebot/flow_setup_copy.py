"""Salon-setup screen copy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowSetupCopy:
    """Preparation title and the retry or error hints."""

    title: str
    hint: str
    retry_hint: str
    error_hint: str
