"""Native WelcomeBot kiosk: MQTT, LLM session, pygame window."""

from welcomebot.app_settings import AppSettings
from welcomebot.avatar_store import AvatarStore
from welcomebot.cam_stream_url import cam_stream_url
from welcomebot.choice_hold import ChoiceHold
from welcomebot.gesture_store import GestureStore
from welcomebot.kiosk_async_loop import KioskAsyncLoop
from welcomebot.kiosk_boot import boot_kiosk
from welcomebot.kiosk_event import kiosk_event
from welcomebot.kiosk_loop import KioskLoop
from welcomebot.kiosk_session_pump import KioskSessionPump
from welcomebot.kiosk_wiring import open_kiosk
from welcomebot.mqtt_gesture_bridge import MqttGestureBridge
from welcomebot.open_frame_presenter import open_frame_presenter
from welcomebot.open_host_metrics_publisher import open_host_metrics_publisher
from welcomebot.open_output_layout import open_output_layout
from welcomebot.open_pose_overlay import open_pose_overlay
from welcomebot.open_preview_source import open_preview_source
from welcomebot.paho_mqtt_pose_client import PahoMqttPoseClient
from welcomebot.preview_mode import PreviewMode
from welcomebot.system_clock import SystemClock


def main() -> None:
    """Start the visitor session and the fullscreen 2D window."""
    settings = AppSettings.from_env()
    store = GestureStore(SystemClock())
    kiosk = open_kiosk()
    metrics = open_host_metrics_publisher(settings, "kiosk")
    bridge = MqttGestureBridge(
        PahoMqttPoseClient(),
        settings.mqtt_host,
        settings.mqtt_port,
        settings.mqtt_topic_gesture,
        store,
    )
    async_loop = KioskAsyncLoop()
    pump = KioskSessionPump(kiosk.dialogue)
    preview = open_preview_source(
        kiosk.flow.preview_mode,
        _preview_url(kiosk.flow.preview_mode),
    )
    overlay = open_pose_overlay(kiosk.flow.preview_mode)
    output = open_output_layout()
    presenter = open_frame_presenter()
    hold = ChoiceHold(
        int(settings.choice_hold_sec * 1000),
        int(settings.choice_idle_sec * 1000),
    )
    metrics.start()
    _start_bridge(bridge)
    async_loop.start()
    async_loop.spawn(kiosk.health.loop())
    retry_sec = kiosk.flow.timing.setup_retry_sec
    async_loop.spawn(boot_kiosk(kiosk.client, kiosk.profiler, kiosk.dialogue, retry_sec))
    async_loop.spawn(pump.serve())
    preview.start()
    try:
        output.apply()
        KioskLoop(
            settings.kiosk_fullscreen,
            settings.display_orientation,
            store,
            pump,
            preview,
            AvatarStore(),
            hold,
            presenter,
            kiosk.flow.preview_mode,
            overlay,
            kiosk.motions,
        ).run()
    finally:
        output.restore()
        preview.stop()
        pump.stop()
        bridge.stop()
        async_loop.run(kiosk.client.aclose())
        async_loop.stop()
        metrics.stop()


def _preview_url(preview_mode: PreviewMode) -> str:
    if preview_mode == PreviewMode.camera:
        return cam_stream_url()
    return ""


def _start_bridge(bridge: MqttGestureBridge) -> None:
    try:
        bridge.start()
    except OSError as error:
        kiosk_event(f"mqtt bridge start deferred: {error}")


if __name__ == "__main__":
    main()
