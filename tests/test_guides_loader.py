"""Guide folders load as avatar+alias records plus a CSS motion catalog."""

from pathlib import Path

import pytest

from welcomebot.guides_loader import load_guides
from welcomebot.repo_paths import guides_dir


def test_load_demo_guides() -> None:
    loaded = load_guides(guides_dir())
    personas = loaded.personas
    assert len(personas) >= 4
    assert personas[0].alias
    assert personas[0].avatar_asset
    assert personas[0].voice
    assert personas[0].motion
    aliases = {persona.alias for persona in personas}
    assert "Cristal Sims" in aliases


def test_guide_folder_without_persona_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "nain").mkdir()
    with pytest.raises(ValueError, match="missing persona.yaml"):
        load_guides(tmp_path)
