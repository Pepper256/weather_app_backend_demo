from datetime import UTC, datetime

from fastapi import APIRouter, Query, Request

from app.api.deps import YoutubeServiceDep
from app.api.openapi_responses import (
    INTERNAL_ERROR,
    NOT_FOUND,
    UPSTREAM_ERROR,
    VALIDATION_ERROR,
)
from app.core.logging import get_logger
from app.schema import YoutubeVideoQueryOutput

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/videos",
    response_model=YoutubeVideoQueryOutput,
    summary="Search YouTube videos for a location",
    responses={
        **NOT_FOUND,
        **VALIDATION_ERROR,
        **UPSTREAM_ERROR,
        **INTERNAL_ERROR,
    },
)
def search_youtube_videos(
    request: Request,
    service: YoutubeServiceDep,
    query: str = Query(
        ...,
        min_length=1,
        max_length=512,
        description="Keywords used to search YouTube",
    ),
    location: str = Query(
        ...,
        min_length=1,
        max_length=512,
        description="City, town, landmark, postal code, or address",
    ),
    max_videos: int = Query(
        10,
        ge=1,
        le=50,
        description="Maximum number of videos to return",
    ),
) -> YoutubeVideoQueryOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.query_params.multi_items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, search youtube videos%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.search_videos(query, location, max_videos)
    except Exception:
        logger.info(
            "[info] Service failure, url: %s, time: %s",
            request.url.path,
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        raise

    logger.info(
        "[info] Service success, url: %s, time: %s",
        request.url.path,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return result
