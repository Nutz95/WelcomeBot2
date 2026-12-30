"""Load every guide folder once and build personas plus badge motions."""

from pathlib import Path

from welcomebot.guide_motion_catalog import GuideMotionCatalog
from welcomebot.guide_motion_factory import build_guide_motion
from welcomebot.i_guide_motion import IGuideMotion
from welcomebot.loaded_guides import LoadedGuides
from welcomebot.motion_params_loader import load_motion_params
from welcomebot.persona_pair import PersonaPair
from welcomebot.yaml_fields import yaml_read_map, yaml_str

_PERSONA_FILE = "persona.yaml"


def load_guides(guides_dir: Path) -> LoadedGuides:
    """Walk config/guides once and return personas with their motion catalog."""
    if not guides_dir.is_dir():
        raise ValueError(f"guides directory is missing: {guides_dir}")
    personas: list[PersonaPair] = []
    motions: dict[str, IGuideMotion] = {}
    for folder in sorted(path for path in guides_dir.iterdir() if path.is_dir()):
        persona_path = folder / _PERSONA_FILE
        if not persona_path.is_file():
            raise ValueError(f"guide folder {folder.name!r} is missing {_PERSONA_FILE}")
        item = yaml_read_map(persona_path)
        persona_id = yaml_str(item, "id")
        if persona_id != folder.name:
            raise ValueError(f"guide folder {folder.name!r} must match id {persona_id!r}")
        params = load_motion_params(item)
        if params.css in motions:
            raise ValueError(f"duplicate guide motion css {params.css!r}")
        personas.append(
            PersonaPair(
                id=persona_id,
                alias=yaml_str(item, "alias"),
                avatar_label=yaml_str(item, "avatar_label"),
                avatar_asset=yaml_str(item, "avatar_asset"),
                voice=yaml_str(item, "voice"),
                motion=params.css,
            )
        )
        motions[params.css] = build_guide_motion(params)
    if not personas:
        raise ValueError(f"no guide folders with {_PERSONA_FILE}: {guides_dir}")
    return LoadedGuides(personas=personas, motions=GuideMotionCatalog(motions))
