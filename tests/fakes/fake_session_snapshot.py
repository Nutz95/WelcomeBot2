"""Build one guide-phase snapshot for native and FastAPI tests."""

from welcomebot.choice_kind import ChoiceKind
from welcomebot.llm_lamp import LlmLamp
from welcomebot.offered_choice import OfferedChoice
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.session_view_state import SessionViewState


def fake_guide_snapshot() -> SessionSnapshot:
    """Return a stable guide screen the tests can publish."""
    return SessionSnapshot(
        view=SessionViewState(
            revision=1,
            phase=SessionPhase.guide,
            eyebrow="Forum",
            title="Choisis ton guide",
            hints=["Lève le bras"],
            choices=[OfferedChoice("nain", "Brume", 1, ChoiceKind.guide)],
            advice="",
            reset_ready=True,
            input_enabled=True,
            timeout_kind="",
            timeout_total_sec=0.0,
            timeout_remaining_sec=0.0,
            history=[],
            stand_indexes=[],
            busy=False,
            guide_avatar="",
            guide_motion="",
            guide_zone=0,
        ),
        timeout_reading_label="",
        timeout_idle_label="",
        finish_map_label="",
        stand_pins=[],
        lamp=LlmLamp.ok,
        lamp_detail="",
    )
