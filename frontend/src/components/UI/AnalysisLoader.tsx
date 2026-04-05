type AnalysisLoaderProps = {
  jobStatus: string
  detail?: string | null
}

const statusLabels: Record<string, string> = {
  queued: '任务已提交',
  downloading: '正在下载参考片',
  probing: '正在探测媒体信息',
  scene_detecting: '正在进行镜头切分',
  running: '正在分析',
}

export function AnalysisLoader({ jobStatus, detail }: AnalysisLoaderProps) {
  const statusText = detail || statusLabels[jobStatus] || '正在生成镜头节奏、色彩和风格卡片。'

  return (
    <div className="panel" style={{ marginTop: 16 }}>
      <strong>分析中...</strong>
      <p>当前任务状态：{jobStatus}</p>
      <p>{statusText}</p>
    </div>
  )
}
