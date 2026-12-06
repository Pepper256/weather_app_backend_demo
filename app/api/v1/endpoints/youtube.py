from fastapi import APIRouter, Query

from app.api.deps import YoutubeServiceDep
from app.api.openapi_responses import (
    INTERNAL_ERROR,
    NOT_FOUND,
    UPSTREAM_ERROR,
    VALIDATION_ERROR,
)
from app.schema import YoutubeVideoQueryOutput

router = APIRouter()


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
    return service.search_videos(query, location, max_videos)
