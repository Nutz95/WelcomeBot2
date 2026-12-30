"""Guide badge motions stay keyed by the persona ids used on the web kiosk."""

from welcomebot.guide_badge_motion import guide_badge_pose


def test_nain_alias_matches_naine_pose() -> None:
    left = guide_badge_pose("nain", 0.4)
    right = guide_badge_pose("naine", 0.4)
    assert left == right


def test_unknown_motion_still_bobs() -> None:
    pose = guide_badge_pose("unknown", 0.0)
    assert pose.scale_x == 1.0
    assert pose.scale_y == 1.0
