"""Load visitor flow YAML, with the idle timeout overridable from the environment."""

from pathlib import Path
from typing import cast
import os

import yaml

from welcomebot.flow_settings import FlowSettings
from welcomebot.preview_mode import PreviewMode
from welcomebot.yaml_fields import YamlMap, yaml_float, yaml_int, yaml_str, yaml_str_list


def load_flow(path: Path) -> FlowSettings:
    """Load config/flow.yaml and apply WELCOMEBOT_IDLE_TIMEOUT_SEC when set."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"flow config must be a mapping: {path}")
    item = cast(YamlMap, raw)
    slots = yaml_int(item, "choice_slots")
    guides = yaml_int(item, "guides_offered")
    if slots < 2 or slots > 4:
        raise ValueError("choice_slots must be 2, 3, or 4")
    if guides < 1 or guides >= slots:
        raise ValueError("guides_offered must leave the last slot for reset")
    return FlowSettings(
        choice_slots=slots,
        guides_offered=guides,
        max_label_chars=yaml_int(item, "max_label_chars"),
        session_idle_sec=_idle_seconds(item),
        finish_read_sec=_non_negative_seconds(item, "finish_read_sec"),
        thinking_min_sec=_non_negative_seconds(item, "thinking_min_sec"),
        session_poll_ms=yaml_int(item, "session_poll_ms"),
        preview_mode=_preview_mode(item),
        reset_choice_id=yaml_str(item, "reset_choice_id"),
        reset_choice_label=yaml_str(item, "reset_choice_label"),
        retry_choice_id=yaml_str(item, "retry_choice_id"),
        retry_choice_label=yaml_str(item, "retry_choice_label"),
        guide_eyebrow=yaml_str(item, "guide_eyebrow"),
        guide_title=yaml_str(item, "guide_title"),
        guide_hints=_hints(item, "guide_hints"),
        ask_eyebrow=yaml_str(item, "ask_eyebrow"),
        ask_hints=_hints(item, "ask_hints"),
        thinking_title=yaml_str(item, "thinking_title"),
        thinking_hints=_hints(item, "thinking_hints"),
        setup_title=yaml_str(item, "setup_title"),
        setup_hint=yaml_str(item, "setup_hint"),
        setup_retry_sec=_positive_seconds(item, "setup_retry_sec"),
        setup_retry_hint=yaml_str(item, "setup_retry_hint"),
        setup_error_hint=yaml_str(item, "setup_error_hint"),
        finish_eyebrow=yaml_str(item, "finish_eyebrow"),
        finish_title=yaml_str(item, "finish_title"),
        finish_reading_hint=yaml_str(item, "finish_reading_hint"),
        finish_ready_hint=yaml_str(item, "finish_ready_hint"),
        finish_map_label=yaml_str(item, "finish_map_label"),
        timeout_reading_label=yaml_str(item, "timeout_reading_label"),
        timeout_idle_label=yaml_str(item, "timeout_idle_label"),
        error_title=yaml_str(item, "error_title"),
        error_hint=yaml_str(item, "error_hint"),
        history_empty=yaml_str(item, "history_empty"),
        history_label=yaml_str(item, "history_label"),
        prompt_history_empty=yaml_str(item, "prompt_history_empty"),
        llm_detail_checking=yaml_str(item, "llm_detail_checking"),
        llm_detail_down=yaml_str(item, "llm_detail_down"),
        llm_detail_not_loaded=yaml_str(item, "llm_detail_not_loaded"),
        llm_detail_bad_json=yaml_str(item, "llm_detail_bad_json"),
        llm_detail_model_list=yaml_str(item, "llm_detail_model_list"),
        llm_detail_context=yaml_str(item, "llm_detail_context"),
        llm_detail_connected=yaml_str(item, "llm_detail_connected"),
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
