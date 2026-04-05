from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel


class ReportResponse(BaseModel):
    project_id: str
    summary: str
    probe: Optional[dict[str, Any]] = None
    resolved_source_value: Optional[str] = None
    scene_analysis: Optional[dict[str, Any]] = None
    style_dna: dict[str, Any]
