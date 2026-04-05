type SummaryPanelProps = {
  summary: string
  profile: Record<string, unknown> | null
  sceneAnalysis?: Record<string, unknown> | null
  resolvedSourceValue?: string | null
}

const profileLabels: Record<string, string> = {
  pace: '节奏',
  orientation: '画幅方向',
  color_temperature: '色温倾向',
  contrast: '对比度',
  brightness: '亮度',
  saturation: '饱和度',
  color_temperature_tendency: '画面冷暖倾向',
  color_temperature_score: '冷暖倾向值',
  face_presence_ratio: '人脸出镜占比',
  average_face_ratio: '人脸平均占画面比例',
  face_stability_ratio: '连续出镜稳定率',
  presenter_stability: '出镜稳定度',
  face_detection_mode: '人脸检测状态',
  motion_intensity: '画面动态感',
  motion_score: '画面差异分数',
  camera_shake: '画面波动感',
  camera_shake_score: '波动分数',
  duration_sec: '时长(秒)',
  resolution: '分辨率',
  fps: '帧率',
  format_name: '封装格式',
  has_audio: '是否有音轨',
  scene_detection_ready: '镜头分析就绪',
  scene_count: '镜头数',
  average_shot_length_sec: '平均镜头时长(秒)',
}

const presenterStabilityLabels: Record<string, string> = {
  stable: '稳定',
  intermittent: '断续',
  rare: '极少',
  unknown: '未知',
}

const faceDetectionModeLabels: Record<string, string> = {
  ok: '可用',
  unavailable: '不可用',
  load_failed: '加载失败',
}

const colorTemperatureLabels: Record<string, string> = {
  warm: '偏暖',
  neutral: '中性',
  cool: '偏冷',
}

const motionIntensityLabels: Record<string, string> = {
  low: '低',
  medium: '中',
  high: '高',
}

const cameraShakeLabels: Record<string, string> = {
  stable: '低波动',
  light: '中等波动',
  noticeable: '高波动',
}

function formatProfileValue(key: string, value: unknown) {
  if (value == null) {
    return '暂无'
  }

  if (key === 'color_temperature' && typeof value === 'string') {
    return '已合并到画面冷暖倾向'
  }

  if (typeof value === 'number') {
    if (key.endsWith('_ratio')) {
      return `${(value * 100).toFixed(1)}%`
    }
    if (key === 'motion_score' || key === 'camera_shake_score' || key === 'color_temperature_score') {
      return value.toFixed(1)
    }
    return Number.isInteger(value) ? String(value) : value.toFixed(2)
  }

  if (key === 'presenter_stability') {
    return presenterStabilityLabels[String(value)] ?? String(value)
  }

  if (key === 'face_detection_mode') {
    return faceDetectionModeLabels[String(value)] ?? String(value)
  }

  if (key === 'color_temperature_tendency') {
    return colorTemperatureLabels[String(value)] ?? String(value)
  }

  if (key === 'motion_intensity') {
    return motionIntensityLabels[String(value)] ?? String(value)
  }

  if (key === 'camera_shake') {
    return cameraShakeLabels[String(value)] ?? String(value)
  }

  return String(value)
}

export function SummaryPanel({ summary, profile, sceneAnalysis, resolvedSourceValue }: SummaryPanelProps) {
  return (
    <div className="panel" style={{ marginBottom: 16 }}>
      <h2>分析摘要</h2>
      <p>{summary || '暂无摘要。'}</p>
      {resolvedSourceValue ? (
        <div className="panel" style={{ padding: 12, marginBottom: 12 }}>
          <strong>解析后的本地文件</strong>
          <div>{resolvedSourceValue}</div>
        </div>
      ) : null}
      {sceneAnalysis ? (
        <div className="panel" style={{ padding: 12, marginBottom: 12 }}>
          <strong>镜头分析状态</strong>
          <div>{sceneAnalysis.mode ? String(sceneAnalysis.mode) : '暂无'}</div>
          <div>{sceneAnalysis.reason ? String(sceneAnalysis.reason) : '暂无原因'}</div>
        </div>
      ) : null}
      {profile ? (
        <div className="card-list">
          {Object.entries(profile).map(([key, value]) => (
            <div key={key} className="panel" style={{ padding: 12 }}>
              <strong>{profileLabels[key] ?? key}</strong>
              <div>{formatProfileValue(key, value)}</div>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  )
}
