"""Editable visitor-flow copy and timing."""

from dataclasses import dataclass

from welcomebot.flow_ask_copy import FlowAskCopy
from welcomebot.flow_choices import FlowChoices
from welcomebot.flow_error_copy import FlowErrorCopy
from welcomebot.flow_finish_copy import FlowFinishCopy
from welcomebot.flow_guide_copy import FlowGuideCopy
from welcomebot.flow_history_copy import FlowHistoryCopy
from welcomebot.flow_setup_copy import FlowSetupCopy
from welcomebot.flow_thinking_copy import FlowThinkingCopy
from welcomebot.flow_timeout_copy import FlowTimeoutCopy
from welcomebot.flow_timing import FlowTiming
from welcomebot.llm_lamp_copy import LlmLampCopy
from welcomebot.preview_mode import PreviewMode


@dataclass(frozen=True)
class FlowSettings:
    """Screen text and timeouts loaded from config/flow.yaml."""

    preview_mode: PreviewMode
    choices: FlowChoices
    timing: FlowTiming
    guide: FlowGuideCopy
    ask: FlowAskCopy
    thinking: FlowThinkingCopy
    setup: FlowSetupCopy
    finish: FlowFinishCopy
    timeout: FlowTimeoutCopy
    error: FlowErrorCopy
    history: FlowHistoryCopy
    llm: LlmLampCopy
