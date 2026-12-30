"""Personas and badge motions loaded from the guide folders."""

from dataclasses import dataclass

from welcomebot.guide_motion_catalog import GuideMotionCatalog
from welcomebot.persona_pair import PersonaPair


@dataclass(frozen=True)
class LoadedGuides:
    """One walk of config/guides: catalog plus the motion objects."""

    personas: list[PersonaPair]
    motions: GuideMotionCatalog

    def __post_init__(self) -> None:
        object.__setattr__(self, "personas", list(self.personas))
