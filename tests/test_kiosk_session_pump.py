"""Session pump publishes dialogue snapshots and queued visitor actions."""

import asyncio

from tests.fakes.fake_kiosk_dialogue import FakeKioskDialogue
from tests.fakes.fake_session_snapshot import fake_guide_snapshot
from welcomebot.kiosk_session_pump import KioskSessionPump


def test_pump_publishes_the_dialogue_snapshot() -> None:
    snapshot = fake_guide_snapshot()
    dialogue = FakeKioskDialogue(snapshot)
    pump = KioskSessionPump(dialogue)
    asyncio.run(_serve_until_ready(pump))
    assert pump.latest_snapshot() == snapshot


def test_pump_applies_a_queued_choice_and_activity() -> None:
    snapshot = fake_guide_snapshot()
    dialogue = FakeKioskDialogue(snapshot)
    pump = KioskSessionPump(dialogue)
    pump.request_choose(2)
    pump.request_activity()
    asyncio.run(_serve_until_ready(pump))
    assert dialogue.chosen == [2]
    assert dialogue.activity == 1
    assert pump.latest_snapshot() == snapshot


async def _serve_until_ready(pump: KioskSessionPump) -> None:
    task = asyncio.create_task(pump.serve())
    for _ in range(50):
        if pump.latest_snapshot() is not None:
            break
        await asyncio.sleep(0.01)
    pump.stop()
    await task
