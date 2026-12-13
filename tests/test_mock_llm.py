from fastapi.testclient import TestClient

from agent_mock_llm import MockLlm, create_app
from agent_mock_llm.cli import build_parser


def test_rules_and_stream():
    mock = MockLlm()
    status, body = mock.chat_completion(
        {"model": "m", "messages": [{"role": "user", "content": "What is the capital of France?"}]}
    )
    assert status == 200
    assert "Paris" in body["choices"][0]["message"]["content"]
    events = list(mock.stream_events({"messages": [{"role": "user", "content": "hello"}]}))
    assert events[-1][2]["choices"][0]["finish_reason"] == "stop"


def test_api_stream_and_requests():
    app = create_app(MockLlm())
    with TestClient(app) as client:
        assert client.get("/v1/models").json()["data"][0]["id"] == "mock-1"
        response = client.post(
            "/v1/chat/completions",
            json={
                "model": "mock-1",
                "messages": [{"role": "user", "content": "hello"}],
                "stream": True,
            },
        )
        assert response.status_code == 200
        assert "[DONE]" in response.text
        assert client.get("/__requests").json()["requests"]


def test_cli_parser():
    args = build_parser().parse_args([])
    assert args.model == "mock-1"
