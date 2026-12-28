"""Startup sequence: retry while the model server is away, then stop on a bad strategy."""

import asyncio

from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_session import LlmSession
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.profile_error import ProfileError
from welcomebot.stand_profiler import StandProfiler


async def boot_kiosk(
    client: LlmSession,
    profiler: StandProfiler,
    dialogue: KioskDialogue,
    retry_sec: float,
) -> None:
    """Load the model and build the strategy. Retry only while the server is away."""
    while True:
        try:
            await client.ensure_loaded()
            await profiler.load_into(dialogue)
            return
        except (LlmTimeout, LlmResponseError) as error:
            kiosk_event(f"setup: echec {type(error).__name__}: {error}")
            dialogue.retry_setup()
            await asyncio.sleep(retry_sec)
        except ProfileError as error:
            kiosk_event(f"setup: echec {type(error).__name__}: {error}")
            dialogue.fail_setup()
            return
