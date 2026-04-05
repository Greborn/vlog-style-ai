import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
})

export type JobResponse = {
  job_id: string
  project_id: string
  status: string
  detail?: string | null
}

export type AssetResponse = {
  asset_id: string
  project_id: string
  source_type: string
  source_value: string
  label?: string | null
}

export type ReportResponse = {
  project_id: string
  summary: string
  probe?: Record<string, unknown>
  resolved_source_value?: string | null
  scene_analysis?: Record<string, unknown> | null
  style_dna: {
    profile: Record<string, unknown>
    cards: Array<Record<string, unknown>>
  }
}

export async function createProject(name: string) {
  const { data } = await api.post('/projects', { name })
  return data
}

export async function registerLocalAsset(projectId: string, filePath: string, label?: string) {
  const { data } = await api.post(`/projects/${projectId}/assets/register-local`, {
    file_path: filePath,
    label,
  })
  return data as AssetResponse
}

export async function createReferenceAnalysis(projectId: string, sourceValue: string) {
  const sourceType = sourceValue.startsWith('http') ? 'url' : 'local_file'
  if (sourceType === 'local_file') {
    const asset = await registerLocalAsset(projectId, sourceValue, 'reference-local')
    const { data } = await api.post(`/projects/${projectId}/jobs/analyze-reference`, {
      source_type: asset.source_type,
      source_value: asset.source_value,
      asset_id: asset.asset_id,
    })
    return data as JobResponse
  }

  const { data } = await api.post(`/projects/${projectId}/jobs/analyze-reference`, {
    source_type: sourceType,
    source_value: sourceValue,
  })
  return data as JobResponse
}

export async function fetchJob(projectId: string, jobId: string) {
  const { data } = await api.get(`/projects/${projectId}/jobs/${jobId}`)
  return data as JobResponse
}

export async function fetchReport(projectId: string) {
  const { data } = await api.get(`/projects/${projectId}/report`)
  return data as ReportResponse
}
