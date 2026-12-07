from __future__ import annotations

from datetime import UTC, datetime

from app.core.logging import get_logger
from app.models.location import Location
from app.repo.interfaces.unit_of_work import UnitOfWork
from app.services.base import BaseService
from app.services.errors import (
    NotFoundError,
    UpstreamTimeoutError,
    UpstreamUnavailableError,
    ValidationError,
)
from app.utils.location_util import LocationUtil


logger = get_logger(__name__)


class CacheService(BaseService):
    """Resolve a query to a cached Location or create a new one.

    This service centralizes the cache-or-create decision so other services
    do not need to duplicate geocoding and repository lookup logic.
    """

    def __init__(self, uow: UnitOfWork) -> None:
        super().__init__(uow)
        self.locations = uow.locations

    def resolve_location(self, query: str) -> Location:
        normalized_query = query.strip() if query else ""
        if not normalized_query:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("Location query cannot be empty")

        existing = self.locations.find_by_address(normalized_query)
        if existing is not None:
            return existing

        try:
            coordinates = LocationUtil.get_latitude_longitude(normalized_query)
        except TimeoutError as exc:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamTimeoutError(
                "Location geocoding timed out"
            ) from exc
        except ConnectionError as exc:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamUnavailableError(
                "Location geocoding service is unavailable"
            ) from exc
        except ValueError as exc:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(str(exc)) from exc

        if coordinates is None:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"No location found for query: {normalized_query}"
            )

        latitude, longitude = coordinates
        try:
            timezone = LocationUtil.get_timezone(latitude, longitude)
        except ValueError as exc:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(str(exc)) from exc

        if not timezone:
            logger.error(
                "[error] function: resolve_location, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(
                "Could not determine a timezone for the resolved location"
            )

        existing = self.locations.find_by_coordinates(latitude, longitude)
        if existing is not None:
            return existing

        return self.locations.create(
            Location(
                address=normalized_query,
                latitude=latitude,
                longitude=longitude,
                timezone=timezone,
                postal_code=self._get_postal_code(latitude, longitude),
            )
        )

    @staticmethod
    def _get_postal_code(latitude: float, longitude: float) -> str | None:
        try:
            return LocationUtil.get_postal_code_from_coord(latitude, longitude)
        except (ConnectionError, TimeoutError, ValueError):
            return None
