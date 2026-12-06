import pytest
from geopy.exc import GeocoderQueryError, GeocoderTimedOut, GeocoderUnavailable

from app.utils import LocationUtil
from app.utils.location_util import geolocator


@pytest.mark.parametrize(
    "address, expected",
    [
        ("Beijing, China", ""),
        ("London, UK", ""),
    ],
)
def test_get_latitude_longitude(address, expected):
    print(LocationUtil.get_latitude_longitude(address))


@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (39.9042, 116.4074, 0),  # somewhere in Beijing
        (27, 148, 0),  # a random location
        (48.8584, 2.2945, 0),  # Eiffel tower
    ],
)
def test_get_address(l, lo, expected):
    print(LocationUtil.get_address(l, lo))


@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (43.6532, -79.3832, "America/Toronto"),
        (40.7128, -74.0060, "America/New_York"),
        (25.2048, 55.2708, "Asia/Dubai"),
    ],
)
def test_get_timezone(l, lo, expected):
    assert LocationUtil.get_timezone(l, lo) == expected


@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (43.6532, -79.3832, ""),
        (40.7128, -74.0060, ""),
        (25.2048, 55.2708, ""),
    ],
)
def test_get_postal_code_from_coord(l, lo, expected):
    print(LocationUtil.get_postal_code_from_coord(l, lo))


def test_get_latitude_longitude_rejects_empty_address():
    with pytest.raises(ValueError, match="Address cannot be empty"):
        LocationUtil.get_latitude_longitude("   ")


def test_get_latitude_longitude_maps_query_error(monkeypatch):
    def fail(_address):
        raise GeocoderQueryError("bad query")

    monkeypatch.setattr(geolocator, "geocode", fail)

    with pytest.raises(ValueError, match="Invalid geocoding query"):
        LocationUtil.get_latitude_longitude("???")


def test_get_latitude_longitude_maps_timeout(monkeypatch):
    def fail(_address):
        raise GeocoderTimedOut("timed out")

    monkeypatch.setattr(geolocator, "geocode", fail)

    with pytest.raises(TimeoutError):
        LocationUtil.get_latitude_longitude("Beijing")


def test_get_latitude_longitude_maps_unavailable(monkeypatch):
    def fail(_address):
        raise GeocoderUnavailable("unavailable")

    monkeypatch.setattr(geolocator, "geocode", fail)

    with pytest.raises(ConnectionError):
        LocationUtil.get_latitude_longitude("Beijing")


@pytest.mark.parametrize(
    "latitude, longitude",
    [(91, 0), (-91, 0), (0, 181), (0, -181), ("x", 0), (0, None)],
)
def test_invalid_coordinates_are_rejected(latitude, longitude):
    with pytest.raises(ValueError):
        LocationUtil.get_address(latitude, longitude)


def test_get_address_returns_none_when_reverse_has_no_result(monkeypatch):
    monkeypatch.setattr(geolocator, "reverse", lambda *args, **kwargs: None)

    assert LocationUtil.get_address(0, 0) is None


def test_get_postal_code_handles_missing_raw_data(monkeypatch):
    class FakeLocation:
        raw = None

    monkeypatch.setattr(
        geolocator,
        "reverse",
        lambda *args, **kwargs: FakeLocation(),
    )

    assert LocationUtil.get_postal_code_from_coord(0, 0) is None


def test_get_postal_code_returns_string(monkeypatch):
    class FakeLocation:
        raw = {"address": {"postcode": 12345}}

    monkeypatch.setattr(
        geolocator,
        "reverse",
        lambda *args, **kwargs: FakeLocation(),
    )

    assert LocationUtil.get_postal_code_from_coord(0, 0) == "12345"
