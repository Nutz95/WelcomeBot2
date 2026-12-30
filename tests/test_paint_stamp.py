"""Paint stamps skip idle frames and keep chrome identity stable."""

from welcomebot.arm_sample import ArmSample
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.display_frame import DisplayFrame
from welcomebot.display_orientation import DisplayOrientation
from welcomebot.llm_lamp import LlmLamp
from welcomebot.paint_stamp import build_paint_stamp
from welcomebot.preview_sample import PreviewSample
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.session_view_state import SessionViewState


def _snapshot(phase: SessionPhase, guide_avatar: str = "") -> SessionSnapshot:
    return SessionSnapshot(
        view=SessionViewState(
            revision=3,
            phase=phase,
            eyebrow="",
            title="",
            hints=[],
            choices=[],
            advice="",
            reset_ready=False,
            input_enabled=True,
            timeout_kind="",
            timeout_total_sec=0.0,
            timeout_remaining_sec=0.0,
            history=[],
            stand_indexes=[],
            busy=False,
            guide_avatar=guide_avatar,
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


def _frame() -> DisplayFrame:
    return DisplayFrame(
        physical_width=1600,
        physical_height=900,
        logical_width=900,
        logical_height=1600,
        rotate_deg=-90,
        orientation=DisplayOrientation.portrait_cw,
    )


def test_idle_guide_phase_does_not_tick_the_live_clock() -> None:
    stamp = build_paint_stamp(
        _snapshot(SessionPhase.guide, "naine.svg"),
        None,
        ChoiceHoldStep(0.0, 0, 0, False),
        ArmSample(-75.0, False),
        0,
        _frame(),
        PreviewSample(None, 4),
        66,
    )
    assert stamp.live_bucket == 0


def test_thinking_phase_ticks_the_live_clock() -> None:
    stamp = build_paint_stamp(
        _snapshot(SessionPhase.thinking),
        None,
        ChoiceHoldStep(0.0, 0, 0, False),
        ArmSample(-75.0, False),
        0,
        _frame(),
        PreviewSample(None, 4),
        66,
    )
    assert stamp.live_bucket == 2


def test_chrome_key_ignores_preview_generation() -> None:
    hold = ChoiceHoldStep(0.2, 1, 0, False)
    arm = ArmSample(10.0, True)
    first = build_paint_stamp(
        _snapshot(SessionPhase.ask),
        None,
        hold,
        arm,
        1,
        _frame(),
        PreviewSample(b"jpeg", 1),
        0,
    )
    second = build_paint_stamp(
        _snapshot(SessionPhase.ask),
        None,
        hold,
        arm,
        1,
        _frame(),
        PreviewSample(b"jpeg", 9),
        0,
    )
    assert first.chrome_key() == second.chrome_key()
    assert first != second


def test_finish_ready_changes_the_stamp_when_idle_is_zero() -> None:
    reading = _snapshot(SessionPhase.finish)
    ready = SessionSnapshot(
        view=SessionViewState(
            revision=3,
            phase=SessionPhase.finish,
            eyebrow="",
            title="",
            hints=["ready"],
            choices=[],
            advice="",
            reset_ready=True,
            input_enabled=True,
            timeout_kind="idle",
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
    hold = ChoiceHoldStep(0.0, 0, 0, False)
    arm = ArmSample(-75.0, False)
    first = build_paint_stamp(reading, None, hold, arm, 0, _frame(), PreviewSample(None, 0), 0)
    second = build_paint_stamp(ready, None, hold, arm, 0, _frame(), PreviewSample(None, 0), 0)
    assert first != second
    assert first.chrome_key() != second.chrome_key()
