from datetime import UTC, date, datetime

from fastapi import APIRouter, Query, Request, Response, status
from pydantic import AwareDatetime

from app.api.deps import DailyWeatherServiceDep
from app.api.openapi_responses import (
    BAD_REQUEST,
    INTERNAL_ERROR,
    NOT_FOUND,
    UPSTREAM_ERROR,
    VALIDATION_ERROR,
)
from app.core.logging import get_logger
from app.schema import (
    DailyWeatherOutput,
    DailyWeatherUpdate,
    WeatherOutput,
    WeatherQueryInput,
    WeatherQueryOutput,
)
from app.services.errors import ValidationError


router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "",
    response_model=list[DailyWeatherOutput],
    summary="List stored daily weather",
    responses={**VALIDATION_ERROR, **INTERNAL_ERROR},
)
def list_daily_weather(
    request: Request,
    service: DailyWeatherServiceDep,
    location_id: int | None = Query(None, ge=1),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> list[DailyWeatherOutput]:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.query_params.multi_items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, list daily weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )

    if start_date and end_date and end_date < start_date:
        logger.info(
            "[info] Service failure, url: %s, time: %s",
            request.url.path,
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        raise ValidationError("end_date must be on or after start_date")

    try:
        result = service.list_daily_weather(
            location_id=location_id,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset,
        )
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


@router.post(
    "",
    response_model=WeatherQueryOutput,
    status_code=status.HTTP_201_CREATED,
    summary="Create a weather query for a location and date range",
    responses={
        **BAD_REQUEST,
        **VALIDATION_ERROR,
        **UPSTREAM_ERROR,
        **INTERNAL_ERROR,
    },
)
def create_weather_query(
    request: Request,
    payload: WeatherQueryInput,
    service: DailyWeatherServiceDep,
) -> WeatherQueryOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in payload.model_dump(exclude_none=True).items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, create weather query%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.create_weather_query(payload)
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
    "/current",
    response_model=WeatherOutput,
    summary="Get the hourly weather matching current_time",
    responses={
        **VALIDATION_ERROR,
        **NOT_FOUND,
        **UPSTREAM_ERROR,
        **INTERNAL_ERROR,
    },
)
def get_current_weather(
    request: Request,
    service: DailyWeatherServiceDep,
    location: str = Query(..., min_length=1, max_length=512),
    current_time: AwareDatetime = Query(
        ...,
        description="Timezone-aware timestamp, e.g. 2026-12-05T14:00:00+08:00",
    ),
) -> WeatherOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.query_params.multi_items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, get current weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.get_current_weather(location, current_time)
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
    "/today",
    response_model=DailyWeatherOutput,
    summary="Get the daily weather for current_time's local date",
    responses={
        **VALIDATION_ERROR,
        **NOT_FOUND,
        **UPSTREAM_ERROR,
        **INTERNAL_ERROR,
    },
)
def get_today_weather(
    request: Request,
    service: DailyWeatherServiceDep,
    location: str = Query(..., min_length=1, max_length=512),
    current_time: AwareDatetime = Query(
        ...,
        description="Timezone-aware timestamp, e.g. 2026-12-05T14:00:00+08:00",
    ),
) -> DailyWeatherOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.query_params.multi_items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, get today weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.get_today_weather(location, current_time)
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
    "/{daily_weather_id}",
    response_model=DailyWeatherOutput,
    summary="Get one daily weather record with hourly details",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def get_daily_weather(
    request: Request,
    daily_weather_id: int,
    service: DailyWeatherServiceDep,
) -> DailyWeatherOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.path_params.items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, get daily weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.get_daily_weather(daily_weather_id)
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


@router.patch(
    "/{daily_weather_id}",
    response_model=DailyWeatherOutput,
    summary="Update a stored daily weather record",
    responses={
        **BAD_REQUEST,
        **NOT_FOUND,
        **VALIDATION_ERROR,
        **INTERNAL_ERROR,
    },
)
def update_daily_weather(
    request: Request,
    daily_weather_id: int,
    payload: DailyWeatherUpdate,
    service: DailyWeatherServiceDep,
) -> DailyWeatherOutput:
    params = [
        f"{key}={value}" for key, value in request.path_params.items()
    ]
    params.extend(
        f"{key}={value}"
        for key, value in payload.model_dump(exclude_none=True).items()
    )
    params_text = f", params: {', '.join(params)}" if params else ""
    logger.info(
        "[info] Service access, url: %s, update daily weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.update_daily_weather(daily_weather_id, payload)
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


@router.delete(
    "/{daily_weather_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a stored daily weather record",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def delete_daily_weather(
    request: Request,
    daily_weather_id: int,
    service: DailyWeatherServiceDep,
) -> Response:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.path_params.items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, delete daily weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        service.delete_daily_weather(daily_weather_id)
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
    return Response(status_code=status.HTTP_204_NO_CONTENT)
