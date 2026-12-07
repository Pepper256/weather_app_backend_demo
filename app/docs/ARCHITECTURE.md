# Architecture

This backend demo uses FastAPI as python backend and SQLite as database

## Service architecture

there are 3 layers in the backend, endpoint, service and repo.

Endpoint communicates with frontend.

Service communicates with endpoint and repo.

Repo communicates with database.

## Dependencies

Endpoints are independent with each other.

LocationService -> dep CacheService -> repo

DailyWeatherService -> dep CacheService -> repo

WeatherService -> repo

ExportService -> repo

YoutubeService -> dep CacheService

The communication between service and repo are defined by unit of work interface