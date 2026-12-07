from __future__ import annotations

import math
from datetime import UTC, datetime
from numbers import Real

import timezonefinder as tf
from geopy.exc import (
    GeocoderAuthenticationFailure,
    GeocoderInsufficientPrivileges,
    GeocoderParseError,
    GeocoderQueryError,
    GeocoderQuotaExceeded,
    GeocoderRateLimited,
    GeocoderServiceError,
    GeocoderTimedOut,
    GeocoderUnavailable,
)
from geopy.geocoders import Nominatim

from app.core.logging import get_logger

geolocator = Nominatim(user_agent="geocoder_weather_app")
logger = get_logger(__name__)

GEOCODER_UNAVAILABLE_ERRORS = (
    GeocoderUnavailable,
    GeocoderRateLimited,
    GeocoderQuotaExceeded,
    GeocoderAuthenticationFailure,
    GeocoderInsufficientPrivileges,
    GeocoderParseError,
    GeocoderServiceError,
)


class LocationUtil:
    """Geocoding and coordinate-based location helpers."""

    @staticmethod
    def _validate_coordinates(latitude: float, longitude: float) -> None:
        if (
            not isinstance(latitude, Real)
            or isinstance(latitude, bool)
            or not math.isfinite(latitude)
            or not -90 <= latitude <= 90
        ):
            logger.error(
                "[error] function: _validate_coordinates, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Invalid latitude")
        if (
            not isinstance(longitude, Real)
            or isinstance(longitude, bool)
            or not math.isfinite(longitude)
            or not -180 <= longitude <= 180
        ):
            logger.error(
                "[error] function: _validate_coordinates, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Invalid longitude")

    @classmethod
    def get_latitude_longitude(cls, address: str) -> tuple[float, float] | None:
        """Return (latitude, longitude), or None when the address is unknown."""
        if not isinstance(address, str) or not address.strip():
            logger.error(
                "[error] function: get_latitude_longitude, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Address cannot be empty")

        try:
            location = geolocator.geocode(address.strip())
        except GeocoderTimedOut as exc:
            logger.error(
                "[error] function: get_latitude_longitude, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise TimeoutError("Geocoding request timed out") from exc
        except GeocoderQueryError as exc:
            logger.error(
                "[error] function: get_latitude_longitude, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Invalid geocoding query") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            logger.error(
                "[error] function: get_latitude_longitude, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ConnectionError("Geocoding service is unavailable") from exc

        if location is None:
            return None

        latitude, longitude = location.latitude, location.longitude
        cls._validate_coordinates(latitude, longitude)
        return (latitude, longitude)

    @classmethod
    def get_address(cls, latitude: float, longitude: float) -> str | None:
        """Return the display address for a coordinate, if one exists."""
        cls._validate_coordinates(latitude, longitude)

        try:
            location = geolocator.reverse((latitude, longitude))
        except GeocoderTimedOut as exc:
            logger.error(
                "[error] function: get_address, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise TimeoutError("Geocoding request timed out") from exc
        except GeocoderQueryError as exc:
            logger.error(
                "[error] function: get_address, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Invalid geocoding query") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            logger.error(
                "[error] function: get_address, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ConnectionError("Geocoding service is unavailable") from exc

        if location is None:
            return None
        return location.address or None

    @classmethod
    def get_timezone(cls, latitude: float, longitude: float) -> str | None:
        """Return the IANA timezone for a coordinate, or None for the ocean."""
        cls._validate_coordinates(latitude, longitude)
        return tf.timezone_at(lat=latitude, lng=longitude)

    @classmethod
    def get_postal_code_from_coord(
        cls,
        latitude: float,
        longitude: float,
    ) -> str | None:
        """Return the postal code for a coordinate, if Nominatim provides one."""
        cls._validate_coordinates(latitude, longitude)

        try:
            location = geolocator.reverse(
                (latitude, longitude),
                addressdetails=True,
            )
        except GeocoderTimedOut as exc:
            logger.error(
                "[error] function: get_postal_code_from_coord, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise TimeoutError("Geocoding request timed out") from exc
        except GeocoderQueryError as exc:
            logger.error(
                "[error] function: get_postal_code_from_coord, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Invalid geocoding query") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            logger.error(
                "[error] function: get_postal_code_from_coord, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ConnectionError("Geocoding service is unavailable") from exc

        if location is None:
            return None

        raw = location.raw or {}
        if not isinstance(raw, dict):
            return None
        address = raw.get("address") or {}
        if not isinstance(address, dict):
            return None

        postal_code = address.get("postcode")
        return str(postal_code) if postal_code is not None else None
