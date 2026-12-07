from __future__ import annotations

from datetime import UTC, date as date_type
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from app.core.logging import get_logger
from app.models.daily_weather import DailyWeather
from app.models.location import Location
from app.models.weather import Weather
from app.repo.interfaces.unit_of_work import UnitOfWork
from app.schema import (
    DailyWeatherOutput,
    DailyWeatherUpdate,
    LocationOutput,
    WeatherOutput,
    WeatherQueryInput,
    WeatherQueryOutput,
    WeatherUpdate,
)
from app.services.base import BaseService
from app.services.cache_service import CacheService
from app.services.errors import (
    NotFoundError,
    UpstreamBadGatewayError,
    UpstreamTimeoutError,
    UpstreamUnavailableError,
    ValidationError,
)
from app.utils.weather_util import WeatherUtil


logger = get_logger(__name__)


class DailyWeatherService(BaseService):
    """CRUD and cache orchestration for daily/hourly weather."""

    def __init__(self, uow: UnitOfWork) -> None:
        super().__init__(uow)
        self.cache = CacheService(uow)
        self.daily_weathers = uow.daily_weathers
        self.weathers = uow.weathers

    def list_daily_weather(
        self,
        *,
        location_id: int | None = None,
        start_date: date_type | None = None,
        end_date: date_type | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[DailyWeatherOutput]:
        """Return stored daily rows matching the filters."""
        rows = self.daily_weathers.search(
            location_id=location_id,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset,
            with_events=True,
        )
        return [DailyWeatherOutput.model_validate(row) for row in rows]

    def get_daily_weather(self, daily_weather_id: int) -> DailyWeatherOutput:
        """Return one daily row with its hourly weather rows."""
        daily = self.daily_weathers.get_with_events(daily_weather_id)
        if daily is None:
            logger.error(
                "[error] function: get_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"Daily weather {daily_weather_id} was not found"
            )
        return DailyWeatherOutput.model_validate(daily)

    def get_weather(self, weather_id: int) -> WeatherOutput:
        """Return one hourly weather record."""
        weather = self.weathers.get(weather_id)
        if weather is None:
            logger.error(
                "[error] function: get_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")
        return WeatherOutput.model_validate(weather)

    def update_weather(
        self,
        weather_id: int,
        payload: WeatherUpdate,
    ) -> WeatherOutput:
        """Correct an hourly weather record and its daily aggregates."""
        weather = self.weathers.get(weather_id)
        if weather is None:
            logger.error(
                "[error] function: update_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")

        updates = {
            field: value
            for field, value in payload.model_dump(exclude_unset=True).items()
            if value is not None
        }
        if not updates:
            logger.error(
                "[error] function: update_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("No fields were provided for update")

        daily_weather_id = weather.daily_weather_id
        self.weathers.update(weather, **updates)

        if "temperature" in updates:
            self._recalculate_daily_temperatures(daily_weather_id)

        updated = self.weathers.get(weather_id)
        if updated is None:
            logger.error(
                "[error] function: update_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")
        return WeatherOutput.model_validate(updated)

    def delete_weather(self, weather_id: int) -> None:
        """Delete an hourly weather record and refresh its daily aggregates."""
        weather = self.weathers.get(weather_id)
        if weather is None:
            logger.error(
                "[error] function: delete_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(f"Weather {weather_id} was not found")

        daily_weather_id = weather.daily_weather_id
        self.weathers.delete(weather)
        self._recalculate_daily_temperatures(daily_weather_id)

    def _recalculate_daily_temperatures(
        self,
        daily_weather_id: int,
    ) -> None:
        """Recompute daily high/low from the remaining hourly records."""
        hourly = self.weathers.list_for_daily(daily_weather_id)
        if not hourly:
            return

        daily = self.daily_weathers.get(daily_weather_id)
        if daily is None:
            logger.error(
                "[error] function: _recalculate_daily_temperatures, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"Daily weather {daily_weather_id} was not found"
            )

        temperatures = [record.temperature for record in hourly]
        self.daily_weathers.update(
            daily,
            highest_temperature=max(temperatures),
            lowest_temperature=min(temperatures),
        )

    def get_current_weather(
        self,
        location_query: str,
        current_time: datetime,
    ) -> WeatherOutput:
        """Return the hourly weather row matching current_time's hour."""
        if current_time.tzinfo is None or current_time.utcoffset() is None:
            logger.error(
                "[error] function: get_current_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("current_time must be timezone-aware")

        location = self.cache.resolve_location(location_query)
        local_date = current_time.astimezone(
            ZoneInfo(location.timezone)
        ).date()
        hour_start = current_time.astimezone(timezone.utc).replace(
            minute=0,
            second=0,
            microsecond=0,
        )

        daily = self.daily_weathers.get_by_location_and_date(
            location.location_id,
            local_date,
        )
        hourly = None
        if daily is not None:
            hourly = self.weathers.get_by_daily_and_hour(
                daily.daily_weather_id,
                hour_start,
            )

        if hourly is None:
            # Cache miss for this hour, fetch and upsert the whole local day.
            self._refresh_day(location, local_date)
            daily = self.daily_weathers.get_by_location_and_date(
                location.location_id,
                local_date,
            )
            if daily is not None:
                hourly = self.weathers.get_by_daily_and_hour(
                    daily.daily_weather_id,
                    hour_start,
                )

        if hourly is None:
            logger.error(
                "[error] function: get_current_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                "No hourly weather found for "
                f"{location_query} at {hour_start.isoformat()}"
            )
        return WeatherOutput.model_validate(hourly)

    def get_today_weather(
        self,
        location_query: str,
        current_time: datetime,
    ) -> DailyWeatherOutput:
        """Return the daily row for current_time's local date."""
        if current_time.tzinfo is None or current_time.utcoffset() is None:
            logger.error(
                "[error] function: get_today_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("current_time must be timezone-aware")

        location = self.cache.resolve_location(location_query)
        local_date = current_time.astimezone(
            ZoneInfo(location.timezone)
        ).date()

        daily = self.daily_weathers.get_by_location_and_date(
            location.location_id,
            local_date,
        )
        if daily is None:
            self._refresh_day(location, local_date)
            daily = self.daily_weathers.get_by_location_and_date(
                location.location_id,
                local_date,
            )

        if daily is None:
            logger.error(
                "[error] function: get_today_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"No daily weather found for {location_query} on {local_date}"
            )

        if not self.weathers.list_for_daily(daily.daily_weather_id):
            self._refresh_day(location, local_date)

        loaded = self.daily_weathers.get_with_events(daily.daily_weather_id)
        if loaded is None:
            logger.error(
                "[error] function: get_today_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"No daily weather found for {location_query} on {local_date}"
            )
        return DailyWeatherOutput.model_validate(loaded)

    def create_weather_query(self, payload: WeatherQueryInput) -> WeatherQueryOutput:
        """Resolve a location, reuse cached dates, and fetch missing dates.
        """
        location = self.cache.resolve_location(payload.location)
        requested_dates = self._date_range(
            payload.start_date,
            payload.end_date,
        )
        cached_dates = self.daily_weathers.existing_dates(
            location.location_id,
            payload.start_date,
            payload.end_date,
        )
        missing_dates = sorted(set(requested_dates) - cached_dates)

        if missing_dates:
            hourly = self._fetch_hourly(location, missing_dates)
            self._store_hourly(location, hourly)

        stored_days = self.daily_weathers.search(
            location_id=location.location_id,
            start_date=payload.start_date,
            end_date=payload.end_date,
            limit=len(requested_dates),
            with_events=True,
        )
        return WeatherQueryOutput(
            location=LocationOutput.model_validate(location),
            days=[DailyWeatherOutput.model_validate(day) for day in stored_days],
        )

    def update_daily_weather(
        self,
        daily_weather_id: int,
        payload: DailyWeatherUpdate,
    ) -> DailyWeatherOutput:
        """Correct stored daily values."""
        daily = self.daily_weathers.get(daily_weather_id)
        if daily is None:
            logger.error(
                "[error] function: update_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"Daily weather {daily_weather_id} was not found"
            )

        updates = {
            field: value
            for field, value in payload.model_dump(exclude_unset=True).items()
            if value is not None
        }
        if not updates:
            logger.error(
                "[error] function: update_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError("No fields were provided for update")

        highest = updates.get(
            "highest_temperature",
            daily.highest_temperature,
        )
        lowest = updates.get(
            "lowest_temperature",
            daily.lowest_temperature,
        )
        if highest < lowest:
            logger.error(
                "[error] function: update_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(
                "highest_temperature must be greater than or equal to "
                "lowest_temperature"
            )

        self.daily_weathers.update(daily, **updates)
        updated = self.daily_weathers.get_with_events(daily_weather_id)
        if updated is None:
            logger.error(
                "[error] function: update_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"Daily weather {daily_weather_id} was not found"
            )
        return DailyWeatherOutput.model_validate(updated)

    def delete_daily_weather(self, daily_weather_id: int) -> None:
        """Delete a daily row; hourly rows cascade."""
        daily = self.daily_weathers.get(daily_weather_id)
        if daily is None:
            logger.error(
                "[error] function: delete_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise NotFoundError(
                f"Daily weather {daily_weather_id} was not found"
            )
        self.daily_weathers.delete(daily)

    @staticmethod
    def _date_range(
        start_date: date_type,
        end_date: date_type,
    ) -> list[date_type]:
        return [
            start_date + timedelta(days=offset)
            for offset in range((end_date - start_date).days + 1)
        ]

    def _refresh_day(
        self,
        location: Location,
        local_date: date_type,
    ) -> None:
        fetched = self._fetch_hourly(location, [local_date])
        self._store_hourly(location, fetched)

    def _fetch_hourly(
        self,
        location: Location,
        dates: list[date_type],
    ) -> pd.DataFrame:
        """Fetch hourly rows for the missing dates and filter to them."""
        start_date = min(dates)
        end_date = max(dates)
        today = datetime.now(ZoneInfo(location.timezone)).date()
        frames: list[pd.DataFrame] = []

        forecast_days = 0
        if end_date >= today:
            forecast_days = (end_date - today).days + 1
            if forecast_days > 16:
                logger.error(
                    "[error] function: _fetch_hourly, time: %s",
                    datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                )
                raise ValidationError(
                    "Forecast requests are limited to 16 days from today"
                )

        if start_date < today:
            history_end = min(end_date, today - timedelta(days=1))
            if start_date <= history_end:
                frames.append(
                    self._fetch_historical(
                        location,
                        start_date,
                        history_end,
                    )
                )

        if forecast_days:
            frames.append(
                self._fetch_forecast(
                    location,
                    max(start_date, today),
                    end_date,
                    forecast_days,
                )
            )

        frames = [frame for frame in frames if not frame.empty]
        if not frames:
            logger.error(
                "[error] function: _fetch_hourly, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "Weather provider returned no hourly data"
            )

        frame = pd.concat(frames, ignore_index=True)
        if "date" not in frame.columns or "temperature_2m" not in frame.columns:
            logger.error(
                "[error] function: _fetch_hourly, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "Weather provider returned an invalid hourly schema"
            )
        frame["date"] = pd.to_datetime(frame["date"])

        wanted = set(dates)
        frame = frame[frame["date"].dt.date.isin(wanted)]

        returned = set(frame["date"].dt.date)
        missing = wanted - returned
        if missing:
            logger.error(
                "[error] function: _fetch_hourly, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "Weather provider did not return data for: "
                + ", ".join(sorted(str(day) for day in missing))
            )
        return frame

    def _fetch_historical(
        self,
        location: Location,
        start_date: date_type,
        end_date: date_type,
    ) -> pd.DataFrame:
        try:
            return WeatherUtil.query_location_weather_dated(
                location.latitude,
                location.longitude,
                start_date.isoformat(),
                end_date.isoformat(),
            )
        except (TimeoutError, requests.exceptions.Timeout) as exc:
            logger.error(
                "[error] function: _fetch_historical, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamTimeoutError(
                "Weather provider timed out"
            ) from exc
        except (ConnectionError, requests.exceptions.ConnectionError) as exc:
            logger.error(
                "[error] function: _fetch_historical, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamUnavailableError(
                "Weather provider is unavailable"
            ) from exc
        except ValueError as exc:
            logger.error(
                "[error] function: _fetch_historical, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(str(exc)) from exc
        except Exception as exc:
            logger.error(
                "[error] function: _fetch_historical, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "Weather provider returned an invalid response"
            ) from exc

    def _fetch_forecast(
        self,
        location: Location,
        start_date: date_type,
        end_date: date_type,
        forecast_days: int,
    ) -> pd.DataFrame:
        try:
            frame = WeatherUtil.query_location_weather(
                location.latitude,
                location.longitude,
                forcast_days=forecast_days,
            )
        except (TimeoutError, requests.exceptions.Timeout) as exc:
            logger.error(
                "[error] function: _fetch_forecast, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamTimeoutError(
                "Weather provider timed out"
            ) from exc
        except (ConnectionError, requests.exceptions.ConnectionError) as exc:
            logger.error(
                "[error] function: _fetch_forecast, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamUnavailableError(
                "Weather provider is unavailable"
            ) from exc
        except ValueError as exc:
            logger.error(
                "[error] function: _fetch_forecast, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(str(exc)) from exc
        except Exception as exc:
            logger.error(
                "[error] function: _fetch_forecast, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise UpstreamBadGatewayError(
                "Weather provider returned an invalid response"
            ) from exc

        if frame.empty:
            return frame
        return frame[
            (frame["date"].dt.date >= start_date)
            & (frame["date"].dt.date <= end_date)
        ]

    def _store_hourly(
        self,
        location: Location,
        frame: pd.DataFrame,
    ) -> None:
        for local_date, group in frame.groupby(frame["date"].dt.date, sort=True):
            group = group.dropna(subset=["date", "temperature_2m"]).copy()
            if group.empty:
                continue
            group = group.sort_values("date")

            temperatures = group["temperature_2m"].astype(float)
            highest = float(temperatures.max())
            lowest = float(temperatures.min())

            daily = self.daily_weathers.get_by_location_and_date(
                location.location_id,
                local_date,
            )
            if daily is None:
                daily = self.daily_weathers.create(
                    DailyWeather(
                        location_id=location.location_id,
                        date=local_date,
                        highest_temperature=highest,
                        lowest_temperature=lowest,
                    )
                )
            else:
                daily = self.daily_weathers.update(
                    daily,
                    highest_temperature=highest,
                    lowest_temperature=lowest,
                )

            self.weathers.delete_for_daily(daily.daily_weather_id)
            for _, row in group.iterrows():
                name = row.get("weather")
                if not isinstance(name, str) or not name:
                    name = "Unknown"
                self.weathers.create(
                    Weather(
                        daily_weather_id=daily.daily_weather_id,
                        name=name,
                        temperature=float(row["temperature_2m"]),
                        date_time=row["date"].to_pydatetime(),
                    )
                )
