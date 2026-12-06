import requests
import pytest

from app.core import settings
from app.utils import YoutubeUtil


@pytest.mark.parametrize(
    "query, location",
    [
        ("computer science tutorial", "India"),
        ("pizza recipe", "Italy"),
        ("Ontario tech companies", "Toronto,  Canada")
    ],
)
def test_search_youtube_videos(query, location):
    videos = YoutubeUtil.search_youtube_videos(query, location, max_videos=3)

    print(videos)


@pytest.mark.parametrize(
    "q, l, lo",
    [
        ("computer science tutorial", 20.5937, 78.9629),
        ("pizza recipe", 41.8719, 12.5674),
    ],
)
def test_search_youtube_videos_by_coords(q, l, lo):
    videos = YoutubeUtil.search_youtube_videos_by_coords(q, l, lo, max_videos=3)

    print(videos)


class FakeResponse:
    def __init__(self, status_code=200, payload=None, json_error=None):
        self.status_code = status_code
        self._payload = payload
        self._json_error = json_error

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(
                "request failed: https://example.test?key=SECRET",
                response=self,
            )

    def json(self):
        if self._json_error is not None:
            raise self._json_error
        return self._payload


def _fake_get(response):
    def get(*args, **kwargs):
        return response

    return get


@pytest.mark.parametrize("max_videos", [0, 51, True, 1.5])
def test_search_by_coords_rejects_invalid_max_videos(max_videos):
    with pytest.raises(ValueError):
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, max_videos)


@pytest.mark.parametrize("query", ["", "   ", None])
def test_search_by_coords_rejects_empty_query(query):
    with pytest.raises(ValueError, match="Query cannot be empty"):
        YoutubeUtil.search_youtube_videos_by_coords(query, 0, 0, 1)


def test_search_youtube_videos_rejects_empty_location():
    with pytest.raises(ValueError, match="Location cannot be empty"):
        YoutubeUtil.search_youtube_videos("weather", "   ", 1)


def test_missing_api_key_is_reported(monkeypatch):
    monkeypatch.setattr(settings, "youtube_api_key", "")

    with pytest.raises(RuntimeError, match="not configured"):
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)


@pytest.mark.parametrize(
    "latitude, longitude",
    [(91, 0), (-91, 0), (0, 181), (0, -181), ("x", 0), (0, None)],
)
def test_search_by_coords_rejects_invalid_coordinates(latitude, longitude):
    with pytest.raises(ValueError):
        YoutubeUtil.search_youtube_videos_by_coords(
            "weather",
            latitude,
            longitude,
            1,
        )


def test_search_by_coords_maps_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.exceptions.Timeout("https://example.test?key=SECRET")

    monkeypatch.setattr("app.utils.youtube_util.requests.get", timeout)

    with pytest.raises(TimeoutError):
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)


def test_search_by_coords_maps_connection_error(monkeypatch):
    def connection_error(*args, **kwargs):
        raise requests.exceptions.ConnectionError(
            "https://example.test?key=SECRET"
        )

    monkeypatch.setattr(
        "app.utils.youtube_util.requests.get",
        connection_error,
    )

    with pytest.raises(ConnectionError):
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)


def test_search_by_coords_maps_http_error_without_leaking_key(monkeypatch):
    monkeypatch.setattr(
        "app.utils.youtube_util.requests.get",
        _fake_get(FakeResponse(status_code=403)),
    )

    with pytest.raises(RuntimeError) as exc_info:
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)

    assert "SECRET" not in str(exc_info.value)


def test_search_by_coords_maps_invalid_json(monkeypatch):
    monkeypatch.setattr(
        "app.utils.youtube_util.requests.get",
        _fake_get(FakeResponse(json_error=ValueError("not json"))),
    )

    with pytest.raises(RuntimeError, match="invalid JSON"):
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)


def test_search_by_coords_rejects_malformed_items(monkeypatch):
    monkeypatch.setattr(
        "app.utils.youtube_util.requests.get",
        _fake_get(FakeResponse(payload={"items": [{}]})),
    )

    with pytest.raises(RuntimeError, match="no valid video items"):
        YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)


def test_search_by_coords_returns_valid_items(monkeypatch):
    payload = {
        "items": [
            {
                "id": {"videoId": "abc123"},
                "snippet": {
                    "title": "Weather",
                    "channelTitle": "Channel",
                    "publishedAt": "2024-01-01T00:00:00Z",
                    "description": "Description",
                },
            }
        ]
    }
    monkeypatch.setattr(
        "app.utils.youtube_util.requests.get",
        _fake_get(FakeResponse(payload=payload)),
    )

    videos = YoutubeUtil.search_youtube_videos_by_coords("weather", 0, 0, 1)

    assert videos == [
        {
            "title": "Weather",
            "video_id": "abc123",
            "url": "https://www.youtube.com/watch?v=abc123",
            "channel": "Channel",
            "published_at": "2024-01-01T00:00:00Z",
            "description": "Description",
        }
    ]


def test_search_youtube_videos_rejects_unresolved_location(monkeypatch):
    monkeypatch.setattr(
        "app.utils.youtube_util.LocationUtil.get_latitude_longitude",
        lambda address: None,
    )

    with pytest.raises(ValueError, match="Could not resolve location"):
        YoutubeUtil.search_youtube_videos("weather", "unknown place", 1)
