from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LandingBuildIn(BaseModel):
    sections: list[dict[str, Any]] = Field(..., min_length=1)


class BlogBuildIn(BaseModel):
    posts: list[dict[str, Any]] = Field(default_factory=list)


class PreviewResponse(BaseModel):
    project: str
    html: str


class PublishResponse(BaseModel):
    project: str
    target_file: str
    status: str
    deployed_url: str | None
    message: str


class SiteBuildRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project: str
    target_file: str
    status: str
    deployed_url: str | None
    error_message: str | None
    created_at: datetime
