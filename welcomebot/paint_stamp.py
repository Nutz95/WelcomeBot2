"""One typed invalidation stamp for the native kiosk frame."""

from dataclasses import dataclass, replace

from welcomebot.arm_sample import ArmSample
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.chrome_key import ChromeKey
from welcomebot.display_frame import DisplayFrame
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.preview_sample import PreviewSample
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.session_view_state import SessionViewState

_LIVE_MS = 33


@dataclass(frozen=True)
class PaintStamp:
    """Fields that decide whether the kiosk must paint again."""

    view: SessionViewState
    frame_id: int
    angle_tenths: int
    arm_visible: bool
    aim_zone: int
    hold_progress: int
    holding_zone: int
    timeout_bucket: int
    width: int
    height: int
    lamp: str
    preview_generation: int
    live_bucket: int

    def chrome_key(self) -> ChromeKey:
        """Visit chrome identity without live preview, pose, or countdown ticks."""
        return ChromeKey(
            view=replace(
                self.view,
                timeout_total_sec=0.0,
                timeout_remaining_sec=0.0,
            ),
            hold_progress=self.hold_progress,
            holding_zone=self.holding_zone,
            aim_zone=self.aim_zone,
            width=self.width,
            height=self.height,
            lamp=self.lamp,
        )


def build_paint_stamp(
    snapshot: SessionSnapshot,
    pose: GestureSnapshot | None,
    hold: ChoiceHoldStep,
    arm: ArmSample,
    zone: int,
    frame: DisplayFrame,
    preview: PreviewSample,
    now_ms: int,
) -> PaintStamp:
    """Build the stamp for the current visit sample."""
    view = snapshot.view
    frame_id = 0 if pose is None else pose.frame_id
    waiting = view.phase in {SessionPhase.thinking, SessionPhase.preparing}
    badge = view.guide_avatar != "" and view.phase not in {
        SessionPhase.guide,
        SessionPhase.preparing,
    }
    live = now_ms // _LIVE_MS if waiting or hold.holding_zone > 0 or badge else 0
    return PaintStamp(
        view=view,
        frame_id=frame_id,
        angle_tenths=int(arm.angle_deg * 10),
        arm_visible=arm.visible,
        aim_zone=zone,
        hold_progress=int(hold.progress * 1000),
        holding_zone=hold.holding_zone,
        timeout_bucket=int(view.timeout_remaining_sec * 20),
        width=frame.logical_width,
        height=frame.logical_height,
        lamp=snapshot.lamp.value,
        preview_generation=preview.generation,
        live_bucket=live,
    )
