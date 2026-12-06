from __future__ import annotations

from collections.abc import Callable
from types import TracebackType

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.repo.implementations.daily_weather import DailyWeatherRepository
from app.repo.implementations.location import LocationRepository
from app.repo.implementations.weather import WeatherRepository


class SqlAlchemyUnitOfWork:
    """Owns one session, its repositories, and the transaction boundary."""

    locations: LocationRepository
    daily_weathers: DailyWeatherRepository
    weathers: WeatherRepository

    def __init__(
        self,
        session_factory: Callable[[], Session] = SessionLocal,
    ) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> SqlAlchemyUnitOfWork:
        self._session = self._session_factory()
        self.locations = LocationRepository(self._session)
        self.daily_weathers = DailyWeatherRepository(self._session)
        self.weathers = WeatherRepository(self._session)
        return self

    def commit(self) -> None:
        if self._session is None:
            raise RuntimeError("UnitOfWork is not active")
        self._session.commit()

    def rollback(self) -> None:
        if self._session is None:
            raise RuntimeError("UnitOfWork is not active")
        self._session.rollback()

    def close(self) -> None:
        if self._session is not None:
            self._session.close()
            self._session = None

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._session is None:
            return

        try:
            if exc_type is None:
                self._session.commit()
            else:
                self._session.rollback()
        except Exception:
            self._session.rollback()
            raise
        finally:
            self.close()
