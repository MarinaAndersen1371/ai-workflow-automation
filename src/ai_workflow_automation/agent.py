import logging
import os

from ollama import Client

from .tool_dispatcher import AVAILABLE_TOOLS, execute_tool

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

    tools = [tool["function"] for tool in AVAILABLE_TOOLS.values()]

    client = Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))

    for iteration in range(max_iterations):
        logger.info("Agent iteration %s", iteration + 1)

        response = client.chat(
            model=model,
            messages=messages,
            tools=tools,
        )

        messages.append(response.message)

        tool_calls = response.message.tool_calls or []

        if not tool_calls:
            logger.info("Agent completed")
            return response.message.content or ""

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

            messages.append(
                {
                    "role": "tool",
                    "tool_name": tool_call.function.name,
                    "content": result,
                }
            )

    logger.warning("Agent reached maximum iterations")

    raise RuntimeError(f"Agent exceeded maximum iterations ({max_iterations})")
