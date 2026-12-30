"""Load the visitor language guard from YAML."""

from pathlib import Path

from welcomebot.language_rule import LanguageRule
from welcomebot.language_rules import LanguageRules
from welcomebot.yaml_fields import yaml_map_list, yaml_read_map, yaml_str


def load_language_rules(path: Path) -> LanguageRules:
    """Load banned forms and their preferred French replacements."""
    raw = yaml_read_map(path)
    avoid = yaml_map_list(raw, "avoid")
    if not avoid:
        raise ValueError(f"language config missing avoid list: {path}")
    rules: list[LanguageRule] = []
    for item in avoid:
        rules.append(LanguageRule(banned=yaml_str(item, "banned"), prefer=yaml_str(item, "prefer")))
    return LanguageRules(avoid=rules)
