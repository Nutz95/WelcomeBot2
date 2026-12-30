"""Attract / idle landing page (FastAPI + HTMX shell)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from welcomebot.config_path_templates import templates_dir
from welcomebot.welcome_state import welcome_state

router = APIRouter()
templates = Jinja2Templates(directory=str(templates_dir()))


@router.get("/", response_class=HTMLResponse)
async def attract_page(request: Request) -> HTMLResponse:
    """Render the idle attract screen with demo catalog counts."""
    state = welcome_state(request)
    flow = state.flow
    settings = state.settings
    return templates.TemplateResponse(
        request,
        "attract.html",
        {
            "stand_count": state.stand_count,
            "persona_count": state.persona_count,
            "orientation": settings.display_orientation,
            "cam_stream_url": state.cam_stream_url,
            "choice_hold_sec": settings.choice_hold_sec,
            "choice_idle_sec": settings.choice_idle_sec,
            "ui_profile": settings.ui_profile,
            "ui_poll_ms": settings.ui_poll_ms,
            "guide_eyebrow": flow.guide.eyebrow,
            "guide_title": flow.guide.title,
            "guide_hints": flow.guide.hints,
            "session_poll_ms": flow.timing.session_poll_ms,
            "preview_mode": flow.preview_mode.value,
            "history_label": flow.history.label,
            "history_empty": flow.history.empty,
            "reset_choice_label": flow.choices.reset.label,
            "setup_title": flow.setup.title,
            "setup_hint": flow.setup.hint,
        },
    )
