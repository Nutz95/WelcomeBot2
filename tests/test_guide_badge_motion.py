"""Guide motions load from folders instead of a hardcoded persona list."""

import pytest

from welcomebot.guides_loader import load_guides
from welcomebot.repo_paths import guides_dir


def test_nain_folder_publishes_the_naine_css_motion() -> None:
    loaded = load_guides(guides_dir())
    nain = next(persona for persona in loaded.personas if persona.id == "nain")
    assert nain.motion == "naine"
    pose = loaded.motions.pose(nain.motion, 0.4)
    assert pose.scale_x == 1.0


def test_unknown_motion_is_rejected() -> None:
    loaded = load_guides(guides_dir())
    with pytest.raises(ValueError, match="unknown guide motion"):
        loaded.motions.pose("unknown", 0.0)
