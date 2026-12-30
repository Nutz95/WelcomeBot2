"""Read the typed WelcomeBot state from a FastAPI request."""

from fastapi import Request

from welcomebot.welcome_app_state import WelcomeAppState


def welcome_state(request: Request) -> WelcomeAppState:
    """Return the composition-root state, or fail when the app is not wired."""
    state = request.app.state.welcome
    if not isinstance(state, WelcomeAppState):
        raise RuntimeError("welcome app state is not wired")
    return state
