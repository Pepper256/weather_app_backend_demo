from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends

from app.repo.unit_of_work_interfaces import UnitOfWork
from app.repo.uow import SqlAlchemyUnitOfWork
from app.services import DailyWeatherService, ExportService, LocationService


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


LocationServiceDep = Annotated[LocationService, Depends(get_location_service)]
DailyWeatherServiceDep = Annotated[
    DailyWeatherService,
    Depends(get_daily_weather_service),
]
ExportServiceDep = Annotated[ExportService, Depends(get_export_service)]
