from __future__ import annotations

from datetime import date
from typing import Any, Protocol

from app.models.daily_weather import DailyWeather


class DailyWeatherRepository(Protocol):
    """Single-purpose persistence contract for daily weather."""

    def create(self, entity: DailyWeather) -> DailyWeather: ...
    def get(self, daily_weather_id: int) -> DailyWeather | None: ...
    def list(self, *, offset: int = 0, limit: int = 100) -> list[DailyWeather]: ...
    def update(self, entity: DailyWeather, **values: Any) -> DailyWeather: ...
    def delete(self, entity: DailyWeather) -> None: ...
    def get_with_events(self, daily_weather_id: int) -> DailyWeather | None: ...
    def get_by_location_and_date(
        self,
        location_id: int,
        weather_date: date,
    ) -> DailyWeather | None: ...
    def search(
        self,
        *,
        location_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int | None = 100,
        offset: int = 0,
        with_events: bool = False,
    ) -> list[DailyWeather]: ...
    def existing_dates(
        self,
        location_id: int,
        start_date: date,
        end_date: date,
    ) -> set[date]: ...
