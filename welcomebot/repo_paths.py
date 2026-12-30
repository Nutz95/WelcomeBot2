"""Resolve repo-rooted config paths from the package location."""

import os
from pathlib import Path


def repo_root() -> Path:
    """Return the WelcomeBot repository root directory."""
    return Path(__file__).resolve().parents[1]


def config_path(name: str) -> Path:
    """Return an absolute path under the repo config/ directory."""
    return repo_root() / "config" / name


def guides_dir() -> Path:
    """Return the folder that holds one subdirectory per guide."""
    return config_path("guides")


def floorplan_path() -> Path:
    """Return the demo salon floorplan image used on the finish screen."""
    return repo_root() / "welcomebot" / "static" / "floorplan-demo.png"


def prompts_dir() -> Path:
    """Prompt folder. WELCOMEBOT_PROMPTS_DIR can point at a compact camera set."""
    raw = os.environ.get("WELCOMEBOT_PROMPTS_DIR", "").strip()
    if raw == "":
        return config_path("prompts")
    path = Path(raw)
    if path.is_absolute():
        return path
    return repo_root() / path
