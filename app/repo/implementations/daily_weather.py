from __future__ import annotations

from datetime import date as date_type
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.daily_weather import DailyWeather
from app.repo.implementations.base import BaseRepository


class DailyWeatherRepository(BaseRepository[DailyWeather]):
    """Single-purpose CRUD and search operations for daily weather."""

    model = DailyWeather

    def create(self, entity: DailyWeather) -> DailyWeather:
        return self.add(entity)

    def get(self, daily_weather_id: int) -> DailyWeather | None:
        return self.db.get(DailyWeather, daily_weather_id)

    def update(self, entity: DailyWeather, **values: Any) -> DailyWeather:
        return super().update(entity, **values)

    def delete(self, entity: DailyWeather) -> None:
        super().delete(entity)

    def get_with_events(self, daily_weather_id: int) -> DailyWeather | None:
        stmt = (
            select(DailyWeather)
            .where(DailyWeather.daily_weather_id == daily_weather_id)
            .options(selectinload(DailyWeather.weather_events))
        )
        return self.db.scalar(stmt)

    def get_by_location_and_date(
        self,
        location_id: int,
        weather_date: date_type,
    ) -> DailyWeather | None:
        stmt = (
            select(DailyWeather)
            .where(
                DailyWeather.location_id == location_id,
                DailyWeather.date == weather_date,
            )
            .limit(1)
        )
        return self.db.scalar(stmt)

    def search(
        self,
        *,
        location_id: int | None = None,
        start_date: date_type | None = None,
        end_date: date_type | None = None,
        limit: int | None = 100,
        offset: int = 0,
        with_events: bool = False,
    ) -> list[DailyWeather]:
        stmt = select(DailyWeather)

        if location_id is not None:
            stmt = stmt.where(DailyWeather.location_id == location_id)
        if start_date is not None:
            stmt = stmt.where(DailyWeather.date >= start_date)
        if end_date is not None:
            stmt = stmt.where(DailyWeather.date <= end_date)

        if with_events:
            stmt = stmt.options(selectinload(DailyWeather.weather_events))

        stmt = stmt.order_by(DailyWeather.date, DailyWeather.daily_weather_id)
        if limit is not None:
            stmt = stmt.limit(limit)
        if offset:
            stmt = stmt.offset(offset)
        return list(self.db.scalars(stmt).all())

    def existing_dates(
        self,
        location_id: int,
        start_date: date_type,
        end_date: date_type,
    ) -> set[date_type]:
        """Dates already cached for this location in the given range."""
        stmt = select(DailyWeather.date).where(
            DailyWeather.location_id == location_id,
            DailyWeather.date >= start_date,
            DailyWeather.date <= end_date,
        )
        return set(self.db.scalars(stmt).all())
