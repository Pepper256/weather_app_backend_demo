from __future__ import annotations

from datetime import date as date_type
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    Float,
    ForeignKey,
    Index,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.location import Location
    from app.models.weather import Weather


class DailyWeather(TimestampMixin, Base):
    """Daily high/low for one location; temperatures are Celsius."""

    __tablename__ = "daily_weathers"
    __table_args__ = (
        # One cached daily row per location and calendar date.
        UniqueConstraint("location_id", "date"),
        CheckConstraint(
            "highest_temperature >= lowest_temperature",
            name="temperature_range",
        ),
        Index("ix_daily_weathers_date", "date"),
    )

    daily_weather_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )
    location_id: Mapped[int] = mapped_column(
        ForeignKey("locations.location_id", ondelete="CASCADE"),
        nullable=False,
    )
    date: Mapped[date_type] = mapped_column(Date, nullable=False)

    highest_temperature: Mapped[float] = mapped_column(Float, nullable=False)
    lowest_temperature: Mapped[float] = mapped_column(Float, nullable=False)

    location: Mapped["Location"] = relationship(
        back_populates="daily_weather_records",
    )
    weather_events: Mapped[list["Weather"]] = relationship(
        back_populates="daily_weather",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Weather.date_time",
    )

    def __repr__(self) -> str:
        return (
            f"DailyWeather(daily_weather_id={self.daily_weather_id!r}, "
            f"location_id={self.location_id!r}, date={self.date!r})"
        )
