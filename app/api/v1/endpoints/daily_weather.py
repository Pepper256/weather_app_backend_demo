from datetime import date

from fastapi import APIRouter, Query, Response, status
from pydantic import AwareDatetime

from app.api.deps import DailyWeatherServiceDep
from app.api.openapi_responses import (
    BAD_REQUEST,
    INTERNAL_ERROR,
    NOT_FOUND,
    UPSTREAM_ERROR,
    VALIDATION_ERROR,
)
from app.schema import (
    DailyWeatherOutput,
    DailyWeatherUpdate,
    WeatherOutput,
    WeatherQueryInput,
    WeatherQueryOutput,
)
from app.services.errors import ValidationError

router = APIRouter()


@router.get(
    "",
    response_model=list[DailyWeatherOutput],
    summary="List stored daily weather",
    responses={**VALIDATION_ERROR, **INTERNAL_ERROR},
)
def list_daily_weather(
    service: DailyWeatherServiceDep,
    location_id: int | None = Query(None, ge=1),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> list[DailyWeatherOutput]:
    if start_date and end_date and end_date < start_date:
        raise ValidationError("end_date must be on or after start_date")

    return service.list_daily_weather(
        location_id=location_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )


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
    payload: WeatherQueryInput,
    service: DailyWeatherServiceDep,
) -> WeatherQueryOutput:
    return service.create_weather_query(payload)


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
    service: DailyWeatherServiceDep,
    location: str = Query(..., min_length=1, max_length=512),
    current_time: AwareDatetime = Query(
        ...,
        description="Timezone-aware timestamp, e.g. 2026-12-05T14:00:00+08:00",
    ),
) -> WeatherOutput:
    return service.get_current_weather(location, current_time)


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
    service: DailyWeatherServiceDep,
    location: str = Query(..., min_length=1, max_length=512),
    current_time: AwareDatetime = Query(
        ...,
        description="Timezone-aware timestamp, e.g. 2026-12-05T14:00:00+08:00",
    ),
) -> DailyWeatherOutput:
    return service.get_today_weather(location, current_time)


@router.get(
    "/{daily_weather_id}",
    response_model=DailyWeatherOutput,
    summary="Get one daily weather record with hourly details",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def get_daily_weather(
    daily_weather_id: int,
    service: DailyWeatherServiceDep,
) -> DailyWeatherOutput:
    return service.get_daily_weather(daily_weather_id)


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
    daily_weather_id: int,
    payload: DailyWeatherUpdate,
    service: DailyWeatherServiceDep,
) -> DailyWeatherOutput:
    return service.update_daily_weather(daily_weather_id, payload)


@router.delete(
    "/{daily_weather_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a stored daily weather record",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def delete_daily_weather(
    daily_weather_id: int,
    service: DailyWeatherServiceDep,
) -> Response:
    service.delete_daily_weather(daily_weather_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
