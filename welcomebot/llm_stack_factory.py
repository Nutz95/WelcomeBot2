"""Build the LM Studio, Basalt, or MaixCAM2 stack from settings."""

from pathlib import Path
import ssl

import httpx

from welcomebot.flow_settings import FlowSettings
from welcomebot.health_catalog import HealthCatalog
from welcomebot.llm_health import LlmHealth
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_stack import LlmStack
from welcomebot.lmstudio_catalog import LmStudioCatalog
from welcomebot.lmstudio_client import LmStudioClient
from welcomebot.loaded_model_client import LoadedModelClient

_HEALTH_BACKENDS = frozenset({"basalt", "maixcam2"})


def open_llm_stack(
    settings: LlmSettings,
    runtime: LlmRuntimeExpectations,
    flow: FlowSettings,
    probe_system: str,
    probe_user: str,
    probe_schema: str,
) -> LlmStack:
    """Inject the catalog and client that match WELCOMEBOT_LLM_BACKEND."""
    verify = _http_verify(settings.ca_file)
    http = httpx.AsyncClient(
        timeout=httpx.Timeout(
            runtime.request_timeout_sec,
            connect=runtime.connect_timeout_sec,
        ),
        verify=verify,
    )
    if settings.backend in _HEALTH_BACKENDS:
        catalog = HealthCatalog(settings, http)
        client = LoadedModelClient(settings, runtime, http, catalog)
    elif settings.backend == "lmstudio":
        client = LmStudioClient(settings, runtime, http)
        catalog = LmStudioCatalog(client)
    else:
        raise ValueError("WELCOMEBOT_LLM_BACKEND must be lmstudio, basalt, or maixcam2")
    health = LlmHealth(
        client,
        catalog,
        runtime,
        flow,
        settings.model,
        probe_system,
        probe_user,
        probe_schema,
    )
    return LlmStack(client=client, health=health)


def _http_verify(ca_file: str) -> bool | ssl.SSLContext:
    if ca_file == "":
        return True
    path = Path(ca_file)
    if not path.is_file():
        raise ValueError(f"WELCOMEBOT_LLM_CA_FILE is missing: {ca_file}")
    try:
        return ssl.create_default_context(cafile=str(path))
    except ssl.SSLError as error:
        raise ValueError(f"WELCOMEBOT_LLM_CA_FILE is not a CA certificate: {ca_file}") from error
