from datetime import UTC, datetime

from fastapi import APIRouter, Request, Response, status

from app.api.deps import DailyWeatherServiceDep
from app.api.openapi_responses import (
    INTERNAL_ERROR,
    NOT_FOUND,
    VALIDATION_ERROR,
)
from app.core.logging import get_logger
from app.schema import WeatherOutput, WeatherUpdate

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/{weather_id}",
    response_model=WeatherOutput,
    summary="Get one hourly weather record",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def get_weather(
    request: Request,
    weather_id: int,
    service: DailyWeatherServiceDep,
) -> WeatherOutput:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.path_params.items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, get weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.get_weather(weather_id)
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
    "/{weather_id}",
    response_model=WeatherOutput,
    summary="Update one hourly weather record",
    responses={**NOT_FOUND, **VALIDATION_ERROR, **INTERNAL_ERROR},
)
def update_weather(
    request: Request,
    weather_id: int,
    payload: WeatherUpdate,
    service: DailyWeatherServiceDep,
) -> WeatherOutput:
    params = [
        f"{key}={value}" for key, value in request.path_params.items()
    ]
    params.extend(
        f"{key}={value}"
        for key, value in payload.model_dump(exclude_none=True).items()
    )
    params_text = f", params: {', '.join(params)}" if params else ""
    logger.info(
        "[info] Service access, url: %s, update weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        result = service.update_weather(weather_id, payload)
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
    "/{weather_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete one hourly weather record",
    responses={**NOT_FOUND, **INTERNAL_ERROR},
)
def delete_weather(
    request: Request,
    weather_id: int,
    service: DailyWeatherServiceDep,
) -> Response:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.path_params.items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, delete weather%s, time: %s",
        request.url.path,
        params_text,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    try:
        service.delete_weather(weather_id)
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
