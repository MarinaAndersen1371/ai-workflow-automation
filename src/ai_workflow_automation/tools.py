import ast
import operator
import re

import httpx


def calculate(expression: str) -> str:
    """Evaluate a basic arithmetic expression safely."""

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large")

            return allowed_operators[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_operators:
            return allowed_operators[type(node.op)](evaluate(node.operand))

        raise ValueError("Unsupported expression")

    try:
        tree = ast.parse(expression, mode="eval")
        return str(evaluate(tree.body))
    except (SyntaxError, ZeroDivisionError, OverflowError) as error:
        raise ValueError("Invalid arithmetic expression") from error


def count_words(text: str) -> str:
    """Count words, characters, and sentences in text."""

    words = text.split()
    sentences = [sentence for sentence in re.split(r"[.!?]+", text) if sentence.strip()]

    return f"Words: {len(words)}, Characters: {len(text)}, Sentences: {len(sentences)}"


def get_weather(city: str) -> str:
    """Return current weather and a three-day forecast for a city."""

    timeout = httpx.Timeout(10.0)

    try:
        # Find the city's geographic coordinates.
        geocoding_response = httpx.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json",
            },
            timeout=timeout,
        )
        geocoding_response.raise_for_status()
        locations = geocoding_response.json().get("results", [])

        if not locations:
            return f"City not found: {city}."

        location = locations[0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        city_name = location["name"]
        country = location.get("country", "")

        # Retrieve current weather and a three-day forecast.
        weather_response = httpx.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "daily": ("weather_code,temperature_2m_max,temperature_2m_min"),
                "forecast_days": 3,
                "timezone": "auto",
            },
            timeout=timeout,
        )
        weather_response.raise_for_status()
        weather = weather_response.json()

        current = weather["current"]
        daily = weather["daily"]

        weather_descriptions = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            80: "Rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            95: "Thunderstorm",
            96: "Thunderstorm with hail",
            99: "Thunderstorm with heavy hail",
        }

        current_description = weather_descriptions.get(
            current["weather_code"],
            "Unknown conditions",
        )

        lines = [
            f"Weather in {city_name}, {country}".rstrip(", "),
            f"Current conditions: {current_description}",
            f"Temperature: {current['temperature_2m']}°C",
            f"Feels like: {current['apparent_temperature']}°C",
            f"Humidity: {current['relative_humidity_2m']}%",
            f"Wind speed: {current['wind_speed_10m']} km/h",
            f"Precipitation: {current['precipitation']} mm",
            "",
            "Three-day forecast:",
        ]

        for index, date in enumerate(daily["time"]):
            description = weather_descriptions.get(
                daily["weather_code"][index],
                "Unknown conditions",
            )
            minimum = daily["temperature_2m_min"][index]
            maximum = daily["temperature_2m_max"][index]

            lines.append(
                f"{date}: {description}, minimum {minimum}°C, maximum {maximum}°C"
            )

        lines.append("Source: Open-Meteo")
        return "\n".join(lines)

    except httpx.HTTPError as error:
        raise RuntimeError(f"Weather service request failed: {error}") from error
