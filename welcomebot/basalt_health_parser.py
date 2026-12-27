"""Read Basalt /health into the shared model-load state."""

import json

from welcomebot.model_load_state import ModelLoadState


def parse_basalt_health(payload: str, model_id: str) -> ModelLoadState:
    """Map Basalt health JSON onto found, loaded, and context size."""
    try:
        loaded = json.loads(payload)
    except json.JSONDecodeError as error:
        raise ValueError("basalt health is not JSON") from error
    if not isinstance(loaded, dict):
        raise ValueError("basalt health is not a mapping")
    reported = loaded.get("model")
    model_name = reported if isinstance(reported, str) else ""
    found = model_name == model_id
    is_loaded = found and loaded.get("loaded") is True
    raw_context = loaded.get("max_context")
    context = raw_context if isinstance(raw_context, int) and not isinstance(raw_context, bool) else 0
    if context < 0:
        context = 0
    return ModelLoadState(
        found=found,
        loaded=is_loaded,
        context_tokens=context if is_loaded else 0,
    )
