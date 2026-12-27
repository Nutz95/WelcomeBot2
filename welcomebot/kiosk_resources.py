"""Handles created for the single kiosk dialogue."""

from dataclasses import dataclass

from welcomebot.flow_settings import FlowSettings
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.llm_health import LlmHealth
from welcomebot.llm_session import LlmSession
from welcomebot.stand_profiler import StandProfiler


@dataclass(frozen=True)
class KioskResources:
    """Dialogue, health loop, and the HTTP client they share."""

    dialogue: KioskDialogue
    health: LlmHealth
    client: LlmSession
    profiler: StandProfiler
    flow: FlowSettings
