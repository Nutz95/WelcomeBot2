"""Build an OpenAI-compatible chat completion payload."""

import json
import time

from generated_reply import GeneratedReply


def openai_chat_payload(model: str, reply: GeneratedReply) -> str:
    """Serialize one assistant message for WelcomeBot."""
    body = {
        "id": "cam2-llm",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": reply.text},
                "finish_reason": reply.finish_reason,
            }
        ],
    }
    return json.dumps(body, ensure_ascii=False)
