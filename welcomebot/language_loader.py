"""Load the visitor language guard from YAML."""

from pathlib import Path
from typing import cast

import yaml

from welcomebot.language_rule import LanguageRule
from welcomebot.language_rules import LanguageRules
from welcomebot.yaml_fields import YamlMap, yaml_str


def load_language_rules(path: Path) -> LanguageRules:
    """Load banned forms and their preferred French replacements."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"language config must be a mapping: {path}")
    avoid_raw = raw.get("avoid")
    if not isinstance(avoid_raw, list) or not avoid_raw:
        raise ValueError(f"language config missing avoid list: {path}")
    rules: list[LanguageRule] = []
    for item in avoid_raw:
        if not isinstance(item, dict):
            raise ValueError("each language rule must be a mapping")
        mapped = cast(YamlMap, item)
        rules.append(LanguageRule(banned=yaml_str(mapped, "banned"), prefer=yaml_str(mapped, "prefer")))
    return LanguageRules(avoid=rules)
