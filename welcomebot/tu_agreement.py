"""Find present-tense verbs that forgot the -s after tu."""

import re
import unicodedata

_TU_CLAUSE = re.compile(
    r"\btu(?:\s+(?:me|te|nous|vous|le|la|les|lui|leur|y|en|t'|m'))*\s+([a-z]+)\b"
)
_SKIP = {
    "es",
    "as",
    "vas",
    "peux",
    "veux",
    "vaux",
    "fais",
    "dis",
    "lis",
    "dois",
    "sais",
    "vois",
    "crois",
    "bois",
    "prends",
    "mets",
    "pars",
    "sors",
    "dors",
    "mens",
    "sens",
    "sers",
    "vis",
    "suis",
    "ris",
}


def find_tu_misses(text: str) -> list[str]:
    """Return snippets like 'tu decore' when the verb is missing its -s."""
    folded = _fold(text)
    hits: list[str] = []
    for match in _TU_CLAUSE.finditer(folded):
        verb = match.group(1)
        if verb in _SKIP or verb.endswith(("s", "x")):
            continue
        if not verb.endswith(("e", "a")):
            continue
        snippet = f"tu {verb}"
        if snippet not in hits:
            hits.append(snippet)
    return hits


def _fold(text: str) -> str:
    lowered = text.casefold()
    decomposed = unicodedata.normalize("NFD", lowered)
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
