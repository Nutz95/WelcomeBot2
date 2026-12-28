"""HTTPS clients refuse a missing CA file and accept a present one."""

import asyncio
from pathlib import Path
import subprocess

import pytest

from welcomebot.flow_loader import load_flow
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_stack import LlmStack
from welcomebot.llm_stack_factory import open_llm_stack
from welcomebot.repo_paths import config_path

_OPENSSL_CNF = """[req]
distinguished_name = req_distinguished_name
x509_extensions = v3_ca
prompt = no
[req_distinguished_name]
CN = welcomebot-test-ca
[v3_ca]
basicConstraints = critical,CA:TRUE
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
"""


def test_missing_ca_file_is_rejected(tmp_path: Path) -> None:
    missing = tmp_path / "missing-ca.crt"
    with pytest.raises(ValueError, match="WELCOMEBOT_LLM_CA_FILE"):
        _open_stack(str(missing))


def test_invalid_ca_file_is_rejected(tmp_path: Path) -> None:
    ca_file = tmp_path / "ca.crt"
    ca_file.write_text("placeholder", encoding="utf-8")
    with pytest.raises(ValueError, match="not a CA certificate"):
        _open_stack(str(ca_file))


def test_present_ca_file_opens_the_stack(tmp_path: Path) -> None:
    ca_file = tmp_path / "ca.crt"
    _write_ca(tmp_path, ca_file)
    stack = _open_stack(str(ca_file))
    asyncio.run(stack.client.aclose())


def _write_ca(folder: Path, path: Path) -> None:
    config = folder / "openssl.cnf"
    config.write_text(_OPENSSL_CNF, encoding="utf-8")
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-keyout",
            str(path.with_suffix(".key")),
            "-out",
            str(path),
            "-days",
            "3650",
            "-nodes",
            "-config",
            str(config),
        ],
        check=True,
        capture_output=True,
    )


def _open_stack(ca_file: str) -> LlmStack:
    settings = LlmSettings(
        backend="basalt",
        base_url="https://127.0.0.1:8443/v1",
        api_key="",
        model="qwen4",
        ca_file=ca_file,
    )
    return open_llm_stack(
        settings,
        load_llm_runtime(config_path("llm/runtime.yaml")),
        load_flow(config_path("flow.yaml")),
        "probe",
        "probe",
        "{}",
    )
