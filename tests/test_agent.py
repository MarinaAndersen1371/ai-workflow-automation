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


def test_agent_returns_final_response(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.return_value = make_response(
            content="Hello! How can I help?"
        )

        result = run_agent("Say hello")

    assert result == "Hello! How can I help?"


def test_agent_executes_tool_and_returns_final_response(monkeypatch):
    tool_call = make_tool_call(
        "calculate",
        {"expression": "125 * 8"},
    )

    responses = [
        make_response(tool_calls=[tool_call]),
        make_response(content="The answer is 1000."),
    ]
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.side_effect = responses

        result = run_agent("Calculate 125 times 8")

    assert result == "The answer is 1000."


def test_agent_stops_after_max_iterations(monkeypatch):
    tool_call = make_tool_call(
        "calculate",
        {"expression": "2 + 2"},
    )
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.return_value = make_response(
            tool_calls=[tool_call]
        )

        with pytest.raises(RuntimeError, match="maximum iterations"):
            run_agent("Calculate something", max_iterations=2)


def test_agent_handles_tool_execution_error(monkeypatch):
    tool_call = make_tool_call(
        "calculate",
        {"expression": "1 / 0"},
    )

    responses = [
        make_response(tool_calls=[tool_call]),
        make_response(content="Division by zero is not allowed."),
    ]
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.side_effect = responses

        result = run_agent("Calculate 1 divided by zero")

    assert result == "Division by zero is not allowed."


def test_agent_executes_count_words_tool_and_returns_final_response(monkeypatch):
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
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    with patch("ai_workflow_automation.agent.Client") as mock_client:
        mock_client.return_value.chat.side_effect = responses

        result = run_agent("Count the words, characters, and sentences.")

    assert result == ("The text contains 6 words, 28 characters, and 2 sentences.")


def test_agent_returns_final_response_from_groq(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")

    groq_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Hello from Groq!",
                    tool_calls=[],
                )
            )
        ]
    )

    with patch("ai_workflow_automation.agent.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.return_value = groq_response

        result = run_agent("Say hello")

    assert result == "Hello from Groq!"


def test_agent_executes_tool_with_groq(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")

    tool_call = SimpleNamespace(
        id="call_123",
        function=SimpleNamespace(
            name="calculate",
            arguments='{"expression": "25 + 15"}',
        ),
    )

    responses = [
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=None,
                        tool_calls=[tool_call],
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="The result is 40.",
                        tool_calls=[],
                    )
                )
            ]
        ),
    ]

    with patch("ai_workflow_automation.agent.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.side_effect = responses

        result = run_agent("Calculate 25 + 15")

    assert result == "The result is 40."
