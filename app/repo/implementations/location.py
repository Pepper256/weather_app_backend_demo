from __future__ import annotations

from typing import Any

from sqlalchemy import select

from app.models.location import Location
from app.repo.implementations.base import BaseRepository


class LocationRepository(BaseRepository[Location]):
    """CRUD and search primitives for stored locations."""

    model = Location

    def create(self, entity: Location) -> Location:
        return self.add(entity)

    def get(self, location_id: int) -> Location | None:
        return self.db.get(Location, location_id)

    def update(self, entity: Location, **values: Any) -> Location:
        return super().update(entity, **values)

    def delete(self, entity: Location) -> None:
        super().delete(entity)

    def find_by_coordinates(
        self,
        latitude: float,
        longitude: float,
    ) -> Location | None:
        stmt = (
            select(Location)
            .where(
                Location.latitude == latitude,
                Location.longitude == longitude,
            )
            .order_by(Location.location_id)
            .limit(1)
        )
        return self.db.scalar(stmt)

    def find_by_address(self, address: str) -> Location | None:
        stmt = (
            select(Location)
            .where(Location.address == address)
            .order_by(Location.location_id)
            .limit(1)
        )
        return self.db.scalar(stmt)

    def find_by_postal_code(self, postal_code: str) -> list[Location]:
        stmt = (
            select(Location)
            .where(Location.postal_code == postal_code)
            .order_by(Location.location_id)
        )
        return list(self.db.scalars(stmt).all())
