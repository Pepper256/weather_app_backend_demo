from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base
from app.db.types import UTCDateTime, ensure_utc
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.daily_weather import DailyWeather


class Weather(TimestampMixin, Base):
    """One hourly weather record inside a daily_weathers row."""

    __tablename__ = "weathers"
    __table_args__ = (
        UniqueConstraint("daily_weather_id", "date_time"),
    )

    weather_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    daily_weather_id: Mapped[int] = mapped_column(
        ForeignKey("daily_weathers.daily_weather_id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    temperature: Mapped[float] = mapped_column(Float, nullable=False)

    # Stored in UTC; use location.timezone when displaying local time.
    date_time: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)

    daily_weather: Mapped["DailyWeather"] = relationship(
        back_populates="weather_events",
    )

    @validates("date_time")
    def _normalize_date_time(self, _key: str, value: datetime) -> datetime:
        return ensure_utc(value, "date_time")

    def __repr__(self) -> str:
        return (
            f"Weather(weather_id={self.weather_id!r}, "
            f"daily_weather_id={self.daily_weather_id!r}, "
            f"name={self.name!r}, temperature={self.temperature!r}, "
            f"date_time={self.date_time!r})"
        )
