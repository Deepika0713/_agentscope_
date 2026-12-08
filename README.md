# AgentScope Assistant

A small chat assistant built with [AgentScope](https://docs.agentscope.io/en/versions/2.0.12/quickstart) **2.0.12** and a Streamlit interface.

You type a message. An AgentScope `Agent` sends it to a configured chat model and the page shows the reply. The same agent object keeps the conversation, so later messages can refer to earlier ones.

Python 3.11 or newer is required. The code in this repository was checked against AgentScope 2.0.12 on Python 3.15.

## Architecture

```
User message
    ↓
Assistant agent     AgentScope Agent (name, system prompt, memory)
    ↓
LLM model           OpenAI, DashScope, or Ollama chat model
    ↓
Agent processing    Agent.reply(UserMsg(...))
    ↓
Agent response      reply.get_text_content()
    ↓
Display             Streamlit chat
```

| Piece | Responsibility | Where it lives |
| --- | --- | --- |
| User message | Text from the chat box, wrapped as `UserMsg` | `app.py`, `agent/assistant.py` |
| Assistant agent | Role instructions and the reply loop | `agent/assistant.py` |
| LLM model | Provider credential and model name | `agent/model_config.py` |
| Agent processing | Calls the model and stores prior turns on the agent | `Agent.reply` |
| Response | Plain text taken from the assistant message | `agent/assistant.py` |
| Display | Chat history and errors | `app.py` |
| Errors | Missing keys and failed replies, without printing secrets | `utils/error_handler.py` |

AgentScope 2.0 does not use the 1.x `agentscope.init()` or `DialogAgent` helpers. This project follows the 2.0 quickstart: construct `Agent` with a `system_prompt` and a chat model.

## Project layout

```
app.py                  Streamlit chat
requirements.txt
.env.example            Placeholder names only
agent/assistant.py      Create the agent and send a message
agent/model_config.py   Read .env and build the chat model
utils/error_handler.py  Configuration and reply errors
```

## Setup

From the project directory:

**Windows**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

A virtual environment is already present in this workspace (`venv`). If you use it, activate it and install dependencies with `pip install -r requirements.txt`.

Edit `.env` and choose one provider. Real keys belong only in `.env`, which is gitignored.

### OpenAI

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key
OPENAI_MODEL=gpt-4.1
```

`OPENAI_BASE_URL` is optional. Set it for an OpenAI-compatible endpoint. Leave it blank for the official OpenAI API.

### DashScope

This is the provider in the AgentScope 2.0.12 quickstart.

```env
LLM_PROVIDER=dashscope
DASHSCOPE_API_KEY=your-dashscope-key
DASHSCOPE_MODEL=qwen-plus
```

### Ollama

No API key. Install the client and run a local model:

```powershell
pip install ollama
```

```env
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

If `LLM_PROVIDER` is empty, the app uses OpenAI when `OPENAI_API_KEY` is set, otherwise DashScope when `DASHSCOPE_API_KEY` is set. Ollama is selected only with `LLM_PROVIDER=ollama`, so a forgotten key is reported instead of being skipped.

## Run

```powershell
.\venv\Scripts\Activate.ps1
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

1. Confirm the sidebar shows the provider and model.
2. Send a message such as `Hello, who are you?`
3. Send a follow-up such as `What did I just ask you?` to see that the agent kept the conversation.
4. Use **New conversation** to drop that context and start again.

If `.env` has no key, the page explains what to set and does not call the model.

## What happens to a message

`create_assistant()` builds:

```python
Agent(
    name="Friday",
    system_prompt="You are Friday, a helpful assistant...",
    model=OpenAIChatModel(
        credential=OpenAICredential(api_key=...),
        model="gpt-4.1",
    ),
)
```

`ask()` then runs:

```python
reply = await agent.reply(UserMsg(name="user", content="Hello"))
text = reply.get_text_content()
```

The next `ask()` on that same object includes the earlier user and assistant messages. **New conversation** creates a new `Agent`, which starts with an empty context.

## Errors

| Situation | What you see |
| --- | --- |
| No API key and no Ollama selection | A configuration message and no chat box |
| Unknown `LLM_PROVIDER` | The allowed names: `openai`, `dashscope`, `ollama` |
| `LLM_TEMPERATURE` is not between 0 and 2 | A configuration message |
| The provider rejects the key or the network fails | The error text under the message, without the API key |
| Ollama is selected but the `ollama` package is missing | An install hint |

## Documentation used

APIs were checked against the installed package (`agentscope==2.0.12`) and the matching docs:

- [Quickstart (v2.0.12)](https://docs.agentscope.io/en/versions/2.0.12/quickstart)
- `Agent`, `UserMsg`, `OpenAIChatModel`, `DashScopeChatModel`, and `OllamaChatModel` in the installed library
