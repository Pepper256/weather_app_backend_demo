from datetime import date

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from app.api.deps import ExportServiceDep
from app.api.openapi_responses import (
    BAD_REQUEST,
    INTERNAL_ERROR,
    VALIDATION_ERROR,
)
from app.schema import ExportFormat
from app.services.errors import ValidationError

router = APIRouter()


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
    if start_date and end_date and end_date < start_date:
        raise ValidationError("end_date must be on or after start_date")

    result = service.export_daily_weather(
        export_format,
        location_id=location_id,
        start_date=start_date,
        end_date=end_date,
    )
    return StreamingResponse(
        iter([result.content]),
        media_type=result.media_type,
        headers={"Content-Disposition": f'attachment; filename="{result.filename}"'},
    )
