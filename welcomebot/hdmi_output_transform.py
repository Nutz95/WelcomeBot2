"""Read the current transform of one wlr-randr output."""


def hdmi_output_transform(report: str, output_name: str) -> str:
    """Return the Transform value for output_name, or normal."""
    current = ""
    for line in report.splitlines():
        if line and not line.startswith(" "):
            current = line.split()[0]
            continue
        if current != output_name:
            continue
        stripped = line.strip()
        if stripped.startswith("Transform:"):
            value = stripped.split(":", 1)[1].strip()
            return value if value else "normal"
    return "normal"
