from __future__ import annotations

import timezonefinder as tf
from geopy.exc import (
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
    GeocoderServiceError,
)


class LocationUtil:
    """Geocoding and coordinate-based location helpers."""

    @classmethod
    def get_latitude_longitude(cls, address: str) -> tuple[float, float] | None:
        """Return (latitude, longitude), or None when the address is unknown."""
        if not address or not address.strip():
            raise ValueError("Address cannot be empty")

        try:
            location = geolocator.geocode(address)
        except GeocoderTimedOut as exc:
            raise TimeoutError("Geocoding request timed out") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            raise ConnectionError("Geocoding service is unavailable") from exc

        if location is None:
            return None
        return (location.latitude, location.longitude)

    @classmethod
    def get_address(cls, latitude: float, longitude: float) -> str | None:
        """Return the display address for a coordinate, if one exists."""
        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")
        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")

        try:
            location = geolocator.reverse((latitude, longitude))
        except GeocoderTimedOut as exc:
            raise TimeoutError("Geocoding request timed out") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            raise ConnectionError("Geocoding service is unavailable") from exc

        return location.address if location else None

    @classmethod
    def get_timezone(cls, latitude: float, longitude: float) -> str | None:
        """Return the IANA timezone for a coordinate, or None for the ocean."""
        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")
        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")
        return tf.timezone_at(lat=latitude, lng=longitude)

    @classmethod
    def get_postal_code_from_coord(
        cls,
        latitude: float,
        longitude: float,
    ) -> str | None:
        """Return the postal code for a coordinate, if Nominatim provides one."""
        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")
        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")

        try:
            location = geolocator.reverse(
                (latitude, longitude),
                addressdetails=True,
            )
        except GeocoderTimedOut as exc:
            raise TimeoutError("Geocoding request timed out") from exc
        except GEOCODER_UNAVAILABLE_ERRORS as exc:
            raise ConnectionError("Geocoding service is unavailable") from exc

        if location is None:
            return None
        address = location.raw.get("address", {})
        return address.get("postcode")
