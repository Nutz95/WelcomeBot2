"""Keep the Pi HDMI output in its native landscape transform."""

from welcomebot.hdmi_output_name import hdmi_output_name
from welcomebot.hdmi_output_transform import hdmi_output_transform
from welcomebot.i_sleeper import ISleeper
from welcomebot.i_wlr_randr import IWlrRandr

_WAIT_SEC = 0.05
_WAIT_TRIES = 10


class WlrOutputLayout:
    """Keep HDMI unrotated so the kiosk can GPU-rotate a portrait frame."""

    def __init__(self, randr: IWlrRandr, sleeper: ISleeper) -> None:
        self._randr = randr
        self._sleeper = sleeper
        self._output = ""
        self._previous = "normal"

    def apply(self) -> None:
        """Force HDMI back to the native landscape transform."""
        report = self._randr.report()
        self._output = hdmi_output_name(report)
        if self._output == "":
            return
        self._previous = hdmi_output_transform(report, self._output)
        self._randr.set_transform(self._output, "normal")
        self._wait_for("normal")

    def restore(self) -> None:
        """Put HDMI back to the transform captured by apply."""
        if self._output == "":
            return
        previous = self._previous
        self._randr.set_transform(self._output, previous)
        self._wait_for(previous)
        self._output = ""

    def _wait_for(self, transform: str) -> None:
        for _ in range(_WAIT_TRIES):
            report = self._randr.report()
            if hdmi_output_transform(report, self._output) == transform:
                return
            self._sleeper.sleep(_WAIT_SEC)
        raise RuntimeError(f"HDMI transform did not become {transform}")
