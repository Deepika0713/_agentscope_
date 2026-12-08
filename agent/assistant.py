"""A single conversational assistant built on AgentScope 2.0.12.

Message flow
------------
User text
    -> UserMsg
    -> Agent.reply  (system prompt + model + stored context)
    -> chat model
    -> Assistant message
    -> plain text returned to the caller

The same ``Agent`` instance keeps prior turns in ``agent.state``. Create a
new agent to start a fresh conversation.
"""

from __future__ import annotations

from agentscope.agent import Agent
from agentscope.message import UserMsg
from agentscope.model import ChatModelBase
from agentscope.types import ReplyFinishedReason

from agent.model_config import ModelSettings, build_chat_model, load_settings
from utils.error_handler import AgentReplyError

_USER_NAME = "user"


def create_assistant(
    settings: ModelSettings | None = None,
    model: ChatModelBase | None = None,
) -> Agent:
    """Build an assistant agent connected to the configured chat model.

    ``model`` is optional so tests can pass a stand-in. The application
    path leaves it empty and builds the model from the environment.
    """
    resolved = settings or load_settings()
    chat_model = model or build_chat_model(resolved)
    return Agent(
        name=resolved.agent_name,
        system_prompt=resolved.system_prompt,
        model=chat_model,
    )


async def ask(agent: Agent, user_text: str) -> str:
    """Send one user message and return the assistant's text reply.

    Calling this again on the same agent includes earlier turns, because
    AgentScope stores them on the agent between ``reply`` calls.
    """
    text = user_text.strip()
    if not text:
        raise AgentReplyError("Type a message before sending.")

    reply = await agent.reply(UserMsg(name=_USER_NAME, content=text))
    return _text_from_reply(reply)


def _text_from_reply(reply) -> str:
    if reply.finished_reason == ReplyFinishedReason.ERROR:
        detail = "The model could not complete a reply."
        if reply.error is not None and reply.error.message:
            detail = reply.error.message
        raise AgentReplyError(detail)

    if reply.finished_reason not in (ReplyFinishedReason.COMPLETED, None):
        raise AgentReplyError(
            f"The agent stopped early ({reply.finished_reason}). "
            "Try a shorter message or start a new conversation."
        )

    content = reply.get_text_content().strip()
    if not content:
        raise AgentReplyError(
            "The agent finished without any text. Try rephrasing the message."
        )
    return content
