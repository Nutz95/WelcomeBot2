"""Read motion parameters from one guide folder mapping."""

from welcomebot.motion_params import DEFAULT_WAVE_HZ, MotionParams
from welcomebot.yaml_fields import (
    YamlMap,
    yaml_map,
    yaml_nested_str,
    yaml_optional_bool,
    yaml_optional_float,
)


def load_motion_params(item: YamlMap) -> MotionParams:
    """Parse the nested motion block of a guide persona file."""
    raw = yaml_map(item, "motion")
    return MotionParams(
        css=yaml_nested_str(raw, "css"),
        wave_hz=yaml_optional_float(raw, "wave_hz", DEFAULT_WAVE_HZ),
        bob=yaml_optional_float(raw, "bob", 0.0),
        hop=yaml_optional_bool(raw, "hop", False),
        swing=yaml_optional_bool(raw, "swing", False),
        angle_base=yaml_optional_float(raw, "angle_base", 0.0),
        angle_span=yaml_optional_float(raw, "angle_span", 0.0),
        scale_x=yaml_optional_float(raw, "scale_x", 0.0),
        scale_y=yaml_optional_float(raw, "scale_y", 0.0),
        spin_deg_per_sec=yaml_optional_float(raw, "spin_deg_per_sec", 0.0),
    )
