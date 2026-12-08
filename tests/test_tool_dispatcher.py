from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from ai_workflow_automation.tool_dispatcher import execute_tool
from ai_workflow_automation.tools import calculate


def make_tool_call(name: str, arguments: dict):
    """Create a lightweight mock of an Ollama tool call."""
    return SimpleNamespace(
        function=SimpleNamespace(
            name=name,
            arguments=arguments,
        )
    )


def test_execute_tool_returns_weather():
    tool_call = make_tool_call(
        "get_weather",
        {"city": "Madrid"},
    )

    result = execute_tool(tool_call)

    assert result == "The weather in Madrid is 22°C and sunny."


def test_execute_tool_rejects_unknown_tool():
    tool_call = make_tool_call(
        "unknown_tool",
        {"city": "Madrid"},
    )

    with pytest.raises(ValueError, match="Unknown tool"):
        execute_tool(tool_call)


def test_execute_tool_rejects_invalid_argument_type():
    tool_call = make_tool_call(
        "get_weather",
        {"city": 12345},
    )

    with pytest.raises(ValidationError):
        execute_tool(tool_call)


def test_execute_tool_rejects_extra_arguments():
    tool_call = make_tool_call(
        "get_weather",
        {
            "city": "Madrid",
            "unexpected": "value",
        },
    )

    with pytest.raises(ValidationError):
        execute_tool(tool_call)


def test_execute_calculator_tool():
    tool_call = make_tool_call(
        "calculate",
        {"expression": "12 * (3 + 2)"},
    )

    result = execute_tool(tool_call)

    assert result == "60"


def test_execute_count_words_tool():
    tool_call = make_tool_call(
        "count_words",
        {"text": "Hello world. This is a test!"},
    )

    result = execute_tool(tool_call)

    assert result == "Words: 6, Characters: 28, Sentences: 2"


@pytest.mark.parametrize(
    "expression",
    [
        "2 ** 11",
        "2 // 3",
        "2 +",
        "1 / 0",
    ],
)
def test_calculate_rejects_invalid_expressions(expression):
    with pytest.raises(ValueError):
        calculate(expression)


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("-5", "-5"),
        ("+5", "5"),
    ],
)
def test_calculate_handles_unary_operators(expression, expected):
    assert calculate(expression) == expected
