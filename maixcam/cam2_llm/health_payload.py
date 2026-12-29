"""Camera /health JSON matching the host catalog parser."""

import json


def health_payload(model: str, loaded: bool, max_context: int) -> str:
    """Report alias, load flag, and KV context size."""
    return json.dumps(
        {
            "model": model,
            "loaded": loaded,
            "max_context": max_context,
        }
    )
