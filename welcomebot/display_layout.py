"""Place kiosk widgets for landscape or portrait logical surfaces."""

from welcomebot.display_orientation import DisplayOrientation
from welcomebot.finish_slots import FinishSlots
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
        pad = max(8, int(min(self.width, self.height) * 0.012))
        self.lamp = ScreenRect(self.stage.x + self.stage.width - pad - 18, self.stage.y + pad, 18, 18)
        self.wait = ScreenRect(self.stage.x, self.stage.y, self.stage.width, self.stage.height)

    def choice_slots(self, prompt_bottom: int) -> ScreenRect:
        """Place the choice chips under the live prompt block."""
        gap = max(18, int(self.height * 0.02))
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
        gap = max(40, int(self.height * 0.036))
        chip_h = 64
        pad = max(16, int(self.stage.width * 0.03))
        stage_bottom = self.stage.y + self.stage.height - pad
        top = prompt_bottom + gap
        choices = ScreenRect(
            self.choices.x,
            max(top + 80, stage_bottom - chip_h),
            self.choices.width,
            chip_h,
        )
        panel = ScreenRect(
            self.finish.x,
            top,
            self.finish.width,
            max(80, choices.y - gap - top),
        )
        return FinishSlots(panel=panel, choices=choices)

    def _landscape(self) -> None:
        dock_w = max(240, int(self.width * 0.26))
        self.stage = ScreenRect(0, 0, self.width - dock_w, self.height)
        self.dock = ScreenRect(self.width - dock_w, 0, dock_w, self.height)
        self._split_stage(max(18, int(self.stage.width * 0.03)))
        self._split_dock_stack()

    def _portrait(self) -> None:
        dock_h = max(240, int(self.height * 0.34))
        self.stage = ScreenRect(0, 0, self.width, self.height - dock_h)
        self.dock = ScreenRect(0, self.height - dock_h, self.width, dock_h)
        self._split_stage(max(28, int(self.stage.height * 0.035)))
        self._split_dock_row()

    def _split_stage(self, gap: int) -> None:
        pad = max(10, int(self.stage.width * 0.03))
        prompt_h = max(90, int(self.stage.height * 0.30))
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
        pad = max(8, int(min(self.dock.width, self.dock.height) * 0.04))
        gauge_h = max(160, int(self.dock.height * 0.46))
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
        pad = max(8, int(min(self.dock.width, self.dock.height) * 0.04))
        inner_w = max(1, self.dock.width - pad * 3)
        gauge_w = max(160, int(inner_w * 0.46))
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
        pad = max(6, int(min(self.preview.width, self.preview.height) * 0.03))
        timeout_h = max(36, int(self.preview.height * 0.16))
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
