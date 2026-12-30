"""Map camera-space pose landmarks onto a preview rectangle."""

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect


class PosePointMapper:
    """Project visible landmarks into the fitted video or silhouette slot."""

    def map(self, rect: ScreenRect, pose: GestureSnapshot) -> list[ScreenPoint | None]:
        """Return one screen point per landmark, or None when a point is hidden."""
        src_w = pose.frame_width or 320
        src_h = pose.frame_height or 224
        mapped: list[ScreenPoint | None] = []
        for point in pose.landmarks:
            if point.x < 0 or point.y < 0:
                mapped.append(None)
            else:
                mapped.append(
                    ScreenPoint(
                        rect.x + int((point.x / src_w) * rect.width),
                        rect.y + int((point.y / src_h) * rect.height),
                    )
                )
        return mapped
