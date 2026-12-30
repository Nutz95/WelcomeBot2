"""Native painter draws a dummy snapshot without opening a window."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from welcomebot.arm_sample import ArmSample
from tests.fakes.fake_avatar_store import FakeAvatarStore
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.display_frame_builder import build_display_frame
from welcomebot.display_layout import DisplayLayout
from welcomebot.display_orientation import DisplayOrientation
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.kiosk_paint_input import KioskPaintInput
from welcomebot.kiosk_painter import KioskPainter
from welcomebot.llm_lamp import LlmLamp
from welcomebot.offered_choice import OfferedChoice
from welcomebot.choice_kind import ChoiceKind
from welcomebot.paint_stamp import build_paint_stamp
from welcomebot.preview_mode import PreviewMode
from tests.fakes.fake_guide_motion_catalog import FakeGuideMotionCatalog
from welcomebot.silhouette_painter import SilhouettePainter
from welcomebot.preview_sample import PreviewSample
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.session_view_state import SessionViewState


def test_painter_draws_guide_chips_on_a_dummy_surface() -> None:
    pygame.init()
    layout = DisplayLayout(1280, 720, DisplayOrientation.landscape)
    painter = KioskPainter(
        KioskFonts(1280, 720),
        FakeAvatarStore(),
        PreviewMode.silhouette,
        SilhouettePainter(),
        FakeGuideMotionCatalog(),
    )
    snapshot = SessionSnapshot(
        view=SessionViewState(
            revision=1,
            phase=SessionPhase.guide,
            eyebrow="Forum",
            title="Choisis ton guide",
            hints=["Lève le bras"],
            choices=[
                OfferedChoice("nain", "Brume", 1, ChoiceKind.guide, "/static/avatars/naine.svg"),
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
    surface = pygame.Surface((1280, 720))
    hold = ChoiceHoldStep(0.4, 1, 0, False)
    stamp = build_paint_stamp(
        snapshot,
        None,
        hold,
        ArmSample(20.0, True),
        1,
        build_display_frame(1280, 720, "landscape"),
        PreviewSample(None, 0),
        0,
    )
    painter.draw(
        surface,
        KioskPaintInput(
            layout=layout,
            snapshot=snapshot,
            pose=None,
            hold=hold,
            angle_deg=20.0,
            aim_zone=1,
            preview_jpeg=None,
            now_ms=0,
            stamp=stamp,
        ),
    )
    slots = layout.choice_slots(layout.prompt.y + layout.prompt.height)
    assert painter.zone_at(slots.x + 10, slots.y + 10) == 1
    painter.draw(
        surface,
        KioskPaintInput(
            layout=layout,
            snapshot=snapshot,
            pose=None,
            hold=hold,
            angle_deg=20.0,
            aim_zone=1,
            preview_jpeg=None,
            now_ms=40,
            stamp=stamp,
        ),
    )
    assert painter.zone_at(slots.x + 10, slots.y + 10) == 1
    pygame.quit()
