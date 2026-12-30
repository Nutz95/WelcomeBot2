"""Place kiosk widgets for landscape or portrait logical surfaces."""

from welcomebot.display_orientation import DisplayOrientation
from welcomebot.finish_slots import FinishSlots
from welcomebot.layout_spacing import (
    CHOICE_GAP_MIN,
    CHOICE_GAP_RATIO,
    DOCK_MIN,
    DOCK_PAD_MIN,
    DOCK_PAD_RATIO,
    FINISH_CHIP_HEIGHT,
    FINISH_GAP_MIN,
    FINISH_GAP_RATIO,
    FINISH_PAD_MIN,
    FINISH_PAD_RATIO,
    FINISH_PANEL_MIN,
    FINISH_RESTART_FLOOR,
    GAUGE_SPAN_MIN,
    GAUGE_SPAN_RATIO,
    LAMP_PAD_MIN,
    LAMP_PAD_RATIO,
    LAMP_SIZE,
    LANDSCAPE_DOCK_RATIO,
    LANDSCAPE_STAGE_GAP_MIN,
    LANDSCAPE_STAGE_GAP_RATIO,
    PORTRAIT_DOCK_RATIO,
    PORTRAIT_STAGE_GAP_MIN,
    PORTRAIT_STAGE_GAP_RATIO,
    PROMPT_HEIGHT_MIN,
    PROMPT_HEIGHT_RATIO,
    STAGE_PAD_MIN,
    STAGE_PAD_RATIO,
    TIMEOUT_HEIGHT_MIN,
    TIMEOUT_HEIGHT_RATIO,
    TIMEOUT_PAD_MIN,
    TIMEOUT_PAD_RATIO,
    layout_span,
)
from welcomebot.screen_rect import ScreenRect


