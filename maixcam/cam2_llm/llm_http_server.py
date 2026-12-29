"""Threaded HTTP server that owns the Qwen engine."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from qwen_engine import QwenEngine


class LlmHttpServer(ThreadingHTTPServer):
    """HTTP server with the camera engine attached for handlers."""

    def __init__(
        self,
        host: str,
        port: int,
        handler: type[BaseHTTPRequestHandler],
        engine: QwenEngine,
    ) -> None:
        super().__init__((host, port), handler)
        self.engine = engine
