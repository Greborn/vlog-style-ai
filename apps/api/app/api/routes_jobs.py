from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.analysis_pipeline import build_report
from app.config import JOBS_DIR, PROJECTS_DIR, REPORTS_DIR
from app.schemas.job import AnalyzeReferenceRequest, JobResponse
from app.store import load_json, save_json

router = APIRouter(prefix="/projects/{project_id}/jobs", tags=["jobs"])


def _job_path(job_id: str) -> Path:
    return JOBS_DIR / f"{job_id}.json"


def _report_path(project_id: str) -> Path:
    return REPORTS_DIR / f"{project_id}.json"


def _project_path(project_id: str) -> Path:
    return PROJECTS_DIR / f"{project_id}.json"


def _update_job(job_id: str, **updates) -> dict:
    job = load_json(_job_path(job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    job.update(updates)
    save_json(_job_path(job_id), job)
    return job


@router.post("/analyze-reference", response_model=JobResponse)
def analyze_reference(project_id: str, payload: AnalyzeReferenceRequest) -> JobResponse:
    project = load_json(_project_path(project_id), None)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")

    source_type = payload.source_type
    source_value = payload.source_value
    if payload.asset_id:
        asset = next((item for item in project.get("assets", []) if item["asset_id"] == payload.asset_id), None)
        if not asset:
            raise HTTPException(status_code=404, detail="asset not found")
        source_type = asset["source_type"]
        source_value = asset["source_value"]

    job_id = str(uuid4())
    queued_job = {
        "job_id": job_id,
        "project_id": project_id,
        "status": "queued",
        "detail": "任务已创建，等待开始分析",
        "source_type": source_type,
        "source_value": source_value,
        "asset_id": payload.asset_id,
    }
    save_json(_job_path(job_id), queued_job)

    def on_status(status: str):
        detail_map = {
            "downloading": "正在下载参考视频",
            "probing": "正在探测媒体信息",
            "scene_detecting": "正在进行镜头切分",
        }
        _update_job(job_id, status=status, detail=detail_map.get(status))

    try:
        report = build_report(project_id, source_type, source_value, on_status=on_status)
        save_json(_report_path(project_id), report)
    except Exception as exc:
        failed_job = _update_job(job_id, status="failed", detail=str(exc))
        return JobResponse(
            job_id=failed_job["job_id"],
            project_id=project_id,
            status=failed_job["status"],
            detail=failed_job.get("detail"),
        )

    completed_job = _update_job(job_id, status="succeeded", detail="分析完成")
    return JobResponse(
        job_id=completed_job["job_id"],
        project_id=project_id,
        status=completed_job["status"],
        detail=completed_job.get("detail"),
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(project_id: str, job_id: str) -> JobResponse:
    job = load_json(_job_path(job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return JobResponse(
        job_id=job["job_id"],
        project_id=project_id,
        status=job["status"],
        detail=job.get("detail"),
    )
