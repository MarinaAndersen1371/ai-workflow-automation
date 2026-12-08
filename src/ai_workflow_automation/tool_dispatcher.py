from .tool_schemas import (
    CalculatorArguments,
    TextStatisticsArguments,
    WeatherArguments,
)
from .tools import calculate, count_words


def get_weather(city: str) -> str:
    """Return simulated weather information for a city."""
    return f"The weather in {city} is 22°C and sunny."


# Explicit allowlist of executable tools
AVAILABLE_TOOLS = {
    "get_weather": {
        "function": get_weather,
        "schema": WeatherArguments,
    },
    "calculate": {
        "function": calculate,
        "schema": CalculatorArguments,
    },
    "count_words": {
        "function": count_words,
        "schema": TextStatisticsArguments,
    },
}


def execute_tool(tool_call) -> str:
    function_name = tool_call.function.name
    arguments = tool_call.function.arguments

    tool = AVAILABLE_TOOLS.get(function_name)

    if tool is None:
        raise ValueError(f"Unknown tool: {function_name}")

    validated_arguments = tool["schema"].model_validate(arguments)

    return tool["function"](**validated_arguments.model_dump())
