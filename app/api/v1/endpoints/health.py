from fastapi import APIRouter

from app.schema import HealthOutput

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthOutput,
    summary="Health check",
)
def health() -> HealthOutput:
    return HealthOutput(status="ok")
