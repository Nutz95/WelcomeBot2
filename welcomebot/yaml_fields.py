"""Shared typed field readers for YAML config mappings."""

from pathlib import Path
from typing import TypeAlias

import yaml

YamlScalar: TypeAlias = str | int | float | bool
YamlValue: TypeAlias = YamlScalar | list["YamlValue"] | dict[str, "YamlValue"]
YamlMap: TypeAlias = dict[str, YamlValue]


def yaml_read_map(path: Path) -> YamlMap:
    """Load a YAML file, require a mapping root, and reject unsupported nodes."""
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    return _checked_map(loaded, str(path))


def yaml_str(item: YamlMap, key: str) -> str:
    """Read a required non-empty string field."""
    value = item.get(key)
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"missing string field {key!r}")
    return value


def yaml_int(item: YamlMap, key: str) -> int:
    """Read a required integer field. Booleans are not integers here."""
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"missing int field {key!r}")
    return value


def yaml_float(item: YamlMap, key: str) -> float:
    """Read a required numeric field as float."""
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"missing number field {key!r}")
    return float(value)


def yaml_map(item: YamlMap, key: str) -> dict[str, YamlScalar]:
    """Read a required nested mapping of scalar fields."""
    nested = yaml_as_map(item.get(key), key)
    result: dict[str, YamlScalar] = {}
    for nested_key, nested_value in nested.items():
        if not isinstance(nested_value, (str, int, float, bool)):
            raise ValueError(f"field {key!r} must contain scalars")
        result[nested_key] = nested_value
    return result


def yaml_as_map(value: YamlValue | None, key: str) -> YamlMap:
    """Require a mapping node that was already validated at load time."""
    if not isinstance(value, dict):
        raise ValueError(f"missing mapping field {key!r}")
    return value


def yaml_map_list(item: YamlMap, key: str) -> list[YamlMap]:
    """Read a required list of mappings. An empty list is allowed."""
    value = item.get(key)
    if not isinstance(value, list):
        raise ValueError(f"missing mapping list {key!r}")
    result: list[YamlMap] = []
    for entry in value:
        result.append(yaml_as_map(entry, key))
    return result


def yaml_optional_float(item: dict[str, YamlScalar], key: str, default: float) -> float:
    """Read an optional numeric field from a nested mapping."""
    value = item.get(key)
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"missing number field {key!r}")
    return float(value)


def yaml_optional_bool(item: dict[str, YamlScalar], key: str, default: bool) -> bool:
    """Read an optional boolean field from a nested mapping."""
    value = item.get(key)
    if value is None:
        return default
    if not isinstance(value, bool):
        raise ValueError(f"missing bool field {key!r}")
    return value


def yaml_nested_str(item: dict[str, YamlScalar], key: str) -> str:
    """Read a required non-empty string from a nested mapping."""
    value = item.get(key)
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"missing string field {key!r}")
    return value


def yaml_str_list(item: YamlMap, key: str) -> list[str]:
    """Read a string list field. A missing field reads as empty."""
    value = item.get(key)
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"field {key!r} must be a list")
    result: list[str] = []
    for entry in value:
        if not isinstance(entry, str):
            raise ValueError(f"field {key!r} must contain strings")
        result.append(entry)
    return result


def _checked_map(raw, label: str) -> YamlMap:
    if not isinstance(raw, dict):
        raise ValueError(f"config must be a mapping: {label}")
    result: YamlMap = {}
    for key, value in raw.items():
        if not isinstance(key, str):
            raise ValueError(f"config keys must be strings: {label}")
        result[key] = _checked_value(value, f"{label}.{key}")
    return result


def _checked_value(raw, label: str) -> YamlValue:
    if isinstance(raw, bool) or isinstance(raw, (str, int, float)):
        return raw
    if isinstance(raw, list):
        return [_checked_value(entry, f"{label}[]") for entry in raw]
    if isinstance(raw, dict):
        return _checked_map(raw, label)
    raise ValueError(f"unsupported YAML node at {label}")
