"""Basalt /health maps onto the shared loaded-model state."""

from welcomebot.basalt_health_parser import parse_basalt_health


def test_loaded_alias_reports_context() -> None:
    payload = '{"loaded": true, "model": "qwen4", "max_context": 65536}'
    state = parse_basalt_health(payload, "qwen4")
    assert state.found
    assert state.loaded
    assert state.context_tokens == 65536


def test_other_alias_is_not_loaded() -> None:
    payload = '{"loaded": true, "model": "other", "max_context": 65536}'
    state = parse_basalt_health(payload, "qwen4")
    assert not state.found
    assert not state.loaded
    assert state.context_tokens == 0
