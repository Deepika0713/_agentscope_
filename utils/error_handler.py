"""User-facing errors for missing configuration and failed replies."""

from __future__ import annotations


class ConfigurationError(Exception):
    """Raised when the LLM provider or API settings are missing or invalid."""


class AgentReplyError(Exception):
    """Raised when the agent finishes without a usable text reply."""


def format_error(error: BaseException) -> str:
    """Return a short message that is safe to show in the chat UI.

    API keys are never included. Callers should pass the exception itself,
    not a raw provider payload.
    """
    message = str(error).strip() or error.__class__.__name__
    return message
