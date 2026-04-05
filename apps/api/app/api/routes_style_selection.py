from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.config import PROJECTS_DIR
from app.schemas.style_selection import StyleSelectionRequest, StyleSelectionResponse
from app.store import load_json, save_json

router = APIRouter(prefix="/projects/{project_id}", tags=["style-selection"])


def _project_path(project_id: str) -> Path:
    return PROJECTS_DIR / f"{project_id}.json"


def _style_selection_path(project_id: str) -> Path:
    return PROJECTS_DIR / f"{project_id}.style-selection.json"


@router.get("/style-selection", response_model=StyleSelectionResponse)
def get_style_selection(project_id: str) -> StyleSelectionResponse:
    project = load_json(_project_path(project_id), None)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")

    selection = load_json(_style_selection_path(project_id), None)
    if not selection:
        raise HTTPException(status_code=404, detail="style selection not found")
    return StyleSelectionResponse(**selection)


@router.put("/style-selection", response_model=StyleSelectionResponse)
def save_style_selection(project_id: str, payload: StyleSelectionRequest) -> StyleSelectionResponse:
    project = load_json(_project_path(project_id), None)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")

    kept_card_ids = [decision.card_id for decision in payload.decisions if decision.action == "keep"]
    removed_card_ids = [decision.card_id for decision in payload.decisions if decision.action == "remove"]
    selection = {
        "project_id": project_id,
        "source_summary": payload.source_summary,
        "selected_card_id": payload.selected_card_id,
        "decisions": [decision.model_dump() for decision in payload.decisions],
        "kept_card_ids": kept_card_ids,
        "removed_card_ids": removed_card_ids,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }
    save_json(_style_selection_path(project_id), selection)
    return StyleSelectionResponse(**selection)
