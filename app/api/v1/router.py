from fastapi import APIRouter

from app.api.v1.endpoints import (
    daily_weather,
    exports,
    health,
    locations,
    weather,
    youtube,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(
    locations.router,
    prefix="/locations",
    tags=["locations"],
)
api_router.include_router(
    daily_weather.router,
    prefix="/daily-weathers",
    tags=["daily-weathers"],
)
api_router.include_router(
    weather.router,
    prefix="/weathers",
    tags=["weathers"],
)
api_router.include_router(
    exports.router,
    prefix="/exports",
    tags=["exports"],
)
api_router.include_router(
    youtube.router,
    prefix="/youtube",
    tags=["youtube"],
)
