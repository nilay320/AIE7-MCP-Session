import asyncio
import os
from typing import Any, Iterable

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import AIMessage, ToolMessage, BaseMessage

# MCP adapters
from langchain_mcp_adapters.client import MultiServerMCPClient


def get_repo_root() -> str:
    return os.path.dirname(os.path.abspath(__file__))


async def build_agent() -> Any:
    load_dotenv()

    # Configure MCP client to run our local stdio server
    repo_root = get_repo_root()
    server_path = os.path.join(repo_root, "server.py")

    client = MultiServerMCPClient(
        {
            "local-mcp": {
                "command": "uv",
                "args": ["--directory", repo_root, "run", "server.py"],
                "transport": "stdio",
            }
        }
    )

    tools = await client.get_tools()

    # Use OpenAI model; expects OPENAI_API_KEY to be set in env or .env
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    agent = create_react_agent(model, tools)
    return agent


async def main() -> None:
    agent = await build_agent()
    print("Agent ready. Try asking something that uses MCP tools, e.g. web search or dice.")
    # Simple REPL
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", ":q"}:
            print("Goodbye!")
            break

        response = await agent.ainvoke({"messages": [{"role": "user", "content": user_input}]})

        def _to_text(content: Any) -> str:
            if isinstance(content, str):
                return content
            if isinstance(content, Iterable) and not isinstance(content, (bytes, bytearray)):
                try:
                    parts = []
                    for part in content:  # e.g., list of content parts
                        if isinstance(part, dict) and "text" in part:
                            parts.append(str(part.get("text", "")))
                        else:
                            parts.append(str(part))
                    return "\n".join(p for p in parts if p)
                except Exception:
                    return str(content)
            return str(content)

        # Extract messages if present
        messages = None
        if isinstance(response, dict) and "messages" in response:
            messages = response["messages"]

        pretty_tool_outputs: list[str] = []
        pretty_ai_text: str | None = None

        if isinstance(messages, list) and all(isinstance(m, BaseMessage) for m in messages):
            for m in messages:
                if isinstance(m, ToolMessage):
                    pretty_tool_outputs.append(_to_text(m.content))
            # last AI message content
            for m in reversed(messages):
                if isinstance(m, AIMessage):
                    pretty_ai_text = _to_text(m.content)
                    break

        if pretty_tool_outputs:
            print("\n[Tool outputs]")
            for idx, txt in enumerate(pretty_tool_outputs, 1):
                print(f"- Tool {idx}:\n{txt}")

        if pretty_ai_text:
            print("\nAssistant:")
            print(pretty_ai_text)
        else:
            # Fallback: print raw
            print("Assistant:", response)

        if os.getenv("SHOW_RAW", "false").lower() == "true":
            print("\n[Raw response]:", response)


if __name__ == "__main__":
    asyncio.run(main())


