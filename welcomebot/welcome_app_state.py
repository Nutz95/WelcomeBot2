"""Typed process state attached by the FastAPI composition root."""

from dataclasses import dataclass

from welcomebot.app_settings import AppSettings
from welcomebot.flow_settings import FlowSettings
from welcomebot.host_metrics_publisher import HostMetricsPublisher
from welcomebot.i_gesture_store import IGestureStore
from welcomebot.i_kiosk_dialogue import IKioskDialogue
from welcomebot.i_mqtt_gesture_bridge import IMqttGestureBridge


@dataclass(frozen=True)
class WelcomeAppState:
    """Settings, pose store, MQTT, metrics, camera URL, and the visitor dialogue."""

    settings: AppSettings
    gesture_store: IGestureStore
    mqtt_bridge: IMqttGestureBridge
    metrics: HostMetricsPublisher
    kiosk: IKioskDialogue
    flow: FlowSettings
    cam_stream_url: str
    stand_count: int
    persona_count: int
