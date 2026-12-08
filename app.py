"""Streamlit chat UI for the AgentScope assistant.

Run from the project root:

    streamlit run app.py
"""

from __future__ import annotations

import asyncio

import streamlit as st

from agent.assistant import ask, create_assistant
from agent.model_config import ModelSettings, load_settings
from utils.error_handler import AgentReplyError, ConfigurationError, format_error


def main() -> None:
    st.set_page_config(page_title="AgentScope Assistant", page_icon=":speech_balloon:")
    st.title("AgentScope Assistant")
    st.caption("User message → assistant agent → LLM → reply")

    settings, config_error = _load_settings()
    _render_sidebar(settings, config_error)

    if config_error is not None:
        st.error(config_error)
        st.info(
            "Copy `.env.example` to `.env`, add a provider key or an Ollama "
            "model, then restart the app. Keys stay in `.env` and are not "
            "written into source code."
        )
        return

    _ensure_session(settings)
    _render_history()
    _handle_input()


def _load_settings() -> tuple[ModelSettings | None, str | None]:
    try:
        return load_settings(), None
    except ConfigurationError as exc:
        return None, format_error(exc)


def _ensure_session(settings: ModelSettings) -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        st.session_state.agent = create_assistant(settings)
        st.session_state.provider = settings.provider
        st.session_state.model_name = settings.model_name


def _render_sidebar(settings: ModelSettings | None, config_error: str | None) -> None:
    with st.sidebar:
        st.header("Setup")
        if settings is None:
            st.warning("LLM is not configured.")
        else:
            st.write(f"**Provider:** {settings.provider}")
            st.write(f"**Model:** {settings.model_name}")
            st.write(f"**Agent:** {settings.agent_name}")

        if st.button("New conversation", disabled=config_error is not None):
            st.session_state.messages = []
            st.session_state.agent = create_assistant(settings)
            st.rerun()

        with st.expander("How this agent works", expanded=False):
            st.markdown(
                """
1. **User message** — the text you type in the chat box.
2. **Assistant agent** — an AgentScope `Agent` named in `.env`. Its system
   prompt defines the role.
3. **LLM model** — `OpenAIChatModel`, `DashScopeChatModel`, or
   `OllamaChatModel`, built from environment variables.
4. **Agent processing** — `Agent.reply()` runs the model. The same agent
   object keeps earlier turns, so follow-up questions have context.
5. **Agent response** — text is read from the returned message.
6. **Display** — this page appends that text to the chat.
                """
            )


def _render_history() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message.get("error"):
                st.error(message["content"])
            else:
                st.markdown(message["content"])


def _handle_input() -> None:
    prompt = st.chat_input("Send a message")
    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            answer = asyncio.run(ask(st.session_state.agent, prompt))
        except (AgentReplyError, ConfigurationError) as exc:
            _show_failure(format_error(exc))
            return
        except Exception as exc:  # noqa: BLE001 — show provider failures in the UI
            _show_failure(f"The request failed: {format_error(exc)}")
            return
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})


def _show_failure(message: str) -> None:
    st.error(message)
    st.session_state.messages.append(
        {"role": "assistant", "content": message, "error": True}
    )


if __name__ == "__main__":
    main()
