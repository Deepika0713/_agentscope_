# DIIAI-19 — Create an Agent Using AgentScope

**Internship Organization:** National Informatics Centre (NIC), Bhubaneswar  
**Assignment ID:** DIIAI-19  
**Assignment:** Create an Agent Using AgentScope

## Overview

This project is a simple AI chat assistant developed using **AgentScope 2.0.12** and **Streamlit**.

The application allows users to interact with an AI assistant through a web-based chat interface. User messages are processed by an AgentScope `Agent`, which communicates with a configured Large Language Model (LLM) and displays the generated response.

The same agent object maintains conversation context, allowing the assistant to refer to previous messages. Users can also start a new conversation to clear the previous context.

The project supports three LLM providers: OpenAI, DashScope, and Ollama.

## Objectives

- Set up the AgentScope development environment.
- Understand the basic AgentScope architecture.
- Create a simple assistant agent.
- Configure the LLM model.
- Send user messages to the agent.
- Display the agent's response.
- Handle basic errors and missing API configurations.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11+ | Programming language |
| AgentScope 2.0.12 | AI agent development framework |
| Streamlit | Web-based chat interface |
| OpenAI | LLM provider |
| DashScope | LLM provider |
| Ollama | Local LLM provider |
| python-dotenv | Environment variable management |

## Architecture

```text
User Message
     |
     v
Streamlit Chat Interface
     |
     v
AgentScope Assistant Agent
     |
     v
Configured LLM Model
(OpenAI / DashScope / Ollama)
     |
     v
Agent Processing
     |
     v
Extract Response
(get_text_content())
     |
     v
Display Response in Streamlit
```

## Project Structure

```text
AgentScope-Assistant/
│
├── app.py
├── requirements.txt
├── .env.example
│
├── agent/
│   ├── assistant.py
│   └── model_config.py
│
└── utils/
    └── error_handler.py
```

### Main Components

| File | Description |
|---|---|
| `app.py` | Streamlit chat interface |
| `agent/assistant.py` | Creates the assistant agent and handles messages |
| `agent/model_config.py` | Configures the LLM model |
| `utils/error_handler.py` | Handles configuration and runtime errors |
| `requirements.txt` | Contains project dependencies |
| `.env.example` | Provides environment variable placeholders |

## Installation and Setup

### 1. Create a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file using `.env.example`.

Configure your preferred LLM provider.

**OpenAI:**

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4.1
```

**DashScope:**

```env
LLM_PROVIDER=dashscope
DASHSCOPE_API_KEY=your_api_key
DASHSCOPE_MODEL=qwen-plus
```

**Ollama:**

```env
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

Keep API keys private. Never upload the actual `.env` file to GitHub.

## Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit, usually:

```text
http://localhost:8501
```

## How the Application Works

### 1. Agent Creation

The application creates an AgentScope `Agent` with a name, system prompt, and configured chat model.

Example:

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

### 2. Sending a User Message

The user message is passed to the agent using `UserMsg` and `Agent.reply()`.

```python
reply = await agent.reply(
    UserMsg(name="user", content="Hello")
)
```

### 3. Displaying the Response

The agent's response is extracted using:

```python
text = reply.get_text_content()
```

The extracted response is then displayed in the Streamlit interface.

### 4. Conversation Memory

The same agent object is reused for subsequent messages, preserving the conversation context.

Selecting **New conversation** creates a new agent with an empty conversation context.

## Error Handling

The application handles common configuration and runtime errors.

| Error Scenario | Handling |
|---|---|
| Missing API key | Displays a configuration message |
| Invalid LLM provider | Displays supported provider names |
| Invalid temperature | Validates the allowed range of 0 to 2 |
| Invalid API credentials | Displays an error without exposing secrets |
| Network failure | Handles model request errors |
| Missing Ollama package | Displays an installation hint |

## Documentation

- [AgentScope 2.0.12 Quickstart](https://docs.agentscope.io/en/versions/2.0.12/quickstart)
- Agent
- UserMsg
- OpenAIChatModel
- DashScopeChatModel
- OllamaChatModel

## Learning Outcomes

After completing this assignment, the following concepts are understood:

- Basic architecture of AgentScope.
- Creation of an AI assistant agent.
- Configuration of different LLM providers.
- Sending messages using `UserMsg`.
- Processing messages using `Agent.reply()`.
- Extracting and displaying LLM responses.
- Maintaining conversation context.
- Handling missing API keys and configuration errors.

---

**Assignment:** DIIAI-19 — Assignment 1.3  
**Project:** AgentScope Assistant  
**Internship:** National Informatics Centre (NIC), Bhubaneswar
