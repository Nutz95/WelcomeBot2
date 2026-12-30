"""Pick a compositor HDMI transform, or a no-op on hosts without wlr-randr."""

import os
import shutil

from welcomebot.i_output_layout import IOutputLayout
from welcomebot.noop_output_layout import NoopOutputLayout
from welcomebot.subprocess_wlr_randr import SubprocessWlrRandr
from welcomebot.system_sleeper import SystemSleeper
from welcomebot.wlr_output_layout import WlrOutputLayout


def open_output_layout() -> IOutputLayout:
    """Use wlr-randr on Wayland Pi sessions, otherwise leave the display alone."""
    if os.name == "nt":
        return NoopOutputLayout()
    if shutil.which("wlr-randr") is None:
        return NoopOutputLayout()
    return WlrOutputLayout(SubprocessWlrRandr(), SystemSleeper())
