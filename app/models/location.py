from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Float, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.daily_weather import DailyWeather


class Location(TimestampMixin, Base):
    """A geocoded place that weather was requested for."""

    __tablename__ = "locations"
    __table_args__ = (
        CheckConstraint(
            "latitude >= -90.0 AND latitude <= 90.0",
            name="latitude_range",
        ),
        CheckConstraint(
            "longitude >= -180.0 AND longitude <= 180.0",
            name="longitude_range",
        ),
    )

    location_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    address: Mapped[str | None] = mapped_column(String(512))
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    postal_code: Mapped[str | None] = mapped_column(String(32), index=True)

    daily_weather_records: Mapped[list["DailyWeather"]] = relationship(
        back_populates="location",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return (
            f"Location(location_id={self.location_id!r}, "
            f"address={self.address!r})"
        )
