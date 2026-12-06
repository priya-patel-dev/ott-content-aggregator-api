
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PlatformCreate(BaseModel):
    name: str
    website_url: str | None = None


class PlatformResponse(BaseModel):
    id: int
    name: str
    website_url: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
