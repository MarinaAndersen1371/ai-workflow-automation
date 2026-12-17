from types import SimpleNamespace
from unittest.mock import MagicMock, patch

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
    geocoding_response = MagicMock()
    geocoding_response.json.return_value = {
        "results": [
            {
                "name": "Madrid",
                "country": "Spain",
                "latitude": 40.4168,
                "longitude": -3.7038,
            }
        ]
    }

    weather_response = MagicMock()
    weather_response.json.return_value = {
        "current": {
            "temperature_2m": 18.5,
            "relative_humidity_2m": 55,
            "apparent_temperature": 18.0,
            "precipitation": 0.0,
            "weather_code": 0,
            "wind_speed_10m": 10.2,
        },
        "daily": {
            "time": ["2026-12-16", "2026-12-17", "2026-12-18"],
            "weather_code": [0, 2, 3],
            "temperature_2m_min": [10, 11, 12],
            "temperature_2m_max": [19, 20, 21],
        },
    }

    with patch(
        "ai_workflow_automation.tools.httpx.get",
        side_effect=[geocoding_response, weather_response],
    ):
        tool_call = make_tool_call(
            "get_weather",
            {"city": "Madrid"},
        )

        result = execute_tool(tool_call)

    assert "Weather in Madrid, Spain" in result
    assert "Current conditions: Clear sky" in result
    assert "Temperature: 18.5°C" in result
    assert "Humidity: 55%" in result
    assert "Three-day forecast:" in result
    assert "Source: Open-Meteo" in result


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
