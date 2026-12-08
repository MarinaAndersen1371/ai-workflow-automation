from pydantic import BaseModel, ConfigDict, Field


class WeatherArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")

    city: str = Field(
        min_length=2,
        max_length=100,
        description="Name of the city",
    )


class CalculatorArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expression: str = Field(
        min_length=1,
        max_length=100,
        description="A basic arithmetic expression",
    )


class TextStatisticsArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        min_length=1,
        max_length=10000,
        description="Text to analyze",
    )
