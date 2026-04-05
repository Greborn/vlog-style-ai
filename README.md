# Vlog Style AI

A local-first AI-assisted workflow for analyzing reference vlog videos and extracting structured editing style signals into a reusable `Style DNA` profile.

This project is built as a full-stack prototype for creator tooling: a FastAPI backend handles project state, analysis jobs, and report generation, while a React + Vite frontend provides a lightweight analysis workspace.

## Project Positioning

`Vlog Style AI` is designed as a practical prototype for video style analysis rather than a generic media downloader or a thin UI wrapper. The goal is to help creators study reference videos, extract repeatable style traits, and prepare structured signals for later editing assistance or creative automation.

Current scope focuses on:

- project creation and persistence
- reference analysis job flow
- style report generation
- placeholder `Style DNA` cards for downstream creative tooling
- a minimal frontend workspace for initiating and reviewing analysis

## Why This Project Is Strong for Review

- **Full-stack architecture**: includes a typed frontend and a Python backend instead of a single-script demo
- **Clear product direction**: targets creator tooling, video analysis, and reusable style representation
- **Structured pipeline design**: project -> asset -> analysis job -> report -> style DNA
- **Local-first workflow**: keeps runtime files and intermediate data on the local machine
- **Extensible foundation**: ready for deeper multimodal analysis, editing suggestions, and style transfer workflows

## Core Capabilities

### 1. Project workspace lifecycle
The backend supports persistent project records and job state management, making the app closer to a real product workflow than a one-off script.

### 2. Reference source analysis
The system can register local video references and trigger analysis jobs for later report generation.

### 3. Style DNA abstraction
Analysis output is organized into a structured `Style DNA` shape, making the style profile reusable by future recommendation or editing modules.

### 4. Report-oriented pipeline
The application exposes report and style endpoints so the frontend can present analysis results as reviewable artifacts.

### 5. Frontend analysis workbench
A React-based UI provides an initial workspace for creating projects, starting analysis, and viewing the evolving product direction.

## Tech Stack

### Backend
- FastAPI
- Pydantic
- Uvicorn
- PySceneDetect
- OpenCV
- yt-dlp

### Frontend
- React
- TypeScript
- Vite
- Zustand
- Axios

## Architecture Overview

```markdown
reference video input
  -> project registration
  -> asset registration
  -> analysis job creation
  -> media probing / scene analysis
  -> report generation
  -> Style DNA cards
  -> frontend review workspace
```

## Repository Structure

```markdown
vlog-style-ai/
├── apps/
│   └── api/
│       ├── app/
│       └── requirements.txt
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── data/                # local runtime data, ignored from git
├── README.md
└── .gitignore
```

## Current Stage

This repository is currently a **working prototype**.

Already available:
- backend API skeleton with project, job, report, and health routes
- project persistence and status flow
- initial style report model
- frontend dashboard and editor workspace skeleton
- local-first data directory organization

Still evolving:
- richer style feature extraction
- more complete evidence playback and annotation
- stronger report detail and explanation quality
- production-ready ingestion and validation layers

## Local Development

### Backend

```bash
cd apps/api
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend dev server proxies `/api` requests to the local FastAPI service.

## Current API Surface

- `POST /projects`
- `GET /projects/{project_id}`
- `POST /projects/{project_id}/jobs/analyze-reference`
- `GET /projects/{project_id}/jobs/{job_id}`
- `GET /projects/{project_id}/style-dna`
- `GET /projects/{project_id}/report`

## Design Notes

- Runtime data is intentionally stored under `data/` and excluded from version control.
- Cookies, downloads, generated reports, and local job artifacts are treated as local machine state.
- The public repository contains code only and avoids uploading user-specific runtime files.

## Privacy and Repository Hygiene

This public-ready version excludes:

- local runtime data
- browser-derived cookies
- downloaded media artifacts
- virtual environments
- frontend build output
- dependency directories such as `node_modules`

## Future Directions

- deeper visual style extraction
- music / pacing / shot rhythm analysis
- editable Style DNA scoring
- evidence-backed explanation cards
- creator-side recommendation and editing assistance
- multi-reference comparison workflows

## Use Cases

- creator tooling prototype
- multimodal AI portfolio project
- full-stack product prototype showcase
- experimental video style analysis workflow

## License

This repository is provided for learning, prototyping, and portfolio presentation.
