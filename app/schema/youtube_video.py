from __future__ import annotations

from pydantic import AwareDatetime, BaseModel, ConfigDict

from app.schema.location import LocationOutput


class YoutubeVideoOutput(BaseModel):
    """One YouTube search result."""

    model_config = ConfigDict(from_attributes=True)

    title: str
    video_id: str
    url: str
    channel: str
    published_at: AwareDatetime
    description: str


class YoutubeVideoQueryOutput(BaseModel):
    """The resolved location and videos returned by one search."""

    location: LocationOutput
    query: str
    videos: list[YoutubeVideoOutput]
