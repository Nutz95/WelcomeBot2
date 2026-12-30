"""FastAPI application factory for the host WelcomeBot UI."""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from welcomebot.app_settings import AppSettings
from welcomebot.cam_stream_url import cam_stream_url
from welcomebot.gesture_store import GestureStore
from welcomebot.kiosk_boot import boot_kiosk
from welcomebot.kiosk_event import kiosk_event
from welcomebot.kiosk_wiring import open_kiosk
from welcomebot.mqtt_gesture_bridge import MqttGestureBridge
from welcomebot.open_host_metrics_publisher import open_host_metrics_publisher
from welcomebot.paho_mqtt_pose_client import PahoMqttPoseClient
from welcomebot.routes_attract import router as attract_router
from welcomebot.routes_cam_stream import router as cam_stream_router
from welcomebot.routes_gesture import router as gesture_router
from welcomebot.routes_session import router as session_router
from welcomebot.system_clock import SystemClock
from welcomebot.welcome_app_state import WelcomeAppState


@asynccontextmanager
async def _lifespan(app: FastAPI):
    settings = AppSettings.from_env()
    store = GestureStore(SystemClock())
    bridge = MqttGestureBridge(
        PahoMqttPoseClient(),
        settings.mqtt_host,
        settings.mqtt_port,
        settings.mqtt_topic_gesture,
        store,
    )
    metrics = open_host_metrics_publisher(settings, "web")
    kiosk = open_kiosk()
    app.state.welcome = WelcomeAppState(
        settings=settings,
        gesture_store=store,
        mqtt_bridge=bridge,
        metrics=metrics,
        kiosk=kiosk.dialogue,
        flow=kiosk.flow,
        cam_stream_url=cam_stream_url(),
        stand_count=kiosk.stand_count,
        persona_count=kiosk.persona_count,
    )
    health_task = asyncio.create_task(kiosk.health.loop())
    profile_task = asyncio.create_task(
        boot_kiosk(kiosk.client, kiosk.profiler, kiosk.dialogue, kiosk.flow.timing.setup_retry_sec)
    )
    try:
        bridge.start()
    except OSError as error:
        kiosk_event(f"mqtt bridge start deferred: {error}")
    try:
        metrics.start()
    except OSError as error:
        kiosk_event(f"metrics publisher start deferred: {error}")
    try:
        yield
    finally:
        profile_task.cancel()
        health_task.cancel()
        metrics.stop()
        bridge.stop()
        await kiosk.client.aclose()


logging.getLogger("uvicorn.access").disabled = True


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application instance."""
    app = FastAPI(title="WelcomeBot", lifespan=_lifespan)
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.include_router(attract_router)
    app.include_router(gesture_router)
    app.include_router(cam_stream_router)
    app.include_router(session_router)
    return app


app = create_app()
