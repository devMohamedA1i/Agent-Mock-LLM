"""CLI for agent-mock-llm."""

from __future__ import annotations

import argparse

import uvicorn

from . import __version__
from .app import create_app
from .core import MockLlm


def build_parser():
    p = argparse.ArgumentParser(
        prog="agent-mock-llm", description="Run a scripted OpenAI-compatible mock LLM."
    )
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--model", default="mock-1")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    uvicorn.run(create_app(MockLlm(model=args.model)), host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
