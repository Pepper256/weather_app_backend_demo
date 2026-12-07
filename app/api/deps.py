from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends

from app.repo.implementations.unit_of_work import SqlAlchemyUnitOfWork
from app.repo.interfaces.unit_of_work import UnitOfWork
from app.services import (
    DailyWeatherService,
    ExportService,
    LocationService,
    WeatherService,
    YoutubeService,
)


def get_uow() -> Iterator[UnitOfWork]:
    with SqlAlchemyUnitOfWork() as uow:
        yield uow


UowDep = Annotated[UnitOfWork, Depends(get_uow)]


def get_location_service(uow: UowDep) -> LocationService:
    return LocationService(uow)


def get_daily_weather_service(uow: UowDep) -> DailyWeatherService:
    return DailyWeatherService(uow)


def get_export_service(uow: UowDep) -> ExportService:
    return ExportService(uow)


def get_youtube_service(uow: UowDep) -> YoutubeService:
    return YoutubeService(uow)


def get_weather_service(uow: UowDep) -> WeatherService:
    return WeatherService(uow)


LocationServiceDep = Annotated[LocationService, Depends(get_location_service)]
DailyWeatherServiceDep = Annotated[
    DailyWeatherService,
    Depends(get_daily_weather_service),
]
ExportServiceDep = Annotated[ExportService, Depends(get_export_service)]
YoutubeServiceDep = Annotated[YoutubeService, Depends(get_youtube_service)]
WeatherServiceDep = Annotated[WeatherService, Depends(get_weather_service)]
