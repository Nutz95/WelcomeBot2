"""Parse wlr-randr reports and keep HDMI on the native transform."""

from tests.fakes.fake_immediate_sleeper import FakeImmediateSleeper
from tests.fakes.fake_wlr_randr import FakeWlrRandr
from welcomebot.hdmi_output_name import hdmi_output_name
from welcomebot.hdmi_output_transform import hdmi_output_transform
from welcomebot.wlr_output_layout import WlrOutputLayout

_REPORT = """DSI-1 "(null)"
  Transform: normal
HDMI-A-1 "Dell Inc. DELL P2014H"
  Transform: 90
"""


def test_hdmi_output_name_reads_the_hdmi_connector() -> None:
    assert hdmi_output_name(_REPORT) == "HDMI-A-1"


def test_hdmi_output_transform_reads_the_named_output() -> None:
    assert hdmi_output_transform(_REPORT, "HDMI-A-1") == "90"
    assert hdmi_output_transform(_REPORT, "DSI-1") == "normal"


def test_apply_forces_hdmi_back_to_normal() -> None:
    randr = FakeWlrRandr("90")
    layout = WlrOutputLayout(randr, FakeImmediateSleeper())
    layout.apply()
    assert randr.sets == ["HDMI-A-1:normal"]
    layout.restore()
    assert randr.sets == ["HDMI-A-1:normal", "HDMI-A-1:90"]


def test_apply_raises_when_the_transform_does_not_stick() -> None:
    sleeper = FakeImmediateSleeper()
    layout = WlrOutputLayout(FakeWlrRandr("90", stick=False), sleeper)
    try:
        layout.apply()
    except RuntimeError as error:
        assert "normal" in str(error)
        assert sleeper.seconds == [0.05] * 10
        return
    raise AssertionError("expected HDMI wait to fail")
