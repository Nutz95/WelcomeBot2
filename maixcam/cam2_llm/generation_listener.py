"""Forward Maix reply fragments to the status board."""

from maix import nn

from generation_board import GenerationBoard


class GenerationListener:
    """Keep the reply callback registered. Generation ends at EOS."""

    def __init__(self, board: GenerationBoard) -> None:
        self._board = board

    def __call__(self, obj: nn.Qwen, resp: nn.QwenResp) -> None:
        """Append the newest decoded fragment. Do not cancel."""
        _ = obj
        self._board.append_fragment(resp.msg_new)
