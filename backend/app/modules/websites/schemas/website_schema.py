from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class WebsiteCreate(BaseModel):
    name: str
    url: str

class WebsiteResponse(BaseModel):
    id: UUID
    name: str
    url: str
    website_id: str
    status: str
    enabled: bool

    class Config:
        orm_mode = True

class BehaviorEventCreate(BaseModel):
    event_type: str
    page_url: Optional[str] = None
    page_title: Optional[str] = None
    metadata_json: Optional[str] = None

class SanoConfigResponse(BaseModel):
    enabled: bool
    theme: dict
    logo: str
    behavior_rules: dict
