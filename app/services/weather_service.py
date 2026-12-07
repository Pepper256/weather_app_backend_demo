from __future__ import annotations

from datetime import UTC, datetime

from app.core.logging import get_logger
from app.repo.interfaces.unit_of_work import UnitOfWork
from app.schema import WeatherOutput, WeatherUpdate
from app.services.base import BaseService
from app.services.errors import NotFoundError, ValidationError


logger = get_logger(__name__)


class WeatherService(BaseService):
    """CRUD operations for hourly weather records."""

    def __init__(self, uow: UnitOfWork) -> None:
        super().__init__(uow)
        self.weathers = uow.weathers

    def get_weather(self, weather_id: int) -> WeatherOutput:
        """Return one hourly weather record."""
        weather = self.weathers.get(weather_id)
        if weather is None:
            logger.error(
                "[error] function: get_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")
        return WeatherOutput.model_validate(weather)

    def update_weather(
        self,
        weather_id: int,
        payload: WeatherUpdate,
    ) -> WeatherOutput:
        """Correct an hourly weather record."""
        weather = self.weathers.get(weather_id)
        if weather is None:
            logger.error(
                "[error] function: update_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")

        updates = {
            field: value
            for field, value in payload.model_dump(exclude_unset=True).items()
            if value is not None
        }
        if not updates:
            logger.error(
                "[error] function: update_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("No fields were provided for update")

        self.weathers.update(weather, **updates)

        updated = self.weathers.get(weather_id)
        if updated is None:
            logger.error(
                "[error] function: update_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")
        return WeatherOutput.model_validate(updated)

    def delete_weather(self, weather_id: int) -> None:
        """Delete an hourly weather record."""
        weather = self.weathers.get(weather_id)
        if weather is None:
            logger.error(
                "[error] function: delete_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")

        self.weathers.delete(weather)
