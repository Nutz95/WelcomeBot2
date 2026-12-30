"""In-memory wlr-randr stand-in for HDMI layout tests."""

_TEMPLATE = """DSI-1 "(null)"
  Transform: normal
HDMI-A-1 "Dell Inc. DELL P2014H"
  Transform: {hdmi}
"""


class FakeWlrRandr:
    """Record transform requests and serve a matching report."""

    def __init__(self, hdmi: str = "90", stick: bool = True) -> None:
        self._hdmi = hdmi
        self._stick = stick
        self.sets: list[str] = []

    def report(self) -> str:
        """Return a two-output compositor report."""
        return _TEMPLATE.format(hdmi=self._hdmi)

    def set_transform(self, output: str, transform: str) -> None:
        """Remember the request and optionally apply it to HDMI."""
        self.sets.append(f"{output}:{transform}")
        if self._stick and output == "HDMI-A-1":
            self._hdmi = transform
