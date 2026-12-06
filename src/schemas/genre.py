
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GenreCreate(BaseModel):
    name: str
    description: str | None = None


class GenreResponse(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
