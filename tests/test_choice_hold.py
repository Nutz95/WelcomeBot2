"""Native dwell timer matches the web hold and idle restart."""

from welcomebot.choice_hold import ChoiceHold


def test_a_zone_locks_after_the_hold_and_a_change_resets_the_bar() -> None:
    hold = ChoiceHold(3000, 5000)
    assert hold.note(1, 0).progress == 0
    assert hold.note(1, 1500).progress == 0.5
    switched = hold.note(2, 1600)
    assert switched.progress == 0
    assert switched.locked_zone == 0
    done = hold.note(2, 4600)
    assert done.just_locked is True
    assert done.locked_zone == 2
    assert done.progress == 1


def test_rest_does_not_lock_and_idle_restarts() -> None:
    hold = ChoiceHold(3000, 5000)
    hold.note(1, 0)
    assert hold.note(1, 3000).locked_zone == 1
    left = hold.note(0, 3100)
    assert left.progress == 0
    assert left.locked_zone == 1
    restart = hold.note(0, 8100)
    assert restart.locked_zone == 0


def test_reset_clears_a_locked_zone() -> None:
    hold = ChoiceHold(3000, 5000)
    hold.note(1, 0)
    hold.note(1, 3000)
    hold.reset()
    after = hold.note(1, 3100)
    assert after.locked_zone == 0
    assert after.just_locked is False
    assert after.progress == 0
