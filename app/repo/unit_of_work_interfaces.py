from __future__ import annotations

from types import TracebackType
from typing import Protocol

from app.repo.daily_weather_interfaces import DailyWeatherRepository
from app.repo.location_interfaces import LocationRepository
from app.repo.weather_interfaces import WeatherRepository


class UnitOfWork(Protocol):
    """Transaction and repository boundary exposed to services."""

    locations: LocationRepository
    daily_weathers: DailyWeatherRepository
    weathers: WeatherRepository

    def commit(self) -> None: ...
    def rollback(self) -> None: ...
    def close(self) -> None: ...
    def __enter__(self) -> UnitOfWork: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...
