from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.config import PROJECTS_DIR
from app.schemas.project import AssetResponse, LocalAssetRegisterRequest, ProjectCreateRequest, ProjectResponse
from app.store import load_json, save_json

router = APIRouter(prefix="/projects", tags=["projects"])


def _project_path(project_id: str) -> Path:
    return PROJECTS_DIR / f"{project_id}.json"


@router.post("", response_model=ProjectResponse)
def create_project(payload: ProjectCreateRequest) -> ProjectResponse:
    project_id = str(uuid4())
    project = {"project_id": project_id, "name": payload.name, "assets": []}
    save_json(_project_path(project_id), project)
    return ProjectResponse(**project)


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: str) -> ProjectResponse:
    project = load_json(_project_path(project_id), None)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")
    return ProjectResponse(**project)


@router.post("/{project_id}/assets/register-local", response_model=AssetResponse)
def register_local_asset(project_id: str, payload: LocalAssetRegisterRequest) -> AssetResponse:
    project = load_json(_project_path(project_id), None)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")

    asset = {
        "asset_id": str(uuid4()),
        "project_id": project_id,
        "source_type": "local_file",
        "source_value": payload.file_path,
        "label": payload.label,
    }
    project.setdefault("assets", []).append(asset)
    save_json(_project_path(project_id), project)
    return AssetResponse(**asset)
