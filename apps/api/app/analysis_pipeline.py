from __future__ import annotations

import hashlib
import json
import subprocess
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlparse

from app.config import DEFAULT_STYLE_DNA, DOUYIN_COOKIES_PATH, DOWNLOADS_DIR
from app.scene_analysis import detect_scenes


def _parse_frame_rate(raw_value: str | None) -> float | None:
    if not raw_value or raw_value == "0/0":
        return None
    numerator, denominator = raw_value.split("/")
    denominator_value = float(denominator)
    if denominator_value == 0:
        return None
    return round(float(numerator) / denominator_value, 2)


def _is_douyin_url(source_value: str) -> bool:
    hostname = urlparse(source_value).hostname or ""
    return "douyin.com" in hostname or "iesdouyin.com" in hostname


def _resolve_douyin_cookie_options() -> dict:
    if DOUYIN_COOKIES_PATH.exists():
        return {"cookiefile": str(DOUYIN_COOKIES_PATH)}
    return {"cookiesfrombrowser": ("chrome",)}


def _download_url_source(source_value: str, on_status=None) -> dict:
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        return {"mode": "missing_downloader", "reason": "未安装 yt-dlp，暂无法下载 URL 视频"}

    download_id = hashlib.md5(source_value.encode("utf-8")).hexdigest()
    output_template = str(DOWNLOADS_DIR / f"{download_id}.%(ext)s")
    options = {
        "outtmpl": output_template,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "format": "mp4/best",
    }
    if _is_douyin_url(source_value):
        options.update(_resolve_douyin_cookie_options())

    try:
        if on_status:
            on_status("downloading")
        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(source_value, download=True)
            file_path = Path(ydl.prepare_filename(info))
    except Exception as exc:
        reason = str(exc)
        if _is_douyin_url(source_value):
            lowered_reason = reason.lower()
            if "cookies" in lowered_reason or "cookie database" in lowered_reason:
                if DOUYIN_COOKIES_PATH.exists():
                    reason = f"抖音链接下载失败：已尝试读取 cookies.txt，但仍不可用，请更新 {DOUYIN_COOKIES_PATH}"
                else:
                    reason = f"抖音链接下载失败：无法读取本机 Chrome 的 Douyin cookies。请先关闭 Chrome 后重试，或在 {DOUYIN_COOKIES_PATH} 放入可用的 cookies.txt"
        return {"mode": "download_failed", "reason": reason}

    if file_path.exists():
        return {"mode": "downloaded", "local_path": str(file_path)}

    candidates = sorted(DOWNLOADS_DIR.glob(f"{download_id}.*"))
    if candidates:
        return {"mode": "downloaded", "local_path": str(candidates[0])}

    return {"mode": "download_failed", "reason": "下载完成但未找到本地文件"}


