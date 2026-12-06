from __future__ import annotations

from app.repo.unit_of_work_interfaces import UnitOfWork
from app.schema import LocationOutput
from app.services.base import BaseService
from app.services.cache_service import CacheService
from app.services.errors import NotFoundError


class LocationService(BaseService):
    """Location listing and lookup."""

    def __init__(self, uow: UnitOfWork) -> None:
        super().__init__(uow)
        self.locations = uow.locations
        self.cache = CacheService(uow)

    def list_locations(
        self,
        query: str | None,
        *,
        limit: int = 10,
        offset: int = 0,
    ) -> list[LocationOutput]:
        """Return stored locations, or resolve one location by query."""
        if query is None:
            locations = self.locations.list(offset=offset, limit=limit)
            return [LocationOutput.model_validate(location) for location in locations]

        location = self.cache.resolve_location(query)
        return [LocationOutput.model_validate(location)]

    def get_location(self, location_id: int) -> LocationOutput:
        """Return one location or raise a not-found error."""
        location = self.locations.get(location_id)
        if location is None:
            raise NotFoundError(f"Location {location_id} was not found")
        return LocationOutput.model_validate(location)
