"""Camera MJPEG URL assembled from the host environment."""

import os

_DEFAULT_PATH = "/stream"


def cam_stream_url() -> str:
    """Build the MaixCam MJPEG URL from WELCOMEBOT_CAM_* variables."""
    path = os.environ.get("WELCOMEBOT_CAM_MJPEG_PATH", _DEFAULT_PATH)
    if not path.startswith("/"):
        path = f"/{path}"
    base = os.environ.get("WELCOMEBOT_CAM_BASE_URL", "").strip().rstrip("/")
    if base == "":
        raise RuntimeError("Set WELCOMEBOT_CAM_BASE_URL to the camera MJPEG host.")
    return f"{base}{path}"
