from __future__ import annotations

import math
from numbers import Real
from typing import Any, Callable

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

geolocator = Nominatim(user_agent="geocoder_weather_app")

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
    def _call_geocoder(
        operation: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """Run a geopy call and translate its errors into stable exceptions."""
        try:
            return operation(*args, **kwargs)
        except GeocoderTimedOut as exc:
            raise TimeoutError("Geocoding request timed out") from exc
        except GeocoderQueryError as exc:
            raise ValueError("Invalid geocoding query") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            raise ConnectionError("Geocoding service is unavailable") from exc

    @staticmethod
    def _validate_coordinates(latitude: float, longitude: float) -> None:
        if (
            not isinstance(latitude, Real)
            or isinstance(latitude, bool)
            or not math.isfinite(latitude)
            or not -90 <= latitude <= 90
        ):
            raise ValueError("Invalid latitude")
        if (
            not isinstance(longitude, Real)
            or isinstance(longitude, bool)
            or not math.isfinite(longitude)
            or not -180 <= longitude <= 180
        ):
            raise ValueError("Invalid longitude")

    @classmethod
    def get_latitude_longitude(cls, address: str) -> tuple[float, float] | None:
        """Return (latitude, longitude), or None when the address is unknown."""
        if not isinstance(address, str) or not address.strip():
            raise ValueError("Address cannot be empty")

        location = cls._call_geocoder(geolocator.geocode, address.strip())
        if location is None:
            return None

        latitude, longitude = location.latitude, location.longitude
        cls._validate_coordinates(latitude, longitude)
        return (latitude, longitude)

    @classmethod
    def get_address(cls, latitude: float, longitude: float) -> str | None:
        """Return the display address for a coordinate, if one exists."""
        cls._validate_coordinates(latitude, longitude)

        location = cls._call_geocoder(
            geolocator.reverse,
            (latitude, longitude),
        )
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

        location = cls._call_geocoder(
            geolocator.reverse,
            (latitude, longitude),
            addressdetails=True,
        )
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
