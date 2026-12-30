"""One visitor moving from guide pick through model-sized steps."""

import random

from welcomebot.choice_deck import answer_deck, finish_deck, guide_deck, retry_deck
from welcomebot.choice_kind import ChoiceKind
from welcomebot.choose_outcome import ChooseOutcome
from welcomebot.dialogue_history_text import history_block
from welcomebot.dialogue_turn import DialogueTurn
from welcomebot.flow_settings import FlowSettings
from welcomebot.guide_draw import GuideDraw
from welcomebot.kiosk_event import kiosk_event
from welcomebot.offered_choice import OfferedChoice
from welcomebot.parsed_step import ParsedStep
from welcomebot.phase_copy import PhaseCopy
from welcomebot.session_phase import SessionPhase
from welcomebot.step_kind import StepKind
from welcomebot.session_view_state import SessionViewState
from welcomebot.timeout_view import TimeoutView
from welcomebot.turn_view import TurnView


class DialogueSession:
    """Step machine. Step count comes from the model. Reset, finish, and idle return to guides."""

    def __init__(
        self,
        flow: FlowSettings,
        guides: GuideDraw,
        known_stand_indexes: set[int],
    ) -> None:
        self._flow = flow
        self._guides = guides
        self._known_stand_indexes = set(known_stand_indexes)
        self._phase = SessionPhase.guide
        self._revision = 0
        self._generation = 0
        self._prompt = ""
        self._advice = ""
        self._guide_alias = ""
        self._guide_voice = ""
        self._guide_avatar = ""
        self._guide_motion = ""
        self._guide_zone = 0
        self._last_choice = ""
        self._opening = True
        self._choices: list[OfferedChoice] = []
        self._history: list[DialogueTurn] = []
        self._stand_indexes: list[int] = []
        self._idle_deadline = 0.0
        self._finish_deadline = 0.0
        self._started = False
        self._wait_hint = ""
        self._setup_hint = flow.setup.hint
        self._copy = _phase_copy(flow)

    def start(self, now: float) -> None:
        """Open the guide screen once. Tests and a ready salon use this."""
        if self._started:
            return
        self._started = True
        self._open_guides(now, "ouverture")

    def begin_setup(self) -> None:
        """Hold the salon on the preparation screen until the strategy exists."""
        self._hold_setup(self._flow.setup.hint, "phase: preparation des stands")

    def open_for_visitors(self, now: float) -> None:
        """Leave preparation once the stand strategy is installed."""
        self._open_guides(now, "strategie prete")

    def retry_setup(self) -> None:
        """Stay on preparation and say that the LLM link will be tried again."""
        self._hold_setup(self._flow.setup.retry_hint, "phase: nouvelle tentative serveur")

    def fail_setup(self) -> None:
        """Stay on preparation and stop when the stand strategy cannot be built."""
        self._hold_setup(self._flow.setup.error_hint, "phase: strategie absente, questionnaire bloque")

    def note_activity(self, now: float) -> None:
        """Push the idle deadline while an arm sits in a valid zone."""
        if self._clock_paused():
            return
        self._idle_deadline = now + self._flow.timing.session_idle_sec

    def generation(self) -> int:
        """Token that drops a late model reply after a restart."""
        return self._generation

    def tick(self, now: float) -> None:
        """Restart on the long idle timeout. The finish read time only arms reset."""
        if not self._started or self._clock_paused():
            return
        if self._idle_deadline > 0 and now >= self._idle_deadline:
            self._open_guides(now, "inactivite")

    def choose(self, zone: int, now: float) -> ChooseOutcome:
        """Accept a locked zone. Reset restarts. Finish waits until the read time."""
        picked = _choice_at(self._choices, zone)
        if picked is None or not self._arm_ready(now):
            return ChooseOutcome(accepted=False, run_model=False)
        if picked.kind == ChoiceKind.reset:
            reason = "bouton fin" if self._phase == SessionPhase.finish else "choix visiteur"
            kiosk_event(f"choix valide: zone {zone} — {picked.label}")
            self._open_guides(now, reason)
            return ChooseOutcome(accepted=True, run_model=False)
        if self._phase in {SessionPhase.thinking, SessionPhase.finish}:
            return ChooseOutcome(accepted=False, run_model=False)
        kiosk_event(f"choix valide: zone {zone} — {picked.label}")
        if picked.kind == ChoiceKind.guide:
            self._guide_alias = picked.label
            self._guide_voice = self._guides.voice_for(picked.label)
            self._guide_avatar = picked.avatar
            self._guide_motion = picked.motion
            self._guide_zone = picked.zone
            self._last_choice = picked.label
            self._opening = True
            return ChooseOutcome(accepted=True, run_model=True)
        if picked.kind == ChoiceKind.retry:
            return ChooseOutcome(accepted=True, run_model=True)
        if picked.kind == ChoiceKind.answer:
            self._remember_answer(picked.label)
            return ChooseOutcome(accepted=True, run_model=True)
        return ChooseOutcome(accepted=False, run_model=False)

    def begin_wait(self) -> None:
        """Show the wait screen and pause the idle timeout."""
        self._phase = SessionPhase.thinking
        self._idle_deadline = 0.0
        self._wait_hint = _random_hint(self._flow.thinking.hints)
        self._revision += 1
        kiosk_event(f"phase: reflexion — {self._wait_hint}")

    def apply_step(self, step: ParsedStep, now: float) -> None:
        """Publish an ask step, or the finish advice with its stand indexes."""
        self._stand_indexes = _known_stands(step.stand_indexes, self._known_stand_indexes)
        if step.kind == StepKind.finish:
            self._advice = step.prompt
            self._phase = SessionPhase.finish
            self._choices = finish_deck(self._flow)
            self._finish_deadline = now + self._flow.timing.finish_read_sec
        else:
            self._prompt = step.prompt
            self._advice = ""
            self._phase = SessionPhase.ask
            self._choices = answer_deck(step.choices, self._flow)
            self._finish_deadline = 0.0
        self._revision += 1
        self._idle_deadline = now + self._flow.timing.session_idle_sec
        _log_published(self._phase, self._prompt or self._advice, self._choices)

    def apply_error(self, now: float) -> None:
        """Show retry plus reset when the model call fails."""
        self._phase = SessionPhase.error
        self._advice = ""
        self._stand_indexes = []
        self._finish_deadline = 0.0
        self._choices = retry_deck(self._flow)
        self._revision += 1
        self._idle_deadline = now + self._flow.timing.session_idle_sec
        kiosk_event("phase: erreur modele")

    def turn_view(self) -> TurnView:
        """Export prompt fields for the next model call."""
        return TurnView(
            guide_alias=self._guide_alias,
            guide_voice=self._guide_voice,
            history_block=history_block(self._history, self._flow.history.prompt_empty),
            last_choice=self._last_choice,
            opening=self._opening,
            answered=len(self._history),
        )

    def view_state(self, now: float) -> SessionViewState:
        """Copy the screen the kiosk should show at this instant."""
        timeout = self.timeout_at(now)
        return SessionViewState(
            revision=self._revision,
            phase=self._phase,
            eyebrow=self._eyebrow(),
            title=self._title(),
            hints=self._hints(now),
            choices=self._choices,
            advice=self._advice,
            reset_ready=self._arm_ready(now),
            input_enabled=self._input_enabled(now),
            timeout_kind=timeout.kind,
            timeout_total_sec=timeout.total_sec,
            timeout_remaining_sec=timeout.remaining_sec,
            history=self._history,
            stand_indexes=self._stand_indexes,
            busy=self._phase == SessionPhase.thinking,
            guide_avatar=self._guide_avatar,
            guide_motion=self._guide_motion,
            guide_zone=self._guide_zone,
        )

    def timeout_at(self, now: float) -> TimeoutView:
        """Which countdown the UI should draw, if any."""
        if self._clock_paused():
            return TimeoutView(kind="", total_sec=0.0, remaining_sec=0.0)
        if self._phase == SessionPhase.finish and not self._reset_ready(now):
            return TimeoutView(
                kind="reading",
                total_sec=self._flow.timing.finish_read_sec,
                remaining_sec=max(0.0, self._finish_deadline - now),
            )
        if self._idle_deadline > 0:
            return TimeoutView(
                kind="idle",
                total_sec=self._flow.timing.session_idle_sec,
                remaining_sec=max(0.0, self._idle_deadline - now),
            )
        return TimeoutView(kind="", total_sec=0.0, remaining_sec=0.0)

    def _clock_paused(self) -> bool:
        return self._phase in {SessionPhase.thinking, SessionPhase.preparing}

    def _input_enabled(self, now: float) -> bool:
        if self._phase == SessionPhase.thinking:
            return False
        return self._arm_ready(now)

    def _arm_ready(self, now: float) -> bool:
        if self._phase == SessionPhase.preparing:
            return False
        if self._phase == SessionPhase.finish:
            return self._reset_ready(now)
        return True

    def _reset_ready(self, now: float) -> bool:
        return self._finish_deadline > 0 and now >= self._finish_deadline

    def _remember_answer(self, label: str) -> None:
        self._history.append(DialogueTurn(prompt=self._prompt, choice_label=label))
        self._last_choice = label
        self._opening = False

    def _hold_setup(self, hint: str, event: str) -> None:
        if self._started and self._phase == SessionPhase.preparing and self._setup_hint == hint:
            return
        self._started = True
        self._phase = SessionPhase.preparing
        self._setup_hint = hint
        self._choices = []
        self._prompt = ""
        self._advice = ""
        self._idle_deadline = 0.0
        self._revision += 1
        kiosk_event(event)

    def _open_guides(self, now: float, reason: str) -> None:
        kiosk_event(f"phase: guide — {reason}")
        self._generation += 1
        self._phase = SessionPhase.guide
        self._prompt = ""
        self._advice = ""
        self._guide_alias = ""
        self._guide_voice = ""
        self._guide_avatar = ""
        self._guide_motion = ""
        self._guide_zone = 0
        self._last_choice = ""
        self._opening = True
        self._history = []
        self._stand_indexes = []
        self._finish_deadline = 0.0
        self._choices = guide_deck(self._guides.offer(), self._flow)
        self._revision += 1
        self._idle_deadline = now + self._flow.timing.session_idle_sec

    def _title(self) -> str:
        title = self._copy[self._phase].title
        return title if title != "" else self._prompt

    def _eyebrow(self) -> str:
        return self._copy[self._phase].eyebrow

    def _hints(self, now: float) -> list[str]:
        if self._phase == SessionPhase.thinking:
            if self._wait_hint == "":
                return []
            return [self._wait_hint]
        if self._phase == SessionPhase.preparing:
            return [self._setup_hint]
        if self._phase == SessionPhase.finish:
            if self._reset_ready(now):
                return [self._flow.finish.ready_hint]
            return [self._flow.finish.reading_hint]
        return list(self._copy[self._phase].hints)


