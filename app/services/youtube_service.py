from __future__ import annotations

from pydantic import ValidationError as PydanticValidationError

from app.repo.interfaces.unit_of_work import UnitOfWork
from app.schema import (
    LocationOutput,
    YoutubeVideoOutput,
    YoutubeVideoQueryOutput,
)
from app.services.base import BaseService
from app.services.cache_service import CacheService
from app.services.errors import (
    ServiceError,
    UpstreamBadGatewayError,
    UpstreamTimeoutError,
    UpstreamUnavailableError,
    ValidationError,
)
from app.utils.youtube_util import YoutubeUtil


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
            raise ValidationError("Query cannot be empty")

        if (
            isinstance(max_videos, bool)
            or not isinstance(max_videos, int)
            or not 1 <= max_videos <= 50
        ):
            raise ValidationError("max_videos must be between 1 and 50")

        if not isinstance(location_query, str) or not location_query.strip():
            raise ValidationError("Location cannot be empty")

        try:
            location = self.cache.resolve_location(location_query.strip())
            raw_videos = YoutubeUtil.search_youtube_videos_by_coords(
                normalized_query,
                location.latitude,
                location.longitude,
                max_videos,
            )
        except ServiceError:
            raise
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        except TimeoutError as exc:
            raise UpstreamTimeoutError("YouTube request timed out") from exc
        except ConnectionError as exc:
            raise UpstreamUnavailableError(
                "YouTube service is unavailable"
            ) from exc
        except RuntimeError as exc:
            raise UpstreamBadGatewayError(str(exc)) from exc
        except Exception as exc:
            raise UpstreamBadGatewayError(
                "YouTube service returned an invalid response"
            ) from exc

        try:
            videos = [
                YoutubeVideoOutput.model_validate(video)
                for video in raw_videos
            ]
        except PydanticValidationError as exc:
            raise UpstreamBadGatewayError(
                "YouTube returned invalid video metadata"
            ) from exc

        return YoutubeVideoQueryOutput(
            location=LocationOutput.model_validate(location),
            query=normalized_query,
            videos=videos,
        )
