from types import SimpleNamespace
from unittest.mock import patch

import pytest

from ai_workflow_automation.agent import run_agent


def make_response(content=None, tool_calls=None):
    return SimpleNamespace(
        message=SimpleNamespace(
            content=content,
            tool_calls=tool_calls or [],
        )
    )


def make_tool_call(name, arguments):
    return SimpleNamespace(
        function=SimpleNamespace(
            name=name,
            arguments=arguments,
        )
    )


def test_agent_returns_final_response():
    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.return_value = make_response(
            content="Hello! How can I help?"
        )

        result = run_agent("Say hello")

    assert result == "Hello! How can I help?"


def test_agent_executes_tool_and_returns_final_response():
    tool_call = make_tool_call(
        "calculate",
        {"expression": "125 * 8"},
    )

    responses = [
        make_response(tool_calls=[tool_call]),
        make_response(content="The answer is 1000."),
    ]

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.side_effect = responses

        result = run_agent("Calculate 125 times 8")

    assert result == "The answer is 1000."


def test_agent_stops_after_max_iterations():
    tool_call = make_tool_call(
        "calculate",
        {"expression": "2 + 2"},
    )

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.return_value = make_response(
            tool_calls=[tool_call]
        )

        with pytest.raises(RuntimeError, match="maximum iterations"):
            run_agent("Calculate something", max_iterations=2)


def test_agent_handles_tool_execution_error():
    tool_call = make_tool_call(
        "calculate",
        {"expression": "1 / 0"},
    )

    responses = [
        make_response(tool_calls=[tool_call]),
        make_response(content="Division by zero is not allowed."),
    ]

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.side_effect = responses

        result = run_agent("Calculate 1 divided by zero")

    assert result == "Division by zero is not allowed."


def test_agent_executes_count_words_tool_and_returns_final_response():
    tool_call = make_tool_call(
        "count_words",
        {"text": "Hello world. This is a test!"},
    )

    responses = [
        make_response(tool_calls=[tool_call]),
        make_response(
            content="The text contains 6 words, 28 characters, and 2 sentences."
        ),
    ]

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.side_effect = responses

        result = run_agent("Count the words, characters, and sentences.")

    assert result == ("The text contains 6 words, 28 characters, and 2 sentences.")
