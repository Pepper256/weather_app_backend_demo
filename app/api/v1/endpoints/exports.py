from datetime import UTC, date, datetime

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from app.api.deps import ExportServiceDep
from app.api.openapi_responses import (
    BAD_REQUEST,
    INTERNAL_ERROR,
    VALIDATION_ERROR,
)
from app.core.logging import get_logger
from app.schema import ExportFormat
from app.services.errors import ValidationError

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/daily-weathers",
    response_class=StreamingResponse,
    summary="Export stored daily weather data",
    responses={
        **BAD_REQUEST,
        **VALIDATION_ERROR,
        **INTERNAL_ERROR,
    },
)
def export_daily_weather(
    request: Request,
    service: ExportServiceDep,
    export_format: ExportFormat = Query(
        ExportFormat.json,
        alias="format",
        description="Output file format",
    ),
    location_id: int | None = Query(None, ge=1),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
) -> StreamingResponse:
    params = ", ".join(
        f"{key}={value}"
        for key, value in request.query_params.multi_items()
    )
    params_text = f", params: {params}" if params else ""
    logger.info(
        "[info] Service access, url: %s, export daily weather%s, time: %s",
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
        result = service.export_daily_weather(
            export_format,
            location_id=location_id,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception:
        logger.info(
            "[info] Service failure, url: %s, time: %s",
            request.url.path,
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        raise

    response = StreamingResponse(
        iter([result.content]),
        media_type=result.media_type,
        headers={"Content-Disposition": f'attachment; filename="{result.filename}"'},
    )
    logger.info(
        "[info] Service success, url: %s, time: %s",
        request.url.path,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return response
