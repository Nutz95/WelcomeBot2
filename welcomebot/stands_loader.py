"""Load demo/production stands YAML into StandRecord values."""

from pathlib import Path

from welcomebot.map_pin import MapPin
from welcomebot.stand_record import StandRecord
from welcomebot.yaml_fields import (
    YamlMap,
    yaml_as_map,
    yaml_float,
    yaml_int,
    yaml_map_list,
    yaml_read_map,
    yaml_str,
    yaml_str_list,
)


def load_stands(path: Path) -> list[StandRecord]:
    """Load stands YAML into typed StandRecord values."""
    raw = yaml_read_map(path)
    result: list[StandRecord] = []
    for item in yaml_map_list(raw, "stands"):
        result.append(_parse_stand(item))
    return result


def _parse_stand(item: YamlMap) -> StandRecord:
    pin = yaml_as_map(item.get("map_pin"), "map_pin")
    return StandRecord(
        id=yaml_str(item, "id"),
        index=yaml_int(item, "index"),
        title=yaml_str(item, "title"),
        short_pitch=yaml_str(item, "short_pitch"),
        tags=yaml_str_list(item, "tags"),
        subjects=yaml_str_list(item, "subjects"),
        activities=yaml_str_list(item, "activities"),
        map_pin=MapPin(x=yaml_float(pin, "x"), y=yaml_float(pin, "y")),
    )
