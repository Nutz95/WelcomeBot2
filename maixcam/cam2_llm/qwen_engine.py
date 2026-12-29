"""Load Qwen on the camera and run one independent chat at a time."""

import threading
from pathlib import Path

from maix import nn

from chat_turn import ChatTurn
from generated_reply import GeneratedReply
from generation_board import GenerationBoard
from generation_listener import GenerationListener
from json_object_text import json_object_complete
from reply_repair import repair_reply
from token_budget import TokenBudget

_CONTEXT = 4095
_LAST_REPLY = Path("/tmp/cam2_last_reply.txt")
_JSON_HINT = "\nRéponds uniquement par un objet JSON de valeurs, sans recopier le schéma."


class QwenEngine:
    """Single NPU owner: system prompt, user send, JSON extract."""

    def __init__(self, mud_path: str, model_id: str, board: GenerationBoard) -> None:
        self._model_id = model_id
        self._board = board
        self._lock = threading.Lock()
        self._model = nn.Qwen(mud_path)
        self._budget = TokenBudget()
        self._loaded = True

    def model_id(self) -> str:
        """Configured alias reported to the host."""
        return self._model_id

    def loaded(self) -> bool:
        """True after the mud has been opened."""
        return self._loaded

    def max_context(self) -> int:
        """KV size of the rebuilt 4k pack."""
        return _CONTEXT

    def complete(self, turn: ChatTurn) -> GeneratedReply:
        """Run one chat. The NPU lock serializes visitors and the health probe."""
        with self._lock:
            return self._complete_locked(turn)

    def _complete_locked(self, turn: ChatTurn) -> GeneratedReply:
        self._board.begin_turn()
        try:
            fitted = self._budget.fit(turn.system + _JSON_HINT, turn.user)
            self._model.set_system_prompt(fitted.system)
            self._model.set_reply_callback(GenerationListener(self._board))
            reply = self._model.send(fitted.user)
            self._model.clear_context()
            if reply.err_code != 0 and not json_object_complete(reply.msg):
                raise RuntimeError(reply.err_msg or reply.msg or "qwen send failed")
            text = repair_reply(reply.msg, turn.schema_text)
            _LAST_REPLY.write_text(reply.msg + "\n---\n" + text + "\n", encoding="utf-8")
            self._board.finish_turn()
            return GeneratedReply(text=text, finish_reason="stop")
        except Exception as error:
            self._board.fail_turn(str(error))
            raise
