from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.config import REPORTS_DIR
from app.schemas.report import ReportResponse
from app.schemas.style_dna import StyleDNAResponse
from app.store import load_json

router = APIRouter(prefix="/projects/{project_id}", tags=["reports"])


def _report_path(project_id: str) -> Path:
    return REPORTS_DIR / f"{project_id}.json"


@router.get("/style-dna", response_model=StyleDNAResponse)
def get_style_dna(project_id: str) -> StyleDNAResponse:
    report = load_json(_report_path(project_id), None)
    if not report:
        raise HTTPException(status_code=404, detail="report not found")
    return StyleDNAResponse(**report["style_dna"])


@router.get("/report", response_model=ReportResponse)
def get_report(project_id: str) -> ReportResponse:
    report = load_json(_report_path(project_id), None)
    if not report:
        raise HTTPException(status_code=404, detail="report not found")
    return ReportResponse(**report)
