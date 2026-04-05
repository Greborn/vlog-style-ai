from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class ProjectCreateRequest(BaseModel):
    name: str


class LocalAssetRegisterRequest(BaseModel):
    file_path: str
    label: Optional[str] = None


class AssetResponse(BaseModel):
    asset_id: str
    project_id: str
    source_type: str
    source_value: str
    label: Optional[str] = None


class ProjectResponse(BaseModel):
    project_id: str
    name: str
    assets: list[AssetResponse] = []
