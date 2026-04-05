from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class AnalyzeReferenceRequest(BaseModel):
    source_type: str
    source_value: str
    asset_id: Optional[str] = None


class JobResponse(BaseModel):
    job_id: str
    project_id: str
    status: str
    detail: Optional[str] = None
