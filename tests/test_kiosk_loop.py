"""Native loop skips idle frames and resets dwell when the deck changes."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from tests.fakes.fake_frame_presenter import FakeFramePresenter
from tests.fakes.fake_gesture_store import FakeGestureStore
from tests.fakes.fake_kiosk_session import FakeKioskSession
from tests.fakes.fake_preview_source import FakePreviewSource
from tests.fakes.fake_avatar_store import FakeAvatarStore
from tests.fakes.fake_guide_motion_catalog import FakeGuideMotionCatalog
from welcomebot.choice_geometry import sector_mid_angle
from welcomebot.choice_hold import ChoiceHold
from welcomebot.choice_kind import ChoiceKind
from welcomebot.display_frame_builder import build_display_frame
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.kiosk_loop import KioskLoop
from welcomebot.llm_lamp import LlmLamp
from welcomebot.offered_choice import OfferedChoice
from welcomebot.preview_mode import PreviewMode
from welcomebot.wire_skeleton_painter import WireSkeletonPainter
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.session_view_state import SessionViewState


def _snapshot(revision: int) -> SessionSnapshot:
    return SessionSnapshot(
        view=SessionViewState(
            revision=revision,
            phase=SessionPhase.guide,
            eyebrow="Forum",
            title="Choisis ton guide",
            hints=["Lève le bras"],
            choices=[
                OfferedChoice("nain", "Brume", 1, ChoiceKind.guide),
                OfferedChoice("restart", "On recommence", 2, ChoiceKind.reset),
            ],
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


def test_idle_guide_frame_is_not_presented_twice() -> None:
    pygame.init()
    session = FakeKioskSession(_snapshot(1))
    presenter = FakeFramePresenter()
    loop = KioskLoop(
        False,
        "landscape",
        FakeGestureStore(),
        session,
        FakePreviewSource(),
        FakeAvatarStore(),
        ChoiceHold(5000, 5000),
        presenter,
        PreviewMode.camera,
        WireSkeletonPainter(),
        FakeGuideMotionCatalog(),
    )
    frame = build_display_frame(1280, 720, "landscape")
    loop.tick(frame)
    loop.tick(frame)
    assert presenter.presents == 1
    pygame.quit()


def test_deck_change_resets_a_locked_choice() -> None:
    pygame.init()
    session = FakeKioskSession(_snapshot(1))
    presenter = FakeFramePresenter()
    pose = GestureSnapshot(
        kind="pose",
        confidence=1.0,
        updated_at_monotonic=0.0,
        arm_visible=True,
        arm_angle_deg=sector_mid_angle(1, 2),
    )
    loop = KioskLoop(
        False,
        "landscape",
        FakeGestureStore(pose),
        session,
        FakePreviewSource(),
        FakeAvatarStore(),
        ChoiceHold(1, 5000),
        presenter,
        PreviewMode.camera,
        WireSkeletonPainter(),
        FakeGuideMotionCatalog(),
    )
    frame = build_display_frame(1280, 720, "landscape")
    loop.tick(frame)
    pygame.time.delay(20)
    loop.tick(frame)
    assert session.chosen == [1]
    session.snapshot = _snapshot(2)
    loop.tick(frame)
    pygame.time.delay(20)
    loop.tick(frame)
    assert session.chosen == [1, 1]
    pygame.quit()
