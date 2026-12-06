import pytest

from app.utils import LocationUtil


@pytest.mark.parametrize(
    "address, expected",
    [
        ("Beijing, China", ""),
        ("London, UK", "")
    ]
)
def test_get_latitude_longitude(address, expected):
    print(LocationUtil.get_latitude_longitude(address))

@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (39.9042, 116.4074, 0), # somewhere in Beijing
        (27, 148, 0), # a random location
        (48.8584, 2.2945, 0) # Eiffel tower
    ]
)
def test_get_address(l, lo, expected):
    print(LocationUtil.get_address(l, lo))

@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (43.6532, -79.3832, "America/Toronto"),
        (40.7128, -74.0060, "America/New_York"),
        (25.2048, 55.2708, "Asia/Dubai")
    ]
)
def test_get_timezone(l, lo, expected):
    assert LocationUtil.get_timezone(l, lo) == expected

@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (43.6532, -79.3832, ""),
        (40.7128, -74.0060, ""),
        (25.2048, 55.2708, "")
    ]
)
def test_get_postal_code_from_coord(l, lo, expected):
    print(LocationUtil.get_postal_code_from_coord(l, lo))