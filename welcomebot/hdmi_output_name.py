"""Read the HDMI connector name from a wlr-randr report."""


def hdmi_output_name(report: str) -> str:
    """Return the first HDMI output id, or an empty string."""
    for line in report.splitlines():
        if line.startswith("HDMI"):
            return line.split()[0]
    return ""