class DisplayLayout:
    """Named rectangles for one logical frame."""

    def __init__(
        self,
        width: int,
        height: int,
        orientation: DisplayOrientation,
    ) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self.orientation = orientation
        if orientation == DisplayOrientation.landscape:
            self._landscape()
        else:
            self._portrait()
        self._place_timeout()
        pad = layout_span(min(self.width, self.height), LAMP_PAD_RATIO, LAMP_PAD_MIN)
        self.lamp = ScreenRect(
            self.stage.x + self.stage.width - pad - LAMP_SIZE,
            self.stage.y + pad,
            LAMP_SIZE,
            LAMP_SIZE,
        )
        self.wait = ScreenRect(self.stage.x, self.stage.y, self.stage.width, self.stage.height)

    def choice_slots(self, prompt_bottom: int) -> ScreenRect:
        """Place the choice chips under the live prompt block."""
        gap = layout_span(self.height, CHOICE_GAP_RATIO, CHOICE_GAP_MIN)
        top = max(self.choices.y, prompt_bottom + gap)
        bottom = self.choices.y + self.choices.height
        return ScreenRect(
            self.choices.x,
            top,
            self.choices.width,
            max(1, bottom - top),
        )

    def finish_slots(self, prompt_bottom: int) -> FinishSlots:
        """Place the finish map above the restart chip."""
        gap = layout_span(self.height, FINISH_GAP_RATIO, FINISH_GAP_MIN)
        pad = layout_span(self.stage.width, FINISH_PAD_RATIO, FINISH_PAD_MIN)
        stage_bottom = self.stage.y + self.stage.height - pad
        top = prompt_bottom + gap
        choices = ScreenRect(
            self.choices.x,
            max(top + FINISH_RESTART_FLOOR, stage_bottom - FINISH_CHIP_HEIGHT),
            self.choices.width,
            FINISH_CHIP_HEIGHT,
        )
        panel = ScreenRect(
            self.finish.x,
            top,
            self.finish.width,
            max(FINISH_PANEL_MIN, choices.y - gap - top),
        )
        return FinishSlots(panel=panel, choices=choices)

    def _landscape(self) -> None:
        dock_w = layout_span(self.width, LANDSCAPE_DOCK_RATIO, DOCK_MIN)
        self.stage = ScreenRect(0, 0, self.width - dock_w, self.height)
        self.dock = ScreenRect(self.width - dock_w, 0, dock_w, self.height)
        self._split_stage(layout_span(self.stage.width, LANDSCAPE_STAGE_GAP_RATIO, LANDSCAPE_STAGE_GAP_MIN))
        self._split_dock_stack()

    def _portrait(self) -> None:
        dock_h = layout_span(self.height, PORTRAIT_DOCK_RATIO, DOCK_MIN)
        self.stage = ScreenRect(0, 0, self.width, self.height - dock_h)
        self.dock = ScreenRect(0, self.height - dock_h, self.width, dock_h)
        self._split_stage(layout_span(self.stage.height, PORTRAIT_STAGE_GAP_RATIO, PORTRAIT_STAGE_GAP_MIN))
        self._split_dock_row()

    def _split_stage(self, gap: int) -> None:
        pad = layout_span(self.stage.width, STAGE_PAD_RATIO, STAGE_PAD_MIN)
        prompt_h = layout_span(self.stage.height, PROMPT_HEIGHT_RATIO, PROMPT_HEIGHT_MIN)
        self.prompt = ScreenRect(
            self.stage.x + pad,
            self.stage.y + pad,
            max(1, self.stage.width - pad * 2),
            prompt_h,
        )
        body_top = self.prompt.y + self.prompt.height + gap
        body_h = max(1, self.stage.y + self.stage.height - body_top - pad)
        self.finish = ScreenRect(self.stage.x + pad, body_top, max(1, self.stage.width - pad * 2), body_h)
        self.choices = ScreenRect(self.stage.x + pad, body_top, max(1, self.stage.width - pad * 2), body_h)

    def _split_dock_stack(self) -> None:
        pad = layout_span(min(self.dock.width, self.dock.height), DOCK_PAD_RATIO, DOCK_PAD_MIN)
        gauge_h = layout_span(self.dock.height, GAUGE_SPAN_RATIO, GAUGE_SPAN_MIN)
        self.gauge = ScreenRect(
            self.dock.x + pad,
            self.dock.y + pad,
            max(1, self.dock.width - pad * 2),
            gauge_h,
        )
        preview_top = self.gauge.y + self.gauge.height + pad
        self.preview = ScreenRect(
            self.dock.x + pad,
            preview_top,
            max(1, self.dock.width - pad * 2),
            max(1, self.dock.y + self.dock.height - preview_top - pad),
        )

    def _split_dock_row(self) -> None:
        pad = layout_span(min(self.dock.width, self.dock.height), DOCK_PAD_RATIO, DOCK_PAD_MIN)
        inner_w = max(1, self.dock.width - pad * 3)
        gauge_w = layout_span(inner_w, GAUGE_SPAN_RATIO, GAUGE_SPAN_MIN)
        self.gauge = ScreenRect(
            self.dock.x + pad,
            self.dock.y + pad,
            gauge_w,
            max(1, self.dock.height - pad * 2),
        )
        preview_x = self.gauge.x + self.gauge.width + pad
        self.preview = ScreenRect(
            preview_x,
            self.dock.y + pad,
            max(1, self.dock.x + self.dock.width - preview_x - pad),
            max(1, self.dock.height - pad * 2),
        )

    def _place_timeout(self) -> None:
        pad = layout_span(min(self.preview.width, self.preview.height), TIMEOUT_PAD_RATIO, TIMEOUT_PAD_MIN)
        timeout_h = layout_span(self.preview.height, TIMEOUT_HEIGHT_RATIO, TIMEOUT_HEIGHT_MIN)
        self.timeout = ScreenRect(
            self.preview.x,
            self.preview.y + self.preview.height - timeout_h,
            self.preview.width,
            timeout_h,
        )
        self.preview = ScreenRect(
            self.preview.x,
            self.preview.y,
            self.preview.width,
            max(1, self.preview.height - timeout_h - pad),
        )
