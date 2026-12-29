"""Repair a 1.5B dialogue JSON so WelcomeBot can parse the step."""

import json

from json_object_text import extract_json_object

_MAX_CHOICES = 3
_FALLBACK_PROMPT = "Et ensuite, qu'est-ce qui te ressemble le plus ?"
_FALLBACK_CHOICES = [
    {"id": "a", "label": "Créer quelque chose de mes mains."},
    {"id": "b", "label": "Comprendre comment ça marche."},
    {"id": "c", "label": "Aider ou protéger les autres."},
]
_CHOICE_IDS = ["a", "b", "c"]


def repair_step_json(raw: str) -> str:
    """Fill missing kind, unique ask choices, and finish stands."""
    loaded = json.loads(extract_json_object(raw))
    if not isinstance(loaded, dict):
        raise ValueError("model text must be an object")
    kind = _kind(loaded)
    loaded["kind"] = kind
    prompt = loaded.get("prompt")
    if not isinstance(prompt, str) or prompt.strip() == "":
        loaded["prompt"] = _FALLBACK_PROMPT
    else:
        loaded["prompt"] = prompt.strip()
    if kind == "ask":
        loaded["choices"] = _ask_choices(loaded.get("choices"))
        loaded["stand_indexes"] = []
    else:
        loaded["choices"] = []
        loaded["stand_indexes"] = _finish_stands(loaded.get("stand_indexes"))
    return json.dumps(loaded, ensure_ascii=False)


def _kind(loaded: dict[str, str]) -> str:
    raw = loaded.get("kind")
    if raw in {"ask", "finish"}:
        return raw
    stands = loaded.get("stand_indexes")
    choices = loaded.get("choices")
    has_stands = isinstance(stands, list) and len(stands) > 0
    has_choices = isinstance(choices, list) and len(choices) > 0
    if has_stands and not has_choices:
        return "finish"
    return "ask"


def _ask_choices(raw: list[dict[str, str]] | str | None) -> list[dict[str, str]]:
    kept: list[dict[str, str]] = []
    seen: set[str] = set()
    if isinstance(raw, list):
        for item in raw:
            choice = _one_choice(item, len(kept))
            if choice is None:
                continue
            key = choice["label"].casefold()
            if key in seen:
                continue
            seen.add(key)
            kept.append(choice)
            if len(kept) == _MAX_CHOICES:
                break
    for fallback in _FALLBACK_CHOICES:
        if len(kept) >= 2:
            break
        if fallback["label"].casefold() in seen:
            continue
        kept.append(dict(fallback))
        seen.add(fallback["label"].casefold())
    return kept


def _one_choice(item: dict[str, str] | str, index: int) -> dict[str, str] | None:
    if not isinstance(item, dict):
        return None
    label = item.get("label")
    if not isinstance(label, str) or label.strip() == "":
        return None
    choice_id = item.get("id")
    if not isinstance(choice_id, str) or choice_id.strip() == "":
        choice_id = _CHOICE_IDS[index]
    return {"id": choice_id.strip(), "label": label.strip()[:80]}


def _finish_stands(raw: list[int] | str | None) -> list[int]:
    kept: list[int] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, bool) or not isinstance(item, int):
                continue
            if item in kept:
                continue
            kept.append(item)
            if len(kept) == 3:
                break
    if kept:
        return kept
    return [0, 1, 2]
