"""Wait overlay stays stable across live refreshes."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from welcomebot.arm_sample import ArmSample
from tests.fakes.fake_avatar_store import FakeAvatarStore
from tests.fakes.fake_guide_motion_catalog import FakeGuideMotionCatalog
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.display_frame_builder import build_display_frame
from welcomebot.display_layout import DisplayLayout
from welcomebot.display_orientation import DisplayOrientation
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.kiosk_paint_input import KioskPaintInput
from welcomebot.kiosk_painter import KioskPainter
from welcomebot.choice_kind import ChoiceKind
from welcomebot.display_palette import BG, LAMP
from welcomebot.llm_lamp import LlmLamp
from welcomebot.offered_choice import OfferedChoice
from welcomebot.paint_stamp import PaintStamp, build_paint_stamp
from welcomebot.open_pose_overlay import open_pose_overlay
from welcomebot.preview_mode import PreviewMode
from welcomebot.preview_sample import PreviewSample
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from tests.pixel_color import pixel_matches
from welcomebot.session_view_state import SessionViewState


def _thinking() -> SessionSnapshot:
    return SessionSnapshot(
        view=SessionViewState(
            revision=4,
            phase=SessionPhase.thinking,
            eyebrow="Forum",
            title="Le guide fouille dans ses notes",
            hints=["Un instant"],
            choices=[
                OfferedChoice("nain", "Brume", 1, ChoiceKind.guide),
                OfferedChoice("restart", "On recommence", 2, ChoiceKind.reset),
            ],
            advice="",
            reset_ready=False,
            input_enabled=False,
            timeout_kind="",
            timeout_total_sec=0.0,
            timeout_remaining_sec=0.0,
            history=[],
            stand_indexes=[],
            busy=True,
            guide_avatar="",
            guide_motion="",
            guide_zone=0,
        ),
        timeout_reading_label="",
        timeout_idle_label="",
        finish_map_label="",
        stand_pins=[],
        lamp=LlmLamp.busy,
        lamp_detail="",
    )


def _stamp(snapshot: SessionSnapshot, now_ms: int) -> PaintStamp:
    return build_paint_stamp(
        snapshot,
        None,
        ChoiceHoldStep(0.0, 0, 0, False),
        ArmSample(-75.0, False),
        0,
        build_display_frame(1280, 720, "landscape"),
        PreviewSample(None, 0),
        now_ms,
    )


def test_wait_veil_does_not_darken_on_the_next_live_tick() -> None:
    _assert_wait_stable(PreviewMode.silhouette)


def test_camera_wait_veil_stays_stable_on_the_next_live_tick() -> None:
    _assert_wait_stable(PreviewMode.camera)


def _assert_wait_stable(preview_mode: PreviewMode) -> None:
    pygame.init()
    layout = DisplayLayout(1280, 720, DisplayOrientation.landscape)
    painter = KioskPainter(
        KioskFonts(1280, 720),
        FakeAvatarStore(),
        preview_mode,
        open_pose_overlay(preview_mode),
        FakeGuideMotionCatalog(),
    )
    surface = pygame.Surface((1280, 720))
    hold = ChoiceHoldStep(0.0, 0, 0, False)
    snapshot = _thinking()
    painter.draw(surface, _wait_paint(layout, snapshot, hold, 0))
    slots = layout.choice_slots(layout.prompt.y + layout.prompt.height)
    sample = (slots.x + 20, slots.y + 20)
    first = surface.get_at(sample)
    lamp = (layout.lamp.x + 9, layout.lamp.y + 9)
    first_lamp = surface.get_at(lamp)
    painter.draw(surface, _wait_paint(layout, snapshot, hold, 40))
    second = surface.get_at(sample)
    second_lamp = surface.get_at(lamp)
    assert not pixel_matches(first, BG)
    assert second == first
    assert not pixel_matches(first_lamp, LAMP[LlmLamp.busy])
    assert second_lamp == first_lamp
    pygame.quit()


def _wait_paint(
    layout: DisplayLayout,
    snapshot: SessionSnapshot,
    hold: ChoiceHoldStep,
    now_ms: int,
) -> KioskPaintInput:
    return KioskPaintInput(
        layout=layout,
        snapshot=snapshot,
        pose=None,
        hold=hold,
        angle_deg=-75.0,
        aim_zone=0,
        preview_jpeg=None,
        now_ms=now_ms,
        stamp=_stamp(snapshot, now_ms),
    )


