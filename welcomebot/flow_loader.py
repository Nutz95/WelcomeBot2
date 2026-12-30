"""Load visitor flow YAML, with the idle timeout overridable from the environment."""

from pathlib import Path
import os

from welcomebot.choice_token import ChoiceToken
from welcomebot.flow_ask_copy import FlowAskCopy
from welcomebot.flow_choices import FlowChoices
from welcomebot.flow_error_copy import FlowErrorCopy
from welcomebot.flow_finish_copy import FlowFinishCopy
from welcomebot.flow_guide_copy import FlowGuideCopy
from welcomebot.flow_history_copy import FlowHistoryCopy
from welcomebot.flow_settings import FlowSettings
from welcomebot.flow_setup_copy import FlowSetupCopy
from welcomebot.flow_thinking_copy import FlowThinkingCopy
from welcomebot.flow_timeout_copy import FlowTimeoutCopy
from welcomebot.flow_timing import FlowTiming
from welcomebot.llm_lamp_copy import LlmLampCopy
from welcomebot.preview_mode import PreviewMode
from welcomebot.yaml_fields import YamlMap, yaml_float, yaml_int, yaml_read_map, yaml_str, yaml_str_list


def load_flow(path: Path) -> FlowSettings:
    """Load config/flow.yaml and apply WELCOMEBOT_IDLE_TIMEOUT_SEC when set."""
    item = yaml_read_map(path)
    return FlowSettings(
        preview_mode=_preview_mode(item),
        choices=_choices(item),
        timing=_timing(item),
        guide=FlowGuideCopy(
            eyebrow=yaml_str(item, "guide_eyebrow"),
            title=yaml_str(item, "guide_title"),
            hints=_hints(item, "guide_hints"),
        ),
        ask=FlowAskCopy(eyebrow=yaml_str(item, "ask_eyebrow"), hints=_hints(item, "ask_hints")),
        thinking=FlowThinkingCopy(
            title=yaml_str(item, "thinking_title"),
            hints=_hints(item, "thinking_hints"),
        ),
        setup=FlowSetupCopy(
            title=yaml_str(item, "setup_title"),
            hint=yaml_str(item, "setup_hint"),
            retry_hint=yaml_str(item, "setup_retry_hint"),
            error_hint=yaml_str(item, "setup_error_hint"),
        ),
        finish=_finish(item),
        timeout=FlowTimeoutCopy(
            reading_label=yaml_str(item, "timeout_reading_label"),
            idle_label=yaml_str(item, "timeout_idle_label"),
        ),
        error=FlowErrorCopy(
            title=yaml_str(item, "error_title"),
            hint=yaml_str(item, "error_hint"),
        ),
        history=FlowHistoryCopy(
            empty=yaml_str(item, "history_empty"),
            label=yaml_str(item, "history_label"),
            prompt_empty=yaml_str(item, "prompt_history_empty"),
        ),
        llm=_llm(item),
    )


def _choices(item: YamlMap) -> FlowChoices:
    slots = yaml_int(item, "choice_slots")
    guides = yaml_int(item, "guides_offered")
    if slots < 2 or slots > 4:
        raise ValueError("choice_slots must be 2, 3, or 4")
    if guides < 1 or guides >= slots:
        raise ValueError("guides_offered must leave the last slot for reset")
    return FlowChoices(
        slots=slots,
        guides_offered=guides,
        max_label_chars=yaml_int(item, "max_label_chars"),
        reset=ChoiceToken(id=yaml_str(item, "reset_choice_id"), label=yaml_str(item, "reset_choice_label")),
        retry=ChoiceToken(id=yaml_str(item, "retry_choice_id"), label=yaml_str(item, "retry_choice_label")),
    )


def _timing(item: YamlMap) -> FlowTiming:
    return FlowTiming(
        session_idle_sec=_idle_seconds(item),
        finish_read_sec=_non_negative_seconds(item, "finish_read_sec"),
        thinking_min_sec=_non_negative_seconds(item, "thinking_min_sec"),
        setup_retry_sec=_positive_seconds(item, "setup_retry_sec"),
        session_poll_ms=yaml_int(item, "session_poll_ms"),
    )


def _finish(item: YamlMap) -> FlowFinishCopy:
    return FlowFinishCopy(
        eyebrow=yaml_str(item, "finish_eyebrow"),
        title=yaml_str(item, "finish_title"),
        reading_hint=yaml_str(item, "finish_reading_hint"),
        ready_hint=yaml_str(item, "finish_ready_hint"),
        map_label=yaml_str(item, "finish_map_label"),
    )


def _llm(item: YamlMap) -> LlmLampCopy:
    return LlmLampCopy(
        checking=yaml_str(item, "llm_detail_checking"),
        down=yaml_str(item, "llm_detail_down"),
        not_loaded=yaml_str(item, "llm_detail_not_loaded"),
        bad_json=yaml_str(item, "llm_detail_bad_json"),
        model_list=yaml_str(item, "llm_detail_model_list"),
        context=yaml_str(item, "llm_detail_context"),
        connected=yaml_str(item, "llm_detail_connected"),
    )


def _preview_mode(item: YamlMap) -> PreviewMode:
    mode = yaml_str(item, "preview_mode")
    if mode == PreviewMode.silhouette.value:
        return PreviewMode.silhouette
    if mode == PreviewMode.camera.value:
        return PreviewMode.camera
    raise ValueError("preview_mode must be silhouette or camera")


def _non_negative_seconds(item: YamlMap, key: str) -> float:
    return _require_non_negative(yaml_float(item, key), key)


def _require_non_negative(seconds: float, key: str) -> float:
    if seconds < 0:
        raise ValueError(f"{key} must be zero or positive")
    return seconds


def _positive_seconds(item: YamlMap, key: str) -> float:
    seconds = yaml_float(item, key)
    if seconds <= 0:
        raise ValueError(f"{key} must be positive")
    return seconds


def _idle_seconds(item: YamlMap) -> float:
    override = os.environ.get("WELCOMEBOT_IDLE_TIMEOUT_SEC", "").strip()
    if override != "":
        return _require_non_negative(float(override), "session_idle_sec")
    return _non_negative_seconds(item, "session_idle_sec")


def _hints(item: YamlMap, key: str) -> list[str]:
    hints = yaml_str_list(item, key)
    if not hints:
        raise ValueError(f"missing string list {key}")
    return hints
