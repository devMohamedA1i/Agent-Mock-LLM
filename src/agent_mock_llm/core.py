"""Scripted OpenAI-compatible mock LLM server."""

from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ScriptRule:
    pattern: str
    response: str
    status: int = 200

    def matches(self, text):
        return re.search(self.pattern, text, re.I) is not None


DEFAULT_RULES = [
    ScriptRule(r"capital of france", "Paris is the capital of France."),
    ScriptRule(r"\bhello\b|\bhi\b", "Hello. How can I help?"),
    ScriptRule(r"error|fail", "Simulated failure response.", status=500),
]


def _prompt_text(messages):
    parts = []
    for message in messages or []:
        content = message.get("content", "")
        if isinstance(content, str):
            parts.append(content)
        elif isinstance(content, list):
            for item in content:
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
    return "\n".join(parts)


class MockLlm:
    def __init__(self, rules=None, model="mock-1", default="Mock response."):
        self.rules = list(rules or DEFAULT_RULES)
        self.model = model
        self.default = default
        self.requests: list[dict] = []

    def _completion(self, prompt):
        for rule in self.rules:
            if rule.matches(prompt):
                return rule.response, rule.status
        return self.default, 200

    def chat_completion(self, payload):
        messages = payload.get("messages") or []
        prompt = _prompt_text(messages)
        model = str(payload.get("model") or self.model)
        self.requests.append({"payload": payload, "prompt": prompt, "at": time.time()})
        content, status = self._completion(prompt)
        body = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": len(content.split()),
                "total_tokens": len(prompt.split()) + len(content.split()),
            },
        }
        return status, body

    def stream_events(self, payload):
        messages = payload.get("messages") or []
        prompt = _prompt_text(messages)
        model = str(payload.get("model") or self.model)
        self.requests.append({"payload": payload, "prompt": prompt, "at": time.time()})
        content, status = self._completion(prompt)
        if status >= 400:
            yield ("error", status, content)
            return
        base = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": model,
        }
        for word in content.split(" "):
            chunk = {
                **base,
                "choices": [{"index": 0, "delta": {"content": word + " "}, "finish_reason": None}],
            }
            yield ("data", 200, chunk)
        yield (
            "data",
            200,
            {**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
        )
