"""Camera LLM HTTP server entrypoint for the rebuilt 4k Qwen pack."""

import sys as py_sys
import traceback

from generation_board import GenerationBoard
from llm_http_handler import LlmHttpHandler
from llm_http_server import LlmHttpServer
from qwen_engine import QwenEngine
from resource_meter import ResourceMeter
from status_screen import StatusScreen


def main() -> None:
    """Show the status screen, load the mud, then serve OpenAI-compatible chat."""
    if len(py_sys.argv) != 4:
        raise SystemExit("usage: main.py /path/model.mud model-id port")
    mud_path = py_sys.argv[1]
    model_id = py_sys.argv[2]
    port = int(py_sys.argv[3])
    board = GenerationBoard()
    board.set_phase("chargement du modele", mud_path)
    screen = StatusScreen(board, ResourceMeter())
    screen.start()
    print("loading", mud_path, flush=True)
    try:
        engine = QwenEngine(mud_path, model_id, board)
    except Exception as error:
        board.fail_turn(str(error))
        print(traceback.format_exc(), flush=True)
        raise
    board.set_phase("pret", model_id + " port " + str(port))
    print("loaded", model_id, "port", port, flush=True)
    server = LlmHttpServer("0.0.0.0", port, LlmHttpHandler, engine)
    server.serve_forever()


if __name__ == "__main__":
    main()
