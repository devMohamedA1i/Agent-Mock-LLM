"""FastAPI surface for the mock LLM."""

from __future__ import annotations

import json

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

from .core import MockLlm


def create_app(mock=None):
    mock = mock or MockLlm()
    app = FastAPI(title="agent-mock-llm", version="0.1.0")
    app.state.mock = mock

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/v1/models")
    async def models():
        return {"object": "list", "data": [{"id": mock.model, "object": "model"}]}

    @app.get("/__requests")
    async def requests():
        return {"requests": mock.requests}

    @app.post("/v1/chat/completions")
    async def chat(request: Request):
        payload = await request.json()
        if payload.get("stream"):
            events = list(mock.stream_events(payload))
            if events and events[0][0] == "error":
                return JSONResponse(
                    status_code=events[0][1], content={"error": {"message": events[0][2]}}
                )

            async def gen():
                for kind, _status, chunk in events:
                    if kind == "data":
                        yield f"data: {json.dumps(chunk)}\n\n"
                yield "data: [DONE]\n\n"

            return StreamingResponse(gen(), media_type="text/event-stream")
        status, body = mock.chat_completion(payload)
        return JSONResponse(status_code=status, content=body)

    return app
