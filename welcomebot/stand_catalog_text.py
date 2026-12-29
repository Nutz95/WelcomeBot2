"""Render stands for the prompts and index them for the floorplan."""

from welcomebot.stand_record import StandRecord


def stands_for_prompt(stands: list[StandRecord], compact: bool = False) -> str:
    """Stand lines the model cites by index on the finish step."""
    if compact:
        return "\n".join(_compact_lines(stands))
    lines = [
        f"- index {stand.index} | {stand.title} | {stand.short_pitch} | tags: {', '.join(stand.tags)}"
        for stand in stands
    ]
    return "\n".join(lines)


def stands_by_index(stands: list[StandRecord]) -> dict[int, StandRecord]:
    """Map stand index to the record that carries its map pin."""
    return {stand.index: stand for stand in stands}


def _compact_lines(stands: list[StandRecord]) -> list[str]:
    return [f"{stand.index} {stand.title}" for stand in stands]
