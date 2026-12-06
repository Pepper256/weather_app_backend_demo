import pytest

from app.utils import WeatherUtil

@pytest.mark.parametrize(
    "t, expected",
    [
        (21, -6.111111),
        (14, -10),
        (102, 38.888888)
    ]
)
def test_fahrenheit_to_celcius(t, expected):
    threshold = 1e-4
    assert WeatherUtil.fahrenheit_to_celcius(t) - expected < threshold


@pytest.mark.parametrize(
    "l, lo, expected",
    [
        (28.7, 66.6, 0)
    ]
)
def test_query_location_weather(l, lo, expected):
    print(WeatherUtil.query_location_weather(l, lo))

@pytest.mark.parametrize(
    "l, lo, st, et, expected",
    [
        (39.9042, 116.4074,"2025-05-12", "2025-05-13", 0)
    ]
)
def test_query_location_weather_dated(l, lo, st, et, expected):
    hourly_weather_data = WeatherUtil.query_location_weather_dated(l, lo, st, et)
    print(hourly_weather_data)


@pytest.mark.parametrize(
    "i, expected",
    [
        (0, 0),
        (23, 0),
        (123123, 0)
    ]
)
def test_get_weather_name(i, expected):
    print(WeatherUtil.get_weather_name(i))