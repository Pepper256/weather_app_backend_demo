from datetime import UTC, datetime

from fastapi import APIRouter, Request

from app.core.logging import get_logger
from app.schema import HealthOutput

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/health",
    response_model=HealthOutput,
    summary="Health check",
)
def health(request: Request) -> HealthOutput:
    logger.info(
        "[info] Service access, url: %s, health check, time: %s",
        request.url.path,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    response = HealthOutput(status="ok")
    logger.info(
        "[info] Service success, url: %s, time: %s",
        request.url.path,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return response
