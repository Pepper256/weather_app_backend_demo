from __future__ import annotations

from datetime import UTC, datetime

from pydantic import ValidationError as PydanticValidationError

from app.core.logging import get_logger
from app.repo.interfaces.unit_of_work import UnitOfWork
from app.schema import (
    LocationOutput,
    YoutubeVideoOutput,
    YoutubeVideoQueryOutput,
)
from app.services.base import BaseService
from app.services.cache_service import CacheService
from app.services.errors import (
    UpstreamBadGatewayError,
    UpstreamTimeoutError,
    UpstreamUnavailableError,
    ValidationError,
)
from app.utils.youtube_util import YoutubeUtil


logger = get_logger(__name__)


class YoutubeService(BaseService):
    """Resolve a location and search YouTube for related videos."""

    def __init__(self, uow: UnitOfWork) -> None:
        super().__init__(uow)
        self.cache = CacheService(uow)

    def search_videos(
        self,
        query: str,
        location_query: str,
        max_videos: int = 10,
    ) -> YoutubeVideoQueryOutput:
        """Search YouTube every time; no YouTube results are persisted."""
        normalized_query = query.strip() if isinstance(query, str) else ""
        if not normalized_query:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("Query cannot be empty")

        if (
            isinstance(max_videos, bool)
            or not isinstance(max_videos, int)
            or not 1 <= max_videos <= 50
        ):
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("max_videos must be between 1 and 50")

        if not isinstance(location_query, str) or not location_query.strip():
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("Location cannot be empty")

        location = self.cache.resolve_location(location_query.strip())

        try:
            raw_videos = YoutubeUtil.search_youtube_videos_by_coords(
                normalized_query,
                location.latitude,
                location.longitude,
                max_videos,
            )
        except ValueError as exc:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(str(exc)) from exc
        except TimeoutError as exc:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamTimeoutError("YouTube request timed out") from exc
        except ConnectionError as exc:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamUnavailableError(
                "YouTube service is unavailable"
            ) from exc
        except RuntimeError as exc:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(str(exc)) from exc
        except Exception as exc:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "YouTube service returned an invalid response"
            ) from exc

        try:
            videos = [
                YoutubeVideoOutput.model_validate(video)
                for video in raw_videos
            ]
        except PydanticValidationError as exc:
            logger.error(
                "[error] function: search_videos, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "YouTube returned invalid video metadata"
            ) from exc

        return YoutubeVideoQueryOutput(
            location=LocationOutput.model_validate(location),
            query=normalized_query,
            videos=videos,
        )
