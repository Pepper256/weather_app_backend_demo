from datetime import UTC, datetime

from fastapi import APIRouter, Query, Request

from app.api.deps import LocationServiceDep
from app.api.openapi_responses import (
    INTERNAL_ERROR,
    NOT_FOUND,
    UPSTREAM_ERROR,
    VALIDATION_ERROR,
)
from app.core.logging import get_logger
from app.schema import LocationOutput

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "",
    response_model=list[LocationOutput],
    summary="List or search locations",
    responses={**VALIDATION_ERROR, **UPSTREAM_ERROR, **INTERNAL_ERROR},
)
def list_locations(
    request: Request,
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
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.query_params.multi_items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, list locations%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.list_locations(query, limit=limit, offset=offset)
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


@router.get(
    "/{location_id}",
    response_model=LocationOutput,
    summary="Get one stored location",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def get_location(
    request: Request,
    location_id: int,
    service: LocationServiceDep,
) -> LocationOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.path_params.items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, get location%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.get_location(location_id)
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
