# agent-mock-llm

Scripted, replayable OpenAI-compatible mock server for fast offline agent CI tests.
A Python and FastAPI package for agentic AI systems and MCP servers that runs locally, with a test suite designed to pass completely offline.

## Problem

Agent tests should not need paid model APIs or network. This mock serves deterministic chat completions (including SSE streaming) from regex rules and records requests for assertions.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the mock:

```bash
agent-mock-llm --port 8080 --model mock-1
```

3. Call it like OpenAI:

```bash
curl -s localhost:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"mock-1","messages":[{"role":"user","content":"What is the capital of France?"}]}'
```

## Architecture

`MockLlm` matches prompt text against ordered `ScriptRule` regexes, returns usage-shaped completions, and can emit word-by-word SSE chunks. The FastAPI app exposes `/v1/models`, `/v1/chat/completions`, `/health`, and `/__requests` for test assertions.

## Usage

```python
from agent_mock_llm import MockLlm, ScriptRule

mock = MockLlm(rules=[ScriptRule("ping", "pong")])
status, body = mock.chat_completion({"messages": [{"role": "user", "content": "ping"}]})
```

CLI flags: `--host`, `--port`, and `--model`.

## License

Apache-2.0. See [LICENSE](LICENSE).
