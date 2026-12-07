from __future__ import annotations

import math
from datetime import UTC, datetime
from numbers import Integral, Real
from typing import Any, Dict, List

import requests

from app.core import settings
from app.core.logging import get_logger
from app.utils.location_util import LocationUtil


URL = "https://www.googleapis.com/youtube/v3/search"
REQUEST_TIMEOUT_SECONDS = 20
LOCATION_RADIUS = "10km"
MAX_VIDEOS = 50

logger = get_logger(__name__)


class YoutubeUtil:
    """Search YouTube videos by location name or coordinates."""

    @classmethod
    def search_youtube_videos(
        cls,
        query: str,
        location: str,
        max_videos: int = 10,
    ) -> List[Dict]:
        """Search YouTube for videos near a location string."""
        cls._validate_query(query)
        cls._validate_max_videos(max_videos)

        if not isinstance(location, str) or not location.strip():
            logger.error(
                "[error] function: search_youtube_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Location cannot be empty")

        coordinates = LocationUtil.get_latitude_longitude(location.strip())
        if coordinates is None:
            logger.error(
                "[error] function: search_youtube_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError(f"Could not resolve location: {location.strip()}")

        latitude, longitude = coordinates
        return cls._search(
            query.strip(),
            latitude,
            longitude,
            int(max_videos),
            function_name="search_youtube_videos",
        )

    @classmethod
    def search_youtube_videos_by_coords(
        cls,
        query: str,
        latitude: float,
        longitude: float,
        max_videos: int = 10,
    ) -> List[Dict]:
        """Search YouTube for videos near a coordinate."""
        cls._validate_query(query)
        cls._validate_max_videos(max_videos)
        cls._validate_coordinates(latitude, longitude)

        return cls._search(
            query.strip(),
            float(latitude),
            float(longitude),
            int(max_videos),
            function_name="search_youtube_videos_by_coords",
        )

    @staticmethod
    def _validate_query(query: str) -> None:
        if not isinstance(query, str) or not query.strip():
            logger.error(
                "[error] function: _validate_query, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("Query cannot be empty")

    @staticmethod
    def _validate_max_videos(max_videos: int) -> None:
        if (
            isinstance(max_videos, bool)
            or not isinstance(max_videos, Integral)
            or not 1 <= max_videos <= MAX_VIDEOS
        ):
            logger.error(
                "[error] function: _validate_max_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError(
                f"max_videos must be an integer between 1 and {MAX_VIDEOS}"
            )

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
    def _search(
        cls,
        query: str,
        latitude: float,
        longitude: float,
        max_videos: int,
        function_name: str,
    ) -> List[Dict]:
        api_key = settings.youtube_api_key.strip()
        if not api_key:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise RuntimeError("YouTube API key is not configured")

        params = {
            "part": "snippet",
            "type": "video",
            "q": query,
            "location": f"{latitude},{longitude}",
            "locationRadius": LOCATION_RADIUS,
            "maxResults": max_videos,
            "order": "relevance",
            "key": api_key,
        }

        try:
            response = requests.get(
                URL,
                params=params,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.exceptions.Timeout:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise TimeoutError("YouTube request timed out") from None
        except requests.exceptions.ConnectionError:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ConnectionError("YouTube service is unavailable") from None
        except requests.exceptions.RequestException:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ConnectionError("YouTube request failed") from None

        if response.status_code == 429 or response.status_code >= 500:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ConnectionError(
                "YouTube service is unavailable "
                f"(HTTP {response.status_code})"
            )

        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise RuntimeError(
                "YouTube API rejected the request "
                f"(HTTP {response.status_code})"
            ) from None

        try:
            data = response.json()
        except ValueError:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise RuntimeError("YouTube returned invalid JSON") from None

        if not isinstance(data, dict):
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise RuntimeError("YouTube returned an invalid response")

        items = data.get("items", [])
        if not isinstance(items, list):
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise RuntimeError("YouTube returned an invalid items list")

        videos = []
        for item in items:
            video = cls._parse_item(item)
            if video is not None:
                videos.append(video)

        if items and not videos:
            logger.error(
                "[error] function: %s, time: %s",
                function_name,
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise RuntimeError("YouTube returned no valid video items")

        return videos

    @staticmethod
    def _parse_item(item: Any) -> Dict | None:
        if not isinstance(item, dict):
            return None

        item_id = item.get("id")
        snippet = item.get("snippet")
        if not isinstance(item_id, dict) or not isinstance(snippet, dict):
            return None

        video_id = item_id.get("videoId")
        title = snippet.get("title")
        channel = snippet.get("channelTitle")
        published_at = snippet.get("publishedAt")
        description = snippet.get("description", "")

        if not isinstance(video_id, str) or not video_id:
            return None
        if not all(
            isinstance(value, str) and value
            for value in (title, channel, published_at)
        ):
            return None
        if not isinstance(description, str):
            description = ""

        return {
            "title": title,
            "video_id": video_id,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "channel": channel,
            "published_at": published_at,
            "description": description,
        }
