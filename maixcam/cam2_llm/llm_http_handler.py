"""OpenAI-compatible HTTP routes for the camera LLM server."""

from http.server import BaseHTTPRequestHandler
import json

from chat_request_parser import parse_chat_request
from health_payload import health_payload
from llm_http_server import LlmHttpServer
from openai_chat_payload import openai_chat_payload
from qwen_engine import QwenEngine


class LlmHttpHandler(BaseHTTPRequestHandler):
    """Serve /health, /v1/models, and /v1/chat/completions."""

    def do_GET(self) -> None:
        """Health and model list. Other paths return 404."""
        if self.path in {"/health", "/health/"}:
            engine = self._engine()
            self._send(200, health_payload(engine.model_id(), engine.loaded(), engine.max_context()))
            return
        if self.path in {"/v1/models", "/v1/models/"}:
            engine = self._engine()
            body = json.dumps({"data": [{"id": engine.model_id(), "object": "model"}]})
            self._send(200, body)
            return
        self._send(404, '{"error":"not found"}')

    def do_POST(self) -> None:
        """Run one structured chat."""
        if self.path not in {"/v1/chat/completions", "/v1/chat/completions/"}:
            self._send(404, '{"error":"not found"}')
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        try:
            turn = parse_chat_request(raw)
            reply = self._engine().complete(turn)
        except (ValueError, RuntimeError, json.JSONDecodeError) as error:
            self._send(500, json.dumps({"error": str(error)}, ensure_ascii=False))
            return
        self._send(200, openai_chat_payload(self._engine().model_id(), reply))

    def log_message(self, format: str, *args: str) -> None:
        """Keep the camera console readable."""
        _ = format
        _ = args

    def _engine(self) -> QwenEngine:
        server = self.server
        if not isinstance(server, LlmHttpServer):
            raise RuntimeError("http server has no engine")
        return server.engine

    def _send(self, status: int, body: str) -> None:
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