def _phase_copy(flow: FlowSettings) -> dict[SessionPhase, PhaseCopy]:
    return {
        SessionPhase.preparing: PhaseCopy(
            eyebrow=flow.setup.title,
            title=flow.setup.title,
            hints=[],
        ),
        SessionPhase.guide: PhaseCopy(
            eyebrow=flow.guide.eyebrow,
            title=flow.guide.title,
            hints=flow.guide.hints,
        ),
        SessionPhase.thinking: PhaseCopy(
            eyebrow=flow.ask.eyebrow,
            title=flow.thinking.title,
            hints=[],
        ),
        SessionPhase.ask: PhaseCopy(
            eyebrow=flow.ask.eyebrow,
            title="",
            hints=flow.ask.hints,
        ),
        SessionPhase.finish: PhaseCopy(
            eyebrow=flow.finish.eyebrow,
            title=flow.finish.title,
            hints=[flow.finish.reading_hint],
        ),
        SessionPhase.error: PhaseCopy(
            eyebrow=flow.error.title,
            title=flow.error.title,
            hints=[flow.error.hint],
        ),
    }


def _random_hint(hints: list[str]) -> str:
    if not hints:
        return ""
    return random.choice(hints)


def _log_published(phase: SessionPhase, text: str, choices: list[OfferedChoice]) -> None:
    shown = " | ".join(choice.label for choice in choices)
    kiosk_event(f"phase: {phase.value} — {text} — choix: {shown}")


def _choice_at(choices: list[OfferedChoice], zone: int) -> OfferedChoice | None:
    for choice in choices:
        if choice.zone == zone:
            return choice
    return None


def _known_stands(stand_indexes: list[int], allowed: set[int]) -> list[int]:
    return [index for index in stand_indexes if index in allowed]
