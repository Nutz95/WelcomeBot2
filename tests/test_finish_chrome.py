"""Finish hints refresh even when the visit revision stays the same."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from tests.fakes.fake_frame_presenter import FakeFramePresenter
from tests.fakes.fake_gesture_store import FakeGestureStore
from tests.fakes.fake_kiosk_session import FakeKioskSession
from tests.fakes.fake_preview_source import FakePreviewSource
from welcomebot.arm_sample import ArmSample
from tests.fakes.fake_avatar_store import FakeAvatarStore
from welcomebot.choice_hold import ChoiceHold
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.choice_kind import ChoiceKind
from welcomebot.display_frame import DisplayFrame
from welcomebot.display_frame_builder import build_display_frame
from welcomebot.display_layout import DisplayLayout
from welcomebot.display_orientation import DisplayOrientation
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.kiosk_loop import KioskLoop
from welcomebot.kiosk_paint_input import KioskPaintInput
from welcomebot.kiosk_painter import KioskPainter
from welcomebot.llm_lamp import LlmLamp
from welcomebot.offered_choice import OfferedChoice
from welcomebot.paint_stamp import build_paint_stamp
from welcomebot.preview_mode import PreviewMode
from tests.fakes.fake_guide_motion_catalog import FakeGuideMotionCatalog
from welcomebot.silhouette_painter import SilhouettePainter
from welcomebot.preview_sample import PreviewSample
from welcomebot.repo_paths import floorplan_path
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.session_view_state import SessionViewState


def _finish(
    *,
    hint: str,
    ready: bool,
    timeout_kind: str,
    remaining: float,
    guide_avatar: str = "",
) -> SessionSnapshot:
    return SessionSnapshot(
        view=SessionViewState(
            revision=9,
            phase=SessionPhase.finish,
            eyebrow="Une piste",
            title="Voici",
            hints=[hint],
            choices=[OfferedChoice("restart", "On recommence", 1, ChoiceKind.reset)],
            advice="Va voir le stand",
            reset_ready=ready,
            input_enabled=ready,
            timeout_kind=timeout_kind,
            timeout_total_sec=15.0 if not ready else 45.0,
            timeout_remaining_sec=remaining,
            history=[],
            stand_indexes=[1],
            busy=False,
            guide_avatar=guide_avatar,
            guide_motion="",
            guide_zone=0,
        ),
        timeout_reading_label="Temps de lecture",
        timeout_idle_label="Redemarrage auto",
        finish_map_label="Plan",
        stand_pins=[],
        lamp=LlmLamp.ok,
        lamp_detail="",
    )


def _frame() -> DisplayFrame:
    return build_display_frame(1280, 720, "landscape")


def _paint(
    layout: DisplayLayout,
    snapshot: SessionSnapshot,
    now_ms: int = 0,
) -> KioskPaintInput:
    return KioskPaintInput(
        layout=layout,
        snapshot=snapshot,
        pose=None,
        hold=ChoiceHoldStep(0.0, 0, 0, False),
        angle_deg=-75.0,
        aim_zone=0,
        preview_jpeg=None,
        now_ms=now_ms,
        stamp=build_paint_stamp(
            snapshot,
            None,
            ChoiceHoldStep(0.0, 0, 0, False),
            ArmSample(-75.0, False),
            0,
            _frame(),
            PreviewSample(None, 0),
            now_ms,
        ),
    )


def _painter() -> KioskPainter:
    return KioskPainter(
        KioskFonts(1280, 720),
        FakeAvatarStore(),
        PreviewMode.silhouette,
        SilhouettePainter(),
        FakeGuideMotionCatalog(),
    )


def _same_pixels(left: pygame.Surface, right: pygame.Surface) -> bool:
    return pygame.image.tobytes(left, "RGB") == pygame.image.tobytes(right, "RGB")


def _hint_row(surface: pygame.Surface, layout: DisplayLayout) -> tuple[tuple[int, int, int], ...]:
    y = layout.prompt.y + 88
    return tuple(surface.get_at((layout.prompt.x + x, y))[:3] for x in range(0, 200, 20))


def test_finish_ready_hint_replaces_the_reading_hint() -> None:
    pygame.init()
    layout = DisplayLayout(1280, 720, DisplayOrientation.landscape)
    reading = _finish(
        hint="Lis tranquille",
        ready=False,
        timeout_kind="reading",
        remaining=0.0,
    )
    ready = _finish(
        hint="Le bouton rouge est chaud",
        ready=True,
        timeout_kind="idle",
        remaining=0.0,
    )
    live = _painter()
    surface = pygame.Surface((1280, 720))
    live.draw(surface, _paint(layout, reading))
    live.draw(surface, _paint(layout, ready))
    fresh = _painter()
    expected = pygame.Surface((1280, 720))
    fresh.draw(expected, _paint(layout, ready))
    assert _hint_row(surface, layout) == _hint_row(expected, layout)
    pygame.quit()


def test_finish_advice_stays_visible_on_a_live_guide_tick() -> None:
    pygame.init()
    pygame.display.set_mode((160, 120))
    layout = DisplayLayout(1280, 720, DisplayOrientation.landscape)
    snapshot = _finish(
        hint="Lis tranquille",
        ready=False,
        timeout_kind="reading",
        remaining=12.0,
        guide_avatar="naine",
    )
    live = _painter()
    surface = pygame.Surface((1280, 720))
    live.draw(surface, _paint(layout, snapshot, 0))
    live.draw(surface, _paint(layout, snapshot, 40))
    expected = pygame.Surface((1280, 720))
    _painter().draw(expected, _paint(layout, snapshot, 40))
    assert _same_pixels(surface, expected)
    pygame.display.quit()
    pygame.quit()


def test_finish_map_draws_the_demo_floorplan() -> None:
    pygame.init()
    pygame.display.set_mode((160, 120))
    layout = DisplayLayout(1280, 720, DisplayOrientation.landscape)
    snapshot = _finish(
        hint="Lis tranquille",
        ready=True,
        timeout_kind="idle",
        remaining=20.0,
        guide_avatar="naine",
    )
    surface = pygame.Surface((1280, 720))
    _painter().draw(surface, _paint(layout, snapshot))
    plan = pygame.image.load(str(floorplan_path()))
    sand = plan.get_at((plan.get_width() // 2, plan.get_height() // 2))
    found = False
    for y in range(layout.stage.y, layout.stage.y + layout.stage.height, 3):
        for x in range(layout.stage.x, layout.stage.x + layout.stage.width, 3):
            pixel = surface.get_at((x, y))
            if pixel.r == sand.r and pixel.g == sand.g and pixel.b == sand.b:
                found = True
                break
        if found:
            break
    assert found
    pygame.display.quit()
    pygame.quit()


def test_loop_presents_finish_ready_when_revision_stays() -> None:
    pygame.init()
    reading = _finish(
        hint="Lis tranquille",
        ready=False,
        timeout_kind="reading",
        remaining=0.0,
    )
    ready = _finish(
        hint="Le bouton rouge est chaud",
        ready=True,
        timeout_kind="idle",
        remaining=0.0,
    )
    session = FakeKioskSession(reading)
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
        PreviewMode.silhouette,
        SilhouettePainter(),
        FakeGuideMotionCatalog(),
    )
    frame = _frame()
    loop.tick(frame)
    session.snapshot = ready
    loop.tick(frame)
    assert presenter.presents == 2
    pygame.quit()
