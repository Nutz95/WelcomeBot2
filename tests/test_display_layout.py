"""Portrait and landscape frames plus both rotation senses."""

from welcomebot.display_frame_builder import build_display_frame
from welcomebot.display_layout import DisplayLayout
from welcomebot.display_orientation import DisplayOrientation
from welcomebot.parse_display_orientation import parse_display_orientation
from welcomebot.pointer_mapper import map_pointer


def test_portrait_alias_is_clockwise() -> None:
    assert parse_display_orientation("portrait") == DisplayOrientation.portrait_cw
    assert parse_display_orientation("portrait_ccw") == DisplayOrientation.portrait_ccw
    assert parse_display_orientation("landscape") == DisplayOrientation.landscape


def test_landscape_hdmi_stays_unrotated() -> None:
    frame = build_display_frame(1920, 1080, "landscape")
    assert frame.logical_width == 1920
    assert frame.logical_height == 1080
    assert frame.rotate_deg == 0


def test_portrait_cw_rotates_a_landscape_framebuffer() -> None:
    frame = build_display_frame(1920, 1080, "portrait_cw")
    assert frame.logical_width == 1080
    assert frame.logical_height == 1920
    assert frame.rotate_deg == -90
    mapped = map_pointer(frame, 0, 0)
    assert mapped.x == 0
    assert mapped.y == 1919


def test_portrait_ccw_uses_the_opposite_rotation() -> None:
    frame = build_display_frame(1920, 1080, "portrait_ccw")
    assert frame.rotate_deg == 90
    mapped = map_pointer(frame, 0, 0)
    assert mapped.x == 1079
    assert mapped.y == 0


def test_already_portrait_framebuffer_needs_no_software_rotate() -> None:
    frame = build_display_frame(1080, 1920, "portrait_cw")
    assert frame.rotate_deg == 0
    assert frame.logical_width == 1080


def test_landscape_layout_puts_the_dock_on_the_right() -> None:
    layout = DisplayLayout(1920, 1080, DisplayOrientation.landscape)
    assert layout.dock.x > layout.stage.x
    assert layout.preview.y > layout.gauge.y
    assert layout.timeout.y >= layout.preview.y + layout.preview.height
    assert layout.choices.width == layout.prompt.width


def test_choice_slots_start_below_the_prompt_block() -> None:
    layout = DisplayLayout(900, 1600, DisplayOrientation.portrait_cw)
    slots = layout.choice_slots(layout.prompt.y + layout.prompt.height + 40)
    assert slots.y > layout.prompt.y + layout.prompt.height
    finish = layout.finish_slots(layout.prompt.y + layout.prompt.height + 40)
    assert finish.panel.y < finish.choices.y
    assert finish.choices.height == 64


def test_portrait_layout_puts_gauge_left_and_preview_right() -> None:
    layout = DisplayLayout(1080, 1920, DisplayOrientation.portrait_cw)
    assert layout.dock.y > layout.stage.y
    assert layout.dock.width == 1080
    assert layout.preview.x > layout.gauge.x
    assert layout.timeout.y >= layout.preview.y + layout.preview.height
    assert layout.choices.y > layout.prompt.y + layout.prompt.height
