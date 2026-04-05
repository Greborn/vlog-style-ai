from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = BASE_DIR / "data"
PROJECTS_DIR = DATA_DIR / "projects"
REPORTS_DIR = DATA_DIR / "reports"
JOBS_DIR = DATA_DIR / "jobs"
DOWNLOADS_DIR = DATA_DIR / "downloads"
COOKIES_DIR = DATA_DIR / "cookies"
DOUYIN_COOKIES_PATH = COOKIES_DIR / "douyin.cookies.txt"

for directory in (DATA_DIR, PROJECTS_DIR, REPORTS_DIR, JOBS_DIR, DOWNLOADS_DIR, COOKIES_DIR):
    directory.mkdir(parents=True, exist_ok=True)

DEFAULT_STYLE_DNA = {
    "profile": {
        "pace": "medium",
        "color_temperature": "cool",
        "contrast": "medium",
    },
    "cards": [
        {
            "id": "pace-medium",
            "title": "中等节奏",
            "dimension": "pacing",
            "score": 0.72,
            "description": "镜头切换频率较均衡，适合户外 vlog 叙事。",
            "evidence_ranges": [{"start_sec": 8, "end_sec": 14, "reason": "节奏代表片段"}],
            "default_selected": True,
        },
        {
            "id": "cool-color",
            "title": "偏冷色调",
            "dimension": "color",
            "score": 0.66,
            "description": "整体色温略冷，强调天空和环境氛围。",
            "evidence_ranges": [{"start_sec": 22, "end_sec": 27, "reason": "色调代表片段"}],
            "default_selected": True,
        },
    ],
}
