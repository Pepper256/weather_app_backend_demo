from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import delete, select

from app.core.logging import get_logger
from app.models.weather import Weather
from app.repo.implementations.base import BaseRepository


logger = get_logger(__name__)


class WeatherRepository(BaseRepository[Weather]):
    """Single-purpose CRUD and search operations for hourly weather."""

    model = Weather

    def create(self, entity: Weather) -> Weather:
        return self.add(entity)

    def get(self, weather_id: int) -> Weather | None:
        return self.db.get(Weather, weather_id)

    def update(self, entity: Weather, **values: Any) -> Weather:
        return super().update(entity, **values)

    def delete(self, entity: Weather) -> None:
        super().delete(entity)

    def list_for_daily(self, daily_weather_id: int) -> list[Weather]:
        stmt = (
            select(Weather)
            .where(Weather.daily_weather_id == daily_weather_id)
            .order_by(Weather.date_time, Weather.weather_id)
        )
        return list(self.db.scalars(stmt).all())

    def get_by_daily_and_hour(
        self,
        daily_weather_id: int,
        date_time: datetime,
    ) -> Weather | None:
        stmt = (
            select(Weather)
            .where(
                Weather.daily_weather_id == daily_weather_id,
                Weather.date_time == date_time,
            )
            .limit(1)
        )
        return self.db.scalar(stmt)

    def delete_for_daily(self, daily_weather_id: int) -> None:
        try:
            self.db.execute(
                delete(Weather).where(
                    Weather.daily_weather_id == daily_weather_id
                )
            )
            self.db.flush()
        except Exception:
            logger.info(
                "[info] delete failure, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise

        logger.info(
            "[info] delete success, time: %s",
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
