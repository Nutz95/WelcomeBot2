"""Pygame event loop for the native WelcomeBot kiosk."""

import pygame

from welcomebot.arm_sample import ArmSample
from welcomebot.choice_geometry import PARK_ANGLE_DEG, zone_for_angle
from welcomebot.choice_hold import ChoiceHold
from welcomebot.display_frame import DisplayFrame
from welcomebot.display_layout import DisplayLayout
from welcomebot.display_palette import BG
from welcomebot import pygame_ink
from welcomebot.screen_size import ScreenSize
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.i_avatar_store import IAvatarStore
from welcomebot.i_frame_presenter import IFramePresenter
from welcomebot.i_guide_motion_catalog import IGuideMotionCatalog
from welcomebot.i_gesture_store import IGestureStore
from welcomebot.i_kiosk_session import IKioskSession
from welcomebot.i_pose_overlay import IPoseOverlay
from welcomebot.i_preview_source import IPreviewSource
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.kiosk_paint_input import KioskPaintInput
from welcomebot.kiosk_painter import KioskPainter
from welcomebot.paint_stamp import PaintStamp, build_paint_stamp
from welcomebot.pointer_mapper import map_pointer
from welcomebot.preview_mode import PreviewMode
from welcomebot.session_snapshot import SessionSnapshot

_FPS = 30
_ACTIVITY_MS = 1000


class KioskLoop:
    """Drive pose, dwell, drawing, and frame present at 30 fps."""

    def __init__(
        self,
        fullscreen: bool,
        orientation: str,
        store: IGestureStore,
        pump: IKioskSession,
        preview: IPreviewSource,
        avatars: IAvatarStore,
        hold: ChoiceHold,
        presenter: IFramePresenter,
        preview_mode: PreviewMode,
        overlay: IPoseOverlay,
        motions: IGuideMotionCatalog,
    ) -> None:
        self._fullscreen = fullscreen
        self._orientation = orientation
        self._store = store
        self._pump = pump
        self._preview = preview
        self._avatars = avatars
        self._hold = hold
        self._presenter = presenter
        self._preview_mode = preview_mode
        self._overlay = overlay
        self._motions = motions
        self._painter: KioskPainter | None = None
        self._paint_size = ScreenSize(0, 0)
        self._last_stamp: PaintStamp | None = None
        self._logical: pygame.Surface | None = None
        self._activity_zone = 0
        self._activity_at = 0
        self._hold_revision = -1
        self._hold_input = False

    def run(self) -> None:
        """Open the window and paint until quit."""
        frame = self._presenter.open(self._fullscreen, self._orientation)
        clock = pygame.time.Clock()
        running = True
        try:
            while running:
                running = self._handle_events(frame)
                frame = self._presenter.current_frame(self._orientation)
                self.tick(frame)
                clock.tick(_FPS)
        finally:
            self._presenter.close()

    def _handle_events(self, frame: DisplayFrame) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._click(frame, event.pos[0], event.pos[1])
        return True

    def _click(self, frame: DisplayFrame, physical_x: int, physical_y: int) -> None:
        painter = self._painter
        if painter is None:
            return
        point = map_pointer(frame, physical_x, physical_y)
        zone = painter.zone_at(point.x, point.y)
        if zone > 0:
            self._pump.request_choose(zone)

    def tick(self, frame: DisplayFrame) -> None:
        """Advance pose, dwell, and paint for one display frame."""
        snapshot = self._pump.latest_snapshot()
        if snapshot is None:
            logical = self._logical_surface(frame.logical_width, frame.logical_height)
            pygame_ink.fill(logical, BG)
            self._presenter.present(logical, frame)
            return
        self._sync_hold(snapshot)
        layout = DisplayLayout(frame.logical_width, frame.logical_height, frame.orientation)
        painter = self._ensure_painter(frame.logical_width, frame.logical_height)
        pose = self._store.latest()
        arm = self._arm(pose)
        zone = self._aim_zone(snapshot, arm)
        now_ms = pygame.time.get_ticks()
        hold = self._hold.note(zone, now_ms)
        self._note_activity(zone, now_ms)
        if hold.just_locked:
            self._pump.request_choose(hold.locked_zone)
        preview = self._preview.latest()
        stamp = build_paint_stamp(snapshot, pose, hold, arm, zone, frame, preview, now_ms)
        if stamp == self._last_stamp:
            return
        self._last_stamp = stamp
        self._present(
            KioskPaintInput(
                layout=layout,
                snapshot=snapshot,
                pose=pose,
                hold=hold,
                angle_deg=arm.angle_deg,
                aim_zone=zone,
                preview_jpeg=preview.jpeg,
                now_ms=now_ms,
                stamp=stamp,
            ),
            frame,
            painter,
        )

    def _present(
        self,
        paint: KioskPaintInput,
        frame: DisplayFrame,
        painter: KioskPainter,
    ) -> None:
        logical = self._logical_surface(frame.logical_width, frame.logical_height)
        painter.draw(logical, paint)
        self._presenter.present(logical, frame)

    def _ensure_painter(self, width: int, height: int) -> KioskPainter:
        size = ScreenSize(width, height)
        if self._painter is not None and self._paint_size == size:
            return self._painter
        self._painter = KioskPainter(
            KioskFonts(width, height),
            self._avatars,
            self._preview_mode,
            self._overlay,
            self._motions,
        )
        self._paint_size = size
        return self._painter

    def _sync_hold(self, snapshot: SessionSnapshot) -> None:
        view = snapshot.view
        if view.revision != self._hold_revision or view.input_enabled != self._hold_input:
            self._hold.reset()
        self._hold_revision = view.revision
        self._hold_input = view.input_enabled

    def _aim_zone(self, snapshot: SessionSnapshot, arm: ArmSample) -> int:
        if not arm.visible or not snapshot.view.input_enabled:
            return 0
        count = max((chip.zone for chip in snapshot.view.choices), default=0)
        return zone_for_angle(arm.angle_deg, count)

    def _note_activity(self, zone: int, now_ms: int) -> None:
        if zone <= 0:
            self._activity_zone = 0
            return
        if zone == self._activity_zone and now_ms - self._activity_at < _ACTIVITY_MS:
            return
        self._activity_zone = zone
        self._activity_at = now_ms
        self._pump.request_activity()

    def _logical_surface(self, width: int, height: int) -> pygame.Surface:
        current = self._logical
        if current is None or current.get_width() != width or current.get_height() != height:
            current = pygame.Surface((width, height))
            self._logical = current
            if self._painter is not None:
                self._painter.invalidate()
        return current

    def _arm(self, pose: GestureSnapshot | None) -> ArmSample:
        if pose is None or not pose.arm_visible:
            return ArmSample(angle_deg=PARK_ANGLE_DEG, visible=False)
        return ArmSample(angle_deg=pose.arm_angle_deg, visible=True)
