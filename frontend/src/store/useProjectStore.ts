import { create } from 'zustand'

type EvidenceRange = {
  start_sec: number
  end_sec: number
  reason: string
}

type StyleCard = {
  id: string
  title: string
  dimension: string
  score: number
  description: string
  evidence_ranges: EvidenceRange[]
  default_selected: boolean
}

type ProjectState = {
  projectId: string | null
  jobId: string | null
  jobStatus: string
  jobDetail: string
  summary: string
  profile: Record<string, unknown> | null
  cards: StyleCard[]
  sceneAnalysis: Record<string, unknown> | null
  resolvedSourceValue: string | null
  error: string
  setProjectId: (projectId: string) => void
  setJobState: (jobId: string | null, jobStatus: string, jobDetail?: string | null) => void
  setReport: (
    summary: string,
    profile: Record<string, unknown> | null,
    cards: StyleCard[],
    sceneAnalysis?: Record<string, unknown> | null,
    resolvedSourceValue?: string | null,
  ) => void
  setError: (error: string) => void
}

export const useProjectStore = create<ProjectState>((set) => ({
  projectId: null,
  jobId: null,
  jobStatus: 'idle',
  jobDetail: '',
  summary: '',
  profile: null,
  cards: [],
  sceneAnalysis: null,
  resolvedSourceValue: null,
  error: '',
  setProjectId: (projectId) => set({ projectId }),
  setJobState: (jobId, jobStatus, jobDetail = '') => set({ jobId, jobStatus, jobDetail }),
  setReport: (summary, profile, cards, sceneAnalysis = null, resolvedSourceValue = null) =>
    set({ summary, profile, cards, sceneAnalysis, resolvedSourceValue, error: '' }),
  setError: (error) => set({ error }),
}))
