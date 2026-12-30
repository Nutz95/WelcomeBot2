"""Native gauge sectors match the web cone."""

from welcomebot.choice_geometry import sector_mid_angle, zone_for_angle


def test_rest_caps_are_outside_the_cone() -> None:
    assert zone_for_angle(90, 4) == 0
    assert zone_for_angle(61, 4) == 0
    assert zone_for_angle(-61, 3) == 0


def test_four_zones_run_from_the_top() -> None:
    assert zone_for_angle(60, 4) == 1
    assert zone_for_angle(15, 4) == 2
    assert zone_for_angle(-15, 4) == 3
    assert zone_for_angle(-60, 4) == 4


def test_sector_mids_sit_inside_their_zone() -> None:
    for count in (2, 3, 4):
        for zone in range(1, count + 1):
            assert zone_for_angle(sector_mid_angle(zone, count), count) == zone
