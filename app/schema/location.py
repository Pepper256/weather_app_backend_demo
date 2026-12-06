from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class LocationOutput(BaseModel):
    """A location returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    location_id: int
    address: str | None = None
    latitude: float
    longitude: float
    timezone: str
    postal_code: str | None = None

