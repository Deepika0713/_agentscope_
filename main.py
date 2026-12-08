import asyncio
import os
import warnings
from dotenv import load_dotenv
from agentscope.agent import Agent
from agentscope.credential import GeminiCredential
from agentscope.message import Msg
from agentscope.model import GeminiChatModel

load_dotenv()
warnings.filterwarnings("ignore", category=DeprecationWarning)


class ConfigurationError(Exception):
    """Raised when required environment variables or settings are missing."""


def build_model() -> GeminiChatModel:
    """Configure the Gemini LLM model and validate required credentials."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.strip():
        raise ConfigurationError(
            "Missing GEMINI_API_KEY environment variable. "
            "Add it to .env or run: $env:GEMINI_API_KEY='your_key'"
        )

    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    return GeminiChatModel(
        credential=GeminiCredential(api_key=api_key.strip()),
        model=model_name,
    )


def extract_text(reply_msg: object) -> str:
    """Extract readable text from the agent's response message."""
    content = getattr(reply_msg, "content", reply_msg)

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, dict):
                if "text" in block:
                    parts.append(str(block["text"]))
                elif block.get("type") == "text":
                    parts.append(str(block.get("text", "")))
            elif hasattr(block, "text"):
                parts.append(str(getattr(block, "text")))
        return "".join(parts).strip()

    return str(content).strip()


async def main() -> None:
    try:
        model = build_model()

        assistant = Agent(
            name="Assistant",
            system_prompt="You are a helpful, concise AI assistant in a CLI chat.",
            model=model,
        )

        print("Chat started! Type 'exit' or 'quit' to end.\n")

        while True:
            user_input = await asyncio.to_thread(input, "You: ")
            user_input = user_input.strip()

            if not user_input:
                continue

            if user_input.lower() in {"exit", "quit"}:
                print("\nGoodbye!")
                break

            user_msg = Msg(
                name="User",
                content=[{"type": "text", "text": user_input}],
                role="user",
            )

            try:
                reply_msg = await assistant.reply(user_msg)
                sender_name = getattr(reply_msg, "name", "Assistant")
                response_text = extract_text(reply_msg)
                print(f"\n[{sender_name}]:\n{response_text}\n")
            except TimeoutError:
                print("\n[Network Error] Request timed out. Try again.\n")
            except Exception as exc:
                print(f"\n[Agent Error] {type(exc).__name__}: {exc}\n")

    except ConfigurationError as exc:
        print(f"[Config Error] {exc}")
    except KeyboardInterrupt:
        print("\nChat interrupted. Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())