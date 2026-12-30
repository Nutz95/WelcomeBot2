"""wlr-randr adapter that shells out to the Wayland compositor."""

import subprocess


class SubprocessWlrRandr:
    """Run the system `wlr-randr` binary."""

    def report(self) -> str:
        """Return the current compositor report, or empty on failure."""
        try:
            completed = subprocess.run(
                ["wlr-randr"],
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError:
            return ""
        if completed.returncode != 0:
            return ""
        return completed.stdout

    def set_transform(self, output: str, transform: str) -> None:
        """Apply one output transform. Failures are left for the waiter."""
        try:
            subprocess.run(
                ["wlr-randr", "--output", output, "--transform", transform],
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError:
            return
