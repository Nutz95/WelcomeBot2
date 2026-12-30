"""YAML roots are validated before loaders read fields."""

from pathlib import Path

import pytest

from welcomebot.repo_paths import config_path
from welcomebot.yaml_fields import yaml_read_map


def test_stands_yaml_keeps_nested_map_pins() -> None:
    raw = yaml_read_map(config_path("stands.yaml"))
    stands = raw["stands"]
    assert isinstance(stands, list)
    first = stands[0]
    assert isinstance(first, dict)
    pin = first["map_pin"]
    assert isinstance(pin, dict)
    assert "x" in pin


def test_yaml_list_root_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "list.yaml"
    path.write_text("- item\n", encoding="utf-8")
    with pytest.raises(ValueError, match="mapping"):
        yaml_read_map(path)


def test_yaml_null_value_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "null.yaml"
    path.write_text("name:\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported YAML node"):
        yaml_read_map(path)
