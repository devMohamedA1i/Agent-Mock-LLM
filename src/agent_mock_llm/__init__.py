"""Scripted mock LLM for offline agent tests."""

from .app import create_app
from .core import DEFAULT_RULES, MockLlm, ScriptRule

__version__ = "0.1.0"
__all__ = ["DEFAULT_RULES", "MockLlm", "ScriptRule", "create_app"]
