from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class WeatherOutput(BaseModel):
    """One hourly weather record."""

    model_config = ConfigDict(from_attributes=True)

    weather_id: int
    daily_weather_id: int
    name: str
    temperature: float
    date_time: AwareDatetime


class WeatherQueryInput(BaseModel):
    """Request weather for a location and an inclusive date range."""

    location: str = Field(
        min_length=1,
        max_length=512,
        examples=["Shanghai"],
    )
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_range(self) -> WeatherQueryInput:
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class ExportFormat(str, Enum):
    json = "json"
    csv = "csv"
    xml = "xml"
    markdown = "markdown"
    pdf = "pdf"
