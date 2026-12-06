from fastapi import APIRouter, Query

from app.api.deps import LocationServiceDep
from app.api.openapi_responses import (
    INTERNAL_ERROR,
    NOT_FOUND,
    UPSTREAM_ERROR,
    VALIDATION_ERROR,
)
from app.schema import LocationOutput

router = APIRouter()


@router.get(
    "",
    response_model=list[LocationOutput],
    summary="List or search locations",
    responses={**VALIDATION_ERROR, **UPSTREAM_ERROR, **INTERNAL_ERROR},
)
def list_locations(
    service: LocationServiceDep,
    query: str | None = Query(
        None,
        min_length=1,
        max_length=512,
        description="City, town, landmark, postal code, or address",
    ),
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
) -> list[LocationOutput]:
    return service.list_locations(query, limit=limit, offset=offset)


@router.get(
    "/{location_id}",
    response_model=LocationOutput,
    summary="Get one stored location",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def get_location(
    location_id: int,
    service: LocationServiceDep,
) -> LocationOutput:
    return service.get_location(location_id)
