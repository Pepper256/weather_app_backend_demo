from pydantic import BaseModel


class HealthOutput(BaseModel):
    status: str
