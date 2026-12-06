from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schema.location import LocationOutput
from app.schema.weather import WeatherOutput


class DailyWeatherOutput(BaseModel):
    """One cached day, including its hourly records."""

    model_config = ConfigDict(from_attributes=True)

    daily_weather_id: int
    location_id: int
    date: date
    highest_temperature: float
    lowest_temperature: float
    hourly: list[WeatherOutput] = Field(
        default_factory=list,
        validation_alias="weather_events",
    )


class DailyWeatherUpdate(BaseModel):
    """Fields that may be corrected by an API client."""

    model_config = ConfigDict(extra="forbid")

    highest_temperature: float | None = None
    lowest_temperature: float | None = None

    @model_validator(mode="after")
    def validate_update(self) -> DailyWeatherUpdate:
        if (
            self.highest_temperature is None
            and self.lowest_temperature is None
        ):
            raise ValueError("at least one temperature must be provided")

        if (
            self.highest_temperature is not None
            and self.lowest_temperature is not None
            and self.highest_temperature < self.lowest_temperature
        ):
            raise ValueError(
                "highest_temperature must be greater than or equal to "
                "lowest_temperature"
            )
        return self


class WeatherQueryOutput(BaseModel):
    """Result of creating or reading a weather query."""

    location: LocationOutput
    days: list[DailyWeatherOutput]
