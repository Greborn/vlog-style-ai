from __future__ import annotations

from pathlib import Path


def detect_scenes(video_path: str) -> dict:
    try:
        from scenedetect import ContentDetector, detect
    except ImportError:
        return {"mode": "missing_dependency", "reason": "未安装 scenedetect", "scene_count": 0, "average_shot_length_sec": None}

    source_path = Path(video_path)
    if not source_path.exists():
        return {"mode": "missing_file", "reason": f"文件不存在: {video_path}", "scene_count": 0, "average_shot_length_sec": None}

    try:
        scenes = detect(str(source_path), ContentDetector())
    except Exception as exc:
        return {"mode": "failed", "reason": str(exc), "scene_count": 0, "average_shot_length_sec": None}

    if not scenes:
        return {"mode": "ok", "reason": "未检测到明显镜头切换", "scene_count": 1, "average_shot_length_sec": None}

    durations = []
    evidence_ranges = []
    for start_time, end_time in scenes[:5]:
        start_sec = round(start_time.get_seconds(), 2)
        end_sec = round(end_time.get_seconds(), 2)
        durations.append(max(end_sec - start_sec, 0))
        evidence_ranges.append({"start_sec": int(start_sec), "end_sec": int(end_sec), "reason": "镜头切分样本"})

    average = round(sum(durations) / len(durations), 2) if durations else None
    return {
        "mode": "ok",
        "reason": "镜头切分完成",
        "scene_count": len(scenes),
        "average_shot_length_sec": average,
        "evidence_ranges": evidence_ranges,
    }
