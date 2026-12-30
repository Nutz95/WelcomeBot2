"""Pick the GPU presenter when SDL2 video bindings exist, otherwise software."""

from welcomebot.i_frame_presenter import IFramePresenter
from welcomebot.pygame_display_size import PygameDisplaySize
from welcomebot.software_frame_presenter import SoftwareFramePresenter

try:
    from welcomebot.fallback_frame_presenter import FallbackFramePresenter
    from welcomebot.sdl_frame_presenter import SdlFramePresenter
except ImportError:
    FallbackFramePresenter = None
    SdlFramePresenter = None


def open_frame_presenter() -> IFramePresenter:
    """Prefer the accelerated texture presenter, with a software fallback."""
    display_size = PygameDisplaySize()
    if FallbackFramePresenter is None or SdlFramePresenter is None:
        return SoftwareFramePresenter(display_size)
    return FallbackFramePresenter(
        SdlFramePresenter(display_size),
        SoftwareFramePresenter(display_size),
    )
