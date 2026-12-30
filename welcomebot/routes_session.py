"""Session poll and arm-choice endpoints."""

from fastapi import APIRouter, Request
from fastapi.responses import Response

from welcomebot.welcome_state import welcome_state

router = APIRouter()


@router.get("/api/session")
async def session_state(request: Request) -> Response:
    """Return the current screen, history, and LLM lamp."""
    snapshot = await welcome_state(request).kiosk.snapshot()
    return Response(content=snapshot.to_json(), media_type="application/json")


@router.post("/api/session/choose")
async def session_choose(request: Request) -> Response:
    """Lock one gauge zone and advance the visit."""
    zone = await _read_zone(request)
    if zone is None:
        return Response(
            content='{"detail":"zone"}',
            status_code=400,
            media_type="application/json",
        )
    snapshot = await welcome_state(request).kiosk.choose(zone)
    return Response(content=snapshot.to_json(), media_type="application/json")


@router.post("/api/session/activity")
async def session_activity(request: Request) -> Response:
    """Reset the idle clock. The arm is in a valid zone."""
    await welcome_state(request).kiosk.note_activity()
    return Response(status_code=204)


async def _read_zone(request: Request) -> int | None:
    loaded = await request.json()
    if not isinstance(loaded, dict):
        return None
    zone = loaded.get("zone")
    if isinstance(zone, bool) or not isinstance(zone, int) or zone < 1:
        return None
    return zone
