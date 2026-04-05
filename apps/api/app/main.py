from fastapi import FastAPI

from app.api.routes_health import router as health_router
from app.api.routes_jobs import router as jobs_router
from app.api.routes_projects import router as projects_router
from app.api.routes_reports import router as reports_router

app = FastAPI(title="Vlog Style AI API", version="0.1.0")
app.include_router(health_router)
app.include_router(projects_router)
app.include_router(jobs_router)
app.include_router(reports_router)