def _probe_source(source_type: str, source_value: str, on_status=None) -> dict:
    if source_type == "url":
        download_result = _download_url_source(source_value, on_status=on_status)
        if download_result["mode"] != "downloaded":
            return download_result
        source_value = download_result["local_path"]
        source_type = "local_file"

    if source_type != "local_file":
        return {"mode": "placeholder", "reason": "暂不支持的源类型"}

    source_path = Path(source_value)
    if not source_path.exists():
        return {"mode": "missing", "reason": f"文件不存在: {source_value}"}

    try:
        if on_status:
            on_status("probing")
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                str(source_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError:
        return {"mode": "missing_ffprobe", "reason": "未检测到 ffprobe，可先安装 FFmpeg 并加入 PATH"}
    except subprocess.CalledProcessError as exc:
        return {"mode": "probe_failed", "reason": exc.stderr.strip() or "ffprobe 执行失败"}

    return {"mode": "probed", "payload": json.loads(result.stdout), "resolved_source_value": str(source_path)}


def _extract_visual_profile(source_value: str) -> dict:
    try:
        import cv2
    except ImportError:
        return {"mode": "missing_dependency", "reason": "未安装 OpenCV"}

    capture = cv2.VideoCapture(source_value)
    if not capture.isOpened():
        return {"mode": "failed", "reason": "无法读取视频帧"}

    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    if frame_count <= 0:
        capture.release()
        return {"mode": "failed", "reason": "未读取到有效帧数"}

    sample_count = min(16, frame_count)
    frame_indexes = sorted({int(index * frame_count / sample_count) for index in range(sample_count)})
    brightness_values = []
    saturation_values = []
    motion_diffs = []
    color_temperature_scores = []
    processed_frames = 0
    face_detected_frames = 0
    face_area_ratios = []
    face_presence_by_frame = []

    face_detection_mode = "unavailable"
    face_cascade = None
    previous_motion_frame = None
    previous_motion_diff = None
    shake_delta_values = []
    cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if cascade_path.exists():
        loaded_cascade = cv2.CascadeClassifier(str(cascade_path))
        if not loaded_cascade.empty():
            face_cascade = loaded_cascade
            face_detection_mode = "ok"
        else:
            face_detection_mode = "load_failed"

    for frame_index in frame_indexes:
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ok, frame = capture.read()
        if not ok or frame is None:
            continue
        processed_frames += 1
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        brightness_values.append(float(hsv_frame[:, :, 2].mean()))
        saturation_values.append(float(hsv_frame[:, :, 1].mean()))

        lab_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        color_temperature_scores.append(float(lab_frame[:, :, 2].mean()) - 128.0)

        grayscale_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        motion_frame = cv2.GaussianBlur(grayscale_frame, (5, 5), 0)
        motion_frame = cv2.resize(motion_frame, (320, max(1, int(motion_frame.shape[0] * 320 / max(1, motion_frame.shape[1])))))
        if previous_motion_frame is not None:
            motion_diff = float(cv2.absdiff(motion_frame, previous_motion_frame).mean())
            motion_diffs.append(motion_diff)
            if previous_motion_diff is not None:
                shake_delta_values.append(abs(motion_diff - previous_motion_diff))
            previous_motion_diff = motion_diff
        previous_motion_frame = motion_frame

        if face_cascade is None:
            face_presence_by_frame.append(False)
            continue

        min_face_size = max(24, int(min(frame.shape[0], frame.shape[1]) * 0.08))
        faces = face_cascade.detectMultiScale(
            grayscale_frame,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(min_face_size, min_face_size),
        )
        if len(faces) == 0:
            face_presence_by_frame.append(False)
            continue

        face_presence_by_frame.append(True)
        face_detected_frames += 1
        largest_face = max(faces, key=lambda candidate: candidate[2] * candidate[3])
        frame_area = max(1, frame.shape[0] * frame.shape[1])
        face_area_ratios.append(round((largest_face[2] * largest_face[3]) / frame_area, 4))

    capture.release()

    if not brightness_values or not saturation_values:
        return {"mode": "failed", "reason": "抽帧失败，未得到视觉统计结果"}

    average_brightness = round(sum(brightness_values) / len(brightness_values), 2)
    average_saturation = round(sum(saturation_values) / len(saturation_values), 2)

    if average_brightness >= 165:
        brightness_label = "bright"
    elif average_brightness <= 95:
        brightness_label = "dark"
    else:
        brightness_label = "balanced"

    if average_saturation >= 135:
        saturation_label = "high"
    elif average_saturation <= 85:
        saturation_label = "muted"
    else:
        saturation_label = "medium"

    face_presence_ratio = round(face_detected_frames / processed_frames, 2) if processed_frames else 0.0
    average_face_ratio = round(sum(face_area_ratios) / len(face_area_ratios), 4) if face_area_ratios else 0.0
    color_temperature_score = round(sum(color_temperature_scores) / len(color_temperature_scores), 2) if color_temperature_scores else 0.0
    motion_score = round(sum(motion_diffs) / len(motion_diffs), 2) if motion_diffs else 0.0
    camera_shake_score = round(sum(shake_delta_values) / len(shake_delta_values), 2) if shake_delta_values else 0.0
    stable_pairs = sum(
        1 for index in range(1, len(face_presence_by_frame)) if face_presence_by_frame[index] and face_presence_by_frame[index - 1]
    )
    face_stability_ratio = round(stable_pairs / max(1, processed_frames - 1), 2) if processed_frames > 1 else 0.0

    if average_saturation <= 60:
        color_temperature_tendency = "neutral"
    elif color_temperature_score >= 6:
        color_temperature_tendency = "warm"
    elif color_temperature_score <= -6:
        color_temperature_tendency = "cool"
    else:
        color_temperature_tendency = "neutral"

    if motion_score >= 18:
        motion_intensity = "high"
    elif motion_score >= 8:
        motion_intensity = "medium"
    else:
        motion_intensity = "low"

    if camera_shake_score >= 6:
        camera_shake = "noticeable"
    elif camera_shake_score >= 2.5:
        camera_shake = "light"
    else:
        camera_shake = "stable"

    if face_detection_mode != "ok":
        presenter_stability = "unknown"
    elif face_presence_ratio >= 0.65 and face_stability_ratio >= 0.45:
        presenter_stability = "stable"
    elif face_presence_ratio >= 0.25:
        presenter_stability = "intermittent"
    else:
        presenter_stability = "rare"

    return {
        "mode": "ok",
        "average_brightness": average_brightness,
        "average_saturation": average_saturation,
        "brightness": brightness_label,
        "saturation": saturation_label,
        "color_temperature_tendency": color_temperature_tendency,
        "color_temperature_score": color_temperature_score,
        "motion_intensity": motion_intensity,
        "motion_score": motion_score,
        "camera_shake": camera_shake,
        "camera_shake_score": camera_shake_score,
        "face_detection_mode": face_detection_mode,
        "face_presence_ratio": face_presence_ratio,
        "average_face_ratio": average_face_ratio,
        "face_stability_ratio": face_stability_ratio,
        "presenter_stability": presenter_stability,
    }


def _build_style_dna_from_probe(probe_result: dict, scene_result: dict, visual_profile: dict, source_type: str, source_value: str) -> dict:
    style_dna = deepcopy(DEFAULT_STYLE_DNA)

    if probe_result["mode"] != "probed":
        style_dna["cards"].append(
            {
                "id": "probe-status",
                "title": "媒体探测待完成",
                "dimension": "source",
                "score": 0.45,
                "description": probe_result["reason"],
                "evidence_ranges": [{"start_sec": 0, "end_sec": 3, "reason": source_value[:80]}],
                "default_selected": False,
            }
        )
        return style_dna

    payload = probe_result["payload"]
    format_info = payload.get("format", {})
    streams = payload.get("streams", [])
    video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    duration = float(format_info.get("duration", 0) or 0)
    width = int(video_stream.get("width", 0) or 0)
    height = int(video_stream.get("height", 0) or 0)
    fps = _parse_frame_rate(video_stream.get("r_frame_rate"))
    format_name = format_info.get("format_name", "unknown")
    has_audio = audio_stream is not None
    is_vertical = height > width if width and height else False
    scene_count = scene_result.get("scene_count", 0)
    average_shot_length_sec = scene_result.get("average_shot_length_sec")
    brightness = visual_profile.get("brightness", "balanced")
    saturation = visual_profile.get("saturation", "medium")
    face_presence_ratio = visual_profile.get("face_presence_ratio", 0.0)
    average_face_ratio = visual_profile.get("average_face_ratio", 0.0)
    face_stability_ratio = visual_profile.get("face_stability_ratio", 0.0)
    presenter_stability = visual_profile.get("presenter_stability", "unknown")
    motion_intensity = visual_profile.get("motion_intensity", "low")
    motion_score = visual_profile.get("motion_score", 0.0)
    camera_shake = visual_profile.get("camera_shake", "stable")
    camera_shake_score = visual_profile.get("camera_shake_score", 0.0)
    color_temperature_tendency = visual_profile.get("color_temperature_tendency", "neutral")
    color_temperature_score = visual_profile.get("color_temperature_score", 0.0)

    if average_shot_length_sec and average_shot_length_sec <= 3:
        pace = "fast"
        pace_score = 0.81
        pace_desc = "镜头平均时长较短，节奏偏快。"
    elif average_shot_length_sec and average_shot_length_sec >= 8:
        pace = "slow"
        pace_score = 0.79
        pace_desc = "镜头平均时长较长，节奏偏慢。"
    elif duration >= 180:
        pace = "slow"
        pace_score = 0.78
        pace_desc = "参考片时长较长，推测更偏慢节奏叙事。"
    elif duration >= 60:
        pace = "medium"
        pace_score = 0.72
        pace_desc = "参考片时长中等，适合均衡叙事节奏。"
    else:
        pace = "fast"
        pace_score = 0.69
        pace_desc = "参考片时长较短，推测更偏紧凑节奏。"

    orientation_label = "vertical" if is_vertical else "horizontal"
    orientation_desc = "竖屏素材，更接近短视频构图。" if is_vertical else "横屏素材，更接近 vlog / 纪录式构图。"
    resolution_desc = f"参考片分辨率 {width or '未知'}x{height or '未知'}。"
    fps_desc = f"当前帧率约 {fps} FPS。" if fps else "当前未探测到有效帧率。"
    scene_desc = (
        f"检测到约 {scene_count} 个镜头，平均镜头时长约 {average_shot_length_sec} 秒。"
        if average_shot_length_sec
        else f"镜头切分状态：{scene_result.get('reason', '未知')}"
    )

    style_dna["profile"] = {
        "pace": pace,
        "orientation": orientation_label,
        "color_temperature": color_temperature_tendency,
        "contrast": "high" if width >= 1920 else "medium",
        "brightness": brightness,
        "saturation": saturation,
        "color_temperature_tendency": color_temperature_tendency,
        "color_temperature_score": color_temperature_score,
        "face_presence_ratio": face_presence_ratio,
        "average_face_ratio": average_face_ratio,
        "face_stability_ratio": face_stability_ratio,
        "presenter_stability": presenter_stability,
        "face_detection_mode": visual_profile.get("face_detection_mode", "unavailable"),
        "motion_intensity": motion_intensity,
        "motion_score": motion_score,
        "camera_shake": camera_shake,
        "camera_shake_score": camera_shake_score,
        "duration_sec": round(duration, 2),
        "resolution": f"{width}x{height}" if width and height else "unknown",
        "fps": fps,
        "format_name": format_name,
        "has_audio": has_audio,
        "scene_detection_ready": True,
        "scene_count": scene_count,
        "average_shot_length_sec": average_shot_length_sec,
    }
    style_dna["cards"] = [
        {
            "id": f"pace-{pace}",
            "title": "节奏判断",
            "dimension": "pacing",
            "score": pace_score,
            "description": pace_desc,
            "evidence_ranges": scene_result.get("evidence_ranges") or [{"start_sec": 0, "end_sec": min(15, max(3, int(duration) or 3)), "reason": "基于时长的节奏推断"}],
            "default_selected": True,
        },
        {
            "id": "scene-density",
            "title": "镜头密度",
            "dimension": "pacing",
            "score": 0.74 if scene_count else 0.4,
            "description": scene_desc,
            "evidence_ranges": scene_result.get("evidence_ranges") or [{"start_sec": 0, "end_sec": 5, "reason": scene_result.get("reason", "镜头切分未完成")}],
            "default_selected": False,
        },
        {
            "id": f"orientation-{orientation_label}",
            "title": "画幅方向",
            "dimension": "format",
            "score": 0.71,
            "description": orientation_desc,
            "evidence_ranges": [{"start_sec": 0, "end_sec": 5, "reason": resolution_desc}],
            "default_selected": False,
        },
        {
            "id": "resolution-shape",
            "title": "分辨率与帧率",
            "dimension": "format",
            "score": 0.67,
            "description": f"{resolution_desc} {fps_desc}",
            "evidence_ranges": [{"start_sec": 0, "end_sec": 5, "reason": format_name}],
            "default_selected": False,
        },
        {
            "id": "visual-look",
            "title": "画面观感",
            "dimension": "color",
            "score": 0.64 if visual_profile.get("mode") == "ok" else 0.41,
            "description": (
                f"亮度偏 {brightness}，饱和度偏 {saturation}，平均亮度 {visual_profile.get('average_brightness', '未知')}，平均饱和度 {visual_profile.get('average_saturation', '未知')}。"
                if visual_profile.get("mode") == "ok"
                else f"视觉统计未完成：{visual_profile.get('reason', '未知原因')}"
            ),
            "evidence_ranges": [{"start_sec": 0, "end_sec": 5, "reason": "基于抽帧视觉统计"}],
            "default_selected": False,
        },
        {
            "id": f"color-temperature-{color_temperature_tendency}",
            "title": "画面冷暖倾向",
            "dimension": "color",
            "score": 0.68 if color_temperature_tendency != "neutral" else 0.56,
            "description": f"基于抽样帧色彩分布的启发式估计，画面整体呈 {('偏暖' if color_temperature_tendency == 'warm' else '偏冷' if color_temperature_tendency == 'cool' else '中性')} 倾向，冷暖倾向值约 {round(color_temperature_score, 1)}。",
            "evidence_ranges": [{"start_sec": 0, "end_sec": 8, "reason": "基于抽样帧蓝黄轴分布的启发式估计，不等同于物理色温测量"}],
            "default_selected": False,
        },
        {
            "id": f"motion-intensity-{motion_intensity}",
            "title": "画面动态感",
            "dimension": "camera",
            "score": 0.78 if motion_intensity == "high" else 0.72 if motion_intensity == "medium" else 0.66,
            "description": f"基于抽样帧差分估计，画面整体动态感为 {motion_intensity}，差异分数约 {round(motion_score, 1)}。",
            "evidence_ranges": [{"start_sec": 0, "end_sec": 8, "reason": "基于相邻抽样帧灰度差分的粗略估计"}],
            "default_selected": True,
        },
        {
            "id": f"camera-shake-{camera_shake}",
            "title": "画面波动感",
            "dimension": "camera",
            "score": 0.8 if camera_shake == "noticeable" else 0.71 if camera_shake == "light" else 0.67,
            "description": f"基于抽样帧差分波动估计，画面波动感为 {camera_shake}，波动分数约 {round(camera_shake_score, 1)}。",
            "evidence_ranges": [{"start_sec": 0, "end_sec": 8, "reason": "基于帧差波动的启发式估计，不等同于精确手持抖动检测"}],
            "default_selected": False,
        },
        {
            "id": f"presenter-presence-{presenter_stability}",
            "title": "人物出镜密度",
            "dimension": "subject",
            "score": 0.76 if face_presence_ratio >= 0.25 else 0.48,
            "description": (
                f"抽样帧中约 {round(face_presence_ratio * 100)}% 检测到人脸，主体出镜稳定度为 {presenter_stability}。"
                if visual_profile.get("face_detection_mode") == "ok"
                else f"人物检测未完成：{visual_profile.get('face_detection_mode', '未知状态')}"
            ),
            "evidence_ranges": [{"start_sec": 0, "end_sec": 8, "reason": "基于抽帧人脸检测"}],
            "default_selected": True,
        },
        {
            "id": "presenter-scale",
            "title": "人物占画面比例",
            "dimension": "subject",
            "score": 0.71 if average_face_ratio >= 0.03 else 0.56,
            "description": (
                f"检测到的人脸平均占画面约 {round(average_face_ratio * 100, 2)}%，连续出镜稳定率约 {round(face_stability_ratio * 100)}%。"
                if visual_profile.get("face_detection_mode") == "ok"
                else "暂无有效的人脸占比统计。"
            ),
            "evidence_ranges": [{"start_sec": 0, "end_sec": 8, "reason": "基于抽帧最大人脸框统计"}],
            "default_selected": False,
        },
        {
            "id": "scene-detect-ready",
            "title": "镜头分析就绪",
            "dimension": "pipeline",
            "score": 0.58,
            "description": "已具备后续接入更细粒度镜头分析的基础媒体信息。",
            "evidence_ranges": [{"start_sec": 0, "end_sec": 5, "reason": scene_result.get("reason", "probe 完成")}],
            "default_selected": False,
        },
    ]
    return style_dna


def build_report(project_id: str, source_type: str, source_value: str, on_status=None) -> dict:
    probe_result = _probe_source(source_type, source_value, on_status=on_status)
    resolved_source_value = probe_result.get("resolved_source_value", source_value)
    if probe_result["mode"] == "probed":
        if on_status:
            on_status("scene_detecting")
        scene_result = detect_scenes(resolved_source_value)
        visual_profile = _extract_visual_profile(resolved_source_value)
    else:
        scene_result = {
            "mode": "skipped",
            "reason": "仅在媒体探测成功时执行镜头切分",
            "scene_count": 0,
            "average_shot_length_sec": None,
        }
        visual_profile = {"mode": "skipped", "reason": "仅在媒体探测成功时执行视觉统计"}
    style_dna = _build_style_dna_from_probe(probe_result, scene_result, visual_profile, source_type, source_value)
    summary = f"Phase 1.4 分析报告：source_type={source_type}，probe_mode={probe_result['mode']}，scene_mode={scene_result['mode']}。"
    if probe_result["mode"] == "probed":
        payload = probe_result["payload"]
        format_info = payload.get("format", {})
        streams = payload.get("streams", [])
        video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
        duration = round(float(format_info.get("duration", 0) or 0), 2)
        width = int(video_stream.get("width", 0) or 0)
        height = int(video_stream.get("height", 0) or 0)
        summary += f" 时长约 {duration} 秒，分辨率 {width or '未知'}x{height or '未知'}，镜头数 {scene_result.get('scene_count', 0)}。"
    else:
        summary += f" {probe_result['reason']}。"

    return {
        "project_id": project_id,
        "summary": summary,
        "probe": probe_result,
        "resolved_source_value": resolved_source_value,
        "scene_analysis": scene_result,
        "style_dna": style_dna,
    }
