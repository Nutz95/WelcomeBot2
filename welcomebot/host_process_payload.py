"""JSON object for one watched process."""

from typing import TypedDict


class HostProcessPayload(TypedDict):
    """MQTT fields for one process group."""

    name: str
    cpu_percent: float
    rss_mb: float
