import logging
import os

from dotenv import load_dotenv
from groq import Groq
from ollama import Client

from .tool_dispatcher import (
    execute_tool,
    get_tool_definitions,
)

load_dotenv()

logger = logging.getLogger(__name__)


def run_agent(
    user_message: str,
    model: str = "qwen3:4b",
    max_iterations: int = 5,
) -> str:
    messages = [
        {
            "role": "user",
            "content": user_message,
        }
    ]

    logger.info("Agent started")

    provider = os.getenv("LLM_PROVIDER", "ollama").lower()

    if provider == "groq":
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    else:
        client = Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))

    tools = get_tool_definitions()
    ## tools = [tool["function"] for tool in AVAILABLE_TOOLS.values()]
    ## client = Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))

    for iteration in range(max_iterations):
        logger.info("Agent iteration %s", iteration + 1)

        if provider == "groq":
            response = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
                messages=messages,
                tools=tools,
            )
            assistant_message = response.choices[0].message
        else:
            response = client.chat(
                model=model,
                messages=messages,
                tools=tools,
            )
            assistant_message = response.message

        if provider == "groq":
            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tool_call.id,
                            "type": "function",
                            "function": {
                                "name": tool_call.function.name,
                                "arguments": tool_call.function.arguments,
                            },
                        }
                        for tool_call in assistant_message.tool_calls or []
                    ],
                }
            )
        else:
            messages.append(assistant_message)

        tool_calls = assistant_message.tool_calls or []

        if not tool_calls:
            logger.info("Agent completed")
            return assistant_message.content or ""

        for tool_call in tool_calls:
            logger.info(
                "Executing tool: %s",
                tool_call.function.name,
            )

            try:
                result = execute_tool(tool_call)
            except Exception as error:
                logger.exception(
                    "Tool execution failed: %s",
                    tool_call.function.name,
                )
                result = f"Tool execution failed: {error}"

            if provider == "groq":
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    }
                )
            else:
                messages.append(
                    {
                        "role": "tool",
                        "tool_name": tool_call.function.name,
                        "content": result,
                    }
                )

    logger.warning("Agent reached maximum iterations")

    raise RuntimeError(f"Agent exceeded maximum iterations ({max_iterations})")
