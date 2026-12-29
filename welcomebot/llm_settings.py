"""LLM connection settings from the environment."""

from dataclasses import dataclass
import os

_BACKENDS = frozenset({"lmstudio", "basalt", "maixcam2"})
_DEFAULT_URLS = {
    "lmstudio": "http://127.0.0.1:1234/v1",
    "basalt": "http://127.0.0.1:8080/v1",
    "maixcam2": "http://127.0.0.1:8001/v1",
}


@dataclass(frozen=True)
class LlmSettings:
    """Backend, base URL, API key, model id, and optional CA file. The key stays out of logs and git."""

    backend: str
    base_url: str
    api_key: str
    model: str
    ca_file: str

    @staticmethod
    def from_env() -> "LlmSettings":
        """Build settings from WELCOMEBOT_LLM_* variables."""
        backend = os.environ.get("WELCOMEBOT_LLM_BACKEND", "lmstudio").strip().lower()
        if backend not in _BACKENDS:
            raise ValueError("WELCOMEBOT_LLM_BACKEND must be lmstudio, basalt, or maixcam2")
        base_url = os.environ.get("WELCOMEBOT_LLM_BASE_URL", _DEFAULT_URLS[backend])
        api_key = os.environ.get("WELCOMEBOT_LLM_API_KEY", "")
        model = os.environ.get("WELCOMEBOT_LLM_MODEL", "")
        ca_file = os.environ.get("WELCOMEBOT_LLM_CA_FILE", "").strip()
        return LlmSettings(
            backend=backend,
            base_url=base_url.rstrip("/"),
            api_key=api_key,
            model=model.strip(),
            ca_file=ca_file,
        )
