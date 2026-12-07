from __future__ import annotations

from .location_util import LocationUtil
import openmeteo_requests
import pandas as pd
import requests_cache
from datetime import UTC, datetime
from retry_requests import retry

from app.core.logging import get_logger


URL = "https://api.open-meteo.com/v1/forecast"
URL_HISTORICAL = "https://archive-api.open-meteo.com/v1/archive"

HOURLY = ["temperature_2m", "weather_code"]
HOURLY_HISTORICAL = ["temperature_2m", "weather_code"]

EXPIRE_AFTER = 3600
RETRIES = 5
BACKOF_FACTOR = 0.2

logger = get_logger(__name__)

cache_session = requests_cache.CachedSession('.cache', expire_after = EXPIRE_AFTER)
retry_session = retry(cache_session, retries = RETRIES, backoff_factor = BACKOF_FACTOR)
openmeteo = openmeteo_requests.Client(session = retry_session)

weather_map = {
	"0": "Clear sky",
	"1": "Mainly clear",
	"2": "Partly cloudy",
	"3": "Overcast",
	"45": "Fog",
	"48": "Depositing rime fog",
	"51": "Light drizzle",
	"53": "Moderate drizzle",
	"55": "Dense drizzle",
	"56": "Light freezing drizzle",
	"57": "Dense freezing drizzle",
	"61": "Slight rain",
	"63": "Moderate rain",
	"65": "Heavy rain",
	"66": "Light freezing rain",
	"67": "Heavy freezing rain",
	"71": "Slight snowfall",
	"73": "Moderate snowfall",
	"75": "Heavy snowfall",
	"77": "Snow grains",
	"80": "Slight rain showers",
	"81": "Moderate rain showers",
	"82": "Violent rain showers",
	"85": "Slight snow showers",
	"86": "Heavy snow showers",
	"95": "Thunderstorm",
	"96": "Thunderstorm with slight hail",
	"97": "Heavy thunderstorm",
	"99": "Thunderstorm with heavy hail"
}

weather_map = {
    int(k): v for k, v in weather_map.items()
}

class WeatherUtil:    
    
    @classmethod
    def fahrenheit_to_celcius(cls, temperature: float) -> float:
        """input temperature in fahrenheit, 
        output temperature in celcius

        Args:
            temperature (float): temperature in fahrenheit

        Returns:
            float: temperature in celcius
        """
        return (temperature - 32) * 5 / 9
    
    @classmethod
    def query_location_weather(cls, 
                               latitude: float,
                                longitude: float,
                               forcast_days: int = 1) -> pd.DataFrame:
        """
        input address output latitude, longitude

        Args:
            latitude (float): latitude
            longitude (float): longitude
            forcast_days (int): forcast day number
            
        Return:
            pd.DataFrame: weather information
            
            This dataframe contains columns date and temperature_2m
        """
        if forcast_days > 16 or forcast_days < 1:
            logger.error(
                "[error] function: query_location_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("forcast_days must between 1 and 16")
        
        # by open meteo api doc
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": HOURLY,
            "timezone": "auto",
            "forecast_days": forcast_days,
        }
        try:
            responses = openmeteo.weather_api(URL, params = params)
            response = responses[0]
        except Exception:
            logger.error(
                "[error] function: query_location_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise
        
        hourly = response.Hourly()
        hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()
        hourly_weather_code = hourly.Variables(1).ValuesAsNumpy()
        hourly_data = {
            "date": pd.date_range(
                start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
                end =  pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
                freq = pd.Timedelta(seconds = hourly.Interval()),
                inclusive = "left"
            ).tz_convert(response.Timezone().decode())
        }
        hourly_data["temperature_2m"] = hourly_temperature_2m
        hourly_data["weather_code"] = hourly_weather_code
        hourly_dataframe = pd.DataFrame(data = hourly_data)
        hourly_dataframe["weather"] = (
            hourly_dataframe["weather_code"]
            .map(weather_map)
            .fillna("Unknown")
        )
        return hourly_dataframe
    
    @classmethod
    def query_location_weather_dated(cls, 
                                latitude: float,
                                longitude: float,
                                start_date: str,
                                end_date: str) -> pd.DataFrame:
        """
        input address output latitude, longitude

        Args:
            latitude (float): latitude
            longitude (float): longitude
            start_date (str): start date of query
            end_date (str): end date of query
            
            start_date and end_date must be of the form year-month-day
                        
        Return:
            pd.DataFrame: weather information
            
            This dataframe contains columns date and temperature_2m
        """
        st = datetime.strptime(start_date, "%Y-%m-%d").date()
        et = datetime.strptime(end_date, "%Y-%m-%d").date()
        if st > et:
            logger.error(
                "[error] function: query_location_weather_dated, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValueError("start_time must be smaller than end_time")
        
        # by open meteo api doc
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date,
            "end_date": end_date,
            "hourly": HOURLY_HISTORICAL,
            "timezone": "auto"
        }
        
        logger.debug(f"[debug] query_location_weather_dated, params: {params}")
        
        try:
            responses = openmeteo.weather_api(URL_HISTORICAL, params = params)
            response = responses[0]
        except Exception:
            logger.error(
                "[error] function: query_location_weather_dated, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise
        
        hourly = response.Hourly()

        hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()
        hourly_weather_code = hourly.Variables(1).ValuesAsNumpy()
        
        timezone = response.Timezone().decode("utf-8")

        hourly_data = {
            "date": pd.date_range(
                start=pd.to_datetime(
                    hourly.Time(), unit="s", utc=True
                ),
                end=pd.to_datetime(
                    hourly.TimeEnd(), unit="s", utc=True
                ),
                freq=pd.Timedelta(seconds=hourly.Interval()),
                inclusive="left"
            ).tz_convert(timezone)
        }

        hourly_data["temperature_2m"] = hourly_temperature_2m
        hourly_data["weather_code"] = hourly_weather_code

        hourly_dataframe = pd.DataFrame(data=hourly_data)

        hourly_dataframe["weather"] = (
            hourly_dataframe["weather_code"]
            .map(weather_map)
            .fillna("Unknown")
        )
        return hourly_dataframe
    
    @classmethod
    def get_weather_name(cls, id: int) -> str:
        """given id return associated weather name
        or None if id is invalid
        
        Args:
            id (int): weather id

        Returns:
            str: weather name
        """
        return weather_map.get(id, None)
        
    