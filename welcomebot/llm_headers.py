"""HTTP headers for an OpenAI-compatible LLM server."""


def llm_headers(api_key: str) -> dict[str, str]:
    """JSON headers, plus a bearer token when a key is configured."""
    headers = {"Content-Type": "application/json"}
    if api_key != "":
        headers["Authorization"] = f"Bearer {api_key}"
    return headers
