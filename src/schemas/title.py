
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TitleCreate(BaseModel):
    name: str
    description: str | None = None
    release_year: int
    duration_minutes: int | None = None
    rating: float | None = None
    title_type: str


class TitleResponse(BaseModel):
    id: int
    name: str
    description: str | None
    release_year: int
    duration_minutes: int | None
    rating: float | None
    title_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
