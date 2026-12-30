"""Process-environment settings for the host WelcomeBot app."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppSettings:
    """Runtime knobs loaded from environment variables."""

    mqtt_host: str
    mqtt_port: int
    mqtt_topic_gesture: str
    mqtt_topic_metrics: str
    metrics_period_ms: int
    display_orientation: str
    choice_hold_sec: float
    choice_idle_sec: float
    ui_profile: str
    ui_poll_ms: int
    kiosk_fullscreen: bool

    @staticmethod
    def from_env() -> "AppSettings":
        """Build settings from WELCOMEBOT_* environment variables."""
        mqtt_host = os.environ.get("WELCOMEBOT_MQTT_HOST", "127.0.0.1")
        mqtt_port = int(os.environ.get("WELCOMEBOT_MQTT_PORT", "1883"))
        topic = os.environ.get(
            "WELCOMEBOT_MQTT_TOPIC_GESTURE",
            "welcomebot/cam/gesture",
        )
        metrics_topic = os.environ.get(
            "WELCOMEBOT_MQTT_TOPIC_METRICS",
            "welcomebot/host/metrics",
        )
        metrics_period_ms = int(os.environ.get("WELCOMEBOT_METRICS_PERIOD_MS", "1000"))
        orientation = os.environ.get("WELCOMEBOT_DISPLAY_ORIENTATION", "portrait")
        hold_sec = float(os.environ.get("WELCOMEBOT_CHOICE_HOLD_SEC", "5"))
        idle_sec = float(os.environ.get("WELCOMEBOT_CHOICE_IDLE_SEC", "5"))
        profile = os.environ.get("WELCOMEBOT_UI_PROFILE", "desktop").strip().lower()
        if profile not in {"desktop", "kiosk"}:
            profile = "desktop"
        poll_default = "250" if profile == "kiosk" else "200"
        poll_ms = int(os.environ.get("WELCOMEBOT_UI_POLL_MS", poll_default))
        fullscreen_raw = os.environ.get("WELCOMEBOT_KIOSK_FULLSCREEN", "").strip()
        kiosk_fullscreen = fullscreen_raw == "1" or (fullscreen_raw == "" and os.name != "nt")
        return AppSettings(
            mqtt_host=mqtt_host,
            mqtt_port=mqtt_port,
            mqtt_topic_gesture=topic,
            mqtt_topic_metrics=metrics_topic,
            metrics_period_ms=max(200, metrics_period_ms),
            display_orientation=orientation,
            choice_hold_sec=hold_sec,
            choice_idle_sec=idle_sec,
            ui_profile=profile,
            ui_poll_ms=max(50, poll_ms),
            kiosk_fullscreen=kiosk_fullscreen,
        )
