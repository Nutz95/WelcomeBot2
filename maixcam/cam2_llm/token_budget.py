"""Fit system and user text into the MaixCAM2 768-token prefill window."""

from tokenizers import Tokenizer

from fitted_prompt import FittedPrompt

_TOKENIZER = "/opt/scripts/llm/qwen2.5_tokenizer/tokenizer.json"
_PREFILL_MAX = 768
_SYSTEM_CHAT_MAX = 250
_USER_MARGIN = 16
_ALIGN = 256
_CLIP_STEP = 8


class TokenBudget:
    """Keep system plus templated user tokens inside one prefill group."""

    def __init__(self) -> None:
        self._tokenizer = Tokenizer.from_file(_TOKENIZER)

    def count(self, text: str) -> int:
        """Return the tokenizer length of one decoded fragment."""
        if text == "":
            return 0
        return len(self._tokenizer.encode(text).ids)

    def fit(self, system: str, user: str) -> FittedPrompt:
        """Clip the system prompt, then clip the user turn to the remaining window."""
        system_fit = self._clip(system, _SYSTEM_CHAT_MAX, system_role=True)
        remain = _align_down(_PREFILL_MAX - self._chat_tokens(system_fit, system_role=True))
        user_fit = self._clip(user, max(remain - _USER_MARGIN, 1), system_role=False)
        return FittedPrompt(system=system_fit, user=user_fit)

    def _clip(self, text: str, limit: int, *, system_role: bool) -> str:
        fitted = text
        while self._chat_tokens(fitted, system_role=system_role) > limit and fitted != "":
            ids = self._tokenizer.encode(fitted).ids
            if len(ids) <= 1:
                return "" if system_role else fitted
            step = _CLIP_STEP if len(ids) > _CLIP_STEP else 1
            fitted = self._tokenizer.decode(ids[:-step])
        return fitted

    def _chat_tokens(self, text: str, *, system_role: bool) -> int:
        if system_role:
            templated = "<|im_start|>system\n" + text + "<|im_end|>\n"
        else:
            templated = "<|im_start|>user\n" + text + "<|im_end|>\n<|im_start|>assistant\n"
        return len(self._tokenizer.encode(templated).ids)


def _align_down(value: int) -> int:
    if value <= 0:
        return 0
    return value - (value % _ALIGN)
