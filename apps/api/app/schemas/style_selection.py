from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel


class StyleDecision(BaseModel):
    card_id: str
    action: Literal["keep", "remove", "unset"]


class StyleSelectionRequest(BaseModel):
    source_summary: Optional[str] = None
    selected_card_id: Optional[str] = None
    decisions: list[StyleDecision]


class StyleSelectionResponse(BaseModel):
    project_id: str
    source_summary: Optional[str] = None
    selected_card_id: Optional[str] = None
    decisions: list[StyleDecision]
    kept_card_ids: list[str]
    removed_card_ids: list[str]
    submitted_at: str
