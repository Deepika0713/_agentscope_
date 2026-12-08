"""Load LLM settings from the environment and build an AgentScope chat model.

Verified against AgentScope 2.0.12. A chat model is constructed with a
provider credential plus a model name. See:
https://docs.agentscope.io/en/versions/2.0.12/quickstart
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from agentscope.credential import (
    DashScopeCredential,
    OllamaCredential,
    OpenAICredential,
)
from agentscope.model import (
    ChatModelBase,
    DashScopeChatModel,
    OllamaChatModel,
    OpenAIChatModel,
)

from utils.error_handler import ConfigurationError

# Official quickstart uses DashScope + qwen-plus. OpenAI is the documented
# swap (OpenAICredential + OpenAIChatModel). Ollama needs no API key.
SUPPORTED_PROVIDERS = ("openai", "dashscope", "ollama")

_MISSING_KEY_HELP = {
    "openai": (
        "Set OPENAI_API_KEY in .env. "
        "Optional: OPENAI_MODEL (default gpt-4.1) and OPENAI_BASE_URL."
    ),
    "dashscope": (
        "Set DASHSCOPE_API_KEY in .env. "
        "Optional: DASHSCOPE_MODEL (default qwen-plus)."
    ),
    "ollama": (
        "Set LLM_PROVIDER=ollama and OLLAMA_MODEL "
        "(for example llama3.2). Optional: OLLAMA_HOST."
    ),
}


@dataclass(frozen=True)
class ModelSettings:
    """Resolved, non-secret settings used to construct the chat model."""

    provider: str
    model_name: str
    agent_name: str
    system_prompt: str
    temperature: float | None


def load_settings() -> ModelSettings:
    """Read .env and return the active provider settings.

    ``LLM_PROVIDER`` selects the backend. When it is omitted, the first
    configured cloud key wins: OpenAI, then DashScope. Ollama is used only
    when selected explicitly, so a missing API key is not hidden.
    """
    load_dotenv()
    provider = _resolve_provider()
    model_name = _model_name_for(provider)
    if not model_name:
        raise ConfigurationError(
            f"No model name is configured for provider '{provider}'. "
            + _MISSING_KEY_HELP[provider]
        )

    return ModelSettings(
        provider=provider,
        model_name=model_name,
        agent_name=_env("AGENT_NAME") or "Friday",
        system_prompt=_env("AGENT_SYSTEM_PROMPT") or _default_system_prompt(),
        temperature=_optional_temperature(),
    )


def build_chat_model(settings: ModelSettings | None = None) -> ChatModelBase:
    """Create the AgentScope chat model for the resolved settings."""
    settings = settings or load_settings()
    temperature = settings.temperature

    if settings.provider == "openai":
        api_key = _require_env("OPENAI_API_KEY", "openai")
        base_url = _env("OPENAI_BASE_URL") or None
        parameters = (
            OpenAIChatModel.Parameters(temperature=temperature)
            if temperature is not None
            else None
        )
        return OpenAIChatModel(
            credential=OpenAICredential(api_key=api_key, base_url=base_url),
            model=settings.model_name,
            parameters=parameters,
        )

    if settings.provider == "dashscope":
        api_key = _require_env("DASHSCOPE_API_KEY", "dashscope")
        if temperature is not None and temperature >= 2:
            raise ConfigurationError(
                "DashScope temperature must be greater than or equal to 0 "
                "and less than 2."
            )
        parameters = (
            DashScopeChatModel.Parameters(temperature=temperature)
            if temperature is not None
            else None
        )
        return DashScopeChatModel(
            credential=DashScopeCredential(api_key=api_key),
            model=settings.model_name,
            parameters=parameters,
        )

    if settings.provider == "ollama":
        host = _env("OLLAMA_HOST") or None
        parameters = (
            OllamaChatModel.Parameters(temperature=temperature)
            if temperature is not None
            else None
        )
        try:
            return OllamaChatModel(
                credential=OllamaCredential(host=host),
                model=settings.model_name,
                parameters=parameters,
            )
        except ImportError as exc:
            raise ConfigurationError(
                "The Ollama client is not installed. "
                "Run: pip install ollama"
            ) from exc

    raise ConfigurationError(
        f"Unsupported LLM provider '{settings.provider}'. "
        f"Use one of: {', '.join(SUPPORTED_PROVIDERS)}."
    )


def _resolve_provider() -> str:
    requested = _env("LLM_PROVIDER").lower()
    if requested:
        if requested not in SUPPORTED_PROVIDERS:
            raise ConfigurationError(
                f"Unsupported LLM_PROVIDER '{requested}'. "
                f"Use one of: {', '.join(SUPPORTED_PROVIDERS)}."
            )
        _require_provider_credentials(requested)
        return requested

    if _env("OPENAI_API_KEY"):
        return "openai"
    if _env("DASHSCOPE_API_KEY"):
        return "dashscope"

    raise ConfigurationError(
        "No LLM provider is configured. Copy .env.example to .env and set "
        "either OPENAI_API_KEY, DASHSCOPE_API_KEY, or LLM_PROVIDER=ollama "
        "with OLLAMA_MODEL. Never commit the real .env file."
    )


def _require_provider_credentials(provider: str) -> None:
    if provider == "openai":
        _require_env("OPENAI_API_KEY", provider)
    elif provider == "dashscope":
        _require_env("DASHSCOPE_API_KEY", provider)
    elif provider == "ollama" and not _env("OLLAMA_MODEL"):
        raise ConfigurationError(_MISSING_KEY_HELP["ollama"])


def _model_name_for(provider: str) -> str:
    if provider == "openai":
        return _env("OPENAI_MODEL") or "gpt-4.1"
    if provider == "dashscope":
        return _env("DASHSCOPE_MODEL") or "qwen-plus"
    return _env("OLLAMA_MODEL")


def _require_env(name: str, provider: str) -> str:
    value = _env(name)
    if value:
        return value
    raise ConfigurationError(
        f"Missing {name} for the {provider} provider. {_MISSING_KEY_HELP[provider]}"
    )


def _optional_temperature() -> float | None:
    raw = _env("LLM_TEMPERATURE")
    if not raw:
        return None
    try:
        temperature = float(raw)
    except ValueError as exc:
        raise ConfigurationError(
            "LLM_TEMPERATURE must be a number between 0 and 2."
        ) from exc
    if not 0 <= temperature <= 2:
        raise ConfigurationError(
            "LLM_TEMPERATURE must be a number between 0 and 2."
        )
    return temperature


def _env(name: str) -> str:
    return os.getenv(name, "").strip()


def _default_system_prompt() -> str:
    return (
        "You are Friday, a helpful assistant built with AgentScope. "
        "Answer clearly and concisely. Use the conversation so far when "
        "the user refers to earlier messages. If you are unsure, say so."
    )
